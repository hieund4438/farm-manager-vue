import time
from datetime import date, timedelta
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from db import get_conn, init_db

app = FastAPI(title="FarmGo Studio Python API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    init_db(force_reset=False)


INVENTORY_CATEGORIES = [
    {"code": "DM000000", "name": "Kho cám"},
    {"code": "DM000001", "name": "Kho thuốc"},
    {"code": "DM000002", "name": "Kho vắc-xin"},
    {"code": "DM000003", "name": "Kho hóa chất"},
    {"code": "DM000004", "name": "Con giống"},
    {"code": "DM000005", "name": "Hàng thu hoạch"},
]


def _uid(prefix: str) -> str:
    return f"{prefix}-{int(time.time() * 1000)}"


def build_state():
    conn = get_conn()
    cur = conn.cursor()

    farm_row = dict(cur.execute("SELECT * FROM farm_settings WHERE id = 1").fetchone())
    farm = {
        "name": farm_row["name"],
        "domain": farm_row["domain"],
        "owner": farm_row["owner"],
        "phone": farm_row["phone"],
        "type": farm_row["type"],
        "plan": farm_row["plan"],
        "theme": farm_row["theme"],
        "showOnboarding": bool(farm_row["show_onboarding"]),
    }

    steps = [
        {
            "id": r["id"],
            "key": r["step_key"],
            "name": r["name"],
            "completed": bool(r["completed"]),
            "route": r["route"],
        }
        for r in cur.execute("SELECT * FROM onboarding_steps ORDER BY id").fetchall()
    ]

    areas = [dict(r) for r in cur.execute("SELECT * FROM areas").fetchall()]

    active_seasons = {}
    for s in cur.execute("SELECT * FROM seasons WHERE is_active = 1").fetchall():
        active_seasons[s["pond_id"]] = {
            "id": s["id"],
            "code": s["code"],
            "breed": s["breed"],
            "startDate": s["start_date"],
            "ageDays": s["age_days"],
            "targetDays": s["target_days"],
            "targetWeightKg": s["target_weight_kg"],
            "initialQty": s["initial_qty"],
            "currentQty": s["current_qty"],
            "deadQty": s["dead_qty"],
            "avgWeightKg": s["avg_weight_kg"],
            "feedConsumedKg": s["feed_consumed_kg"],
            "seedCost": s["seed_cost"],
            "feedCost": s["feed_cost"],
            "medicineCost": s["medicine_cost"],
            "otherCost": s["other_cost"],
            "revenue": s["revenue"],
        }

    ponds = [
        {
            "id": p["id"],
            "areaId": p["area_id"],
            "name": p["name"],
            "code": p["code"],
            "capacity": p["capacity"],
            "status": p["status"],
            "season": active_seasons.get(p["id"]),
        }
        for p in cur.execute("SELECT * FROM ponds").fetchall()
    ]

    products = [
        {
            "id": p["id"],
            "code": p["code"],
            "name": p["name"],
            "categoryCode": p["category_code"],
            "brand": p["brand"],
            "unit": p["unit"],
            "stock": p["stock"],
            "minStock": p["min_stock"],
            "price": p["price"],
        }
        for p in cur.execute("SELECT * FROM products").fetchall()
    ]

    stock_movements = [
        {
            "id": m["id"],
            "date": m["date"],
            "type": m["type"],
            "productId": m["product_id"],
            "productName": m["product_name"],
            "qty": m["qty"],
            "unit": m["unit"],
            "ref": m["ref"],
            "cost": m["cost"],
        }
        for m in cur.execute("SELECT * FROM stock_movements ORDER BY date DESC, rowid DESC").fetchall()
    ]

    meal_logs = [
        {
            "id": m["id"],
            "date": m["date"],
            "pondId": m["pond_id"],
            "seasonCode": m["season_code"],
            "productId": m["product_id"],
            "productName": m["product_name"],
            "morningKg": m["morning_kg"],
            "afternoonKg": m["afternoon_kg"],
            "totalKg": m["total_kg"],
            "cost": m["cost"],
            "note": m["note"],
        }
        for m in cur.execute("SELECT * FROM meal_logs ORDER BY date DESC, rowid DESC").fetchall()
    ]

    todo_logs = [
        {
            "id": t["id"],
            "date": t["date"],
            "pondId": t["pond_id"],
            "taskType": t["task_type"],
            "method": t["method"],
            "title": t["title"],
            "assignee": t["assignee"],
            "done": bool(t["done"]),
        }
        for t in cur.execute("SELECT * FROM todo_logs ORDER BY date DESC, rowid DESC").fetchall()
    ]

    health_logs = [
        {
            "id": h["id"],
            "date": h["date"],
            "pondId": h["pond_id"],
            "avgWeightKg": h["avg_weight_kg"],
            "lossQty": h["loss_qty"],
            "dungStatus": h["dung_status"],
            "note": h["note"],
        }
        for h in cur.execute("SELECT * FROM health_logs ORDER BY date DESC, rowid DESC").fetchall()
    ]

    env_logs = [
        {
            "id": e["id"],
            "date": e["date"],
            "pondId": e["pond_id"],
            "tempAir": e["temp_air"],
            "humidity": e["humidity"],
            "phWater": e["ph_water"],
            "nh3": e["nh3"],
            "status": e["status"],
            "note": e["note"],
        }
        for e in cur.execute("SELECT * FROM env_logs ORDER BY date DESC, rowid DESC").fetchall()
    ]

    orders = [
        {
            "id": o["id"],
            "date": o["date"],
            "customer": o["customer"],
            "pondId": o["pond_id"],
            "seasonCode": o["season_code"],
            "productName": o["product_name"],
            "qty": o["qty"],
            "totalKg": o["total_kg"],
            "unitPrice": o["unit_price"],
            "totalAmount": o["total_amount"],
            "paidAmount": o["paid_amount"],
            "status": o["status"],
            "paymentStatus": o["payment_status"],
        }
        for o in cur.execute("SELECT * FROM orders ORDER BY date DESC, rowid DESC").fetchall()
    ]

    cashflows = [
        {
            "id": c["id"],
            "date": c["date"],
            "type": c["type"],
            "category": c["category"],
            "fund": c["fund"],
            "target": c["target"],
            "seasonCode": c["season_code"],
            "amount": c["amount"],
            "note": c["note"],
        }
        for c in cur.execute("SELECT * FROM cashflows ORDER BY date DESC, rowid DESC").fetchall()
    ]

    addons = [
        {
            "id": a["id"],
            "name": a["name"],
            "desc": a["desc"],
            "price": a["price"],
            "enabled": bool(a["enabled"]),
            "core": bool(a["core"]),
        }
        for a in cur.execute("SELECT * FROM addons").fetchall()
    ]

    notifications = [
        {
            "id": n["id"],
            "title": n["title"],
            "detail": n["detail"],
            "time": n["time"],
            "read": bool(n["read"]),
            "route": n["route"],
        }
        for n in cur.execute("SELECT * FROM notifications").fetchall()
    ]

    # 7-day trend series for Dashboard dual-axis chart (#019788 bar feed + #e2495b line loss)
    today = date.today()
    trend_points = []
    base_feeds = [920, 965, 1010, 995, 1045, 1080, sum(m["totalKg"] for m in meal_logs if m["date"] == today.isoformat()) or 1090]
    base_loss = [4, 3, 5, 2, 3, 4, sum(h["lossQty"] for h in health_logs if h["date"] == today.isoformat()) or 5]
    for i in range(7):
        day = today - timedelta(days=6 - i)
        trend_points.append(
            {
                "label": day.strftime("%d/%m"),
                "feed_kg": round(base_feeds[i], 1),
                "loss_qty": int(base_loss[i]),
            }
        )

    conn.close()
    return {
        "farm": farm,
        "onboardingSteps": steps,
        "areas": areas,
        "ponds": ponds,
        "inventoryCategories": INVENTORY_CATEGORIES,
        "products": products,
        "stockMovements": stock_movements,
        "mealLogs": meal_logs,
        "todoLogs": todo_logs,
        "healthLogs": health_logs,
        "envLogs": env_logs,
        "orders": orders,
        "cashflows": cashflows,
        "addons": addons,
        "notifications": notifications,
        "seasonTrend": trend_points,
    }


# ---------------- Pydantic Schemas ----------------

class AreaIn(BaseModel):
    name: str
    code: str = ""
    location: str = ""
    manager: str = ""


class PondIn(BaseModel):
    areaId: str
    name: str
    code: str = ""
    capacity: int = 2000


class SeasonStartIn(BaseModel):
    pondId: str
    breed: str
    initialQty: int
    targetDays: int = 45
    targetWeightKg: float = 2.5
    seedCost: float = 0
    startDate: Optional[str] = None


class MealIn(BaseModel):
    date: Optional[str] = None
    pondId: str
    productId: str
    morningKg: float = 0
    afternoonKg: float = 0
    note: str = ""


class TodoIn(BaseModel):
    date: Optional[str] = None
    pondId: str
    taskType: str = "medicine"
    method: str = "drink"
    title: str
    assignee: str = "Kỹ thuật viên"


class TodoToggleIn(BaseModel):
    id: str


class HealthIn(BaseModel):
    date: Optional[str] = None
    pondId: str
    avgWeightKg: float
    lossQty: int = 0
    dungStatus: str = "Bình thường"
    note: str = ""


class EnvIn(BaseModel):
    date: Optional[str] = None
    pondId: str
    tempAir: float
    humidity: float
    phWater: float = 7.0
    nh3: float = 10
    note: str = ""


class ProductIn(BaseModel):
    code: str = ""
    name: str
    categoryCode: str
    brand: str = "Khác"
    unit: str = "Kg"
    stock: float = 0
    minStock: float = 0
    price: float = 0


class StockTxIn(BaseModel):
    productId: str
    type: str
    qty: float
    unitPrice: float = 0
    ref: str = ""
    createCashflow: bool = False


class OrderIn(BaseModel):
    date: Optional[str] = None
    customer: str
    pondId: str
    qty: int
    totalKg: float
    unitPrice: float
    paidAmount: float = 0
    closeSeason: bool = False


class CashflowIn(BaseModel):
    date: Optional[str] = None
    type: str
    category: str
    fund: str = "Quỹ tiền mặt"
    target: str = "Khác"
    seasonCode: str = ""
    amount: float
    note: str = ""


class ToggleAddonIn(BaseModel):
    id: str


class FarmUpdateIn(BaseModel):
    name: str
    owner: str
    phone: str


class ThemeIn(BaseModel):
    theme: str


class AiChatIn(BaseModel):
    message: str


# ---------------- Endpoints ----------------

@app.get("/api/health")
def health():
    return {"status": "ok", "backend": "python-fastapi-sqlite"}


@app.get("/{domain}/data/bootstrap")
def get_bootstrap(domain: str):
    return build_state()


@app.get("/{domain}/data/service-info")
def get_service_info(domain: str):
    st = build_state()
    return {
        "name": st["farm"]["name"],
        "status": 1,
        "domain_business_payment_type": "lite",
        "farms_count": 1,
    }


@app.post("/{domain}/data/area/store")
def store_area(domain: str, body: AreaIn):
    conn = get_conn()
    cur = conn.cursor()
    cnt = cur.execute("SELECT COUNT(*) FROM areas").fetchone()[0]
    aid = _uid("area")
    cur.execute(
        "INSERT INTO areas (id, name, code, location, manager) VALUES (?, ?, ?, ?, ?)",
        (aid, body.name.strip(), body.code.strip() or f"K{cnt + 1}", body.location.strip() or "Khu mới", body.manager.strip() or "Hiếu Nguyễn"),
    )
    conn.commit()
    conn.close()
    return {"ok": True, "state": build_state()}


@app.post("/{domain}/data/pond/store")
def store_pond(domain: str, body: PondIn):
    conn = get_conn()
    cur = conn.cursor()
    cnt = cur.execute("SELECT COUNT(*) FROM ponds").fetchone()[0]
    pid = _uid("pond")
    cur.execute(
        "INSERT INTO ponds (id, area_id, name, code, capacity, status) VALUES (?, ?, ?, ?, ?, 'empty')",
        (pid, body.areaId, body.name.strip(), body.code.strip() or f"CH-{cnt + 1}", body.capacity),
    )
    conn.commit()
    conn.close()
    return {"ok": True, "state": build_state()}


@app.post("/{domain}/data/season/start")
def start_season(domain: str, body: SeasonStartIn):
    conn = get_conn()
    cur = conn.cursor()
    pond = cur.execute("SELECT * FROM ponds WHERE id = ?", (body.pondId,)).fetchone()
    if not pond:
        conn.close()
        raise HTTPException(status_code=404, detail="Không tìm thấy chuồng")

    cur.execute("UPDATE seasons SET is_active = 0 WHERE pond_id = ?", (body.pondId,))
    cur.execute("UPDATE ponds SET status = 'active' WHERE id = ?", (body.pondId,))

    sid = _uid("SS")
    code = "L26-" + pond["code"].replace("CH-", "")
    seed_cost = body.seedCost if body.seedCost > 0 else body.initialQty * 14000
    cur.execute(
        """
        INSERT INTO seasons (
            id, pond_id, code, breed, start_date, age_days, target_days, target_weight_kg,
            initial_qty, current_qty, dead_qty, avg_weight_kg, feed_consumed_kg,
            seed_cost, feed_cost, medicine_cost, other_cost, revenue, is_active
        ) VALUES (?, ?, ?, ?, ?, 1, ?, ?, ?, ?, 0, 0.045, 0, ?, 0, 0, 0, 0, 1)
        """,
        (
            sid,
            body.pondId,
            code,
            body.breed.strip(),
            body.startDate or date.today().isoformat(),
            body.targetDays,
            body.targetWeightKg,
            body.initialQty,
            body.initialQty,
            seed_cost,
        ),
    )
    cur.execute("UPDATE onboarding_steps SET completed = 1 WHERE step_key = 'herd'")
    conn.commit()
    conn.close()
    return {"ok": True, "state": build_state()}


@app.post("/{domain}/data/meals/store")
def store_meal(domain: str, body: MealIn):
    total_kg = (body.morningKg or 0) + (body.afternoonKg or 0)
    if total_kg <= 0:
        raise HTTPException(status_code=400, detail="Số lượng cám phải lớn hơn 0")

    conn = get_conn()
    cur = conn.cursor()
    pond = cur.execute("SELECT * FROM ponds WHERE id = ?", (body.pondId,)).fetchone()
    season = cur.execute("SELECT * FROM seasons WHERE pond_id = ? AND is_active = 1", (body.pondId,)).fetchone()
    product = cur.execute("SELECT * FROM products WHERE id = ?", (body.productId,)).fetchone()
    if not pond or not season or not product:
        conn.close()
        raise HTTPException(status_code=404, detail="Dữ liệu chuồng hoặc kho cám không hợp lệ")

    cost = round(total_kg * product["price"])
    d_str = body.date or date.today().isoformat()

    cur.execute(
        "INSERT INTO meal_logs (id, date, pond_id, season_code, product_id, product_name, morning_kg, afternoon_kg, total_kg, cost, note) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (_uid("ml"), d_str, body.pondId, season["code"], product["id"], product["name"], body.morningKg, body.afternoonKg, total_kg, cost, body.note),
    )
    cur.execute(
        "UPDATE seasons SET feed_consumed_kg = feed_consumed_kg + ?, feed_cost = feed_cost + ? WHERE id = ?",
        (total_kg, cost, season["id"]),
    )
    new_stock = max(0, round(product["stock"] - total_kg, 1))
    cur.execute("UPDATE products SET stock = ? WHERE id = ?", (new_stock, product["id"]))
    cur.execute(
        "INSERT INTO stock_movements (id, date, type, product_id, product_name, qty, unit, ref, cost) VALUES (?, ?, 'out', ?, ?, ?, ?, ?, ?)",
        (_uid("sm"), d_str, product["id"], product["name"], total_kg, product["unit"], f"Ghi cám {pond['name']}", cost),
    )
    cur.execute("UPDATE onboarding_steps SET completed = 1 WHERE step_key = 'daily'")
    conn.commit()
    conn.close()
    return {"ok": True, "state": build_state()}


@app.post("/{domain}/data/todo/store")
def store_todo(domain: str, body: TodoIn):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO todo_logs (id, date, pond_id, task_type, method, title, assignee, done) VALUES (?, ?, ?, ?, ?, ?, ?, 0)",
        (_uid("td"), body.date or date.today().isoformat(), body.pondId, body.taskType, body.method, body.title.strip(), body.assignee.strip()),
    )
    conn.commit()
    conn.close()
    return {"ok": True, "state": build_state()}


