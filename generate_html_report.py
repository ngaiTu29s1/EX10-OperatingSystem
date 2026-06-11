import os

html_content = """<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <title>Báo cáo Bài tập lớn Hệ điều hành Phân tán</title>
    <style>
        body {
            font-family: 'Times New Roman', Times, serif;
            font-size: 13pt;
            line-height: 1.5;
            margin: 40px;
            color: #000;
        }
        .cover-page {
            text-align: center;
            height: 95vh;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            page-break-after: always;
        }
        .univ-title {
            font-size: 14pt;
            font-weight: bold;
            margin-bottom: 5px;
        }
        .univ-sub {
            font-size: 14pt;
            font-weight: bold;
            margin-bottom: 20px;
        }
        .line-sep {
            width: 200px;
            border-top: 2px solid #000;
            margin: 0 auto;
        }
        .report-title {
            font-size: 20pt;
            font-weight: bold;
            color: #B40000;
            margin-top: 150px;
            margin-bottom: 150px;
            text-transform: uppercase;
        }
        .student-info {
            text-align: left;
            margin-left: 20%;
            font-size: 13pt;
            font-weight: bold;
            line-height: 1.8;
        }
        .date-location {
            font-size: 12pt;
            font-style: italic;
            margin-top: 100px;
        }
        h1 {
            font-size: 16pt;
            font-weight: bold;
            color: #B40000;
            margin-top: 30px;
            margin-bottom: 15px;
            border-bottom: 2px solid #B40000;
            padding-bottom: 5px;
            page-break-before: always;
        }
        h2 {
            font-size: 13pt;
            font-weight: bold;
            color: #333;
            margin-top: 20px;
            margin-bottom: 10px;
        }
        p {
            text-align: justify;
            margin-bottom: 12px;
            text-indent: 30px;
        }
        ul {
            margin-bottom: 15px;
            padding-left: 40px;
        }
        li {
            margin-bottom: 5px;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 15px;
            margin-bottom: 15px;
        }
        th, td {
            border: 1px solid #000;
            padding: 10px;
            text-align: left;
        }
        th {
            background-color: #B40000;
            color: #ffffff;
            font-weight: bold;
        }
        .gray-table th {
            background-color: #404040;
        }
        tr:nth-child(even) td {
            background-color: #F9F9F9;
        }
        .code-block {
            background-color: #F2F2F2;
            border: 1px solid #D0D0D0;
            font-family: 'Courier New', Courier, monospace;
            font-size: 10pt;
            padding: 15px;
            white-space: pre-wrap;
            margin-top: 15px;
            margin-bottom: 15px;
            text-indent: 0px;
            line-height: 1.3;
        }
        .img-container {
            text-align: center;
            margin-top: 15px;
            margin-bottom: 25px;
            page-break-inside: avoid;
        }
        .img-container img {
            width: 95%;
            border: 1px solid #ccc;
            box-shadow: 1px 1px 4px rgba(0,0,0,0.15);
        }
        .img-caption {
            font-size: 11pt;
            font-style: italic;
            margin-top: 6px;
            color: #444;
        }
    </style>
</head>
<body>

    <!-- TRANG BÌA -->
    <div class="cover-page">
        <div>
            <div class="univ-title">ĐẠI HỌC BÁCH KHOA HÀ NỘI</div>
            <div class="univ-sub">TRƯỜNG ĐIỆN - ĐIỆN TỬ</div>
            <div class="line-sep"></div>
        </div>
        
        <div class="report-title">
            BÁO CÁO BÀI TẬP LỚN HỆ ĐIỀU HÀNH<br><br>
            ĐỀ TÀI: THIẾT KẾ VÀ HIỆN THỰC BỘ LẬP LỊCH TÁC VỤ PHÂN TÁN<br>(DISTRIBUTED TASK SCHEDULER)
        </div>
        
        <div class="student-info">
            Giảng viên hướng dẫn: &nbsp;PGS. TS. Phạm Văn Tiến<br>
            Lớp học phần: &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;169263<br>
            Sinh viên thực hiện: &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Trần Tuấn Tú<br>
            Mã số sinh viên: &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;20223819
        </div>
        
        <div class="date-location">
            Hà Nội, Tháng 06 năm 2026
        </div>
    </div>

    <!-- MỤC 1 -->
    <h1>1. KIẾN TRÚC THIẾT KẾ HỆ THỐNG</h1>
    
    <h2>1.1. Mô hình tổng quan Master-Worker</h2>
    <p>Hệ thống được thiết kế theo mô hình phân tán tập trung <strong>Master-Worker</strong>, hoạt động độc lập trên nhiều tiến trình (Processes) giao tiếp với nhau qua giao thức mạng TCP/IP.</p>
    <ul>
        <li><strong>Master Node (Nút chính):</strong> Đóng vai trò là TCP Server. Master duy trì hàng đợi tác vụ trung tâm (Task Queue), quản lý danh sách các nút Worker đang hoạt động (Worker Table), thực hiện các thuật toán lập lịch giao việc, giám sát hoạt động của Worker qua nhịp tim (Heartbeat) và thực hiện thu hồi, phân bổ lại tác vụ khi phát hiện lỗi Worker.</li>
        <li><strong>Worker Nodes (Nút tính toán):</strong> Đóng vai trò là TCP Clients. Các Worker khi khởi chạy sẽ tự động kết nối và đăng ký thông số (Cores CPU) với Master. Worker duy trì luồng tính toán nhận tác vụ CPU-heavy và gửi trả kết quả, song song với đó là luồng gửi nhịp tim định kỳ báo hiệu sự sống.</li>
        <li><strong>Client Node (Nút gửi việc):</strong> Kết nối tạm thời tới Master, gửi danh sách tác vụ rồi đứng đợi cho tới khi toàn bộ tác vụ được hoàn thành, nhận lại kết quả tổng hợp rồi hiển thị các thông số hiệu năng (Thời gian hoàn thành, thông lượng).</li>
    </ul>
    
    <h2>1.2. Thiết kế Đa luồng (Multi-threading) & Đồng bộ (Synchronization)</h2>
    <p>Để tối ưu hóa việc xử lý song song và tránh việc các tiến trình bị nghẽn (Blocking) khi giao tiếp qua Socket mạng, hệ thống đã triển khai các luồng độc lập như sau:</p>
    <p><strong>Phía Master Node:</strong></p>
    <ul>
        <li><em>Luồng lắng nghe (Accept Thread):</em> Liên tục chấp nhận kết nối TCP từ Worker mới và Client Submitter.</li>
        <li><em>Luồng lập lịch (Scheduler Thread):</em> Chạy ngầm, tự động lấy các tác vụ ở trạng thái READY và giao cho Worker thích hợp.</li>
        <li><em>Luồng giám sát (Heartbeat Monitor):</em> Kiểm tra trạng thái sống của các Worker mỗi giây. Phát hiện lỗi khi ngắt kết nối.</li>
        <li><em>Luồng xử lý Worker (Worker Conn Handler):</em> Nhận Heartbeat định kỳ và nhận kết quả (RESULT) từ từng Worker cụ thể.</li>
    </ul>
    <p><strong>Phía Worker Node:</strong></p>
    <ul>
        <li><em>Luồng tính toán (Main Thread):</em> Đăng ký với Master, nhận tác vụ, gọi thư viện tính toán và gửi trả kết quả.</li>
        <li><em>Luồng gửi nhịp tim (Heartbeat Sender):</em> Chạy ngầm định kỳ mỗi 2 giây gửi tín hiệu nhịp tim lên Master, độc lập với luồng chính đang tính toán tác vụ nặng.</li>
    </ul>
    <p><em>Cơ chế đồng bộ hóa:</em> Do các luồng chia sẻ các cấu trúc dữ liệu toàn cục như danh sách Worker và hàng đợi tác vụ, chương trình sử dụng std::mutex để tránh tranh chấp dữ liệu (Race Conditions) và sử dụng std::condition_variable để thông báo đánh thức luồng Scheduler hoạt động tối ưu, tiết kiệm tài nguyên CPU.</p>
    
    <h2>1.3. Giao thức truyền thông mạng TCP & JSON</h2>
    <p>Hệ thống giao tiếp qua TCP Socket chuẩn POSIX bảo đảm đường truyền tin cậy. Dữ liệu truyền tải được định dạng dưới dạng chuỗi JSON thông qua thư viện nlohmann/json. Để giải quyết triệt để lỗi phân mảnh dữ liệu mạng (TCP Fragmentation), hệ thống đóng gói các thông điệp dưới dạng Length-Prefixed Packets: gửi kèm 4 byte độ dài (định dạng Network Byte Order) trước chuỗi thông điệp JSON thực tế. Các bản tin chính bao gồm:</p>
    <ul>
        <li><strong>REGISTER:</strong> Worker báo ID và số Cores CPU lên Master để đăng ký vào hệ thống.</li>
        <li><strong>TASK:</strong> Master chỉ định tác vụ, loại tính toán và dữ liệu đầu vào cho Worker xử lý.</li>
        <li><strong>RESULT:</strong> Worker gửi kết quả tính toán đã hoàn tất về cho Master cập nhật.</li>
        <li><strong>HEARTBEAT:</strong> Worker gửi định kỳ 2 giây/lần để Master duy trì trạng thái sống.</li>
    </ul>

    <!-- MỤC 2 -->
    <h1>2. CÔNG VIỆC THỰC HIỆN VÀ CẤU TRÚC MÃ NGUỒN</h1>
    <p>Mã nguồn được tổ chức sạch sẽ, phân chia rõ ràng giữa các tệp tiêu đề (headers) và tệp nguồn hiện thực (src):</p>
    
    <table>
        <thead>
            <tr>
                <th style="width: 25%">Tên File</th>
                <th style="width: 20%">Thư mục</th>
                <th style="width: 55%">Mô tả chức năng chính</th>
            </tr>
        </thead>
        <tbody>
            <tr>
                <td><strong>protocol.h</strong></td>
                <td>include/</td>
                <td>Định nghĩa cấu trúc dữ liệu Task, WorkerInfo và hàm helper read_all, write_all, send_json, receive_json qua TCP socket.</td>
            </tr>
            <tr>
                <td><strong>tasks.h / .cpp</strong></td>
                <td>src/, include/</td>
                <td>Hiện thực các thuật toán nặng tiêu tốn CPU: Tính số nguyên tố, nhân ma trận, Monte Carlo Pi, Word Count.</td>
            </tr>
            <tr>
                <td><strong>master.cpp</strong></td>
                <td>src/</td>
                <td>Hiện thực Master Node đa luồng điều phối, lập lịch (FIFO, RR, LL), giám sát nhịp tim và tự động chuyển giao tác vụ lỗi.</td>
            </tr>
            <tr>
                <td><strong>worker.cpp</strong></td>
                <td>src/</td>
                <td>Hiện thực Worker Node tự kết nối, chạy luồng gửi nhịp tim định kỳ và nhận/xử lý tác vụ tính toán.</td>
            </tr>
            <tr>
                <td><strong>client.cpp</strong></td>
                <td>src/</td>
                <td>Hiện thực Client gửi loạt tác vụ đồng thời lên Master, đứng đợi kết quả và đo lường tổng thời gian, thông lượng.</td>
            </tr>
            <tr>
                <td><strong>Makefile</strong></td>
                <td>Thư mục gốc</td>
                <td>File cấu hình biên dịch tối ưu hóa (-O3) và hỗ trợ đa luồng (-pthread) cho C++17.</td>
            </tr>
            <tr>
                <td><strong>run_experiment.sh</strong></td>
                <td>Thư mục gốc</td>
                <td>Script Bash tự động hóa các thử nghiệm thực nghiệm và dọn dẹp tiến trình ngầm.</td>
            </tr>
        </tbody>
    </table>

    <!-- MỤC 3 -->
    <h1>3. KẾT QUẢ THỬ NGHIỆM THỰC NGHIỆM</h1>
    <p>Các bài thử nghiệm được chạy thực tế trên máy tính cá nhân Linux thu được kết quả cụ thể như sau:</p>
    
    <h2>3.1. Thử nghiệm 1: Tính mở rộng (Scalability)</h2>
    <p>Kịch bản thử nghiệm: Gửi đồng thời 60 tác vụ tính số nguyên tố (N=200,000) vào hệ thống. Thay đổi số lượng Worker tính toán từ 1 Worker, 2 Workers đến 4 Workers và ghi nhận thời gian chạy thực tế:</p>
    
    <table class="gray-table">
        <thead>
            <tr>
                <th>Số lượng Worker</th>
                <th>Tổng thời gian xử lý (ms)</th>
                <th>Thông lượng (Tác vụ/Giây)</th>
            </tr>
        </thead>
        <tbody>
            <tr>
                <td><strong>1 Worker</strong></td>
                <td>15,309 ms</td>
                <td>3.91 tác vụ/giây</td>
            </tr>
            <tr>
                <td><strong>2 Workers</strong></td>
                <td>7,660 ms</td>
                <td>7.83 tác vụ/giây</td>
            </tr>
            <tr>
                <td><strong>4 Workers</strong></td>
                <td>3,878 ms</td>
                <td>15.47 tác vụ/giây</td>
            </tr>
        </tbody>
    </table>
    <p><strong>Nhận xét:</strong> Khi số lượng Worker tăng gấp đôi (từ 1 lên 2, hoặc từ 2 lên 4), tổng thời gian xử lý giảm đi gần một nửa (tương ứng tốc độ tăng gần như tuyến tính - Linear Speedup). Điều này chứng minh thuật toán lập lịch phân phối công việc của Master hoạt động cực kỳ hiệu quả và hệ thống có khả năng mở rộng tốt khi tăng quy mô nút tính toán.</p>
    
    <h2>3.2. Thử nghiệm 2: So sánh các chính sách lập lịch (Scheduling Policies)</h2>
    <p>Kịch bản thử nghiệm: Cố định hệ thống với 3 Workers, gửi cùng loạt 60 tác vụ tính toán đồng nhất (N=200,000). So sánh giữa 3 chính sách lập lịch: FIFO, Round Robin (RR), Least Loaded (LL):</p>
    
    <table class="gray-table">
        <thead>
            <tr>
                <th>Chính sách lập lịch</th>
                <th>Thời gian hoàn thành (ms)</th>
                <th>Thông lượng (Tác vụ/Giây)</th>
            </tr>
        </thead>
        <tbody>
            <tr>
                <td><strong>FIFO (First In First Out)</strong></td>
                <td>5,109 ms</td>
                <td>11.74 tác vụ/giây</td>
            </tr>
            <tr>
                <td><strong>Round Robin (Xoay vòng)</strong></td>
                <td>5,109 ms</td>
                <td>11.74 tác vụ/giây</td>
            </tr>
            <tr>
                <td><strong>Least Loaded (Tải ít nhất)</strong></td>
                <td>5,110 ms</td>
                <td>11.74 tác vụ/giây</td>
            </tr>
        </tbody>
    </table>
    <p><strong>Giải thích kết quả:</strong> Do các tác vụ gửi vào hệ thống có kích thước tính toán hoàn toàn bằng nhau (đồng nhất), tải trọng làm việc của mỗi tác vụ là như nhau, nên cả 3 thuật toán lập lịch đều đưa ra kết quả phân phối công việc tương đương nhau và thời gian hoàn thành xấp xỉ nhau (khoảng 5.1s). Thuật toán Least Loaded sẽ hoạt động hiệu quả hơn hẳn khi hệ thống có sự đan xen giữa tác vụ nặng và tác vụ nhẹ hoặc các Worker có năng lực tính toán khác nhau.</p>
    
    <h2>3.3. Thử nghiệm 3: Khả năng chịu lỗi và Phục hồi (Failure Recovery)</h2>
    <p>Kịch bản thử nghiệm: Khởi chạy 3 Workers, submit 20 tác vụ nặng (N=500,000) vào hệ thống. Khi các tác vụ đang chạy, tiến hành tắt đột ngột (kill -9) Worker 2.</p>
    <p>Nhật ký thực tế ghi nhận từ màn hình chạy của Master:</p>
    
    <div class="code-block">[15:10:51][MASTER] Worker 2 dang ky thanh cong. CPU Cores: 2
[15:10:51][MASTER] Worker 3 dang ky thanh cong. CPU Cores: 2
[15:10:51][MASTER] Nhan yeu cau SUBMIT tu Client voi 20 tac vu.
[15:10:51][SCHEDULER] Giao tac vu 1 (prime_counting) cho Worker 1 (Tai hien tai: 1)
[15:10:51][SCHEDULER] Giao tac vu 2 (prime_counting) cho Worker 2 (Tai hien tai: 1)
[15:10:51][SCHEDULER] Giao tac vu 3 (prime_counting) cho Worker 3 (Tai hien tai: 1)
[15:10:51][SCHEDULER] Giao tac vu 4 (prime_counting) cho Worker 1 (Tai hien tai: 2)
[15:10:51][SCHEDULER] Giao tac vu 5 (prime_counting) cho Worker 2 (Tai hien tai: 2)
[15:10:51][SCHEDULER] Giao tac vu 6 (prime_counting) cho Worker 3 (Tai hien tai: 2)
[15:10:53][MASTER] Worker 2 bi loi (mat heartbeat/ngat ket noi). Dang thuc hien phuc hoi...
[15:10:53][MASTER] Da chuyen 4 tac vu cua Worker 2 ve trang thai READY.
[15:10:53][SCHEDULER] Giao tac vu 2 (prime_counting) cho Worker 1 (Tai hien tai: 3)
[15:10:53][SCHEDULER] Giao tac vu 5 (prime_counting) cho Worker 3 (Tai hien tai: 3)
[15:10:54][MASTER] Tac vu 1 da HOAN THANH boi Worker 1. Ket qua: 41538
[15:10:54][MASTER] Tac vu 3 da HOAN THANH boi Worker 3. Ket qua: 41538</div>
    
    <p><strong>Phân tích:</strong> Master đã phát hiện kịp thời sự cố ngắt kết nối/mất heartbeat của Worker 2. Sau đó, Master tự động thu hồi 4 tác vụ đang chạy dở của Worker 2 đưa về trạng thái READY, đồng thời phân bổ lại sang cho Worker 1 và Worker 3 thực thi nốt. Kết quả cuối cùng client nhận về đủ kết quả của 20/20 tác vụ. Không có tác vụ nào bị lỗi hay mất mát dữ liệu.</p>

    <!-- MỤC 4 -->
    <h1>4. MINH CHỨNG KẾT QUẢ CHẠY HỆ THỐNG</h1>
    <p>Để làm minh chứng cho việc hệ thống hoạt động đúng yêu cầu đề bài, sinh viên tiến hành chụp lại màn hình các cửa sổ Terminal khi chạy thủ công như sau:</p>
    
    <h2>4.1. Ảnh chụp Terminal Master Node:</h2>
    <p style="font-style: italic; text-indent: 0;">Mô tả: Minh chứng Master nhận đăng ký từ 2 Worker khác nhau, nhận danh sách công việc từ Client, lập lịch và phân phối công việc cho các Worker xử lý.</p>
    
    <div class="img-container">
        <img src="/home/TranTuanTu_20223819/Pictures/Screenshots/Master_KhoiDong_DangKy.png" alt="Master Khởi động và Nhận đăng ký">
        <div class="img-caption">Hình 4.1. Log khởi động của Master Node và nhận đăng ký từ các Worker</div>
    </div>
    
    <div class="img-container">
        <img src="/home/TranTuanTu_20223819/Pictures/Screenshots/Master_PhanPhoi_NhanKetQua.png" alt="Master Phân phối và Nhận kết quả">
        <div class="img-caption">Hình 4.2. Log Master phân phối các tác vụ tính toán và nhận kết quả trả về từ Worker 1, Worker 2</div>
    </div>
    
    <h2>4.2. Ảnh chụp Terminal các Worker Nodes:</h2>
    <p style="font-style: italic; text-indent: 0;">Mô tả: Minh chứng các Worker chạy tính toán tác vụ, trả về kết quả cho Master và định kỳ gửi tín hiệu sống Heartbeat.</p>
    
    <div class="img-container">
        <img src="/home/TranTuanTu_20223819/Pictures/Screenshots/Worker1_KhoiDong_DangKy.png" alt="Worker 1 Khởi động">
        <div class="img-caption">Hình 4.3. Log khởi động, kết nối và đăng ký thành công của Worker Node 1</div>
    </div>
    
    <div class="img-container">
        <img src="/home/TranTuanTu_20223819/Pictures/Screenshots/Worker2_KhoiDong_DangKy.png" alt="Worker 2 Khởi động">
        <div class="img-caption">Hình 4.4. Log khởi động, kết nối và đăng ký thành công của Worker Node 2</div>
    </div>

    <div class="img-container">
        <img src="/home/TranTuanTu_20223819/Pictures/Screenshots/Worker1_ThucThi_GuiKetQua.png" alt="Worker 1 Thực thi tác vụ">
        <div class="img-caption">Hình 4.5. Nhật ký Worker Node 1 nhận, thực thi song song các tác vụ lẻ và gửi trả kết quả cho Master</div>
    </div>

    <div class="img-container">
        <img src="/home/TranTuanTu_20223819/Pictures/Screenshots/Worker2_ThucThi_GuiKetQua.png" alt="Worker 2 Thực thi tác vụ">
        <div class="img-caption">Hình 4.6. Nhật ký Worker Node 2 nhận, thực thi song song các tác vụ chẵn và gửi trả kết quả cho Master</div>
    </div>

    <h2>4.3. Ảnh chụp Terminal Client Submitter:</h2>
    <p style="font-style: italic; text-indent: 0;">Mô tả: Minh chứng Client gửi các tác vụ thành công, nhận đủ kết quả và in ra kết quả đo lường thời gian chạy cũng như thông lượng.</p>
    
    <div class="img-container">
        <img src="/home/TranTuanTu_20223819/Pictures/Screenshots/Client_NhanKetQua_DoHieuNang.png" alt="Client Nhận kết quả và Đo hiệu năng">
        <div class="img-caption">Hình 4.7. Output của Client Submitter hiển thị danh sách các tác vụ hoàn thành, tổng thời gian xử lý và thông lượng hệ thống</div>
    </div>

    <!-- MỤC 5 -->
    <h1>5. ĐỊA CHỈ GITHUB CHỨA MÃ NGUỒN</h1>
    <p>Toàn bộ mã nguồn dự án, tệp tiêu đề, kịch bản thử nghiệm tự động và hướng dẫn sử dụng chi tiết đã được đưa lên kho chứa mã nguồn cá nhân Github phục vụ cho việc kiểm tra và đánh giá:</p>
    <p style="font-weight: bold; font-size: 14pt; text-indent: 0; text-align: center; color: blue;">
        Địa chỉ repository Github: &nbsp; https://github.com/ngaiTu29s1/EX10-OperatingSystem
    </p>
    <p style="font-style: italic; text-indent: 0; text-align: center;">Kho chứa bao gồm đầy đủ lịch sử commit và tài liệu hướng dẫn nhanh (README.md) để chạy trực tiếp chương trình.</p>

</body>
</html>
"""

# Ghi file HTML
html_filename = "BaoCao_Distributed_Task_Scheduler.html"
with open(html_filename, "w", encoding="utf-8") as f:
    f.write(html_content)

print(f"[HTML Report] Đã tạo thành công file báo cáo HTML: {html_filename}")
