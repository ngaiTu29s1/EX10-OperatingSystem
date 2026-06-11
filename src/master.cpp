#include <iostream>
#include <thread>
#include <mutex>
#include <condition_variable>
#include <vector>
#include <map>
#include <chrono>
#include <algorithm>
#include <unistd.h>
#include <sys/socket.h>
#include <netinet/in.h>
#include "protocol.h"

// Biến toàn cục để lưu trữ cấu hình hệ thống
std::string scheduling_policy = "fifo"; // "fifo", "rr", "ll"
int port = 8080;

// Các cấu trúc dữ liệu dùng chung
std::vector<Task> global_tasks;
std::map<int, WorkerInfo> workers; // worker_id -> WorkerInfo

// Khóa đồng bộ và biến điều kiện
std::mutex mtx;
std::condition_variable cv_scheduler;
std::condition_variable cv_clients;

// Biến điều khiển Round Robin
size_t rr_worker_index = 0;

// Hàm in nhật ký kèm dấu thời gian
void log_msg(const std::string& prefix, const std::string& message) {
    auto now = std::chrono::system_clock::to_time_t(std::chrono::system_clock::now());
    struct tm buf;
    localtime_r(&now, &buf);
    char time_str[32];
    strftime(time_str, sizeof(time_str), "%H:%M:%S", &buf);
    std::cout << "[" << time_str << "][" << prefix << "] " << message << std::endl;
}

// Xử lý khi phát hiện Worker bị lỗi
void handle_worker_failure(int worker_id) {
    std::lock_guard<std::mutex> lock(mtx);
    if (workers.find(worker_id) == workers.end() || !workers[worker_id].alive) {
        return;
    }
    
    workers[worker_id].alive = false;
    log_msg("MASTER", "Worker " + std::to_string(worker_id) + " bi loi (mat heartbeat/ngat ket noi). Dang thuc hien phuc hoi...");
    
    // Dong socket cua worker do
    close(workers[worker_id].socket_fd);
    
    // Tim tat ca cac tac vu dang chay tren worker nay va chuyen lai ve READY
    int reassigned_count = 0;
    for (auto& t : global_tasks) {
        if (t.assigned_worker == worker_id && t.status == "RUNNING") {
            t.status = "READY";
            t.assigned_worker = -1;
            reassigned_count++;
        }
    }
    
    log_msg("MASTER", "Da chuyen " + std::to_string(reassigned_count) + " tac vu cua Worker " + std::to_string(worker_id) + " ve trang thai READY.");
    
    // Thong bao cho scheduler lap lich lai
    cv_scheduler.notify_all();
}

// Luồng xử lý kết nối trực tiếp với từng Worker sau khi dang ky
void handle_worker_connection(int worker_id, int fd) {
    log_msg("MASTER", "Bat dau theo doi tin nhan tu Worker " + std::to_string(worker_id));
    while (true) {
        json msg;
        if (!receive_json(fd, msg)) {
            // Ngắt kết nối socket
            break;
        }
        
        std::string type = msg.value("type", "");
        if (type == "HEARTBEAT") {
            std::lock_guard<std::mutex> lock(mtx);
            if (workers.find(worker_id) != workers.end() && workers[worker_id].alive) {
                workers[worker_id].last_heartbeat = std::chrono::steady_clock::now();
                // log_msg("MASTER", "Nhan heartbeat tu Worker " + std::to_string(worker_id));
            }
        } else if (type == "RESULT") {
            int task_id = msg.value("task_id", -1);
            std::string output = msg.value("output", "");
            
            std::lock_guard<std::mutex> lock(mtx);
            // Cập nhật tác vụ
            auto it = std::find_if(global_tasks.begin(), global_tasks.end(), [task_id](const Task& t) {
                return t.task_id == task_id;
            });
            
            if (it != global_tasks.end()) {
                it->status = "COMPLETED";
                it->output_data = output;
                log_msg("MASTER", "Tac vu " + std::to_string(task_id) + " da HOAN THANH boi Worker " + std::to_string(worker_id) + ". Ket qua: " + output);
            }
            
            // Giảm tải cho worker
            if (workers.find(worker_id) != workers.end()) {
                workers[worker_id].current_load = std::max(0, workers[worker_id].current_load - 1);
            }
            
            // Thông báo cho Scheduler và Client đang đợi
            cv_scheduler.notify_all();
            cv_clients.notify_all();
        }
    }
    
    // Nếu thoát khỏi vòng lặp có nghĩa là socket bị đứt
    handle_worker_failure(worker_id);
}

