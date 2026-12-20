from config import get_db

# Room types grouped by painted surfaces
WALLS_AND_CEILING = ("bedroom", "reception")
CEILING_ONLY = ("bathroom", "kitchen")

# Number of coats per work type (putty, sealer, paint)
PLANS = {
    "renovation": {"putty": 1, "sealer": 1, "paint": 2},
    "plastering": {"putty": 4, "sealer": 2, "paint": 2},
}


def load_prices(tier):
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute("SELECT * FROM tier_prices WHERE tier = %s", (tier,))
    row = cur.fetchone()
    cur.execute("SELECT k, v FROM settings")
    settings = {r["k"]: float(r["v"]) for r in cur.fetchall()}
    cur.close()
    db.close()
    if not row:
        raise ValueError("فئة الدهان غير صحيحة")
    return row, settings


def room_area(room, settings):
    """Calculate the paintable area of a single room based on its type."""
    rtype = room["type"]
    length = float(room["length"])
    width = float(room["width"])
    if length <= 0 or width <= 0:
        raise ValueError("أبعاد الغرفة لازم تكون أكبر من صفر")

    ceiling = length * width

    if rtype in CEILING_ONLY:
        return ceiling

    if rtype in WALLS_AND_CEILING:
        height = float(room["height"])
        if height <= 0:
            raise ValueError("ارتفاع الغرفة لازم يكون أكبر من صفر")
        doors = int(room.get("doors", 0))
        windows = int(room.get("windows", 0))
        if doors < 0 or windows < 0:
            raise ValueError("عدد الأبواب والشبابيك لا يمكن أن يكون سالباً")
        walls = 2 * (length + width) * height
        openings = doors * settings["door_area"] + windows * settings["window_area"]
        walls_net = walls - openings
        if walls_net <= 0:
            raise ValueError("مساحة الأبواب والشبابيك أكبر من مساحة الحيطان")
        return walls_net + ceiling

    raise ValueError("نوع الغرفة غير صحيح")


def calculate_cost(rooms, work_type, tier):
    """Calculate material quantities, costs, and labor for a list of rooms."""
    if not rooms:
        raise ValueError("اختار غرفة واحدة على الأقل")
    if work_type not in PLANS:
        raise ValueError("نوع الشغل غير صحيح")

    prices, s = load_prices(tier)
    plan = PLANS[work_type]

    room_results = []
    total_area = 0.0
    for r in rooms:
        a = room_area(r, s)
        total_area += a
        room_results.append({**r, "area": round(a, 2)})

    # ---- Quantities ----
    putty_units = total_area / s["putty_coverage"] * plan["putty"]
    sealer_units = total_area / s["sealer_coverage"] * plan["sealer"]
    paint_units = total_area / s["paint_coverage"] * plan["paint"]

    # ---- Materials ----
    putty_cost = putty_units * float(prices["putty_price"])
    sealer_cost = sealer_units * s["sealer_price"]
    paint_cost = paint_units * float(prices["paint_price"])
    extras = s["sanding_cost"] + s["tape_cost"]
    material_cost = putty_cost + sealer_cost + paint_cost + extras

    # ---- Labor ----
    labor_rate = s["labor_renovation"] if work_type == "renovation" else s["labor_plastering"]
    labor_cost = total_area * labor_rate

    total = material_cost + labor_cost

    return {
        "rooms": room_results,
        "total_area": round(total_area, 2),
        "putty_units": round(putty_units, 2),
        "sealer_units": round(sealer_units, 2),
        "paint_units": round(paint_units, 2),
        "putty_cost": round(putty_cost, 2),
        "sealer_cost": round(sealer_cost, 2),
        "paint_cost": round(paint_cost, 2),
        "extras_cost": round(extras, 2),
        "material_cost": round(material_cost, 2),
        "labor_cost": round(labor_cost, 2),
        "total_cost": round(total, 2),
    }


# Quick CLI test: python calculator.py
if __name__ == "__main__":
    rooms = [
        {"type": "bedroom", "length": 4, "width": 4, "height": 3, "doors": 1, "windows": 1},
        {"type": "reception", "length": 6, "width": 4, "height": 3, "doors": 1, "windows": 2},
        {"type": "bathroom", "length": 2, "width": 2},
        {"type": "kitchen", "length": 3, "width": 3},
    ]
    result = calculate_cost(rooms, "renovation", "economic")
    for key, value in result.items():
        if key != "rooms":
            print(key, "=", value)
