# Bộ Lập Lịch Tác Vụ Phân Tán (Distributed Task Scheduler)

Dự án này hiện thực hóa một hệ thống lập lịch tác vụ phân tán đơn giản theo mô hình **Master - Worker** bằng ngôn ngữ C++17, sử dụng lập trình mạng TCP Socket và cơ chế giao tiếp qua thông điệp JSON.

---

## 📋 HƯỚNG DẪN NỘP BÀI (SUBMISSION GUIDE)

Theo yêu cầu của đề tài Bài tập lớn môn Hệ điều hành, các thành viên cần thực hiện nộp bài turn-in riêng biệt. Hồ sơ nộp bài của bạn đã được chuẩn bị đầy đủ bao gồm các thành phần sau:

### 1. Báo cáo Chi tiết (Tệp PDF hoặc DOCX)
Bạn đã có sẵn các file báo cáo được điền đầy đủ thông tin về Trường Điện - Điện tử, giảng viên hướng dẫn (PGS. TS. Phạm Văn Tiến), mã lớp học phần (169263), thông tin cá nhân của bạn và số liệu thực nghiệm:
*   **Tệp PDF chính thức (khuyên dùng để nộp ngay):** [BaoCao_Distributed_Task_Scheduler.pdf](BaoCao_Distributed_Task_Scheduler.pdf) (đã được căn lề chuẩn, font Times New Roman, định dạng HUST chuyên nghiệp).
*   **Tệp HTML nguồn:** [BaoCao_Distributed_Task_Scheduler.html](BaoCao_Distributed_Task_Scheduler.html) (nếu giáo viên bắt buộc nộp file Word `.docx`, hãy mở file HTML này bằng Microsoft Word, rồi bấm **File -> Save As -> Word Document (.docx)**).
*   **Tệp Markdown thô:** [BaoCao_Distributed_Task_Scheduler.md](BaoCao_Distributed_Task_Scheduler.md).

### 2. Các Ảnh Chụp Màn Hình Minh Chứng
Các ảnh chụp màn hình chạy thực tế hệ thống của bạn đã được lọc bỏ ảnh lỗi, tối ưu và lưu trữ trực tiếp tại thư mục `/home/TranTuanTu_20223819/Pictures/Screenshots` với các tên gọi tương ứng để chèn vào báo cáo:
1.  `Master_KhoiDong_DangKy.png`: Minh chứng Master khởi động và nhận diện các Worker.
2.  `Worker1_KhoiDong_DangKy.png`: Minh chứng Worker 1 đăng ký thành công và gửi nhịp tim.
3.  `Worker2_KhoiDong_DangKy.png`: Minh chứng Worker 2 đăng ký thành công và gửi nhịp tim.
4.  `Master_PhanPhoi_NhanKetQua.png`: Minh chứng Master nhận 10 tác vụ, chia tải và nhận lại kết quả.
5.  `Worker1_ThucThi_GuiKetQua.png`: Minh chứng Worker 1 xử lý song song các tác vụ lẻ.
6.  `Worker2_ThucThi_GuiKetQua.png`: Minh chứng Worker 2 xử lý song song các tác vụ chẵn.
7.  `Client_NhanKetQua_DoHieuNang.png`: Bảng tổng kết thời gian chạy (143 ms) và thông lượng của Client.

### 3. Mã Nguồn trên Github
Mã nguồn dự án của bạn đã được liên kết với Github thành công:
*   **Địa chỉ Repository:** `https://github.com/ngaiTu29s1/EX10-OperatingSystem` (đã được điền sẵn vào mục 5 của báo cáo).
*   *Lưu ý:* Đảm bảo kho lưu trữ này đã được chuyển sang chế độ **Public** trên trang web Github để Giảng viên có thể truy cập và chấm điểm.

---

## 💻 HƯỚNG DẪN BIÊN DỊCH VÀ CHẠY THỬ NGHIỆM

### 1. Hướng dẫn Biên dịch
Mở Terminal tại thư mục gốc của dự án và chạy:
```bash
make clean && make
```
Sau khi biên dịch thành công, bạn sẽ nhận được 3 file thực thi ở thư mục gốc: `master`, `worker` và `client`.

### 2. Cách Chạy Thử Nghiệm Tự Động
Chạy script Bash sau để kiểm tra tự động các bài thử nghiệm về Hiệu năng (Scalability), Thuật toán Lập lịch (Policies) hoặc Chịu lỗi (Failure Recovery):
```bash
./run_experiment.sh
```

### 3. Cách Chạy Thủ Công (Để kiểm tra trực quan)
Mở 4 tab/cửa sổ Terminal khác nhau và khởi chạy theo thứ tự:

1.  **Terminal 1 (Chạy Master):**
    ```bash
    ./master fifo 8080
    # Cú pháp: ./master [chính_sách: fifo|rr|ll] [cổng_lắng_nghe]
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
    # Cú pháp: ./client [Số_tác_vụ] [Loại_tác_vụ] [Đầu_vào] [Cổng_Master] [IP_Master]
    ```

---

## 🛠️ CÁC LOẠI TÁC VỤ HỖ TRỢ
*   `prime_counting`: Đếm số nguyên tố $\le N$ (Ví dụ đầu vào: `"200000"`).
*   `matrix_mult`: Nhân ma trận $N \times N$ (Ví dụ đầu vào: `"200"`).
*   `monte_carlo`: Ước lượng số $\pi$ bằng Monte Carlo (Ví dụ đầu vào: `"1000000"`).
*   `word_count`: Đếm tần suất từ (Ví dụ đầu vào: đoạn văn bản hoặc đường dẫn file text).