// Luồng giám sát nhịp tim (Heartbeat Monitor)
void heartbeat_monitor_thread() {
    log_msg("MONITOR", "Luong Giam Sat Heartbeat da bat dau.");
    while (true) {
        std::this_thread::sleep_for(std::chrono::seconds(1));
        auto now = std::chrono::steady_clock::now();
        
        std::vector<int> failed_workers;
        {
            std::lock_guard<std::mutex> lock(mtx);
            for (auto& pair : workers) {
                if (pair.second.alive) {
                    auto elapsed = std::chrono::duration_cast<std::chrono::seconds>(now - pair.second.last_heartbeat).count();
                    if (elapsed > 6) {
                        failed_workers.push_back(pair.first);
                    }
                }
            }
        }
        
        for (int wid : failed_workers) {
            handle_worker_failure(wid);
        }
    }
}

// Lựa chọn Worker tiếp theo dựa trên chính sách lập lịch
// Yêu cầu: Đang giữ khóa mtx
int select_worker() {
    std::vector<int> active_worker_ids;
    for (const auto& pair : workers) {
        if (pair.second.alive) {
            active_worker_ids.push_back(pair.first);
        }
    }
    
    if (active_worker_ids.empty()) {
        return -1;
    }
    
    if (scheduling_policy == "rr") {
        // Round Robin
        if (rr_worker_index >= active_worker_ids.size()) {
            rr_worker_index = 0;
        }
        int selected = active_worker_ids[rr_worker_index];
        rr_worker_index = (rr_worker_index + 1) % active_worker_ids.size();
        return selected;
    } else if (scheduling_policy == "ll") {
        // Least Loaded (Tải ít nhất)
        int min_load = 999999;
        int selected = -1;
        for (int wid : active_worker_ids) {
            if (workers[wid].current_load < min_load) {
                min_load = workers[wid].current_load;
                selected = wid;
            }
        }
        return selected;
    } else {
        // Mặc định: FIFO (Ta chọn bất cứ worker nào còn tài nguyên rảnh hoặc tải thấp nhất)
        // Trong FIFO, việc lựa chọn task theo thứ tự đến là chính, ở đây ta phân bổ cho worker có tải thấp nhất
        int min_load = 999999;
        int selected = -1;
        for (int wid : active_worker_ids) {
            if (workers[wid].current_load < workers[wid].cpu_cores) { // Ưu tiên worker chưa đầy tải
                if (workers[wid].current_load < min_load) {
                    min_load = workers[wid].current_load;
                    selected = wid;
                }
            }
        }
        // Nếu tất cả các worker đều bận, chọn worker có tải thấp nhất
        if (selected == -1) {
            int min_load_all = 999999;
            for (int wid : active_worker_ids) {
                if (workers[wid].current_load < min_load_all) {
                    min_load_all = workers[wid].current_load;
                    selected = wid;
                }
            }
        }
        return selected;
    }
}

