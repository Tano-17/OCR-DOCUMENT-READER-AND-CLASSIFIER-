"""
Generates 4 synthetic test documents as PNG images using only Pillow.
Run:  python generate_samples.py
"""

import sys, os
# Force UTF-8 output on Windows to avoid cp1252 codec errors
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).parent / "sample_docs"
OUT.mkdir(exist_ok=True)


def get_font(size=14, bold=False):
    """Try to load a system font, fall back to default."""
    candidates = []
    if sys.platform == "win32":
        base = "C:/Windows/Fonts/"
        candidates = [
            base + ("arialbd.ttf" if bold else "arial.ttf"),
            base + "calibri.ttf",
            base + "segoeui.ttf",
        ]
    else:
        candidates = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]

    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue

    return ImageFont.load_default()


def new_doc(w=900, h=1200, bg="#ffffff"):
    img = Image.new("RGB", (w, h), bg)
    draw = ImageDraw.Draw(img)
    return img, draw


def line(draw, y, x1=60, x2=840, color="#e2e8f0"):
    draw.line([(x1, y), (x2, y)], fill=color, width=1)


# ── 1. INVOICE ────────────────────────────────────────────────────────────────

def make_invoice():
    img, d = new_doc(bg="#fafafa")

    # Header bar
    d.rectangle([0, 0, 900, 120], fill="#1e3a5f")
    d.text((60, 30), "ACME CORPORATION", font=get_font(28, bold=True), fill="#ffffff")
    d.text((60, 70), "123 Business Ave, New York, NY 10001  |  info@acmecorp.com", font=get_font(12), fill="#93c5fd")

    # Invoice title
    d.text((60, 145), "INVOICE", font=get_font(36, bold=True), fill="#1e3a5f")
    d.text((620, 145), "Invoice #: INV-2024-0087", font=get_font(13), fill="#475569")
    d.text((620, 168), "Date:       May 20, 2024",   font=get_font(13), fill="#475569")
    d.text((620, 191), "Due Date:   June 19, 2024",  font=get_font(13), fill="#ef4444")

    line(d, 225)

    # Bill to
    d.text((60, 240), "BILL TO", font=get_font(11, bold=True), fill="#94a3b8")
    d.text((60, 262), "Johnson & Partners LLC",    font=get_font(14, bold=True), fill="#1e293b")
    d.text((60, 284), "456 Client Street",          font=get_font(13), fill="#475569")
    d.text((60, 304), "Chicago, IL 60601",           font=get_font(13), fill="#475569")
    d.text((60, 324), "accounts@jandp.com",          font=get_font(13), fill="#475569")

    line(d, 360)

    # Table header
    d.rectangle([60, 370, 840, 398], fill="#1e3a5f")
    for x, label in [(70, "DESCRIPTION"), (500, "QTY"), (580, "UNIT PRICE"), (720, "AMOUNT")]:
        d.text((x, 375), label, font=get_font(11, bold=True), fill="#ffffff")

    # Line items
    items = [
        ("Web Application Development", "1",  "$8,500.00", "$8,500.00"),
        ("UI/UX Design Package",         "1",  "$2,200.00", "$2,200.00"),
        ("Server Setup & Configuration", "3",  "$450.00",   "$1,350.00"),
        ("Monthly Maintenance (May)",    "1",  "$600.00",   "$600.00"),
        ("SSL Certificate (1 year)",     "2",  "$75.00",    "$150.00"),
    ]
    y = 410
    for i, (desc, qty, unit, amt) in enumerate(items):
        bg_color = "#f8fafc" if i % 2 == 0 else "#ffffff"
        d.rectangle([60, y, 840, y + 28], fill=bg_color)
        d.text((70,  y + 7), desc, font=get_font(12), fill="#334155")
        d.text((500, y + 7), qty,  font=get_font(12), fill="#334155")
        d.text((580, y + 7), unit, font=get_font(12), fill="#334155")
        d.text((720, y + 7), amt,  font=get_font(12, bold=True), fill="#334155")
        y += 30

    line(d, y + 10)

    # Totals
    for label, value, bold in [
        ("Subtotal",  "$12,800.00", False),
        ("Tax (8%)",  "$1,024.00",  False),
        ("TOTAL DUE", "$13,824.00", True),
    ]:
        y += 20
        d.text((600, y), label, font=get_font(13, bold=bold), fill="#1e293b")
        d.text((720, y), value, font=get_font(13, bold=bold),
               fill="#1e3a5f" if bold else "#475569")

    # Footer
    d.rectangle([0, 1140, 900, 1200], fill="#f1f5f9")
    d.text((60, 1158), "Payment terms: Net 30 · Please include invoice number with payment",
           font=get_font(11), fill="#94a3b8")
    d.text((60, 1178), "Bank: First National Bank  |  Account: 0012-3456-789  |  Routing: 021000021",
           font=get_font(11), fill="#94a3b8")

    img.save(OUT / "invoice.png", dpi=(150, 150))
    print("[OK] invoice.png")