@app.post("/{domain}/data/todo/toggle")
def toggle_todo(domain: str, body: TodoToggleIn):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("UPDATE todo_logs SET done = CASE WHEN done = 1 THEN 0 ELSE 1 END WHERE id = ?", (body.id,))
    conn.commit()
    conn.close()
    return {"ok": True, "state": build_state()}


@app.post("/{domain}/data/health/store")
def store_health(domain: str, body: HealthIn):
    conn = get_conn()
    cur = conn.cursor()
    season = cur.execute("SELECT * FROM seasons WHERE pond_id = ? AND is_active = 1", (body.pondId,)).fetchone()
    if not season:
        conn.close()
        raise HTTPException(status_code=404, detail="Chuồng hiện không có lứa đang nuôi")

    lost = max(0, body.lossQty)
    cur.execute(
        "INSERT INTO health_logs (id, date, pond_id, avg_weight_kg, loss_qty, dung_status, note) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (_uid("hl"), body.date or date.today().isoformat(), body.pondId, body.avgWeightKg, lost, body.dungStatus, body.note),
    )
    new_qty = max(0, season["current_qty"] - lost)
    cur.execute(
        "UPDATE seasons SET avg_weight_kg = ?, dead_qty = dead_qty + ?, current_qty = ? WHERE id = ?",
        (body.avgWeightKg, lost, new_qty, season["id"]),
    )
    conn.commit()
    conn.close()
    return {"ok": True, "state": build_state()}