// Luồng lập lịch tác vụ (Scheduler Thread)
void scheduler_thread() {
    log_msg("SCHEDULER", "Luong Lap Lich da bat dau. Chinh sach: " + scheduling_policy);
    while (true) {
        std::unique_lock<std::mutex> lock(mtx);
        
        // Đợi cho đến khi có tác vụ READY và có ít nhất một Worker ALIVE
        cv_scheduler.wait(lock, []() {
            bool has_ready_task = std::any_of(global_tasks.begin(), global_tasks.end(), [](const Task& t) {
                return t.status == "READY";
            });
            bool has_alive_worker = std::any_of(workers.begin(), workers.end(), [](const auto& pair) {
                return pair.second.alive;
            });
            return has_ready_task && has_alive_worker;
        });
        
        // Tìm tác vụ READY đầu tiên (FIFO theo thứ tự hàng đợi)
        auto task_it = std::find_if(global_tasks.begin(), global_tasks.end(), [](const Task& t) {
            return t.status == "READY";
        });
        
        if (task_it != global_tasks.end()) {
            int worker_id = select_worker();
            if (worker_id != -1) {
                // Giao việc
                Task& t = *task_it;
                t.status = "RUNNING";
                t.assigned_worker = worker_id;
                workers[worker_id].current_load++;
                
                log_msg("SCHEDULER", "Giao tac vu " + std::to_string(t.task_id) + " (" + t.type + ") cho Worker " + std::to_string(worker_id) + " (Tai hien tai: " + std::to_string(workers[worker_id].current_load) + ")");
                
                // Gửi gói tin giao việc qua socket của worker
                int worker_fd = workers[worker_id].socket_fd;
                json job_msg = {
                    {"type", "TASK"},
                    {"task_id", t.task_id},
                    {"operation", t.type},
                    {"input", t.input_data}
                };
                
                // Giải phóng khóa trước khi gửi qua mạng để tránh block hệ thống
                lock.unlock();
                if (!send_json(worker_fd, job_msg)) {
                    log_msg("SCHEDULER", "Gui tac vu that bai cho Worker " + std::to_string(worker_id));
                    handle_worker_failure(worker_id);
                }
                lock.lock();
            }
        }
    }
}

// Luồng xử lý kết nối tạm thời từ Client (Submitter) hoặc Worker đăng ký ban đầu
void handle_client_connection(int client_fd) {
    json request;
    if (!receive_json(client_fd, request)) {
        close(client_fd);
        return;
    }
    
    std::string type = request.value("type", "");
    
    if (type == "REGISTER") {
        int worker_id = request.value("worker_id", -1);
        int cpu_cores = request.value("cpu_cores", 1);
        
        if (worker_id == -1) {
            close(client_fd);
            return;
        }
        
        {
            std::lock_guard<std::mutex> lock(mtx);
            WorkerInfo w;
            w.worker_id = worker_id;
            w.alive = true;
            w.cpu_cores = cpu_cores;
            w.current_load = 0;
            w.last_heartbeat = std::chrono::steady_clock::now();
            w.socket_fd = client_fd;
            
            workers[worker_id] = w;
            log_msg("MASTER", "Worker " + std::to_string(worker_id) + " dang ky thanh cong. CPU Cores: " + std::to_string(cpu_cores));
            
            // Trả về kết quả đăng ký thành công cho worker
            json ack = {{"status", "OK"}};
            send_json(client_fd, ack);
            
            // Kích hoạt Scheduler kiểm tra công việc mới
            cv_scheduler.notify_all();
        }
        
        // Chuyển socket này sang luồng giám sát Worker kết nối lâu dài
        std::thread(handle_worker_connection, worker_id, client_fd).detach();
        
    } else if (type == "SUBMIT_TASKS") {
        std::vector<int> submitted_ids;
        std::vector<Task> new_tasks;
        
        if (request.contains("tasks") && request["tasks"].is_array()) {
            for (auto& jt : request["tasks"]) {
                Task t = Task::from_json(jt);
                t.status = "READY";
                t.assigned_worker = -1;
                new_tasks.push_back(t);
                submitted_ids.push_back(t.task_id);
            }
        }
        
        log_msg("MASTER", "Nhan yeu cau SUBMIT tu Client voi " + std::to_string(new_tasks.size()) + " tac vu.");
        
        {
            std::lock_guard<std::mutex> lock(mtx);
            for (const auto& t : new_tasks) {
                global_tasks.push_back(t);
            }
            cv_scheduler.notify_all();
        }
        
        // Đợi cho đến khi tất cả các task vừa submit đạt trạng thái COMPLETED
        std::unique_lock<std::mutex> lock(mtx);
        cv_clients.wait(lock, [&submitted_ids]() {
            for (int tid : submitted_ids) {
                auto it = std::find_if(global_tasks.begin(), global_tasks.end(), [tid](const Task& t) {
                    return t.task_id == tid;
                });
                if (it == global_tasks.end() || it->status != "COMPLETED") {
                    return false; // Còn ít nhất 1 tác vụ chưa hoàn thành
                }
            }
            return true;
        });
        
        // Thu thập kết quả trả về cho client
        json response = {{"type", "RESULTS"}, {"tasks", json::array()}};
        for (int tid : submitted_ids) {
            auto it = std::find_if(global_tasks.begin(), global_tasks.end(), [tid](const Task& t) {
                return t.task_id == tid;
            });
            if (it != global_tasks.end()) {
                response["tasks"].push_back(it->to_json());
            }
        }
        
        lock.unlock();
        send_json(client_fd, response);
        close(client_fd);
        log_msg("MASTER", "Da tra lai tat ca ket qua va ngat ket noi voi Client Submitter.");
    } else {
        // Bản tin không hợp lệ
        close(client_fd);
    }
}

