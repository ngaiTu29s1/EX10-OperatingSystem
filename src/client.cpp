#include <iostream>
#include <chrono>
#include <string>
#include <unistd.h>
#include <sys/socket.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include "protocol.h"

int main(int argc, char* argv[]) {
    int num_tasks = 10;
    std::string task_type = "prime_counting";
    std::string task_input = "200000";
    int master_port = 8080;
    std::string master_ip = "127.0.0.1";
    
    // Cú pháp: ./client [num_tasks] [task_type] [task_input] [master_port] [master_ip]
    if (argc > 1) {
        num_tasks = std::stoi(argv[1]);
    }
    if (argc > 2) {
        task_type = argv[2];
    }
    if (argc > 3) {
        task_input = argv[3];
    }
    if (argc > 4) {
        master_port = std::stoi(argv[4]);
    }
    if (argc > 5) {
        master_ip = argv[5];
    }
    
    std::cout << "[CLIENT] Dang khoi tao. Chuan bi gui " << num_tasks << " tac vu loai: " 
              << task_type << " voi dau vao: " << task_input << std::endl;
              
    // Kết nối tới Master
    int client_fd = socket(AF_INET, SOCK_STREAM, 0);
    if (client_fd < 0) {
        std::cerr << "[CLIENT] Loi tao socket!" << std::endl;
        return 1;
    }
    
    struct sockaddr_in serv_addr;
    serv_addr.sin_family = AF_INET;
    serv_addr.sin_port = htons(master_port);
    
    if (inet_pton(AF_INET, master_ip.c_str(), &serv_addr.sin_addr) <= 0) {
        std::cerr << "[CLIENT] Dia chi IP cua Master khong hop le!" << std::endl;
        return 1;
    }
    
    std::cout << "[CLIENT] Dang ket noi toi Master tai " << master_ip << ":" << master_port << "..." << std::endl;
    if (connect(client_fd, (struct sockaddr*)&serv_addr, sizeof(serv_addr)) < 0) {
        std::cerr << "[CLIENT] Ket noi toi Master that bai!" << std::endl;
        return 1;
    }
    
    // Tạo cấu trúc danh sách task
    json tasks_arr = json::array();
    for (int i = 1; i <= num_tasks; ++i) {
        json t = {
            {"task_id", i},
            {"type", task_type},
            {"input_data", task_input},
            {"status", "READY"},
            {"assigned_worker", -1},
            {"output_data", ""}
        };
        tasks_arr.push_back(t);
    }
    
    json submit_msg = {
        {"type", "SUBMIT_TASKS"},
        {"tasks", tasks_arr}
    };
    
    std::cout << "[CLIENT] Da gui thong diep SUBMIT_TASKS. Dang thuc hien do thoi gian chay..." << std::endl;
    auto start_time = std::chrono::high_resolution_clock::now();
    
    if (!send_json(client_fd, submit_msg)) {
        std::cerr << "[CLIENT] Gui danh sach tac vu that bai!" << std::endl;
        close(client_fd);
        return 1;
    }
    
    // Đợi kết quả
    json response;
    if (!receive_json(client_fd, response)) {
        std::cerr << "[CLIENT] Nhieu kha nang ket noi voi Master bi dut hoac xay ra loi khi xu ly!" << std::endl;
        close(client_fd);
        return 1;
    }
    
    auto end_time = std::chrono::high_resolution_clock::now();
    auto elapsed = std::chrono::duration_cast<std::chrono::milliseconds>(end_time - start_time).count();
    
    std::cout << "\n==============================================" << std::endl;
    std::cout << "[CLIENT] DA NHAN KET QUA TU MASTER!" << std::endl;
    std::cout << "Tong thoi gian xu ly: " << elapsed << " ms (" << (elapsed / 1000.0) << " giay)" << std::endl;
    std::cout << "Thong luong (Throughput): " << (num_tasks / (elapsed / 1000.0)) << " tac vu/giay" << std::endl;
    std::cout << "==============================================\n" << std::endl;
    
    // Hien thi mot vai ket qua tieu bieu
    if (response.contains("tasks") && response["tasks"].is_array()) {
        auto res_arr = response["tasks"];
        std::cout << "Chi tiet mot so tac vu da hoan thanh:" << std::endl;
        int display_limit = std::min(5, (int)res_arr.size());
        for (int i = 0; i < display_limit; ++i) {
            auto t = res_arr[i];
            std::cout << " - Task ID " << t.value("task_id", -1) 
                      << " | Worker: " << t.value("assigned_worker", -1) 
                      << " | Status: " << t.value("status", "") 
                      << " | Output: " << t.value("output_data", "") << std::endl;
        }
        if ((int)res_arr.size() > display_limit) {
            std::cout << " ... va " << (res_arr.size() - display_limit) << " tac vu khac." << std::endl;
        }
    }
    
    close(client_fd);
    return 0;
}
