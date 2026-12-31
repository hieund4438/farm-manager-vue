# FarmOS — Ứng dụng Quản trị Trang trại Chăn nuôi

Ứng dụng web quản trị trang trại chăn nuôi với giao diện **Vue 3 + Bootstrap 4** (phong cách ERP mật độ cao) kết hợp **Python FastAPI + SQLite** backend.

## Tính năng chính
- **Bảng tin điều hành**: 4 lối tắt nhanh (*Ghi cám, Vật nuôi, Môi trường, Ghi công việc*), 6 KPI tổng quan, danh sách tổng đàn, biểu đồ cho ăn & hao hụt 7 ngày, so sánh lứa nuôi, cảnh báo kho/đàn và giao dịch gần đây.
- **Khu nuôi & Chuồng nuôi**: Quản lý khu/chuồng với bộ lọc trực tiếp trên bảng, khởi tạo lứa nuôi mới, xem chi tiết hạch toán lãi lỗ từng lứa.
- **Ghi nhật ký chăn nuôi**: Ma trận **Khu × Chuồng × Cữ ăn** (tự động trừ tồn kho & cộng chi phí lứa), theo dõi vật nuôi/hao hụt, chỉ số môi trường, công việc & lịch vắc-xin.
- **Kho hàng hóa**: Quản lý kho theo danh mục (cám, thuốc, vắc-xin, hóa chất, con giống), cảnh báo tồn kho thấp, nhập/xuất kho & lịch sử xuất nhập.
- **Bán hàng & Thu hoạch**: Tạo đơn bán theo chuồng, tự trừ sĩ số đàn, sinh phiếu thu tự động và mã QR truy xuất hồ sơ nuôi.
- **Sổ quỹ & Báo cáo hạch toán**: Lập phiếu thu/chi gắn lứa nuôi, bảng tính FCR/giá thành/lợi nhuận dự kiến, xuất CSV.
- **Trợ lý AI**: Hỏi đáp FCR, hạch toán, tồn kho trực tiếp từ dữ liệu SQLite.

## Cài đặt & Chạy nhanh

### Yêu cầu
- Node.js >= 20
- Python >= 3.11 (hoặc `uv`)

### Cài đặt lần đầu
```bash
# 1. Cài đặt Frontend
npm install

# 2. Cài đặt Python Backend
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cd ..
```

### Khởi chạy cả Frontend + Backend
```bash
./start.sh
```
- **Frontend (Vue 3)**: `http://localhost:5173`
- **Backend API (FastAPI Swagger)**: `http://127.0.0.1:8000/docs`
