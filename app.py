import json
import math
import os
import secrets
from functools import wraps
from flask import (Flask, render_template, request, jsonify, send_file,
                   abort, session, redirect, url_for, flash)
from werkzeug.security import check_password_hash
from config import SECRET_KEY, get_db
from calculator import calculate_cost
from pdf_generator import generate_quote_pdf
from email_sender import send_request_email

app = Flask(__name__)
app.secret_key = SECRET_KEY


# ---------- Helper Functions ----------
def query_all(sql, params=()):
    """Execute a SELECT query and return all rows."""
    db = get_db()
    cur = db.cursor(dictionary=True)
    cur.execute(sql, params)
    rows = cur.fetchall()
    cur.close()
    db.close()
    return rows


def execute(sql, params=()):
    """Execute an INSERT, UPDATE, or DELETE statement."""
    db = get_db()
    cur = db.cursor()
    cur.execute(sql, params)
    db.commit()
    cur.close()
    db.close()


def parse_estimate(data):
    """Parse estimate JSON payload into (rooms, work_type, tier); raises ValueError on invalid input."""
    if not isinstance(data, dict):
        raise ValueError("بيانات غير صحيحة")

    rooms_in = data.get("rooms")
    if not isinstance(rooms_in, list) or not rooms_in:
        raise ValueError("اختار غرفة واحدة على الأقل")
    if len(rooms_in) > 30:
        raise ValueError("عدد الغرف كبير جداً")

    rooms = []
    try:
        for r in rooms_in:
            rooms.append(dict(
                type=r.get("type", ""),
                length=float(r.get("length", 0) or 0),
                width=float(r.get("width", 0) or 0),
                height=float(r.get("height", 0) or 0),
                doors=int(r.get("doors", 0) or 0),
                windows=int(r.get("windows", 0) or 0),
            ))
    except (TypeError, ValueError, AttributeError):
        raise ValueError("برجاء إدخال أرقام صحيحة في كل الحقول")

    for r in rooms:
        for k in ("length", "width", "height"):
            if not math.isfinite(r[k]) or r[k] > 1000:
                raise ValueError("برجاء إدخال أرقام صحيحة في كل الحقول")

    return rooms, data.get("work_type", ""), data.get("paint_type", "")


# ================== Public Pages ==================
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/catalog")
def catalog():
    category = request.args.get("category", "all")
    if category in ("warm", "cool", "neutral"):
        colors = query_all(
            "SELECT * FROM colors WHERE category = %s ORDER BY ral_code", (category,))
    else:
        category = "all"
        colors = query_all("SELECT * FROM colors ORDER BY category, ral_code")
    return render_template("catalog.html", colors=colors, active=category)


@app.route("/estimate")
def estimate():
    tiers = query_all("SELECT * FROM tier_prices")
    settings = {r["k"]: float(r["v"]) for r in query_all("SELECT * FROM settings")}
    return render_template("estimate.html", tiers=tiers, settings=settings)


# ================== API Endpoints ==================
@app.route("/api/rooms/<category>")
def api_rooms(category):
    """Return a sample room image for the given color category."""
    if category not in ("warm", "cool", "neutral"):
        return jsonify({"error": "فئة غير صحيحة"}), 400
    rows = query_all(
        "SELECT image_path FROM room_images WHERE category = %s ORDER BY id LIMIT 1",
        (category,))
    return jsonify([r["image_path"] for r in rows])