# ── 2. CONTRACT ────────────────────────────────────────────────────────────────

def make_contract():
    img, d = new_doc(bg="#ffffff")

    d.text((250, 40), "SERVICE AGREEMENT", font=get_font(30, bold=True), fill="#1e293b")
    line(d, 85, color="#1e293b")

    d.text((60, 100), 'This Service Agreement ("Agreement") is entered into as of June 1, 2024,',
           font=get_font(13), fill="#334155")
    d.text((60, 122), "between the following parties:", font=get_font(13), fill="#334155")

    d.text((60, 160), "PARTY A (Service Provider):", font=get_font(13, bold=True), fill="#1e293b")
    d.text((60, 182), "TechSolutions Inc., registered at 789 Innovation Drive, San Francisco, CA 94103",
           font=get_font(13), fill="#475569")

    d.text((60, 220), "PARTY B (Client):", font=get_font(13, bold=True), fill="#1e293b")
    d.text((60, 242), "Global Retail Group Ltd., registered at 22 Commerce Blvd, Austin, TX 73301",
           font=get_font(13), fill="#475569")

    line(d, 278)

    sections = [
        ("1. SCOPE OF SERVICES",
         "TechSolutions Inc. agrees to provide software development, consulting, and\n"
         "maintenance services as detailed in Schedule A attached hereto."),
        ("2. TERM",
         "This Agreement shall commence on June 1, 2024 and continue until May 31, 2025,\n"
         "unless terminated earlier in accordance with Section 8."),
        ("3. PAYMENT TERMS",
         "Client shall pay Service Provider a monthly retainer of $5,000 USD, due within\n"
         "15 days of invoice. Late payments incur 1.5% monthly interest."),
        ("4. CONFIDENTIALITY",
         "Both parties agree to maintain strict confidentiality of all proprietary\n"
         "information disclosed during the term of this Agreement."),
        ("5. INTELLECTUAL PROPERTY",
         "All deliverables created under this Agreement shall become the property of Client\n"
         "upon full payment. Service Provider retains rights to pre-existing materials."),
        ("6. GOVERNING LAW",
         "This Agreement shall be governed by and construed in accordance with the laws\n"
         "of the State of California, without regard to conflict of law provisions."),
        ("7. LIMITATION OF LIABILITY",
         "Neither party shall be liable for indirect, incidental, or consequential damages.\n"
         "Total liability is limited to fees paid in the preceding three months."),
    ]

    y = 295
    for title, body in sections:
        d.text((60, y), title, font=get_font(13, bold=True), fill="#1e3a5f")
        y += 22
        for line_text in body.split("\n"):
            d.text((60, y), line_text, font=get_font(12), fill="#475569")
            y += 20
        y += 10

    line(d, y + 10)
    y += 30
    d.text((60,  y), "IN WITNESS WHEREOF, the parties have executed this Agreement:", font=get_font(12), fill="#475569")
    y += 40
    d.text((60,  y), "TechSolutions Inc.",      font=get_font(13, bold=True), fill="#1e293b")
    d.text((500, y), "Global Retail Group Ltd.", font=get_font(13, bold=True), fill="#1e293b")
    y += 28
    d.text((60,  y), "Signature: _______________________", font=get_font(12), fill="#475569")
    d.text((500, y), "Signature: _______________________", font=get_font(12), fill="#475569")
    y += 24
    d.text((60,  y), "Name: Sarah Chen, CEO",            font=get_font(12), fill="#475569")
    d.text((500, y), "Name: Marcus Webb, COO",           font=get_font(12), fill="#475569")
    y += 24
    d.text((60,  y), "Date: ____________________________", font=get_font(12), fill="#475569")
    d.text((500, y), "Date: ____________________________", font=get_font(12), fill="#475569")

    img.save(OUT / "contract.png", dpi=(150, 150))
    print("[OK] contract.png")


