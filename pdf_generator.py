import os
import json
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from arabic_reshaper import ArabicReshaper
from bidi.algorithm import get_display
from config import OWNER_NAME, OWNER_PHONE, OWNER_EMAIL, get_db
from calculator import calculate_cost
from constants import WORK_TYPES, TIERS, ROOM_TYPES

# ---------- Arabic Font Setup ----------
FONT_PATH = os.path.join(os.path.dirname(__file__), "fonts", "Cairo.ttf")
pdfmetrics.registerFont(TTFont("Cairo", FONT_PATH))

reshaper = ArabicReshaper(configuration={"use_unshaped_instead_of_isolated": True})


def ar(text):
    """Reshape and reorder Arabic text for proper RTL rendering."""
    return get_display(reshaper.reshape(str(text)))


def fmt(n):
    return f"{float(n):,.2f}"


def generate_quote_pdf(req):
    """Generate a PDF quotation for a request row and return it as a BytesIO buffer."""
    # Use snapshot saved at request time so later price updates do not alter past quotes
    calc = json.loads(req["result_json"]) if req.get("result_json") else None
    if calc is None:  # Recalculate for legacy requests
        db = get_db()
        cur = db.cursor(dictionary=True)
        cur.execute("SELECT * FROM request_rooms WHERE request_id = %s ORDER BY id", (req["id"],))
        room_rows = cur.fetchall()
        cur.close()
        db.close()
        rooms = [dict(type=r["room_type"], length=float(r["length_m"]),
                      width=float(r["width_m"]), height=float(r["height_m"]),
                      doors=r["doors"], windows=r["windows"]) for r in room_rows]
        calc = calculate_cost(rooms, req["work_type"], req["paint_type"])

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4,
                            rightMargin=2*cm, leftMargin=2*cm,
                            topMargin=2*cm, bottomMargin=2*cm)

    title = ParagraphStyle("title", fontName="Cairo", fontSize=20,
                           alignment=TA_CENTER, spaceAfter=6)
    sub = ParagraphStyle("sub", fontName="Cairo", fontSize=11,
                         alignment=TA_CENTER, textColor=colors.grey)
    heading = ParagraphStyle("heading", fontName="Cairo", fontSize=14,
                             alignment=TA_RIGHT, spaceBefore=14, spaceAfter=6)

    def make_table(rows, col_widths, header=False):
        t = Table([[ar(c) for c in row] for row in rows], colWidths=col_widths)
        style = [
            ("FONTNAME", (0, 0), (-1, -1), "Cairo"),
            ("FONTSIZE", (0, 0), (-1, -1), 11),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]
        if header:
            style.append(("BACKGROUND", (0, 0), (-1, 0), colors.whitesmoke))
        else:
            style.append(("BACKGROUND", (0, 0), (0, -1), colors.whitesmoke))
        t.setStyle(TableStyle(style))
        return t

    story = []
    story.append(Paragraph(ar("عرض سعر دهانات"), title))
    story.append(Spacer(1, 15))
    story.append(Paragraph(
        ar(f"رقم الطلب: {req['id']}   |   التاريخ: {req['created_at']:%Y-%m-%d}"), sub))
    story.append(Spacer(1, 10))

    # ---- Customer Details ----
    story.append(Paragraph(ar("بيانات العميل"), heading))
    story.append(make_table([
        [req["customer_name"], "الاسم"],
        [req["phone"], "رقم الهاتف"],
    ], [8*cm, 6*cm]))

    # ---- Work Details ----
    story.append(Paragraph(ar("تفاصيل الشغل"), heading))
    story.append(make_table([
        [WORK_TYPES.get(req["work_type"], req["work_type"]), "نوع الشغل"],
        [TIERS.get(req["paint_type"], req["paint_type"]), "فئة الخامات"],
        [f"{fmt(calc['total_area'])} م2", "إجمالي المساحة"],
    ], [8*cm, 6*cm]))

    # ---- Rooms Table ----
    story.append(Paragraph(ar("تفاصيل الغرف"), heading))
    rows = [["المساحة (م2)", "أبواب/شبابيك", "الأبعاد", "النوع"]]
    for r in calc["rooms"]:
        if r["type"] in ("bedroom", "reception"):
            dims = f"{r['length']:g} × {r['width']:g} × {r['height']:g}"
            openings = f"{r['doors']} / {r['windows']}"
        else:
            dims = f"{r['length']:g} × {r['width']:g}"
            openings = "-"
        rows.append([fmt(r["area"]), openings, dims, ROOM_TYPES.get(r["type"], r["type"])])
    story.append(make_table(rows, [3.5*cm, 3.5*cm, 5*cm, 4*cm], header=True))

    # ---- Cost Breakdown ----
    story.append(Paragraph(ar("تفاصيل التكلفة"), heading))
    cost = make_table([
        [f"{fmt(calc['putty_cost'])} جنيه", "المعجون"],
        [f"{fmt(calc['sealer_cost'])} جنيه", "السيلر"],
        [f"{fmt(calc['paint_cost'])} جنيه", "الدهان"],
        [f"{fmt(calc['extras_cost'])} جنيه", "سنفرة وتيب"],
        [f"{fmt(calc['material_cost'])} جنيه", "إجمالي الخامات"],
        [f"{fmt(calc['labor_cost'])} جنيه", "العمالة"],
        [f"{fmt(calc['total_cost'])} جنيه", "الإجمالي"],
    ], [6*cm, 8*cm])
    cost.setStyle(TableStyle([("BACKGROUND", (0, 6), (-1, 6), colors.lightgrey)]))
    story.append(cost)

    # ---- Contact Information ----
    story.append(Paragraph(ar("للتواصل والتأكيد"), heading))
    story.append(make_table([
        [OWNER_NAME, "الاسم"],
        [OWNER_PHONE, "الهاتف"],
        [OWNER_EMAIL, "الإيميل"],
    ], [8*cm, 6*cm]))

    story.append(Spacer(1, 10))
    story.append(Paragraph(ar("هذا العرض تقديري وقابل للتعديل بعد المعاينة."), sub))

    doc.build(story)
    buffer.seek(0)
    return buffer