@app.post("/{domain}/data/environment/store")
def store_environment(domain: str, body: EnvIn):
    status = "Cảnh báo" if (body.tempAir > 30 or body.tempAir < 20 or body.nh3 > 20) else ("Cảnh báo nhẹ" if body.tempAir > 28.5 else "Tốt")
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO env_logs (id, date, pond_id, temp_air, humidity, ph_water, nh3, status, note) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (_uid("ev"), body.date or date.today().isoformat(), body.pondId, body.tempAir, body.humidity, body.phWater, body.nh3, status, body.note),
    )
    conn.commit()
    conn.close()
    return {"ok": True, "state": build_state()}


@app.post("/{domain}/data/product/store")
def store_product(domain: str, body: ProductIn):
    conn = get_conn()
    cur = conn.cursor()
    cnt = cur.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    cur.execute(
        "INSERT INTO products (id, code, name, category_code, brand, unit, stock, min_stock, price) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (_uid("p"), body.code.strip() or f"SP-{cnt + 1}", body.name.strip(), body.categoryCode, body.brand, body.unit, body.stock, body.minStock, body.price),
    )
    conn.commit()
    conn.close()
    return {"ok": True, "state": build_state()}


@app.post("/{domain}/data/inventory/transaction")
def inventory_tx(domain: str, body: StockTxIn):
    conn = get_conn()
    cur = conn.cursor()
    prod = cur.execute("SELECT * FROM products WHERE id = ?", (body.productId,)).fetchone()
    if not prod or body.qty <= 0:
        conn.close()
        raise HTTPException(status_code=400, detail="Dữ liệu kho không hợp lệ")

    price = body.unitPrice if body.unitPrice > 0 else prod["price"]
    cost = round(body.qty * price)
    d_str = date.today().isoformat()

    if body.type == "in":
        new_stock = round(prod["stock"] + body.qty, 1)
        cur.execute("UPDATE products SET stock = ?, price = ? WHERE id = ?", (new_stock, price, prod["id"]))
    else:
        new_stock = max(0, round(prod["stock"] - body.qty, 1))
        cur.execute("UPDATE products SET stock = ? WHERE id = ?", (new_stock, prod["id"]))

    cur.execute(
        "INSERT INTO stock_movements (id, date, type, product_id, product_name, qty, unit, ref, cost) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (_uid("sm"), d_str, body.type, prod["id"], prod["name"], body.qty, prod["unit"], body.ref or ("Nhập kho" if body.type == "in" else "Xuất kho"), cost),
    )

    if body.type == "in" and body.createCashflow:
        cur.execute(
            "INSERT INTO cashflows (id, date, type, category, fund, target, season_code, amount, note) VALUES (?, ?, 'expense', ?, ?, ?, '', ?, ?)",
            (f"PC-{str(int(time.time()))[-5:]}", d_str, "Nhập hàng vào kho", "Tài khoản ngân hàng", body.ref or "Nhà cung cấp", cost, f"Nhập {body.qty} {prod['unit']} {prod['name']}"),
        )

    conn.commit()
    conn.close()
    return {"ok": True, "state": build_state()}