# ── 3. RECEIPT ─────────────────────────────────────────────────────────────────

def make_receipt():
    img, d = new_doc(w=600, h=900, bg="#ffffff")

    # Store header
    d.rectangle([0, 0, 600, 130], fill="#0f172a")
    d.text((150, 18),  "THE DAILY GRIND",  font=get_font(26, bold=True), fill="#f59e0b")
    d.text((165, 58),  "Coffee & Bakery",   font=get_font(14),           fill="#94a3b8")
    d.text((110, 82),  "44 Maple Street, Boston, MA 02101", font=get_font(11), fill="#64748b")
    d.text((190, 102), "Tel: (617) 555-0198",               font=get_font(11), fill="#64748b")

    d.text((60,  150), "RECEIPT",      font=get_font(22, bold=True), fill="#0f172a")
    d.text((60,  182), "Date:    May 25, 2024    10:34 AM", font=get_font(12), fill="#475569")
    d.text((60,  202), "Order #: 00847",                    font=get_font(12), fill="#475569")
    d.text((60,  222), "Cashier: Emma T.",                  font=get_font(12), fill="#475569")

    line(d, 248, x1=60, x2=540, color="#334155")

    items = [
        ("Latte (Large)",          "$5.50"),
        ("Blueberry Muffin",       "$3.25"),
        ("Avocado Toast",          "$9.75"),
        ("Orange Juice (Fresh)",   "$4.50"),
        ("Chocolate Croissant",    "$4.00"),
        ("Espresso Shot (extra)",  "$1.00"),
    ]

    y = 265
    for name, price in items:
        d.text((60,  y), name,  font=get_font(13), fill="#1e293b")
        d.text((450, y), price, font=get_font(13), fill="#1e293b")
        y += 28

    line(d, y + 8, x1=60, x2=540, color="#334155")

    y += 25
    d.text((60,  y), "Subtotal",     font=get_font(13), fill="#475569")
    d.text((450, y), "$28.00",       font=get_font(13), fill="#475569")
    y += 26
    d.text((60,  y), "Tax (6.25%)", font=get_font(13), fill="#475569")
    d.text((450, y), "$1.75",        font=get_font(13), fill="#475569")
    y += 26
    d.text((60,  y), "Tip (15%)",   font=get_font(13), fill="#475569")
    d.text((450, y), "$4.20",        font=get_font(13), fill="#475569")

    line(d, y + 18, x1=60, x2=540, color="#0f172a")

    y += 30
    d.text((60,  y), "TOTAL",  font=get_font(18, bold=True), fill="#0f172a")
    d.text((420, y), "$33.95", font=get_font(18, bold=True), fill="#0f172a")

    y += 45
    d.text((60,  y), "Payment Method: VISA **** 4821", font=get_font(13), fill="#475569")
    y += 24
    d.text((60,  y), "Authorization:  #TDG-20240525-847", font=get_font(12), fill="#94a3b8")

    y += 45
    line(d, y, x1=60, x2=540, color="#e2e8f0")
    y += 18
    d.text((120, y), "Thank you for visiting The Daily Grind!", font=get_font(13), fill="#64748b")
    y += 22
    d.text((150, y), "See you tomorrow!",                     font=get_font(13), fill="#64748b")

    img.save(OUT / "receipt.png", dpi=(150, 150))
    print("[OK] receipt.png")


# ── 4. ID CARD ─────────────────────────────────────────────────────────────────