int main(int argc, char* argv[]) {
    // Phân tích tham số dòng lệnh
    // Cú pháp: ./master [fifo|rr|ll] [port]
    if (argc > 1) {
        scheduling_policy = argv[1];
        if (scheduling_policy != "fifo" && scheduling_policy != "rr" && scheduling_policy != "ll") {
            std::cerr << "Chinh sach lap lich khong hop le. Chon: fifo, rr, ll." << std::endl;
            return 1;
        }
    }
    if (argc > 2) {
        port = std::stoi(argv[2]);
    }
    
    log_msg("MASTER", "Khoi dong Master Node...");
    
    // Khởi động các luồng Scheduler và Heartbeat Monitor
    std::thread(scheduler_thread).detach();
    std::thread(heartbeat_monitor_thread).detach();
    
    // Thiết lập TCP Socket Server
    int server_fd = socket(AF_INET, SOCK_STREAM, 0);
    if (server_fd < 0) {
        std::cerr << "Loi tao socket Master!" << std::endl;
        return 1;
    }
    
    int opt = 1;
    if (setsockopt(server_fd, SOL_SOCKET, SO_REUSEADDR, &opt, sizeof(opt)) < 0) {
        std::cerr << "Loi thiet lap SO_REUSEADDR!" << std::endl;
        return 1;
    }
    
    struct sockaddr_in address;
    address.sin_family = AF_INET;
    address.sin_addr.s_addr = INADDR_ANY;
    address.sin_port = htons(port);
    
    if (bind(server_fd, (struct sockaddr*)&address, sizeof(address)) < 0) {
        std::cerr << "Loi bind socket vao port " << port << "!" << std::endl;
        return 1;
    }
    
    if (listen(server_fd, 20) < 0) {
        std::cerr << "Loi listen tren socket!" << std::endl;
        return 1;
    }
    
    log_msg("MASTER", "Master dang lang nghe tren port " + std::to_string(port) + "...");
    
    while (true) {
        struct sockaddr_in client_addr;
        socklen_t addr_len = sizeof(client_addr);
        int client_fd = accept(server_fd, (struct sockaddr*)&client_addr, &addr_len);
        if (client_fd >= 0) {
            std::thread(handle_client_connection, client_fd).detach();
        }
    }
    
    close(server_fd);
    return 0;
}