@app.route("/api/calculate", methods=["POST"])
def api_calculate():
    """Calculate an estimate without saving it to the database."""
    try:
        rooms, work_type, tier = parse_estimate(request.get_json(silent=True))
        return jsonify(calculate_cost(rooms, work_type, tier))
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@app.route("/api/submit", methods=["POST"])
def api_submit():
    """Calculate and save a request with its rooms, then return the PDF link."""
    data = request.get_json(silent=True) or {}
    name = str(data.get("customer_name", "")).strip()
    phone = str(data.get("phone", "")).strip()
    if not name or not phone:
        return jsonify({"error": "الاسم ورقم الهاتف مطلوبين"}), 400
    if len(name) > 100:
        return jsonify({"error": "الاسم طويل جداً"}), 400

    clean_phone = phone.replace(" ", "").replace("-", "")
    if clean_phone.startswith("+20"):
        clean_phone = "0" + clean_phone[3:]
    elif clean_phone.startswith("0020"):
        clean_phone = "0" + clean_phone[4:]

    if not (clean_phone.isdigit() and len(clean_phone) == 11 and clean_phone.startswith("01")):
        return jsonify({"error": "برجاء إدخال رقم موبايل مصري صحيح مكون من 11 رقم يبدأ بـ 01"}), 400
    phone = clean_phone

    try:
        rooms, work_type, tier = parse_estimate(data)
        result = calculate_cost(rooms, work_type, tier)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    db = get_db()
    cur = db.cursor()
    token = secrets.token_urlsafe(16)
    # Legacy single-room columns are zeroed out since room details are stored in request_rooms
    cur.execute(
        """INSERT INTO requests
           (customer_name, phone, length_m, width_m, height_m, doors, windows,
            work_type, paint_type, coats, net_area, liters_needed,
            material_cost, labor_cost, total_cost, total_area, rooms_json,
            result_json, pdf_token)
           VALUES (%s,%s,0,0,0,0,0,%s,%s,0,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
        (name, phone, work_type, tier,
         result["total_area"], result["paint_units"],
         result["material_cost"], result["labor_cost"], result["total_cost"],
         result["total_area"], json.dumps(result["rooms"], ensure_ascii=False),
         json.dumps(result, ensure_ascii=False), token),
    )
    request_id = cur.lastrowid

    for r in result["rooms"]:
        cur.execute(
            """INSERT INTO request_rooms
               (request_id, room_type, length_m, width_m, height_m, doors, windows, area)
               VALUES (%s,%s,%s,%s,%s,%s,%s,%s)""",
            (request_id, r["type"], r["length"], r["width"], r["height"],
             r["doors"], r["windows"], r["area"]),
        )
    db.commit()
    cur.close()
    db.close()

    send_request_email(request_id, name, phone, work_type, tier, result)

    return jsonify({
        "request_id": request_id,
        "result": result,
        "pdf_url": f"/quote/{request_id}/pdf?t={token}",
    })


@app.route("/quote/<int:request_id>/pdf")
def quote_pdf(request_id):
    rows = query_all("SELECT * FROM requests WHERE id = %s", (request_id,))
    if not rows:
        abort(404)
    req = rows[0]
    stored = req.get("pdf_token") or ""
    token = request.args.get("t", "")
    ok_token = bool(stored) and secrets.compare_digest(stored.encode(), token.encode())
    if not (session.get("admin_id") or ok_token):
        abort(404)
    pdf = generate_quote_pdf(req)
    return send_file(pdf, mimetype="application/pdf",
                     as_attachment=True,
                     download_name=f"quote_{request_id}.pdf")


# ================== Admin Panel ==================
def admin_required(f):
    """Require an authenticated admin session to access the route."""
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not session.get("admin_id"):
            return redirect(url_for("admin_login"))
        return f(*args, **kwargs)
    return wrapper


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        rows = query_all("SELECT * FROM admins WHERE username = %s", (username,))
        if rows and check_password_hash(rows[0]["password_hash"], password):
            session.clear()
            session["admin_id"] = rows[0]["id"]
            return redirect(url_for("admin_dashboard"))
        flash("اسم المستخدم أو الباسورد غلط", "error")
    return render_template("admin/login.html")


@app.route("/admin/logout")
def admin_logout():
    session.clear()
    return redirect(url_for("admin_login"))


@app.route("/admin")
@admin_required
def admin_dashboard():
    stats = query_all(
        "SELECT COUNT(*) AS total, COALESCE(SUM(total_cost),0) AS revenue FROM requests")[0]
    latest = query_all("SELECT * FROM requests ORDER BY created_at DESC LIMIT 5")
    colors_count = query_all("SELECT COUNT(*) AS c FROM colors")[0]["c"]
    return render_template("admin/dashboard.html", stats=stats,
                           latest=latest, colors_count=colors_count)


@app.route("/admin/requests")
@admin_required
def admin_requests():
    rows = query_all("SELECT * FROM requests ORDER BY created_at DESC")
    rooms = query_all("SELECT * FROM request_rooms ORDER BY id")
    by_req = {}
    for r in rooms:
        by_req.setdefault(r["request_id"], []).append(r)
    for row in rows:
        row["rooms"] = by_req.get(row["id"], [])
    return render_template("admin/requests.html", requests=rows)


@app.route("/admin/requests/<int:request_id>/delete", methods=["POST"])
@admin_required
def admin_delete_request(request_id):
    execute("DELETE FROM requests WHERE id = %s", (request_id,))
    flash("تم حذف الطلب", "success")
    return redirect(url_for("admin_requests"))


@app.route("/admin/prices", methods=["GET", "POST"])
@admin_required
def admin_prices():
    if request.method == "POST":
        try:
            for t in ("economic", "standard", "luxury"):
                paint = float(request.form[f"paint_{t}"])
                putty = float(request.form[f"putty_{t}"])
                if paint <= 0 or putty <= 0:
                    raise ValueError
                execute("""UPDATE tier_prices SET paint_price=%s, putty_price=%s
                           WHERE tier=%s""", (paint, putty, t))
            for k in ("paint_coverage", "putty_coverage", "sealer_coverage",
                      "sealer_price", "sanding_cost", "tape_cost",
                      "labor_renovation", "labor_plastering",
                      "door_area", "window_area"):
                v = float(request.form[k])
                if v <= 0:
                    raise ValueError
                execute("UPDATE settings SET v=%s WHERE k=%s", (v, k))
            flash("تم تحديث الأسعار", "success")
        except (ValueError, KeyError):
            flash("برجاء إدخال أرقام صحيحة أكبر من صفر", "error")
        return redirect(url_for("admin_prices"))

    tiers = {r["tier"]: r for r in query_all("SELECT * FROM tier_prices")}
    settings = {r["k"]: r["v"] for r in query_all("SELECT * FROM settings")}
    return render_template("admin/prices.html", tiers=tiers, s=settings)


def valid_color_form(form):
    """Validate color form input and return (ral_code, name, hex_code, category) or None."""
    ral = form.get("ral_code", "").strip()
    name = form.get("name", "").strip()
    hex_code = form.get("hex_code", "").strip()
    category = form.get("category", "")
    ok = (ral and name and category in ("warm", "cool", "neutral")
          and len(hex_code) == 7 and hex_code.startswith("#")
          and all(c in "0123456789abcdefABCDEF" for c in hex_code[1:]))
    return (ral, name, hex_code.upper(), category) if ok else None


@app.route("/admin/colors")
@admin_required
def admin_colors():
    rows = query_all("SELECT * FROM colors ORDER BY category, ral_code")
    return render_template("admin/colors.html", colors=rows)


@app.route("/admin/colors/add", methods=["POST"])
@admin_required
def admin_add_color():
    data = valid_color_form(request.form)
    if not data:
        flash("بيانات اللون غير صحيحة (الـ HEX لازم يكون زي #FFFFFF)", "error")
    else:
        execute("""INSERT INTO colors (ral_code, name, hex_code, category)
                   VALUES (%s,%s,%s,%s)""", data)
        flash("تمت إضافة اللون", "success")
    return redirect(url_for("admin_colors"))


@app.route("/admin/colors/<int:color_id>/edit", methods=["POST"])
@admin_required
def admin_edit_color(color_id):
    data = valid_color_form(request.form)
    if not data:
        flash("بيانات اللون غير صحيحة", "error")
    else:
        execute("""UPDATE colors SET ral_code=%s, name=%s, hex_code=%s, category=%s
                   WHERE id=%s""", data + (color_id,))
        flash("تم تعديل اللون", "success")
    return redirect(url_for("admin_colors"))


@app.route("/admin/colors/<int:color_id>/delete", methods=["POST"])
@admin_required
def admin_delete_color(color_id):
    execute("DELETE FROM colors WHERE id = %s", (color_id,))
    flash("تم حذف اللون", "success")
    return redirect(url_for("admin_colors"))


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