def make_id_card():
    img, d = new_doc(w=900, h=580, bg="#1a237e")

    # Card body
    d.rectangle([0, 0, 900, 580], fill="#0d47a1")
    # Decorative background circles
    d.ellipse([-80, -80, 320, 320], fill="#1565c0")
    d.ellipse([620, 300, 980, 660], fill="#1565c0")

    # Header bar
    d.rectangle([0, 0, 900, 90], fill="#0a1f6e")
    d.text((60,  18),  "UNITED STATES OF AMERICA",         font=get_font(18, bold=True), fill="#ffffff")
    d.text((60,  48),  "NATIONAL IDENTITY DOCUMENT",       font=get_font(14),            fill="#90caf9")
    d.text((680, 25),  "ID",                                font=get_font(32, bold=True), fill="#ffd700")

    # Photo placeholder
    d.rectangle([60, 115, 240, 315], fill="#1565c0", outline="#90caf9", width=2)
    d.text((90,  195), "PHOTO",  font=get_font(16, bold=True), fill="#90caf9")

    # Personal details
    d.text((270, 115), "SURNAME",            font=get_font(10), fill="#90caf9")
    d.text((270, 132), "RICHARDSON",         font=get_font(18, bold=True), fill="#ffffff")

    d.text((270, 168), "GIVEN NAMES",        font=get_font(10), fill="#90caf9")
    d.text((270, 185), "JAMES EDWARD",       font=get_font(18, bold=True), fill="#ffffff")

    d.text((270, 222), "DATE OF BIRTH",      font=get_font(10), fill="#90caf9")
    d.text((270, 239), "14 MAR 1989",        font=get_font(16), fill="#ffffff")

    d.text((270, 272), "NATIONALITY",        font=get_font(10), fill="#90caf9")
    d.text((270, 289), "AMERICAN",           font=get_font(16), fill="#ffffff")

    d.text((550, 115), "ID NUMBER",          font=get_font(10), fill="#90caf9")
    d.text((550, 132), "US-489-203-761",     font=get_font(18, bold=True), fill="#ffd700")

    d.text((550, 168), "DATE OF ISSUE",      font=get_font(10), fill="#90caf9")
    d.text((550, 185), "01 JAN 2022",        font=get_font(16), fill="#ffffff")

    d.text((550, 222), "DATE OF EXPIRY",     font=get_font(10), fill="#90caf9")
    d.text((550, 239), "01 JAN 2032",        font=get_font(16), fill="#ef5350")

    d.text((550, 272), "SEX",                font=get_font(10), fill="#90caf9")
    d.text((550, 289), "M",                  font=get_font(16), fill="#ffffff")

    # MRZ zone
    d.rectangle([0, 460, 900, 580], fill="#0a1f6e")
    d.text((60, 472), "MACHINE READABLE ZONE", font=get_font(9), fill="#64748b")
    d.text((60, 490), "IDUSARICHARDSON<<JAMES<EDWARD<<<<<<<<<<<<<<<<<<", font=get_font(13), fill="#90caf9")
    d.text((60, 512), "489203761USA8903146M3201018<<<<<<<<<<<<<<<4",     font=get_font(13), fill="#90caf9")

    # Signature line
    d.line([(270, 420), (530, 420)], fill="#90caf9", width=1)
    d.text((270, 430), "Holder's Signature", font=get_font(9), fill="#64748b")

    img.save(OUT / "id_card.png", dpi=(150, 150))
    print("[OK] id_card.png")


# ── 5. BANK STATEMENT ──────────────────────────────────────────────────────────

