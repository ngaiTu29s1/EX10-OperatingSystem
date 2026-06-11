# ĐẠI HỌC BÁCH KHOA HÀ NỘI
## TRƯỜNG ĐIỆN - ĐIỆN TỬ
### BÁO CÁO BÀI TẬP LỚN MÔN HỆ ĐIỀU HÀNH

---

## ĐỀ TÀI: THIẾT KẾ VÀ HIỆN THỰC BỘ LẬP LỊCH TÁC VỤ PHÂN TÁN (DISTRIBUTED TASK SCHEDULER)

**Sinh viên thực hiện:** Trần Tuấn Tú  
**Mã số sinh viên (MSSV):** 20223819  
**Lớp học phần:** 169263  
**Giảng viên hướng dẫn:** PGS. TS. Phạm Văn Tiến  

*Hà Nội, Tháng 06 năm 2026*

---

## 1. KIẾN TRÚC THIẾT KẾ HỆ THỐNG

### 1.1. Mô hình tổng quan Master-Worker
Hệ thống được thiết kế theo mô hình phân tán tập trung **Master-Worker**, hoạt động độc lập trên nhiều tiến trình (Processes) giao tiếp với nhau qua giao thức mạng TCP/IP.
*   **Master Node (Nút chính):** Đóng vai trò là TCP Server. Master duy trì hàng đợi tác vụ trung tâm (`Task Queue`), quản lý danh sách các nút Worker đang hoạt động (`Worker Table`), thực hiện các thuật toán lập lịch giao việc, giám sát hoạt động của Worker qua nhịp tim (Heartbeat) và thực hiện thu hồi, phân bổ lại tác vụ khi phát hiện lỗi Worker.
*   **Worker Nodes (Nút tính toán):** Đóng vai trò là TCP Clients. Các Worker khi khởi chạy sẽ tự động kết nối và đăng ký thông số (Cores CPU) với Master. Worker duy trì luồng tính toán nhận tác vụ CPU-heavy và gửi trả kết quả, song song với đó là luồng gửi nhịp tim định kỳ báo hiệu sự sống.
*   **Client Node (Nút gửi việc):** Kết nối tạm thời tới Master, gửi danh sách tác vụ rồi đứng đợi cho tới khi toàn bộ tác vụ được hoàn thành, nhận lại kết quả tổng hợp rồi hiển thị các thông số hiệu năng (Thời gian hoàn thành, thông lượng).

### 1.2. Thiết kế Đa luồng (Multi-threading) & Đồng bộ (Synchronization)
Hệ thống sử dụng các luồng chạy ngầm của thư viện `<thread>` chuẩn C++17 để đảm bảo không bị nghẽn (non-blocking) mạng khi tính toán:
*   **Master Node Threads:**
    1.  *Accept Thread:* Chạy ở luồng chính, lắng nghe kết nối mới và tạo luồng riêng xử lý từng Client/Worker.
    2.  *Scheduler Thread:* Luồng lập lịch chạy ngầm. Thức dậy khi có task `READY` và có Worker rảnh. Sử dụng `std::condition_variable` để đồng bộ.
    3.  *Heartbeat Monitor Thread:* Quét trạng thái Worker mỗi giây. Nếu `Thời gian hiện tại - last_heartbeat > 6s`, đánh dấu lỗi và đẩy các task bị dở về trạng thái `READY` để tái lập lịch.
    4.  *Worker Connection Handler:* Nhận dữ liệu kết quả và heartbeat từ từng Worker trên kết nối TCP riêng biệt.
*   **Worker Node Threads:**
    1.  *Task Executor Thread (Luồng chính):* Đăng ký, nhận việc từ socket, tính toán tuần tự và gửi `RESULT` trả về.
    2.  *Heartbeat Sender Thread:* Luồng phụ định kỳ gửi thông điệp `HEARTBEAT` tới Master mỗi 2 giây, độc lập với luồng chính đang tính toán tác vụ nặng.

*Cơ chế đồng bộ:* Sử dụng `std::mutex` bảo vệ các tài nguyên dùng chung như bảng Worker (`workers`) và hàng đợi tác vụ (`global_tasks`).

### 1.3. Giao thức truyền thông (Communication Protocol)
Hệ thống sử dụng định dạng dữ liệu **JSON** để truyền nhận gói tin qua TCP Socket. 
Để xử lý triệt để lỗi phân mảnh luồng byte TCP (TCP Fragmentation), hệ thống bọc các gói tin dưới dạng **Length-Prefixed**: Gửi 4 byte độ dài của chuỗi JSON (dưới dạng Network Byte Order - `htonl`) ngay trước khi gửi chuỗi JSON thực tế. Các loại thông điệp chính:
*   `REGISTER`: Đăng ký Worker (`{"type":"REGISTER", "worker_id": 1, "cpu_cores": 4}`).
*   `TASK`: Master giao việc cho Worker (`{"type":"TASK", "task_id": 10, "operation": "prime_counting", "input": "200000"}`).
*   `RESULT`: Worker trả kết quả cho Master (`{"type":"RESULT", "task_id": 10, "output": "17984"}`).
*   `HEARTBEAT`: Worker gửi định kỳ 2 giây/lần để Master duy trì trạng thái sống.

