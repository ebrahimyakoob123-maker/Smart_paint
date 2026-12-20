import smtplib
import threading
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from config import (SMTP_SERVER, SMTP_PORT, SMTP_USER,
                    SMTP_PASSWORD, ADMIN_EMAIL)
from constants import WORK_TYPES, TIERS, ROOM_TYPES


def _send(subject, body):
    if not SMTP_USER or not SMTP_PASSWORD:
        print("Email skipped: SMTP credentials are not configured.")
        return

    try:
        msg = MIMEMultipart()
        msg["From"] = SMTP_USER
        msg["To"] = ADMIN_EMAIL
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain", "utf-8"))

        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=15) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.send_message(msg)
        print("Email sent to admin")
    except Exception as e:
        # Request is already saved in the database even if email delivery fails
        print("Email failed:", e)


def send_request_email(request_id, name, phone, work_type, tier, result):
    """Send request details to the admin in a background thread."""
    lines = []
    for r in result["rooms"]:
        label = ROOM_TYPES.get(r["type"], r["type"])
        lines.append(f"- {label}: {r['length']:g} × {r['width']:g}"
                     + (f" × {r['height']:g}" if r["type"] in ("bedroom", "reception") else "")
                     + f"  ({r['area']} م2)")
    rooms_text = "\n".join(lines)

    subject = f"طلب تسعير جديد رقم {request_id} - {name}"
    body = f"""طلب تسعير جديد

رقم الطلب: {request_id}
الاسم: {name}
رقم الهاتف: {phone}

نوع الشغل: {WORK_TYPES.get(work_type, work_type)}
فئة الخامات: {TIERS.get(tier, tier)}

--- الغرف ---
{rooms_text}

--- التقدير ---
إجمالي المساحة: {result['total_area']} م2
المعجون: {result['putty_cost']} جنيه
السيلر: {result['sealer_cost']} جنيه
الدهان: {result['paint_cost']} جنيه
سنفرة وتيب: {result['extras_cost']} جنيه
إجمالي الخامات: {result['material_cost']} جنيه
العمالة: {result['labor_cost']} جنيه
الإجمالي: {result['total_cost']} جنيه

برجاء التواصل مع العميل لتأكيد الموعد.
"""
    threading.Thread(target=_send, args=(subject, body), daemon=True).start()