@app.post("/{domain}/data/order/store")
def store_order(domain: str, body: OrderIn):
    conn = get_conn()
    cur = conn.cursor()
    pond = cur.execute("SELECT * FROM ponds WHERE id = ?", (body.pondId,)).fetchone()
    season = cur.execute("SELECT * FROM seasons WHERE pond_id = ? AND is_active = 1", (body.pondId,)).fetchone()

    total_amount = round(body.totalKg * body.unitPrice)
    paid = min(total_amount, max(0, body.paidAmount))
    pay_status = "Thanh toán hoàn tất" if paid >= total_amount else ("Thanh toán còn thiếu" if paid > 0 else "Chưa thanh toán")
    d_str = body.date or date.today().isoformat()
    order_id = f"DH-{str(int(time.time() * 1000))[-6:]}"

    season_code = season["code"] if season else "Khác"
    product_name = f"{season['breed']} ({pond['name']})" if (season and pond) else "Vật nuôi thương phẩm"

    cur.execute(
        "INSERT INTO orders (id, date, customer, pond_id, season_code, product_name, qty, total_kg, unit_price, total_amount, paid_amount, status, payment_status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'DONE', ?)",
        (order_id, d_str, body.customer.strip() or "Khách lẻ", body.pondId, season_code, product_name, body.qty, body.totalKg, body.unitPrice, total_amount, paid, pay_status),
    )

    if season:
        rem = max(0, season["current_qty"] - body.qty)
        cur.execute("UPDATE seasons SET current_qty = ?, revenue = revenue + ? WHERE id = ?", (rem, total_amount, season["id"]))
        if body.closeSeason or rem == 0:
            cur.execute("UPDATE seasons SET is_active = 0 WHERE id = ?", (season["id"],))
            cur.execute("UPDATE ponds SET status = 'cleaning' WHERE id = ?", (body.pondId,))

    if paid > 0:
        cur.execute(
            "INSERT INTO cashflows (id, date, type, category, fund, target, season_code, amount, note) VALUES (?, ?, 'income', ?, ?, ?, ?, ?, ?)",
            (f"PT-{str(int(time.time()))[-5:]}", d_str, "Thu tiền bán / thu hoạch", "Tài khoản ngân hàng", body.customer.strip() or "Khách lẻ", season_code, paid, f"Thanh toán đơn {order_id}"),
        )

    conn.commit()
    conn.close()
    return {"ok": True, "order_id": order_id, "state": build_state()}