def make_bank_statement():
    img, d = new_doc(bg="#f8fafc")

    # Header
    d.rectangle([0, 0, 900, 110], fill="#003087")  # Chase-style navy
    d.text((60,  20),  "FIRST NATIONAL BANK",         font=get_font(26, bold=True), fill="#ffffff")
    d.text((60,  60),  "Account Statement",            font=get_font(16),            fill="#93c5fd")
    d.text((60,  84),  "Member FDIC · Est. 1952",     font=get_font(11),            fill="#60a5fa")
    d.text((650, 30),  "Statement Period:",            font=get_font(11),            fill="#93c5fd")
    d.text((650, 50),  "May 1 – May 31, 2024",        font=get_font(13, bold=True), fill="#ffffff")

    # Account info
    d.text((60,  128), "Account Holder:", font=get_font(11, bold=True), fill="#64748b")
    d.text((60,  148), "Alexandra M. Torres",          font=get_font(16, bold=True), fill="#0f172a")
    d.text((60,  172), "Account Number:  **** **** 7823", font=get_font(13), fill="#475569")
    d.text((60,  194), "Account Type:    Checking",       font=get_font(13), fill="#475569")

    d.text((550, 128), "Opening Balance:",  font=get_font(11, bold=True), fill="#64748b")
    d.text((550, 148), "$4,218.55",         font=get_font(18, bold=True), fill="#003087")
    d.text((550, 182), "Closing Balance:",  font=get_font(11, bold=True), fill="#64748b")
    d.text((550, 202), "$3,947.20",         font=get_font(18, bold=True), fill="#003087")

    line(d, 228)

    # Transactions table
    d.rectangle([60, 238, 840, 264], fill="#003087")
    for x, label in [(70, "DATE"), (170, "DESCRIPTION"), (540, "DEBIT"), (640, "CREDIT"), (720, "BALANCE")]:
        d.text((x, 244), label, font=get_font(11, bold=True), fill="#ffffff")

    txns = [
        ("01 May", "Opening Balance",              "",         "",         "4,218.55"),
        ("02 May", "PAYROLL – Apex Solutions Inc", "",         "3,200.00", "7,418.55"),
        ("03 May", "RENT – Elmwood Apartments",    "1,800.00", "",         "5,618.55"),
        ("05 May", "GROCERY STORE – Whole Foods",  "127.43",   "",         "5,491.12"),
        ("07 May", "NETFLIX SUBSCRIPTION",         "15.99",    "",         "5,475.13"),
        ("10 May", "ATM WITHDRAWAL",               "200.00",   "",         "5,275.13"),
        ("12 May", "ELECTRIC BILL – ConEd",        "94.50",    "",         "5,180.63"),
        ("15 May", "ONLINE TRANSFER – J. Torres",  "",         "500.00",   "5,680.63"),
        ("18 May", "RESTAURANT – La Maison",       "68.40",    "",         "5,612.23"),
        ("20 May", "AMAZON PRIME PURCHASE",        "89.99",    "",         "5,522.24"),
        ("22 May", "GAS STATION – Shell",          "52.14",    "",         "5,470.10"),
        ("25 May", "INSURANCE PREMIUM – Allstate", "312.90",   "",         "5,157.20"),
        ("28 May", "SPOTIFY SUBSCRIPTION",         "9.99",     "",         "5,147.21"),
        ("30 May", "COFFEE SHOP – Daily Grind",    "33.95",    "",         "5,113.26"),
        ("31 May", "BANK FEE – Monthly Service",   "12.00",    "",         "5,101.26"),
        ("31 May", "INTEREST EARNED",              "",         "2.06",     "5,103.32"),
    ]

    y = 272
    for i, (date, desc, debit, credit, balance) in enumerate(txns):
        bg = "#f8fafc" if i % 2 == 0 else "#ffffff"
        d.rectangle([60, y, 840, y + 24], fill=bg)
        d.text((70,  y + 4), date,    font=get_font(11), fill="#475569")
        d.text((170, y + 4), desc,    font=get_font(11), fill="#334155")
        d.text((540, y + 4), debit,   font=get_font(11), fill="#ef4444" if debit  else "#334155")
        d.text((640, y + 4), credit,  font=get_font(11), fill="#10b981" if credit else "#334155")
        d.text((720, y + 4), balance, font=get_font(11, bold=True), fill="#1e293b")
        y += 26

    line(d, y + 5)

    d.text((60, y + 15),  "CLOSING BALANCE:",     font=get_font(14, bold=True), fill="#0f172a")
    d.text((650, y + 15), "$3,947.20",            font=get_font(14, bold=True), fill="#003087")

    # Footer
    d.rectangle([0, 1150, 900, 1200], fill="#f1f5f9")
    d.text((60, 1162), "This statement is for informational purposes only. Please report discrepancies within 30 days.",
           font=get_font(10), fill="#94a3b8")

    img.save(OUT / "bank_statement.png", dpi=(150, 150))
    print("[OK] bank_statement.png")


# ── Main ───────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print(f"Generating sample documents in: {OUT}\n")
    make_invoice()
    make_contract()
    make_receipt()
    make_id_card()
    make_bank_statement()
    print(f"\n[DONE] All 5 test documents generated in: {OUT}")
