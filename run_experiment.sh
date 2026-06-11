#!/bin/bash

# Port mặc định cho Master
PORT=8080

# Hàm dọn dẹp các tiến trình chạy ngầm khi script thoát hoặc bị ngắt
cleanup() {
    echo -e "\n[SH] Dang don dep cac tien trinh chay ngam (master, worker)..."
    pkill -f "./master" 2>/dev/null
    pkill -f "./worker" 2>/dev/null
    sleep 1
}
trap cleanup EXIT

# Biên dịch mã nguồn
echo "[SH] Dang bien dich cac file nguon C++..."
make clean
make -j$(nproc)
if [ $? -ne 0 ]; then
    echo "[SH] Loi bien dich! Vui long kiem tra code."
    exit 1
fi
echo "[SH] Bien dich thanh cong."

# Thử nghiệm 1: Scalability (Đo hiệu năng khi tăng số lượng Worker)
run_scalability() {
    echo -e "\n=============================================="
    echo "THU NGHIEM 1: TINH MO RONG (SCALABILITY)"
    echo "Co dinh: 60 tac vu (prime_counting, N=200,000)"
    echo "Thay doi: 1, 2, va 4 Workers"
    echo -e "==============================================\n"

    for num_workers in 1 2 4; do
        echo "[SH] Khoi dong Master (FIFO)..."
        ./master fifo $PORT > master_scalability_${num_workers}.log 2>&1 &
        sleep 1

        echo "[SH] Khoi dong $num_workers Worker(s)..."
        for ((i = 1; i <= num_workers; i++)); do
            ./worker $i $PORT 2 > worker_${i}_scalability_${num_workers}.log 2>&1 &
        done
        sleep 2 # Cho phep tat ca worker dang ky thanh cong

        echo "[SH] Chay Client de submit 60 tac vu..."
        ./client 60 prime_counting 200000 $PORT

        # Don dep truoc khi qua luot chay tiep theo
        pkill -f "./master" 2>/dev/null
        pkill -f "./worker" 2>/dev/null
        sleep 2
    done
}

# Thử nghiệm 2: Scheduling Policies (So sánh chính sách lập lịch)
run_policies() {
    echo -e "\n=============================================="
    echo "THU NGHIEM 2: SO SANH CHINH SACH LAP LICH"
    echo "Co dinh: 3 Workers, 60 tac vu (prime_counting)"
    echo "Thay doi: FIFO vs Round Robin vs Least Loaded"
    echo -e "==============================================\n"

    for policy in fifo rr ll; do
        echo -e "\n--- Chay voi chinh sach: ${policy^^} ---"
        echo "[SH] Khoi dong Master (${policy})..."
        ./master $policy $PORT > master_policy_${policy}.log 2>&1 &
        sleep 1

        echo "[SH] Khoi dong 3 Workers..."
        for i in 1 2 3; do
            ./worker $i $PORT 2 > worker_${i}_policy_${policy}.log 2>&1 &
        done
        sleep 2

        echo "[SH] Chay Client de submit 60 tac vu..."
        ./client 60 prime_counting 200000 $PORT

        # Don dep
        pkill -f "./master" 2>/dev/null
        pkill -f "./worker" 2>/dev/null
        sleep 2
    done
}

# Thử nghiệm 3: Failure Recovery (Khả năng chịu lỗi và tự phục hồi)
run_recovery() {
    echo -e "\n=============================================="
    echo "THU NGHIEM 3: PHUC HOI LOI (FAILURE RECOVERY)"
    echo "Kich ban: 3 Workers, gui 20 tac vu ton nhieu CPU."
    echo "Giua chung: Kill dot ngot Worker 2."
    echo "Muc tieu: Master phai tu phan bo lai va hoan thanh du 20 tac vu."
    echo -e "==============================================\n"

    echo "[SH] Khoi dong Master (FIFO)..."
    ./master fifo $PORT > master_recovery.log 2>&1 &
    sleep 1

    echo "[SH] Khoi dong 3 Workers..."
    for i in 1 2 3; do
        ./worker $i $PORT 2 > worker_${i}_recovery.log 2>&1 &
    done
    sleep 2

    echo "[SH] Chay Client submit 20 tac vu CPU-heavy (prime_counting N=500,000) trong nen..."
    ./client 20 prime_counting 500000 $PORT > client_recovery.out 2>&1 &
    CLIENT_PID=$!

    # Đợi 2 giây khi tác vụ đang được xử lý, sau đó hạ Worker 2
    sleep 2
    echo -e "\n[SH] >>> TIEN HANH KILL DOT NGOT WORKER 2 (PID/Process)..."
    pkill -f "./worker 2 " 2>/dev/null
    echo "[SH] Da kill Worker 2. Doi Master phat hien loi sau 6 giay..."

    # Đợi Client hoàn thành và hiển thị kết quả
    wait $CLIENT_PID
    cat client_recovery.out

    echo -e "\n[SH] Xem nhat ky cua Master (nhung dong cuoi):"
    tail -n 15 master_recovery.log
}

# Hướng dẫn chạy các bài test
show_menu() {
    echo "=============================================="
    echo " HE THONG THU NGHIEM DISTRIBUTED TASK SCHEDULER"
    echo "=============================================="
    echo "1. Chay Thu nghiem 1: Tinh mo rong (Scalability)"
    echo "2. Chay Thu nghiem 2: Cac chinh sach lap lich (Scheduling Policies)"
    echo "3. Chay Thu nghiem 3: Phuc hoi loi (Failure Recovery)"
    echo "4. Chay Tat ca cac thu nghiem"
    echo "5. Thoat"
    echo "=============================================="
    read -p "Chon tuy chon (1-5): " opt
    case $opt in
        1) run_scalability ;;
        2) run_policies ;;
        3) run_recovery ;;
        4) run_scalability; run_policies; run_recovery ;;
        5) exit 0 ;;
        *) echo "Lua chon khong hop le!"; show_menu ;;
    esac
}

if [ $# -gt 0 ]; then
    case $1 in
        "scalability") run_scalability ;;
        "policies") run_policies ;;
        "recovery") run_recovery ;;
        "all") run_scalability; run_policies; run_recovery ;;
        *) echo "Tham so khong hop le. Cac lua chon: scalability, policies, recovery, all" ;;
    esac
else
    show_menu
fi
