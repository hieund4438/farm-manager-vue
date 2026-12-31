import sqlite3
import json
from datetime import date, timedelta
from pathlib import Path

DB_PATH = Path(__file__).parent / "farm.db"


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(force_reset: bool = False):
    if force_reset and DB_PATH.exists():
        DB_PATH.unlink()

    conn = get_conn()
    cur = conn.cursor()

    cur.executescript(
        """
        CREATE TABLE IF NOT EXISTS farm_settings (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            name TEXT NOT NULL,
            domain TEXT NOT NULL,
            owner TEXT NOT NULL,
            phone TEXT NOT NULL,
            type TEXT NOT NULL,
            plan TEXT NOT NULL,
            theme TEXT NOT NULL DEFAULT 'teal',
            show_onboarding INTEGER NOT NULL DEFAULT 1
        );

        CREATE TABLE IF NOT EXISTS onboarding_steps (
            id INTEGER PRIMARY KEY,
            step_key TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            completed INTEGER NOT NULL DEFAULT 0,
            route TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS areas (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            code TEXT NOT NULL,
            location TEXT NOT NULL,
            manager TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS ponds (
            id TEXT PRIMARY KEY,
            area_id TEXT NOT NULL,
            name TEXT NOT NULL,
            code TEXT NOT NULL,
            capacity INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'empty'
        );

        CREATE TABLE IF NOT EXISTS seasons (
            id TEXT PRIMARY KEY,
            pond_id TEXT NOT NULL,
            code TEXT NOT NULL,
            breed TEXT NOT NULL,
            start_date TEXT NOT NULL,
            age_days INTEGER NOT NULL,
            target_days INTEGER NOT NULL,
            target_weight_kg REAL NOT NULL,
            initial_qty INTEGER NOT NULL,
            current_qty INTEGER NOT NULL,
            dead_qty INTEGER NOT NULL DEFAULT 0,
            avg_weight_kg REAL NOT NULL,
            feed_consumed_kg REAL NOT NULL DEFAULT 0,
            seed_cost REAL NOT NULL DEFAULT 0,
            feed_cost REAL NOT NULL DEFAULT 0,
            medicine_cost REAL NOT NULL DEFAULT 0,
            other_cost REAL NOT NULL DEFAULT 0,
            revenue REAL NOT NULL DEFAULT 0,
            is_active INTEGER NOT NULL DEFAULT 1
        );

        CREATE TABLE IF NOT EXISTS products (
            id TEXT PRIMARY KEY,
            code TEXT NOT NULL,
            name TEXT NOT NULL,
            category_code TEXT NOT NULL,
            brand TEXT NOT NULL,
            unit TEXT NOT NULL,
            stock REAL NOT NULL DEFAULT 0,
            min_stock REAL NOT NULL DEFAULT 0,
            price REAL NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS stock_movements (
            id TEXT PRIMARY KEY,
            date TEXT NOT NULL,
            type TEXT NOT NULL,
            product_id TEXT NOT NULL,
            product_name TEXT NOT NULL,
            qty REAL NOT NULL,
            unit TEXT NOT NULL,
            ref TEXT NOT NULL,
            cost REAL NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS meal_logs (
            id TEXT PRIMARY KEY,
            date TEXT NOT NULL,
            pond_id TEXT NOT NULL,
            season_code TEXT NOT NULL,
            product_id TEXT NOT NULL,
            product_name TEXT NOT NULL,
            morning_kg REAL NOT NULL,
            afternoon_kg REAL NOT NULL,
            total_kg REAL NOT NULL,
            cost REAL NOT NULL,
            note TEXT NOT NULL DEFAULT ''
        );

        CREATE TABLE IF NOT EXISTS todo_logs (
            id TEXT PRIMARY KEY,
            date TEXT NOT NULL,
            pond_id TEXT NOT NULL,
            task_type TEXT NOT NULL,
            method TEXT NOT NULL,
            title TEXT NOT NULL,
            assignee TEXT NOT NULL,
            done INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS health_logs (
            id TEXT PRIMARY KEY,
            date TEXT NOT NULL,
            pond_id TEXT NOT NULL,
            avg_weight_kg REAL NOT NULL,
            loss_qty INTEGER NOT NULL DEFAULT 0,
            dung_status TEXT NOT NULL,
            note TEXT NOT NULL DEFAULT ''
        );

        CREATE TABLE IF NOT EXISTS env_logs (
            id TEXT PRIMARY KEY,
            date TEXT NOT NULL,
            pond_id TEXT NOT NULL,
            temp_air REAL NOT NULL,
            humidity REAL NOT NULL,
            ph_water REAL NOT NULL,
            nh3 REAL NOT NULL,
            status TEXT NOT NULL,
            note TEXT NOT NULL DEFAULT ''
        );

        CREATE TABLE IF NOT EXISTS orders (
            id TEXT PRIMARY KEY,
            date TEXT NOT NULL,
            customer TEXT NOT NULL,
            pond_id TEXT NOT NULL,
            season_code TEXT NOT NULL,
            product_name TEXT NOT NULL,
            qty INTEGER NOT NULL,
            total_kg REAL NOT NULL,
            unit_price REAL NOT NULL,
            total_amount REAL NOT NULL,
            paid_amount REAL NOT NULL,
            status TEXT NOT NULL,
            payment_status TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS cashflows (
            id TEXT PRIMARY KEY,
            date TEXT NOT NULL,
            type TEXT NOT NULL,
            category TEXT NOT NULL,
            fund TEXT NOT NULL,
            target TEXT NOT NULL,
            season_code TEXT NOT NULL DEFAULT '',
            amount REAL NOT NULL,
            note TEXT NOT NULL DEFAULT ''
        );

        CREATE TABLE IF NOT EXISTS addons (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            desc TEXT NOT NULL,
            price TEXT NOT NULL,
            enabled INTEGER NOT NULL DEFAULT 0,
            core INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS notifications (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            detail TEXT NOT NULL,
            time TEXT NOT NULL,
            read INTEGER NOT NULL DEFAULT 0,
            route TEXT NOT NULL
        );
        """
    )

    existing = cur.execute("SELECT COUNT(*) FROM farm_settings").fetchone()[0]
    if existing == 0:
        seed_demo_data(conn)

    conn.commit()
    conn.close()