@app.post("/{domain}/data/cashflow/store")
def store_cashflow(domain: str, body: CashflowIn):
    if body.amount <= 0:
        raise HTTPException(status_code=400, detail="Số tiền phải lớn hơn 0")

    conn = get_conn()
    cur = conn.cursor()
    prefix = "PT" if body.type == "income" else "PC"
    cid = f"{prefix}-{str(int(time.time() * 1000))[-5:]}"
    cur.execute(
        "INSERT INTO cashflows (id, date, type, category, fund, target, season_code, amount, note) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (cid, body.date or date.today().isoformat(), body.type, body.category, body.fund, body.target.strip() or "Khác", body.seasonCode, body.amount, body.note),
    )

    if body.type == "expense" and body.seasonCode:
        col = "medicine_cost" if ("thuốc" in body.category.lower() or "vắc" in body.category.lower()) else "other_cost"
        cur.execute(f"UPDATE seasons SET {col} = {col} + ? WHERE code = ? AND is_active = 1", (body.amount, body.seasonCode))
        cur.execute("UPDATE onboarding_steps SET completed = 1 WHERE step_key = 'cashflow'")

    conn.commit()
    conn.close()
    return {"ok": True, "state": build_state()}


@app.post("/{domain}/data/app/toggle")
def toggle_addon(domain: str, body: ToggleAddonIn):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("UPDATE addons SET enabled = CASE WHEN enabled = 1 THEN 0 ELSE 1 END WHERE id = ? AND core = 0", (body.id,))
    conn.commit()
    conn.close()
    return {"ok": True, "state": build_state()}


