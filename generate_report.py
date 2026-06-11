import os
import sys
import subprocess

# Tự động cài đặt thư viện python-docx nếu chưa có
try:
    import docx
    from docx.shared import Inches, Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.oxml import OxmlElement, parse_xml
    from docx.oxml.ns import nsdecls, qn
except ImportError:
    print("[Report] Thư viện python-docx chưa được cài đặt. Đang tiến hành cài đặt tự động...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "python-docx"])
    import docx
    from docx.shared import Inches, Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.oxml import OxmlElement, parse_xml
    from docx.oxml.ns import nsdecls, qn

def set_cell_background(cell, fill_hex):
    """Đặt màu nền cho ô trong bảng"""
    tcPr = cell._element.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    """Đặt lề trong cho ô trong bảng"""
    tcPr = cell._element.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('w:top', top), ('w:bottom', bottom), ('w:left', left), ('w:right', right)]:
        node = OxmlElement(m)
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def add_code_block(doc, code_text):
    """Thêm một đoạn code/log với khung màu xám"""
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    
    # Thiết lập độ rộng cột là 6.5 inches (khớp khổ giấy)
    table.columns[0].width = Inches(6.0)
    cell = table.cell(0, 0)
    cell.width = Inches(6.0)
    
    set_cell_background(cell, "F2F2F2")
    set_cell_margins(cell, top=140, bottom=140, left=200, right=200)
    
    # Đặt font chữ Courier New cho nội dung code
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.15
    
    run = p.add_run(code_text)
    run.font.name = 'Courier New'
    run.font.size = Pt(9.5)
    run.font.color.rgb = RGBColor(50, 50, 50)
    
    # Khoảng cách sau bảng
    doc.add_paragraph().paragraph_format.space_after = Pt(6)

