#include "tasks.h"
#include <vector>
#include <random>
#include <sstream>
#include <map>
#include <algorithm>
#include <fstream>
#include <iostream>

// Kiểm tra số nguyên tố
static bool is_prime(int num) {
    if (num <= 1) return false;
    if (num <= 3) return true;
    if (num % 2 == 0 || num % 3 == 0) return false;
    for (int i = 5; i * i <= num; i += 6) {
        if (num % i == 0 || num % (i + 2) == 0) return false;
    }
    return true;
}

// Đếm số nguyên tố <= N
int count_primes(int n) {
    int count = 0;
    for (int i = 2; i <= n; ++i) {
        if (is_prime(i)) {
            count++;
        }
    }
    return count;
}

// Nhân hai ma trận size x size ngẫu nhiên, trả về checksum tổng ma trận kết quả
double matrix_multiply(int size) {
    if (size <= 0) return 0.0;
    
    // Khởi tạo bộ sinh số ngẫu nhiên
    std::mt19937 prng(1337);
    std::uniform_real_distribution<double> dist(0.0, 1.0);
    
    std::vector<std::vector<double>> A(size, std::vector<double>(size));
    std::vector<std::vector<double>> B(size, std::vector<double>(size));
    std::vector<std::vector<double>> C(size, std::vector<double>(size, 0.0));
    
    for (int i = 0; i < size; ++i) {
        for (int j = 0; j < size; ++j) {
            A[i][j] = dist(prng);
            B[i][j] = dist(prng);
        }
    }
    
    // Thực hiện phép nhân
    for (int i = 0; i < size; ++i) {
        for (int k = 0; k < size; ++k) {
            for (int j = 0; j < size; ++j) {
                C[i][j] += A[i][k] * B[k][j];
            }
        }
    }
    
    // Tính checksum
    double sum = 0.0;
    for (int i = 0; i < size; ++i) {
        for (int j = 0; j < size; ++j) {
            sum += C[i][j];
        }
    }
    return sum;
}

// Tính Monte Carlo Pi
double monte_carlo_pi(int samples) {
    if (samples <= 0) return 0.0;
    
    std::mt19937 prng(std::random_device{}());
    std::uniform_real_distribution<double> dist(0.0, 1.0);
    
    int inside_circle = 0;
    for (int i = 0; i < samples; ++i) {
        double x = dist(prng);
        double y = dist(prng);
        if (x * x + y * y <= 1.0) {
            inside_circle++;
        }
    }
    
    return 4.0 * inside_circle / samples;
}

// Đếm tần suất từ
std::string word_count(const std::string& input_text_or_path) {
    std::string text = "";
    
    // Thử mở như một đường dẫn file, nếu không thành công coi như là text trực tiếp
    std::ifstream infile(input_text_or_path);
    if (infile.is_open()) {
        std::stringstream buffer;
        buffer << infile.rdbuf();
        text = buffer.str();
    } else {
        text = input_text_or_path;
    }
    
    std::map<std::string, int> freq;
    std::stringstream ss(text);
    std::string word;
    
    while (ss >> word) {
        // Chuẩn hóa từ (chuyển thành chữ thường và loại bỏ ký tự đặc biệt)
        std::string clean_word = "";
        for (char c : word) {
            if (std::isalnum(c)) {
                clean_word += std::tolower(c);
            }
        }
        if (!clean_word.empty()) {
            freq[clean_word]++;
        }
    }
    
    // Sắp xếp các từ theo tần suất giảm dần
    std::vector<std::pair<std::string, int>> sorted_words(freq.begin(), freq.end());
    std::sort(sorted_words.begin(), sorted_words.end(), 
              [](const std::pair<std::string, int>& a, const std::pair<std::string, int>& b) {
                  return a.second > b.second;
              });
    
    // Tạo chuỗi kết quả hiển thị top 5 từ phổ biến nhất
    std::stringstream result;
    result << "{";
    int limit = std::min(5, (int)sorted_words.size());
    for (int i = 0; i < limit; ++i) {
        result << "\"" << sorted_words[i].first << "\":" << sorted_words[i].second;
        if (i < limit - 1) result << ", ";
    }
    result << "}";
    
    return result.str();
}
