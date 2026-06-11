# Bộ Lập Lịch Tác Vụ Phân Tán (Distributed Task Scheduler)

Dự án này hiện thực hóa một hệ thống lập lịch tác vụ phân tán đơn giản theo mô hình **Master - Worker** bằng ngôn ngữ C++17, sử dụng lập trình mạng TCP Socket và cơ chế giao tiếp qua thông điệp JSON.

---

## 1. Cấu Trúc Thư Mục
Dự án được tổ chức gọn gàng như sau:
*   `include/`: Chứa các file tiêu đề (`.h`, `.hpp`) bao gồm giao thức JSON, định nghĩa bản tin mạng và các khai báo tác vụ CPU.
*   `src/`: Chứa mã nguồn hiện thực hóa (`.cpp`) cho Master, Worker, Client và các hàm tính toán CPU.
*   `Makefile`: Cấu hình biên dịch tự động.
*   `run_experiment.sh`: Kịch bản Bash chạy thử nghiệm tự động.
*   `README.md`: Hướng dẫn sử dụng này.

---

## 2. Hướng Dẫn Biên Dịch
Trước khi chạy, hãy mở Terminal trong thư mục này và chạy lệnh biên dịch:
```bash
make clean && make
```
Sau khi biên dịch thành công, bạn sẽ nhận được 3 file thực thi ở thư mục gốc:
*   `master`: Tiến trình điều phối trung tâm.
*   `worker`: Tiến trình tính toán.
*   `client`: Tiến trình gửi tác vụ và đo lường hiệu năng.

---

## 3. Cách Chạy Thử Nghiệm

### Cách 1: Sử Dụng Script Tự Động (Khuyên dùng)
Chạy script Bash sau để mở menu tương tác:
```bash
./run_experiment.sh
```
Bạn có thể chọn chạy các bài thử nghiệm:
1.  **Scalability (Tính mở rộng):** Đo thời gian hoàn thành 60 tác vụ khi tăng số lượng Worker từ 1 -> 2 -> 4.
2.  **Scheduling Policies (So sánh lập lịch):** Đo hiệu năng so sánh giữa các thuật toán lập lịch `FIFO`, `Round Robin` và `Least Loaded`.
3.  **Failure Recovery (Khả năng chịu lỗi):** Chạy thử nghiệm 3 Workers, tự động tắt đột ngột (kill -9) Worker 2 khi đang tính toán để kiểm tra xem Master có tự động giao lại việc cho các Worker còn lại không.

---

### Cách 2: Chạy Thủ Công Trên 1 Máy (Localhost)
Để trực quan hóa quá trình giao tiếp, bạn hãy mở các cửa sổ/tab Terminal khác nhau và chạy theo thứ tự:

1.  **Terminal 1 (Chạy Master):**
    ```bash
    ./master fifo 8080
    # Cú pháp: ./master [thuật_toán_lập_lịch: fifo|rr|ll] [cổng_lắng_nghe]
    ```
2.  **Terminal 2 (Chạy Worker 1):**
    ```bash
    ./worker 1 8080 2
    # Cú pháp: ./worker [ID_Worker] [Cổng_Master] [Số_nhân_CPU] [IP_Master]
    ```
3.  **Terminal 3 (Chạy Worker 2):**
    ```bash
    ./worker 2 8080 2
    ```
4.  **Terminal 4 (Chạy Client gửi tác vụ):**
    ```bash
    ./client 10 prime_counting 200000 8080
    # Cú pháp: ./client [Số_tác_vụ] [Loại_tác_vụ] [Tham_số_đầu_vào] [Cổng_Master] [IP_Master]
    ```

---

### Cách 3: Chạy Trên Nhiều Máy Tính Khác Nhau (Mạng LAN)
Nếu muốn chạy trên nhiều máy tính thực tế trong mạng:

1.  Xác định địa chỉ IP của máy chạy Master (ví dụ: `192.168.1.50`).
2.  Trên máy Master, khởi chạy:
    ```bash
    ./master ll 8080
    ```
3.  Trên các máy Worker khác, chạy lệnh kết nối tới IP của Master:
    ```bash
    ./worker 1 8080 4 192.168.1.50
    ```
4.  Trên máy Client (bất kỳ máy nào trong mạng), gửi tác vụ tới Master:
    ```bash
    ./client 50 prime_counting 200000 8080 192.168.1.50
    ```

---

## 4. Các Loại Tác Vụ Được Hỗ Trợ
Khi chạy Client, bạn có thể thay đổi tham số `Loại_tác_vụ` bằng các từ khóa sau:
*   `prime_counting`: Đếm số lượng số nguyên tố $\le N$ (Tham số đầu vào: ví dụ `"200000"`).
*   `matrix_mult`: Nhân ma trận kích thước $N \times N$ (Tham số đầu vào: ví dụ `"200"`).
*   `monte_carlo`: Ước lượng số $\pi$ bằng Monte Carlo (Tham số đầu vào: số lượng mẫu, ví dụ `"1000000"`).
*   `word_count`: Đếm tần suất từ (Tham số đầu vào: nội dung văn bản hoặc đường dẫn file text).