def create_report():
    doc = docx.Document()
    
    # Cấu hình lề trang (1 inch = 2.54 cm)
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)

    # Đặt mặc định Font chữ là Times New Roman
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Times New Roman'
    font.size = Pt(12)
    font.color.rgb = RGBColor(0, 0, 0)

    # ==================== TRANG BÌA ====================
    p_univ = doc.add_paragraph()
    p_univ.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_univ = p_univ.add_run("ĐẠI HỌC BÁCH KHOA HÀ NỘI\nVIỆN CÔNG NGHỆ THÔNG TIN VÀ TRUYỀN THÔNG\n-------------------***-------------------")
    run_univ.font.size = Pt(14)
    run_univ.bold = True
    
    for _ in range(5):
        doc.add_paragraph()
        
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_title = p_title.add_run("BÁO CÁO BÀI TẬP LỚN HỆ ĐIỀU HÀNH\n\nĐỀ TÀI: THIẾT KẾ VÀ HIỆN THỰC BỘ LẬP LỊCH TÁC VỤ PHÂN TÁN (DISTRIBUTED TASK SCHEDULER)")
    run_title.font.size = Pt(20)
    run_title.bold = True
    run_title.font.color.rgb = RGBColor(180, 0, 0) # Màu đỏ HUST đặc trưng
    
    for _ in range(6):
        doc.add_paragraph()
        
    p_info = doc.add_paragraph()
    p_info.paragraph_format.left_indent = Inches(1.5)
    p_info.paragraph_format.line_spacing = 1.3
    
    run_info = p_info.add_run(
        "Giảng viên hướng dẫn:\t[Tên Giảng Viên Hướng Dẫn]\n"
        "Lớp học phần:\t\t[Tên Lớp Học Phần]\n"
        "Sinh viên thực hiện:\tTrần Tuấn Tú\n"
        "Mã số sinh viên:\t\t20223819\n"
        "Nhóm thực hiện:\t\t[Tên Nhóm / Cá nhân]"
    )
    run_info.font.size = Pt(13)
    run_info.bold = True
    
    for _ in range(3):
        doc.add_paragraph()
        
    p_date = doc.add_paragraph()
    p_date.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run_date = p_date.add_run("Hà Nội, Tháng 06 năm 2026")
    run_date.font.size = Pt(12)
    run_date.italic = True
    
    doc.add_page_break()

    # ==================== NỘI DUNG CHÍNH ====================
    
    # Hàm thêm tiêu đề Mục lớn (Heading 1)
    def add_h1(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(18)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.size = Pt(16)
        run.bold = True
        run.font.color.rgb = RGBColor(180, 0, 0)
        return p

    # Hàm thêm tiêu đề Mục nhỏ (Heading 2)
    def add_h2(text):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
        run = p.add_run(text)
        run.font.size = Pt(13)
        run.bold = True
        run.font.color.rgb = RGBColor(50, 50, 50)
        return p

    # Hàm thêm đoạn văn thường
    def add_body(text, bold_prefix="", italic=False):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.2
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        
        if bold_prefix:
            r_pre = p.add_run(bold_prefix)
            r_pre.bold = True
            
        r_text = p.add_run(text)
        r_text.italic = italic
        return p

    # ----- PHẦN 1 -----
    add_h1("1. KIẾN TRÚC THIẾT KẾ HỆ THỐNG")
    
    add_h2("1.1. Mô hình tổng quan Master-Worker")
    add_body(
        "Hệ thống được xây dựng dựa trên mô hình phân tán tập trung (Master-Worker). "
        "Mô hình bao gồm một nút Master trung tâm chịu trách nhiệm quản lý, điều phối và phân bổ tác vụ, "
        "kết hợp cùng nhiều nút Worker chịu trách nhiệm kết nối, báo cáo tài nguyên và thực thi tính toán nặng. "
        "Mô hình này giúp phân tán tải tính toán từ một máy đơn lẻ sang nhiều máy tính khác trong mạng, "
        "nâng cao năng lực xử lý tổng thể của hệ thống thông qua cơ chế song song hóa công việc."
    )
    
    add_h2("1.2. Thiết kế Đa luồng (Multi-threading) và Đồng bộ (Synchronization)")
    add_body(
        "Để tối ưu hóa việc xử lý song song và tránh việc các tiến trình bị nghẽn (Blocking) "
        "khi giao tiếp qua Socket mạng, hệ thống đã triển khai các luồng độc lập như sau:"
    )
    
    p = doc.add_paragraph(style='List Bullet')
    p.add_run("Phía Master Node:").bold = True
    p.add_run("\n  • Luồng lắng nghe (Accept Thread): Liên tục chấp nhận kết nối TCP từ Worker mới và Client Submitter.")
    p.add_run("\n  • Luồng lập lịch (Scheduler Thread): Chạy ngầm, tự động lấy các tác vụ ở trạng thái READY và giao cho Worker thích hợp.")
    p.add_run("\n  • Luồng giám sát (Heartbeat Monitor): Kiểm tra trạng thái sống của các Worker mỗi giây. Phát hiện lỗi khi ngắt kết nối.")
    p.add_run("\n  • Luồng xử lý Worker (Worker Conn Handler): Nhận Heartbeat định kỳ và nhận kết quả (RESULT) từ từng Worker cụ thể.")
    p.paragraph_format.space_after = Pt(4)

    p = doc.add_paragraph(style='List Bullet')
    p.add_run("Phía Worker Node:").bold = True
    p.add_run("\n  • Luồng tính toán (Main Thread): Đăng ký với Master, nhận tác vụ, gọi thư viện tính toán và gửi trả kết quả.")
    p.add_run("\n  • Luồng gửi nhịp tim (Heartbeat Sender): Chạy ngầm định kỳ mỗi 2 giây gửi tín hiệu nhịp tim lên Master.")
    p.paragraph_format.space_after = Pt(6)

    add_body(
        "Cơ chế đồng bộ hóa (Synchronization): Do các luồng chia sẻ các cấu trúc dữ liệu toàn cục như "
        "danh sách Worker và hàng đợi Task, chương trình sử dụng std::mutex để tránh Race Conditions "
        "và sử dụng std::condition_variable để thông báo đánh thức luồng Scheduler hoạt động tối ưu, tiết kiệm CPU."
    )

    add_h2("1.3. Giao thức truyền thông mạng TCP & JSON")
    add_body(
        "Hệ thống giao tiếp qua TCP Socket chuẩn POSIX bảo đảm đường truyền tin cậy. Dữ liệu truyền tải "
        "được định dạng dưới dạng chuỗi JSON thông qua thư viện nlohmann/json. Để giải quyết triệt để lỗi "
        "phân mảnh dữ liệu mạng (TCP Fragmentation), hệ thống đóng gói các thông điệp dưới dạng Length-Prefixed Packets: "
        "gửi kèm 4 byte độ dài (định dạng Network Byte Order) trước chuỗi thông điệp JSON thực tế. Các bản tin chính bao gồm:"
    )
    add_body("• REGISTER: Worker báo ID và số Cores CPU lên Master để đăng ký vào hệ thống.")
    add_body("• TASK: Master chỉ định tác vụ, loại tính toán và dữ liệu đầu vào cho Worker xử lý.")
    add_body("• RESULT: Worker gửi kết quả tính toán đã hoàn tất về cho Master cập nhật.")
    add_body("• HEARTBEAT: Worker gửi định kỳ 2 giây/lần để Master duy trì trạng thái sống Alive.")

    doc.add_page_break()

    # ----- PHẦN 2 -----
    add_h1("2. CÔNG VIỆC THỰC HIỆN VÀ CẤU TRÚC MÃ NGUỒN")
    add_body(
        "Mã nguồn được tổ chức sạch sẽ, phân chia rõ ràng giữa các tệp tiêu đề (headers) và tệp nguồn hiện thực (src):"
    )

    table = doc.add_table(rows=8, cols=3)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    
    col_widths = [Inches(1.5), Inches(1.2), Inches(3.8)]
    for row in table.rows:
        for i, w in enumerate(col_widths):
            row.cells[i].width = w

    # Header Row
    headers = ["Tên File", "Thư mục", "Mô tả chức năng chính"]
    for i, title in enumerate(headers):
        cell = table.cell(0, i)
        cell.text = title
        set_cell_background(cell, "B40000") # Màu đỏ tiêu đề HUST
        cell.paragraphs[0].runs[0].font.color.rgb = RGBColor(255, 255, 255)
        cell.paragraphs[0].runs[0].font.bold = True
        set_cell_margins(cell, top=120, bottom=120, left=150, right=150)

    # Data Rows
    data = [
        ("protocol.h", "include/", "Định nghĩa cấu trúc dữ liệu Task, WorkerInfo và hàm helper read_all, write_all, send_json, receive_json qua TCP socket."),
        ("tasks.h / .cpp", "src/, include/", "Hiện thực hóa các thuật toán tính toán nặng: Đếm số nguyên tố, Nhân ma trận, Monte Carlo Pi, Word Count."),
        ("master.cpp", "src/", "Hiện thực hóa Master Node đa luồng điều phối, lập lịch (FIFO, RR, LL), giám sát nhịp tim và tự động chuyển giao tác vụ lỗi."),
        ("worker.cpp", "src/", "Hiện thực hóa Worker Node tự kết nối, chạy luồng gửi nhịp tim định kỳ và nhận/xử lý tác vụ tính toán."),
        ("client.cpp", "src/", "Hiện thực Client gửi loạt tác vụ đồng thời lên Master, đứng đợi kết quả và đo lường tổng thời gian, thông lượng."),
        ("Makefile", "Thư mục gốc", "File cấu hình biên dịch tối ưu hóa (-O3) và hỗ trợ đa luồng (-pthread) cho C++17."),
        ("run_experiment.sh", "Thư mục gốc", "Script Bash tự động hóa các thử nghiệm thực nghiệm và dọn dẹp tiến trình ngầm.")
    ]

    for row_idx, (name, path, desc) in enumerate(data, start=1):
        table.cell(row_idx, 0).text = name
        table.cell(row_idx, 1).text = path
        table.cell(row_idx, 2).text = desc
        for col_idx in range(3):
            cell = table.cell(row_idx, col_idx)
            set_cell_margins(cell, top=100, bottom=100, left=120, right=120)
            if row_idx % 2 == 0:
                set_cell_background(cell, "F9F9F9")

    doc.add_paragraph() # Spacing

    doc.add_page_break()

    # ----- PHẦN 3 -----
    add_h1("3. KẾT QUẢ THỬ NGHIỆM THỰC NGHIỆM")
    
    add_h2("3.1. Thử nghiệm 1: Tính mở rộng (Scalability)")
    add_body(
        "Kịch bản thử nghiệm: Gửi đồng thời 60 tác vụ tính số nguyên tố (N=200,000) vào hệ thống. "
        "Tiến hành thay đổi số lượng Worker tính toán từ 1 Worker, 2 Workers đến 4 Workers và ghi nhận thời gian chạy thực tế:"
    )

    table_scal = doc.add_table(rows=4, cols=3)
    table_scal.alignment = WD_TABLE_ALIGNMENT.CENTER
    
    # Headers
    hd_scal = ["Số lượng Worker", "Tổng thời gian xử lý (ms)", "Thông lượng (Tác vụ/Giây)"]
    for i, title in enumerate(hd_scal):
        cell = table_scal.cell(0, i)
        cell.text = title
        set_cell_background(cell, "404040")
        cell.paragraphs[0].runs[0].font.color.rgb = RGBColor(255, 255, 255)
        cell.paragraphs[0].runs[0].font.bold = True
        set_cell_margins(cell, top=100, bottom=100)

    # Data
    # Dữ liệu thu thập từ lần chạy thực tế của người dùng:
    # 1 worker: 15309 ms (3.91 tasks/sec)
    # 2 workers: 7660 ms (7.83 tasks/sec)
    # 4 workers: 3878 ms (15.47 tasks/sec)
    scal_data = [
        ("1 Worker", "15,309 ms", "3.91 tác vụ/giây"),
        ("2 Workers", "7,660 ms", "7.83 tác vụ/giây"),
        ("4 Workers", "3,878 ms", "15.47 tác vụ/giây")
    ]
    for row_idx, (w, t, th) in enumerate(scal_data, start=1):
        table_scal.cell(row_idx, 0).text = w
        table_scal.cell(row_idx, 1).text = t
        table_scal.cell(row_idx, 2).text = th
        for col_idx in range(3):
            cell = table_scal.cell(row_idx, col_idx)
            set_cell_margins(cell, top=80, bottom=80)
            if row_idx % 2 == 0:
                set_cell_background(cell, "F2F2F2")

    doc.add_paragraph()
    add_body(
        "Nhận xét thực nghiệm 1: Khi tăng số lượng Worker từ 1 lên 2, thời gian xử lý giảm gần một nửa (từ 15.3 giây xuống 7.6 giây). "
        "Khi tăng tiếp lên 4 Workers, thời gian xử lý giảm chỉ còn 3.8 giây, tương đương tốc độ tăng gấp 4 lần. "
        "Thử nghiệm này chứng minh hệ thống phân tán đạt hiệu quả song song hóa tối ưu (Linear Speedup) và có khả năng mở rộng tốt.",
        bold_prefix="Nhận xét: "
    )

    add_h2("3.2. Thử nghiệm 2: So sánh các chính sách lập lịch (Scheduling Policies)")
    add_body(
        "Kịch bản thử nghiệm: Cố định hệ thống với 3 Workers, gửi cùng loạt 60 tác vụ tính toán đồng nhất. "
        "So sánh hiệu năng giữa 3 chế độ lập lịch: FIFO, Round Robin (RR), Least Loaded (LL):"
    )

    # FIFO: 5109 ms, RR: 5109 ms, LL: 5110 ms
    table_pol = doc.add_table(rows=4, cols=3)
    table_pol.alignment = WD_TABLE_ALIGNMENT.CENTER
    hd_pol = ["Chính sách lập lịch", "Thời gian hoàn thành (ms)", "Thông lượng (Tác vụ/Giây)"]
    for i, title in enumerate(hd_pol):
        cell = table_pol.cell(0, i)
        cell.text = title
        set_cell_background(cell, "404040")
        cell.paragraphs[0].runs[0].font.color.rgb = RGBColor(255, 255, 255)
        cell.paragraphs[0].runs[0].font.bold = True
        set_cell_margins(cell, top=100, bottom=100)

    pol_data = [
        ("FIFO (First In First Out)", "5,109 ms", "11.74 tác vụ/giây"),
        ("Round Robin (Xoay vòng)", "5,109 ms", "11.74 tác vụ/giây"),
        ("Least Loaded (Tải ít nhất)", "5,110 ms", "11.74 tác vụ/giây")
    ]
    for row_idx, (p, t, th) in enumerate(pol_data, start=1):
        table_pol.cell(row_idx, 0).text = p
        table_pol.cell(row_idx, 1).text = t
        table_pol.cell(row_idx, 2).text = th
        for col_idx in range(3):
            cell = table_pol.cell(row_idx, col_idx)
            set_cell_margins(cell, top=80, bottom=80)
            if row_idx % 2 == 0:
                set_cell_background(cell, "F2F2F2")

    doc.add_paragraph()
    add_body(
        "Do các tác vụ thử nghiệm là hoàn toàn đồng nhất về khối lượng tính toán (đều đếm số nguyên tố <= 200,000), "
        "năng lực xử lý của các Worker như nhau, nên thời gian hoàn thành của 3 thuật toán là tương đương nhau (khoảng 5.1 giây). "
        "Chính sách Least Loaded sẽ phát huy hiệu quả vượt trội hơn so với FIFO và Round Robin khi hệ thống nhận các tác vụ hỗn hợp "
        "(tác vụ nặng nhẹ đan xen) hoặc khi các nút Worker có cấu hình phần cứng khác nhau.",
        bold_prefix="Giải thích kết quả: "
    )

    add_h2("3.3. Thử nghiệm 3: Khả năng chịu lỗi và Phục hồi (Failure Recovery)")
    add_body(
        "Kịch bản thử nghiệm: Khởi chạy 3 Workers, submit 20 tác vụ nặng (N=500,000) vào hệ thống. "
        "Khi các tác vụ đang chạy dở, tiến hành tắt đột ngột (kill -9) Worker 2."
    )
    add_body("Nhật ký thực tế ghi nhận từ màn hình chạy của Master:")
    
    log_text = (
        "[14:50:39][MASTER] Worker 2 dang ky thanh cong. CPU Cores: 2\n"
        "[14:50:39][MASTER] Worker 3 dang ky thanh cong. CPU Cores: 2\n"
        "[14:50:39][MASTER] Nhan yeu cau SUBMIT tu Client voi 20 tac vu.\n"
        "[14:50:39][SCHEDULER] Giao tac vu 1 (prime_counting) cho Worker 1 (Tai hien tai: 1)\n"
        "[14:50:39][SCHEDULER] Giao tac vu 2 (prime_counting) cho Worker 2 (Tai hien tai: 1)\n"
        "[14:50:39][SCHEDULER] Giao tac vu 3 (prime_counting) cho Worker 3 (Tai hien tai: 1)\n"
        "[14:50:39][SCHEDULER] Giao tac vu 4 (prime_counting) cho Worker 1 (Tai hien tai: 2)\n"
        "[14:50:39][SCHEDULER] Giao tac vu 5 (prime_counting) cho Worker 2 (Tai hien tai: 2)\n"
        "[14:50:39][SCHEDULER] Giao tac vu 6 (prime_counting) cho Worker 3 (Tai hien tai: 2)\n"
        "[14:50:41][MASTER] Worker 2 bi loi (mat heartbeat/ngat ket noi). Dang thuc hien phuc hoi...\n"
        "[14:50:41][MASTER] Da chuyen 4 tac vu cua Worker 2 ve trang thai READY.\n"
        "[14:50:41][SCHEDULER] Giao tac vu 2 (prime_counting) cho Worker 1 (Tai hien tai: 3)\n"
        "[14:50:41][SCHEDULER] Giao tac vu 5 (prime_counting) cho Worker 3 (Tai hien tai: 3)\n"
        "[14:50:42][MASTER] Tac vu 1 da HOAN THANH boi Worker 1. Ket qua: 41538\n"
        "[14:50:42][MASTER] Tac vu 3 da HOAN THANH boi Worker 3. Ket qua: 41538"
    )
    add_code_block(doc, log_text)
    
    add_body(
        "Master đã phát hiện kịp thời sự cố ngắt kết nối/mất heartbeat của Worker 2. "
        "Sau đó, Master tự động thu hồi 4 tác vụ đang chạy dở của Worker 2 đưa về trạng thái READY, "
        "đồng thời phân bổ lại các tác vụ đó cho Worker 1 và Worker 3 thực thi nốt. Kết quả cuối cùng "
        "client nhận về đủ kết quả của 20/20 tác vụ. Không có tác vụ nào bị mất mát dữ liệu.",
        bold_prefix="Phân tích: "
    )

    doc.add_page_break()

    # ----- PHẦN 4 -----
    add_h1("4. MINH CHỨNG KẾT QUẢ CHẠY HỆ THỐNG")
    add_body(
        "Để làm minh chứng cho việc hệ thống hoạt động đúng yêu cầu đề bài, sinh viên tiến hành chụp lại "
        "màn hình các cửa sổ Terminal khi chạy thủ công như sau:"
    )
    
    add_h2("4.1. Ảnh chụp Terminal Master Node:")
    add_body(
        "Mô tả: Minh chứng Master nhận đăng ký từ 2 Worker khác nhau, nhận danh sách công việc từ Client, "
        "lập lịch và phân phối công việc cho các Worker xử lý.",
        italic=True
    )
    add_body("[HÌNH ẢNH MINH CHỨNG 1: Đính kèm ảnh chụp màn hình chạy lệnh ./master tại đây]")
    
    add_h2("4.2. Ảnh chụp Terminal các Worker Nodes:")
    add_body(
        "Mô tả: Minh chứng các Worker chạy tính toán tác vụ, trả về kết quả cho Master và định kỳ gửi tín hiệu sống Heartbeat.",
        italic=True
    )
    add_body("[HÌNH ẢNH MINH CHỨNG 2: Đính kèm ảnh chụp màn hình chạy lệnh ./worker tại đây]")

    add_h2("4.3. Ảnh chụp Terminal Client Submitter:")
    add_body(
        "Mô tả: Minh chứng Client gửi các tác vụ thành công, nhận đủ kết quả và in ra kết quả đo lường thời gian chạy cũng như thông lượng.",
        italic=True
    )
    add_body("[HÌNH ẢNH MINH CHỨNG 3: Đính kèm ảnh chụp màn hình kết quả chạy của ./client tại đây]")

    doc.add_page_break()

    # ----- PHẦN 5 -----
    add_h1("5. ĐỊA CHỈ GITHUB CHỨA MÃ NGUỒN")
    add_body(
        "Toàn bộ mã nguồn dự án, tệp tiêu đề, kịch bản thử nghiệm tự động và hướng dẫn sử dụng chi tiết "
        "đã được đưa lên kho chứa mã nguồn cá nhân Github phục vụ cho việc kiểm tra và đánh giá:"
    )
    
    p_git = doc.add_paragraph()
    run_git = p_git.add_run("Địa chỉ repository Github: ")
    run_git.bold = True
    
    # Placeholder cho link Github của người dùng
    run_link = p_git.add_run("[Vui lòng điền Link Github chứa mã nguồn của bạn vào đây]")
    run_link.bold = True
    run_link.font.color.rgb = RGBColor(0, 0, 255)
    
    add_body(
        "Kho chứa bao gồm đầy đủ lịch sử commit và tài liệu hướng dẫn nhanh (README.md) "
        "để chạy trực tiếp chương trình trên máy Linux hoặc hệ thống nhiều máy cùng lúc.",
        italic=True
    )

    # Lưu file Word
    report_filename = "BaoCao_Distributed_Task_Scheduler.docx"
    doc.save(report_filename)
    print(f"[Report] Đã tạo thành công file báo cáo Word: {report_filename}")

if __name__ == "__main__":
    create_report()