def seed_demo_data(conn: sqlite3.Connection):
    today = date.today()
    today_s = today.isoformat()
    d1 = (today - timedelta(days=1)).isoformat()
    d2 = (today - timedelta(days=2)).isoformat()
    d3 = (today - timedelta(days=3)).isoformat()
    d4 = (today - timedelta(days=4)).isoformat()
    d10 = (today - timedelta(days=10)).isoformat()

    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO farm_settings (id, name, domain, owner, phone, type, plan, theme, show_onboarding)
        VALUES (1, ?, ?, ?, ?, ?, ?, ?, 1)
        """,
        ("Nguyễn Đức Hiếu", "nguyenduchieu", "Hiếu Nguyễn", "0393329268", "poultry", "Gói Tiêu chuẩn", "teal"),
    )

    cur.executemany(
        "INSERT INTO onboarding_steps (id, step_key, name, completed, route) VALUES (?, ?, ?, ?, ?)",
        [
            (1, "watch_video", "Tìm hiểu cách sử dụng", 1, "/dashboard"),
            (2, "infrastructure", "Tạo Khu nuôi & Chuồng nuôi", 1, "/areas"),
            (3, "inventory", "Thiết lập Kho hàng & Hàng hóa", 1, "/inventory"),
            (4, "herd", "Nhập đàn - Vào giống", 1, "/areas"),
            (5, "daily", "Ghi nhật ký cám & sức khỏe", 1, "/daily/meal"),
            (6, "cashflow", "Tạo phiếu chi vào lứa nuôi", 0, "/cashflow"),
        ],
    )

    cur.executemany(
        "INSERT INTO areas (id, name, code, location, manager) VALUES (?, ?, ?, ?, ?)",
        [
            ("area-1", "Khu A — Gà thịt công nghiệp", "KA", "Khu chuồng lạnh phía Bắc", "Nguyễn Văn Hùng"),
            ("area-2", "Khu B — Gà ta thả vườn", "KB", "Đồi thoáng phía Đông", "Trần Thị Mai"),
            ("area-3", "Khu C — Vịt siêu thịt", "KC", "Khu gần ao sinh học", "Lê Minh Tuấn"),
        ],
    )

    cur.executemany(
        "INSERT INTO ponds (id, area_id, name, code, capacity, status) VALUES (?, ?, ?, ?, ?, ?)",
        [
            ("pond-1", "area-1", "Chuồng A1", "CH-A1", 3000, "active"),
            ("pond-2", "area-1", "Chuồng A2", "CH-A2", 3000, "active"),
            ("pond-3", "area-2", "Chuồng B1", "CH-B1", 2000, "active"),
            ("pond-4", "area-2", "Chuồng B2", "CH-B2", 2000, "cleaning"),
            ("pond-5", "area-3", "Chuồng C1", "CH-C1", 2500, "active"),
            ("pond-6", "area-3", "Chuồng C2", "CH-C2", 2500, "empty"),
        ],
    )

    cur.executemany(
        """
        INSERT INTO seasons (
            id, pond_id, code, breed, start_date, age_days, target_days, target_weight_kg,
            initial_qty, current_qty, dead_qty, avg_weight_kg, feed_consumed_kg,
            seed_cost, feed_cost, medicine_cost, other_cost, revenue, is_active
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)
        """,
        [
            ("SS-2026-01", "pond-1", "L26-A1", "Gà Ross 308", (today - timedelta(days=39)).isoformat(), 40, 45, 2.6, 2500, 2438, 62, 2.32, 8940, 35000000, 118500000, 7800000, 11200000, 0),
            ("SS-2026-02", "pond-2", "L26-A2", "Gà Cobb 500", (today - timedelta(days=23)).isoformat(), 24, 45, 2.55, 2800, 2755, 45, 1.18, 4950, 39200000, 66800000, 5400000, 6800000, 0),
            ("SS-2026-03", "pond-3", "L26-B1", "Gà Ri Lai chọn lọc", (today - timedelta(days=74)).isoformat(), 75, 95, 1.95, 1800, 1742, 58, 1.62, 6620, 27000000, 84200000, 6100000, 8900000, 42496000),
            ("SS-2026-04", "pond-5", "L26-C1", "Vịt Cherry Valley", (today - timedelta(days=35)).isoformat(), 36, 48, 3.1, 2000, 1962, 38, 2.45, 9850, 32000000, 124500000, 4900000, 9300000, 0),
        ],
    )

    cur.executemany(
        "INSERT INTO products (id, code, name, category_code, brand, unit, stock, min_stock, price) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [
            ("p-1", "CAM-01", "Cám CP 510S (Gà con 1-21 ngày)", "DM000000", "C.P. Việt Nam", "Kg", 1450, 600, 14200),
            ("p-2", "CAM-02", "Cám CP 511 (Gà thịt tăng trưởng)", "DM000000", "C.P. Việt Nam", "Kg", 3200, 1000, 13200),
            ("p-3", "CAM-03", "Cám Cargill 3102 (Vịt vỗ béo)", "DM000000", "Cargill", "Kg", 420, 800, 12650),
            ("p-4", "TH-01", "Điện giải Gluco K-C Thảo dược", "DM000001", "Hanvet", "Gói", 45, 20, 65000),
            ("p-5", "TH-02", "Men tiêu hóa Bio-Lacto Pro", "DM000001", "Bio-Pharmachemie", "Kg", 8, 15, 185000),
            ("p-6", "VX-01", "Vắc-xin Gumboro đông khô (1000 liều)", "DM000002", "Navetco", "Lọ", 14, 10, 125000),
            ("p-7", "VX-02", "Vắc-xin Newcastle Lasota (1000 liều)", "DM000002", "Navetco", "Lọ", 6, 10, 95000),
            ("p-8", "HC-01", "Sát trùng chuồng Benkocid 1L", "DM000003", "Vemedim", "Chai", 18, 8, 165000),
            ("p-9", "CG-01", "Gà giống Ross 308 (1 ngày tuổi)", "DM000004", "Japfa", "Con", 0, 0, 14000),
            ("p-10", "THH-01", "Gà thịt thương phẩm xuất chuồng", "DM000005", "Trang trại", "Kg", 0, 0, 54000),
        ],
    )

    cur.executemany(
        "INSERT INTO stock_movements (id, date, type, product_id, product_name, qty, unit, ref, cost) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [
            ("sm-1", today_s, "out", "p-2", "Cám CP 511 (Gà thịt tăng trưởng)", 320, "Kg", "Ghi cám Chuồng A1", 4224000),
            ("sm-2", today_s, "out", "p-3", "Cám Cargill 3102 (Vịt vỗ béo)", 360, "Kg", "Ghi cám Chuồng C1", 4554000),
            ("sm-3", d2, "in", "p-2", "Cám CP 511 (Gà thịt tăng trưởng)", 2500, "Kg", "PN-261229 (Đại lý Minh Phát)", 33000000),
            ("sm-4", d3, "in", "p-4", "Điện giải Gluco K-C Thảo dược", 30, "Gói", "PN-261228 (Thú y Đông Anh)", 1950000),
        ],
    )

    cur.executemany(
        "INSERT INTO meal_logs (id, date, pond_id, season_code, product_id, product_name, morning_kg, afternoon_kg, total_kg, cost, note) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [
            ("ml-1", today_s, "pond-1", "L26-A1", "p-2", "Cám CP 511 (Gà thịt tăng trưởng)", 165, 155, 320, 4224000, "Ăn khỏe, hết máng"),
            ("ml-2", today_s, "pond-2", "L26-A2", "p-1", "Cám CP 510S (Gà con 1-21 ngày)", 110, 115, 225, 3195000, "Chuyển dần sang 511"),
            ("ml-3", today_s, "pond-3", "L26-B1", "p-2", "Cám CP 511 (Gà thịt tăng trưởng)", 95, 90, 185, 2442000, "Thả vườn buổi sáng"),
            ("ml-4", today_s, "pond-5", "L26-C1", "p-3", "Cám Cargill 3102 (Vịt vỗ béo)", 180, 180, 360, 4554000, "Tăng khẩu phần vỗ béo"),
            ("ml-5", d1, "pond-1", "L26-A1", "p-2", "Cám CP 511 (Gà thịt tăng trưởng)", 160, 155, 315, 4158000, "Ổn định"),
            ("ml-6", d1, "pond-5", "L26-C1", "p-3", "Cám Cargill 3102 (Vịt vỗ béo)", 175, 175, 350, 4427500, "Ổn định"),
        ],
    )

    cur.executemany(
        "INSERT INTO todo_logs (id, date, pond_id, task_type, method, title, assignee, done) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        [
            ("td-1", today_s, "pond-2", "medicine", "drink", "Pha điện giải Gluco K-C chống nóng trưa", "Nguyễn Văn Hùng", 1),
            ("td-2", today_s, "pond-1", "environment", "spray", "Phun khử mùi đệm lót sinh học & kiểm tra quạt hút", "Nguyễn Văn Hùng", 0),
            ("td-3", today_s, "pond-3", "medicine", "inject", "Bổ sung Vitamin ADE giai đoạn 75 ngày", "Trần Thị Mai", 0),
            ("td-4", today_s, "pond-4", "environment", "spray", "Phun sát trùng Benkocid nghỉ chuồng đợt 2", "Trần Thị Mai", 1),
        ],
    )

    cur.executemany(
        "INSERT INTO health_logs (id, date, pond_id, avg_weight_kg, loss_qty, dung_status, note) VALUES (?, ?, ?, ?, ?, ?, ?)",
        [
            ("hl-1", today_s, "pond-1", 2.32, 2, "Bình thường", "Đàn đồng đều, chuẩn bị xuất tỉa"),
            ("hl-2", today_s, "pond-2", 1.18, 3, "Hơi lỏng nhẹ", "Đã bổ sung men tiêu hóa Bio-Lacto Pro"),
            ("hl-3", d1, "pond-5", 2.45, 1, "Bình thường", "Lông mượt, tăng trọng đều"),
        ],
    )

    cur.executemany(
        "INSERT INTO env_logs (id, date, pond_id, temp_air, humidity, ph_water, nh3, status, note) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [
            ("ev-1", today_s, "pond-1", 25.5, 64, 7.1, 11, "Tốt", "Quạt thông gió chạy ổn định"),
            ("ev-2", today_s, "pond-2", 29.2, 68, 7.2, 14, "Cảnh báo nhẹ", "Nhiệt độ trưa hơi cao, tăng tốc độ giàn mát"),
            ("ev-3", today_s, "pond-5", 26.0, 72, 7.0, 12, "Tốt", "Nước uống sạch"),
        ],
    )

    cur.executemany(
        "INSERT INTO orders (id, date, customer, pond_id, season_code, product_name, qty, total_kg, unit_price, total_amount, paid_amount, status, payment_status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [
            ("DH-2612-001", d4, "Thương lái Phạm Văn Long", "pond-3", "L26-B1", "Gà Ri Lai chọn lọc (xuất tỉa đợt 1)", 320, 531.2, 80000, 42496000, 42496000, "DONE", "Thanh toán hoàn tất"),
            ("DH-2612-002", d10, "Công ty Thực phẩm Sạch An Bình", "pond-4", "L26-B2 (Đã kết thúc)", "Gà ta thương phẩm", 1680, 3192.0, 76000, 242592000, 200000000, "DONE", "Thanh toán còn thiếu"),
        ],
    )

    cur.executemany(
        "INSERT INTO cashflows (id, date, type, category, fund, target, season_code, amount, note) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [
            ("PT-2612-01", d4, "income", "Thu tiền bán / thu hoạch", "Tài khoản ngân hàng", "Thương lái Phạm Văn Long", "L26-B1", 42496000, "Thanh toán đơn DH-2612-001"),
            ("PC-2612-04", d2, "expense", "Nhập cám chăn nuôi", "Tài khoản ngân hàng", "Đại lý Minh Phát", "L26-A1", 33000000, "Thanh toán 2.5 tấn cám CP 511"),
            ("PC-2612-03", d3, "expense", "Tiền điện", "Quỹ tiền mặt", "Điện lực địa phương", "L26-A1", 6450000, "Tiền điện quạt & giàn mát tháng 12"),
            ("PC-2612-02", d4, "expense", "Công nhân", "Quỹ tiền mặt", "Tổ kỹ thuật Khu A-B-C", "L26-A2", 18500000, "Tạm ứng lương nhân công tháng 12"),
            ("PT-2612-00", d10, "income", "Thu tiền bán / thu hoạch", "Tài khoản ngân hàng", "Công ty Thực phẩm Sạch An Bình", "L26-B2", 200000000, "Đợt 1 đơn DH-2612-002"),
        ],
    )

    cur.executemany(
        "INSERT INTO addons (id, name, desc, price, enabled, core) VALUES (?, ?, ?, ?, ?, ?)",
        [
            ("area", "Khu nuôi", "Thiết lập hạ tầng nuôi theo khu nuôi, chuồng nuôi.", "Miễn phí", 1, 1),
            ("todo", "Ghi nhật ký", "Nhật ký chăn nuôi và giao việc cho công nhân.", "430.000đ/Năm", 1, 0),
            ("product", "Quản lý tồn kho", "Quản lý hàng hóa tồn kho, cảnh báo định mức.", "Miễn phí", 1, 1),
            ("order", "Quản lý bán hàng", "Quản lý bán hàng, thu hoạch và công nợ khách.", "430.000đ/Năm", 1, 0),
            ("cashflow", "Quản lý sổ quỹ", "Sổ quỹ và các phiếu thu chi theo lứa nuôi.", "430.000đ/Năm", 1, 0),
            ("egg", "Trứng thương phẩm", "Quản lý và thu hoạch gà đẻ trứng thương phẩm.", "430.000đ/Năm", 0, 0),
            ("incubator", "Quản lý ấp nở", "Quản lý sản xuất ấp nở giống gia cầm.", "430.000đ/Năm", 0, 0),
            ("einvoice", "Hóa đơn điện tử", "Xuất hóa đơn điện tử từ đơn bán qua nhà cung cấp.", "Miễn phí", 0, 0),
            ("trace", "Truy xuất hồ sơ nuôi", "Mã QR trên đơn bán để người mua xem hồ sơ nuôi.", "Miễn phí", 1, 0),
        ],
    )

    cur.executemany(
        "INSERT INTO notifications (id, title, detail, time, read, route) VALUES (?, ?, ?, ?, ?, ?)",
        [
            ("n-1", "Tồn kho thấp: Cám Cargill 3102", "Còn 420 Kg (dưới định mức 800 Kg)", "15 phút trước", 0, "/inventory/DM000000"),
            ("n-2", "Chuồng A1 sắp đến ngày xuất bán", "Đạt 40/45 ngày tuổi · Trọng lượng TB 2.32 kg", "1 giờ trước", 0, "/areas"),
            ("n-3", "Cảnh báo nhiệt độ Chuồng A2", "Ghi nhận 29.2°C lúc kiểm tra môi trường", "2 giờ trước", 0, "/daily/environment"),
            ("n-4", "Đã thu 42,5 tr từ đơn DH-2612-001", "Ghi nhận vào Tài khoản ngân hàng", "Hôm qua", 1, "/cashflow"),
        ],
    )