---

## 2. CÔNG VIỆC THỰC HIỆN VÀ CẤU TRÚC MÃ NGUỒN

Dự án được triển khai trên môi trường Linux (C++17) và tổ chức như sau:

| Tên File | Thư mục | Mô tả vai trò và chức năng |
| :--- | :--- | :--- |
| **include/json.hpp** | `include/` | Thư viện xử lý JSON header-only từ hãng nlohmann. |
| **include/protocol.h** | `include/` | Định nghĩa struct `Task`, `WorkerInfo` và các hàm gửi/nhận byte chuẩn qua TCP (`send_json`, `receive_json`). |
| **include/tasks.h** / **src/tasks.cpp** | `include/`, `src/` | Định nghĩa và hiện thực các thuật toán nặng tiêu tốn CPU: Tính số nguyên tố, nhân ma trận, Monte Carlo Pi, Word Count. |
| **src/master.cpp** | `src/` | Điểm khởi chạy Master Node: Khởi tạo Server, quản lý kết nối, giám sát heartbeat, lập lịch công việc và xử lý sự cố. |
| **src/worker.cpp** | `src/` | Điểm khởi chạy Worker Node: Kết nối tới Master, gửi heartbeat định kỳ, nhận tác vụ và thực hiện tính toán. |
| **src/client.cpp** | `src/` | Tiến trình Client gửi tác vụ, đo thời gian chạy và thông lượng xử lý của hệ thống. |
| **Makefile** | Thư mục gốc | Tệp tự động hóa biên dịch với các cờ tối ưu hóa `-O3` và `-pthread`. |
| **run_experiment.sh** | Thư mục gốc | Script Bash tự động hóa các thử nghiệm thực nghiệm và dọn dẹp tiến trình ngầm. |

---

## 3. KẾT QUẢ THỬ NGHIỆM THỰC NGHIỆM

Các bài thử nghiệm được chạy thực tế trên máy tính cá nhân Linux thu được kết quả cụ thể như sau:

### 3.1. Thử nghiệm 1: Tính mở rộng (Scalability)
*Kịch bản:* Cố định gửi 60 tác vụ tính số nguyên tố ($N=200,000$). Thay đổi số lượng Worker hoạt động: 1, 2, và 4 Workers.

| Số lượng Worker | Tổng thời gian xử lý (ms) | Thông lượng (Tác vụ/Giây) |
| :---: | :---: | :---: |
| **1 Worker** | 15,309 ms | 3.91 tác vụ/giây |
| **2 Workers** | 7,660 ms | 7.83 tác vụ/giây |
| **4 Workers** | 3,878 ms | 15.47 tác vụ/giây |

**Nhận xét:** Khi số lượng Worker tăng gấp đôi (từ 1 lên 2, hoặc từ 2 lên 4), tổng thời gian xử lý giảm đi gần một nửa (tương ứng tốc độ tăng gần như tuyến tính - Linear Speedup). Điều này chứng minh thuật toán lập lịch phân phối công việc của Master hoạt động cực kỳ hiệu quả và hệ thống có khả năng mở rộng tốt khi tăng quy mô nút tính toán.

### 3.2. Thử nghiệm 2: So sánh thuật toán lập lịch (Scheduling Policies)
*Kịch bản:* Cố định hệ thống với 3 Workers, gửi cùng loạt 60 tác vụ tính toán đồng nhất ($N=200,000$). So sánh giữa 3 chính sách lập lịch: FIFO, Round Robin (RR), Least Loaded (LL).

| Thuật toán lập lịch | Tổng thời gian xử lý (ms) | Thông lượng (Tác vụ/Giây) |
| :--- | :---: | :---: |
| **FIFO (First In First Out)** | 5,109 ms | 11.74 tác vụ/giây |
| **Round Robin (Xoay vòng)** | 5,109 ms | 11.74 tác vụ/giây |
| **Least Loaded (Tải ít nhất)** | 5,110 ms | 11.74 tác vụ/giây |

**Giải thích:** Do 60 tác vụ gửi vào hệ thống có kích thước tính toán hoàn toàn bằng nhau (đồng nhất), tải trọng làm việc của mỗi tác vụ là như nhau, nên cả 3 thuật toán lập lịch đều đưa ra kết quả phân phối công việc tương đương nhau và thời gian hoàn thành xấp xỉ nhau (khoảng 5.1s). Thuật toán Least Loaded sẽ hoạt động hiệu quả hơn hẳn khi hệ thống có sự đan xen giữa tác vụ nặng và tác vụ nhẹ.

