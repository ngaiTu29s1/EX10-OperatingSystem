#ifndef TASKS_H
#define TASKS_H

#include <string>

// Tác vụ A: Đếm số nguyên tố <= n
int count_primes(int n);

// Tác vụ B: Nhân ma trận size x size và trả về tổng các phần tử của ma trận kết quả (checksum)
double matrix_multiply(int size);

// Tác vụ C: Ước lượng số Pi bằng phương pháp Monte Carlo
double monte_carlo_pi(int samples);

// Tác vụ D: Đếm tần suất từ trong file hoặc chuỗi văn bản lớn
std::string word_count(const std::string& input_text_or_path);

#endif // TASKS_H