@app.post("/{domain}/data/farm/update")
def update_farm(domain: str, body: FarmUpdateIn):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("UPDATE farm_settings SET name = ?, owner = ?, phone = ? WHERE id = 1", (body.name, body.owner, body.phone))
    conn.commit()
    conn.close()
    return {"ok": True, "state": build_state()}


@app.post("/{domain}/data/farm/change-theme")
def change_theme(domain: str, body: ThemeIn):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("UPDATE farm_settings SET theme = ? WHERE id = 1", (body.theme,))
    conn.commit()
    conn.close()
    return {"ok": True, "theme": body.theme}


@app.post("/{domain}/data/step/dismiss")
def dismiss_onboarding(domain: str):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("UPDATE farm_settings SET show_onboarding = 0 WHERE id = 1")
    conn.commit()
    conn.close()
    return {"ok": True}


@app.post("/{domain}/data/notifications/read-all")
def read_all_notifications(domain: str):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("UPDATE notifications SET read = 1")
    conn.commit()
    conn.close()
    return {"ok": True, "state": build_state()}


@app.post("/{domain}/data/ai/chat")
def ai_chat(domain: str, body: AiChatIn):
    st = build_state()
    q = body.message.lower()
    active = [p for p in st["ponds"] if p["status"] == "active" and p["season"]]

    metrics = []
    for p in active:
        s = p["season"]
        biomass = s["currentQty"] * s["avgWeightKg"]
        fcr = round(s["feedConsumedKg"] / biomass, 2) if biomass > 0 else 0
        total_cost = s["seedCost"] + s["feedCost"] + s["medicineCost"] + s["otherCost"]
        est_price = 78000 if "Ri" in s["breed"] else (49000 if "Vịt" in s["breed"] else 54000)
        est_rev = round(biomass * est_price) + s["revenue"]
        metrics.append({"pond": p["name"], "code": s["code"], "breed": s["breed"], "fcr": fcr, "feed": s["feedConsumedKg"], "biomass": round(biomass), "cost": total_cost, "profit": est_rev - total_cost})

    def fmt_tr(v):
        return f"{v / 1_000_000:.1f} tr"

    if "fcr" in q:
        metrics.sort(key=lambda x: x["fcr"], reverse=True)
        lines = [f"{i+1}. {m['pond']} ({m['breed']}): FCR = {m['fcr']} · Cám {m['feed']:,.0f} kg · Sinh khối {m['biomass']:,.0f} kg" for i, m in enumerate(metrics)]
        reply = "Xếp hạng FCR các lứa đang nuôi (truy vấn trực tiếp từ Python SQLite):\n" + "\n".join(lines)
    elif "hạch toán" in q or "lãi" in q or "chi phí" in q:
        lines = [f"• {m['pond']} ({m['code']}): Chi phí {fmt_tr(m['cost'])} | Lãi dự kiến {fmt_tr(m['profit'])}" for m in metrics]
        total_p = sum(m["profit"] for m in metrics)
        reply = "Hạch toán nhanh các lứa đang nuôi:\n" + "\n".join(lines) + f"\n\nTổng lãi dự kiến toàn trại: {fmt_tr(total_p)}"
    elif "kho" in q or "cám" in q or "hết" in q:
        low = [p for p in st["products"] if p["minStock"] > 0 and p["stock"] <= p["minStock"]]
        if not low:
            reply = "Tất cả vật tư trong kho đều trên mức tối thiểu."
        else:
            lines = [f"• {p['name']}: còn {p['stock']:,.0f} / định mức {p['minStock']:,.0f} {p['unit']}" for p in low]
            reply = f"Cảnh báo {len(low)} mặt hàng sắp hết trong kho:\n" + "\n".join(lines)
    else:
        total_qty = sum(p["season"]["currentQty"] for p in active)
        pending = sum(1 for t in st["todoLogs"] if not t["done"])
        low_cnt = sum(1 for p in st["products"] if p["minStock"] > 0 and p["stock"] <= p["minStock"])
        reply = (
            f"Tổng quan trang trại (Python Backend):\n"
            f"• Chuồng đang nuôi: {len(active)}/{len(st['ponds'])} ({total_qty:,} con)\n"
            f"• Công việc chưa hoàn thành: {pending} việc\n"
            f"• Mặt hàng dưới định mức kho: {low_cnt} mặt hàng"
        )

    return {"reply": reply}


@app.post("/{domain}/data/demo/reset")
def reset_demo(domain: str):
    init_db(force_reset=True)
    return {"ok": True, "state": build_state()}