### 3.3. Thử nghiệm 3: Khả năng chịu lỗi và Phục hồi (Failure Recovery)
*Kịch bản:* Khởi chạy 3 Workers. Gửi 20 tác vụ nặng ($N=500,000$). Khi các tác vụ đang chạy, tiến hành tắt đột ngột (kill -9) Worker 2.
*Nhật ký sự kiện thực tế ghi nhận trên Master:*
```text
[14:50:39][MASTER] Worker 2 dang ky thanh cong. CPU Cores: 2
[14:50:39][MASTER] Worker 3 dang ky thanh cong. CPU Cores: 2
[14:50:39][MASTER] Nhan yeu cau SUBMIT tu Client voi 20 tac vu.
[14:50:39][SCHEDULER] Giao tac vu 1 (prime_counting) cho Worker 1 (Tai hien tai: 1)
[14:50:39][SCHEDULER] Giao tac vu 2 (prime_counting) cho Worker 2 (Tai hien tai: 1)
[14:50:39][SCHEDULER] Giao tac vu 3 (prime_counting) cho Worker 3 (Tai hien tai: 1)
[14:50:39][SCHEDULER] Giao tac vu 4 (prime_counting) cho Worker 1 (Tai hien tai: 2)
[14:50:39][SCHEDULER] Giao tac vu 5 (prime_counting) cho Worker 2 (Tai hien tai: 2)
[14:50:39][SCHEDULER] Giao tac vu 6 (prime_counting) cho Worker 3 (Tai hien tai: 2)
[14:50:41][MASTER] Worker 2 bi loi (mat heartbeat/ngat ket noi). Dang thuc hien phuc hoi...
[14:50:41][MASTER] Da chuyen 4 tac vu cua Worker 2 ve trang thai READY.
[14:50:41][SCHEDULER] Giao tac vu 2 (prime_counting) cho Worker 1 (Tai hien tai: 3)
[14:50:41][SCHEDULER] Giao tac vu 5 (prime_counting) cho Worker 3 (Tai hien tai: 3)
[14:50:42][MASTER] Tac vu 1 da HOAN THANH boi Worker 1. Ket qua: 41538
[14:50:42][MASTER] Tac vu 3 da HOAN THANH boi Worker 3. Ket qua: 41538
```

**Nhận xét:** Master đã tự động phát hiện sự cố mất nhịp tim của Worker 2 ngay khi socket bị đóng đột ngột. Master tự động thu hồi 4 tác vụ đang chạy dở của Worker 2 về hàng đợi dưới trạng thái READY, và phân bổ lại sang cho Worker 1 và Worker 3 thực thi nốt. Client nhận đủ 20/20 tác vụ, hệ thống phục hồi lỗi thành công mà không gây mất mát dữ liệu.

---

## 4. HƯỚNG DẪN CHẠY VÀ ẢNH CHỤP MÀN HÌNH MINH CHỨNG

### 4.1. Hướng dẫn chạy thử nghiệm thủ công trên 1 máy
1.  **Biên dịch chương trình:** Chạy `make clean && make` tại thư mục chứa code.
2.  **Mở Terminal 1 (Chạy Master):**
    ```bash
    ./master fifo 8080
    ```
3.  **Mở Terminal 2 (Chạy Worker 1):**
    ```bash
    ./worker 1 8080 2
    ```
4.  **Mở Terminal 3 (Chạy Worker 2):**
    ```bash
    ./worker 2 8080 2
    ```
5.  **Mở Terminal 4 (Chạy Client gửi tác vụ):**
    ```bash
    ./client 10 prime_counting 200000 8080
    ```

### 4.2. Chỉ dẫn chụp ảnh màn hình làm minh chứng kết quả
*   **Ảnh minh chứng 1 (Màn hình chạy Master):** Chụp lại terminal chạy `./master fifo 8080` khi đang giao nhiệm vụ cho các Worker và nhận kết quả từ Worker.
*   **Ảnh minh chứng 2 (Màn hình chạy Worker):** Chụp lại terminal chạy `./worker` của cả 2 Worker khi đang nhận tác vụ tính toán và hiển thị log gửi nhịp tim.
*   **Ảnh minh chứng 3 (Màn hình Client):** Chụp lại terminal chạy `./client` hiển thị chi tiết 5 tác vụ đã hoàn thành cùng bảng tóm tắt thời gian hoàn thành (Ví dụ: `Tong thoi gian xu ly: ... ms`, `Throughput: ... tac vu/giay`).

---

## 5. ĐỊA CHỈ GITHUB CHỨA MÃ NGUỒN

Mã nguồn đầy đủ của dự án, bao gồm tệp tiêu đề, mã nguồn tính toán đa luồng và các kịch bản thử nghiệm tự động đã được lưu trữ công khai tại kho chứa mã nguồn cá nhân:

**Địa chỉ repository Github:** https://github.com/ngaiTu29s1/EX10-OperatingSystem

---
*Báo cáo kết thúc.*
