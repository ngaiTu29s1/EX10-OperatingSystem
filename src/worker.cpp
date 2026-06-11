#include <iostream>
#include <thread>
#include <mutex>
#include <chrono>
#include <string>
#include <unistd.h>
#include <sys/socket.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include "protocol.h"
#include "tasks.h"

// Biến điều khiển Worker
int worker_id = 1;
std::string master_ip = "127.0.0.1";
int master_port = 8080;
int cpu_cores = 4;
int client_fd = -1;

std::mutex socket_write_mtx;

// Gửi JSON an toàn đa luồng
bool send_json_safe(int fd, const json& j) {
    std::lock_guard<std::mutex> lock(socket_write_mtx);
    return send_json(fd, j);
}

// In nhật ký kèm dấu thời gian
void log_worker(const std::string& message) {
    auto now = std::chrono::system_clock::to_time_t(std::chrono::system_clock::now());
    struct tm buf;
    localtime_r(&now, &buf);
    char time_str[32];
    strftime(time_str, sizeof(time_str), "%H:%M:%S", &buf);
    std::cout << "[" << time_str << "][WORKER_" << worker_id << "] " << message << std::endl;
}

// Luồng gửi Heartbeat định kỳ mỗi 2 giây
void heartbeat_sender_thread() {
    log_worker("Luong gui Heartbeat da bat dau.");
    while (true) {
        std::this_thread::sleep_for(std::chrono::seconds(2));
        
        json hb_msg = {
            {"type", "HEARTBEAT"},
            {"worker_id", worker_id}
        };
        
        if (!send_json_safe(client_fd, hb_msg)) {
            log_worker("Gui Heartbeat that bai! Ket noi den Master bi ngat.");
            break;
        }
        // log_worker("Da gui Heartbeat.");
    }
}

int main(int argc, char* argv[]) {
    // Cú pháp: ./worker [worker_id] [master_port] [cpu_cores] [master_ip]
    if (argc > 1) {
        worker_id = std::stoi(argv[1]);
    }
    if (argc > 2) {
        master_port = std::stoi(argv[2]);
    }
    if (argc > 3) {
        cpu_cores = std::stoi(argv[3]);
    }
    if (argc > 4) {
        master_ip = argv[4];
    }
    
    log_worker("Khoi dong Worker Node...");
    
    // Kết nối tới Master
    client_fd = socket(AF_INET, SOCK_STREAM, 0);
    if (client_fd < 0) {
        std::cerr << "Loi tao socket Worker!" << std::endl;
        return 1;
    }
    
    struct sockaddr_in serv_addr;
    serv_addr.sin_family = AF_INET;
    serv_addr.sin_port = htons(master_port);
    
    if (inet_pton(AF_INET, master_ip.c_str(), &serv_addr.sin_addr) <= 0) {
        std::cerr << "Dia chi IP cua Master khong hop le!" << std::endl;
        return 1;
    }
    
    log_worker("Dang ket noi den Master tai " + master_ip + ":" + std::to_string(master_port) + "...");
    if (connect(client_fd, (struct sockaddr*)&serv_addr, sizeof(serv_addr)) < 0) {
        std::cerr << "Ket noi den Master that bai!" << std::endl;
        return 1;
    }
    
    log_worker("Da ket noi den Master. Dang gui yeu cau dang ky...");
    
    // Gửi yêu cầu đăng ký ban đầu
    json reg_msg = {
        {"type", "REGISTER"},
        {"worker_id", worker_id},
        {"cpu_cores", cpu_cores}
    };
    
    if (!send_json_safe(client_fd, reg_msg)) {
        std::cerr << "Gui thong diep REGISTER that bai!" << std::endl;
        close(client_fd);
        return 1;
    }
    
    // Đợi ACK từ Master
    json ack;
    if (!receive_json(client_fd, ack) || ack.value("status", "") != "OK") {
        std::cerr << "Master tu choi yeu cau dang ky!" << std::endl;
        close(client_fd);
        return 1;
    }
    
    log_worker("Dang ky thanh cong!");
    
    // Khởi động luồng gửi Heartbeat
    std::thread(heartbeat_sender_thread).detach();
    
    // Vòng lặp chính: Đợi nhận tác vụ và thực thi
    while (true) {
        json task_msg;
        if (!receive_json(client_fd, task_msg)) {
            log_worker("Ket noi den Master bi ngat! Dung Worker.");
            break;
        }
        
        std::string type = task_msg.value("type", "");
        if (type == "TASK") {
            int task_id = task_msg.value("task_id", -1);
            std::string op = task_msg.value("operation", "");
            std::string input = task_msg.value("input", "");
            
            log_worker("Nhan duoc tac vu " + std::to_string(task_id) + " (" + op + ") voi input: " + input);
            
            std::string output_str = "";
            try {
                if (op == "prime_counting") {
                    int n = std::stoi(input);
                    int res = count_primes(n);
                    output_str = std::to_string(res);
                } else if (op == "matrix_mult") {
                    int size = std::stoi(input);
                    double res = matrix_multiply(size);
                    output_str = std::to_string(res);
                } else if (op == "monte_carlo") {
                    int samples = std::stoi(input);
                    double res = monte_carlo_pi(samples);
                    output_str = std::to_string(res);
                } else if (op == "word_count") {
                    output_str = word_count(input);
                } else {
                    output_str = "ERROR: Loai tac vu khong hop le!";
                }
            } catch (const std::exception& e) {
                output_str = std::string("ERROR: Exception: ") + e.what();
            }
            
            log_worker("Hoan thanh tac vu " + std::to_string(task_id) + ". Gui ket qua ve Master.");
            
            // Gửi kết quả về Master
            json res_msg = {
                {"type", "RESULT"},
                {"task_id", task_id},
                {"output", output_str}
            };
            
            if (!send_json_safe(client_fd, res_msg)) {
                log_worker("Gui ket qua that bai! Ket noi den Master da hong.");
                break;
            }
        }
    }
    
    close(client_fd);
    return 0;
}
