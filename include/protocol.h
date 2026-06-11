#ifndef PROTOCOL_H
#define PROTOCOL_H

#include <iostream>
#include <string>
#include <vector>
#include <sys/socket.h>
#include <netinet/in.h>
#include <unistd.h>
#include <arpa/inet.h>
#include <chrono>
#include "json.hpp"

using json = nlohmann::json;

// Cấu trúc đại diện cho một Task trong hệ thống
struct Task {
    int task_id;
    std::string type;         // "prime_counting", "matrix_mult", "monte_carlo", "word_count"
    std::string input_data;   // chứa tham số dạng chuỗi (ví dụ: "1000000" hoặc "200" hoặc đường dẫn file)
    std::string status;       // "READY", "RUNNING", "COMPLETED", "FAILED"
    int assigned_worker;      // ID of worker, -1 if none
    std::string output_data;  // Kết quả dạng chuỗi
    
    // Chuyển đổi sang JSON
    json to_json() const {
        return json{
            {"task_id", task_id},
            {"type", type},
            {"input_data", input_data},
            {"status", status},
            {"assigned_worker", assigned_worker},
            {"output_data", output_data}
        };
    }

    // Khởi tạo từ JSON
    static Task from_json(const json& j) {
        Task t;
        t.task_id = j.at("task_id").get<int>();
        t.type = j.at("type").get<std::string>();
        t.input_data = j.at("input_data").get<std::string>();
        t.status = j.at("status").get<std::string>();
        t.assigned_worker = j.at("assigned_worker").get<int>();
        t.output_data = j.at("output_data").get<std::string>();
        return t;
    }
};

// Cấu trúc lưu thông tin của Worker phía Master
struct WorkerInfo {
    int worker_id;
    bool alive;
    int cpu_cores;
    int current_load;
    std::chrono::steady_clock::time_point last_heartbeat;
    int socket_fd;
};

// Gửi chính xác N bytes qua socket (xử lý ghi một phần)
inline bool write_all(int fd, const void* buffer, size_t length) {
    const char* ptr = reinterpret_cast<const char*>(buffer);
    while (length > 0) {
        ssize_t written = write(fd, ptr, length);
        if (written <= 0) {
            if (written < 0 && (errno == EAGAIN || errno == EWOULDBLOCK || errno == EINTR)) {
                continue;
            }
            return false; // Lỗi socket hoặc đóng kết nối
        }
        ptr += written;
        length -= written;
    }
    return true;
}

// Đọc chính xác N bytes từ socket (xử lý đọc một phần)
inline bool read_all(int fd, void* buffer, size_t length) {
    char* ptr = reinterpret_cast<char*>(buffer);
    while (length > 0) {
        ssize_t bytes_read = read(fd, ptr, length);
        if (bytes_read <= 0) {
            if (bytes_read < 0 && (errno == EAGAIN || errno == EWOULDBLOCK || errno == EINTR)) {
                continue;
            }
            return false; // Lỗi socket hoặc kết nối bị đóng bởi bên kia
        }
        ptr += bytes_read;
        length -= bytes_read;
    }
    return true;
}

// Gửi một đối tượng JSON qua socket bằng cách tiền tố độ dài (4 bytes)
inline bool send_json(int fd, const json& j) {
    std::string s = j.dump();
    uint32_t len = s.length();
    uint32_t net_len = htonl(len);
    
    // Gửi độ dài (4 bytes)
    if (!write_all(fd, &net_len, sizeof(net_len))) {
        return false;
    }
    // Gửi nội dung chuỗi JSON
    return write_all(fd, s.data(), len);
}

// Nhận một đối tượng JSON từ socket
inline bool receive_json(int fd, json& j) {
    uint32_t net_len = 0;
    
    // Đọc độ dài (4 bytes)
    if (!read_all(fd, &net_len, sizeof(net_len))) {
        return false;
    }
    uint32_t len = ntohl(net_len);
    
    // Đọc nội dung chuỗi JSON
    std::vector<char> buffer(len + 1, 0);
    if (!read_all(fd, buffer.data(), len)) {
        return false;
    }
    
    try {
        j = json::parse(buffer.data());
        return true;
    } catch (const std::exception& e) {
        std::cerr << "Lỗi phân tích cú pháp JSON: " << e.what() << std::endl;
        return false;
    }
}

#endif // PROTOCOL_H
