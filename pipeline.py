"""
Document Classification Pipeline
Uses Groq vision model to OCR, classify, and extract structured fields from any image or PDF.
No Tesseract required — the AI does it all!
"""

import base64
import json
import os
import sys
from pathlib import Path
from io import BytesIO

# Ensure UTF-8 output on Windows (avoids cp1252 errors with special chars)
if sys.platform == "win32":
    import io as _io
    sys.stdout = _io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

import fitz  # pymupdf — handles PDFs with no system install needed
from PIL import Image, ImageEnhance
from groq import Groq

# ── Configuration ──────────────────────────────────────────────────────────────

from dotenv import load_dotenv
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY not set. Add it to your .env file or environment variables.")
VISION_MODEL  = "meta-llama/llama-4-scout-17b-16e-instruct"   # Groq vision model
OCR_QUALITY_THRESHOLD = 0.60   # Below this → flag for human review

client = Groq(api_key=GROQ_API_KEY)

# Supported document types and their expected fields
DOCUMENT_SCHEMAS = {
    "invoice": [
        "vendor_name", "invoice_number", "date", "due_date",
        "bill_to", "line_items", "subtotal", "tax", "total_amount", "currency"
    ],
    "contract": [
        "parties", "effective_date", "expiry_date", "governing_law",
        "key_clauses", "signatures"
    ],
    "receipt": [
        "merchant_name", "date", "items", "subtotal", "tax",
        "total", "payment_method"
    ],
    "id_card": [
        "full_name", "date_of_birth", "id_number", "expiry_date",
        "issuing_country", "nationality"
    ],
    "bank_statement": [
        "account_holder", "account_number", "bank_name",
        "statement_period", "transactions", "closing_balance"
    ],
    "resume": [
        "full_name", "email", "phone", "skills",
        "education", "work_experience"
    ],
    "other": ["key_value_pairs", "main_topics"],
}

FIELD_HINTS = {
    "invoice":       "vendor_name, invoice_number, date, due_date, bill_to, line_items (array of {description, qty, unit_price, amount}), subtotal, tax, total_amount, currency",
    "contract":      "parties (array of names), effective_date, expiry_date, governing_law, key_clauses (array of clause summaries), signatures (array)",
    "receipt":       "merchant_name, date, items (array of {name, price}), subtotal, tax, total, payment_method",
    "id_card":       "full_name, date_of_birth, id_number, expiry_date, issuing_country, nationality",
    "bank_statement":"account_holder, account_number, bank_name, statement_period, transactions (array of {date, description, amount}), closing_balance",
    "resume":        "full_name, email, phone, skills (array), education (array of {institution, degree, year}), work_experience (array of {company, role, duration})",
    "other":         "key_value_pairs (object with any found pairs), main_topics (array)",
}


# ── Image Helpers ───────────────────────────────────────────────────────────────

def preprocess_image(img: Image.Image) -> Image.Image:
    """Lightly enhance image quality before sending to Groq."""
    if img.mode not in ("RGB", "L"):
        img = img.convert("RGB")

    w, h = img.size
    # Upscale tiny images so the model can read text clearly
    if min(w, h) < 900:
        scale = 900 / min(w, h)
        img = img.resize((int(w * scale), int(h * scale)), Image.LANCZOS)

    # Boost contrast + sharpness
    img = ImageEnhance.Contrast(img).enhance(1.25)
    img = ImageEnhance.Sharpness(img).enhance(1.4)
    return img


def image_to_base64(img: Image.Image) -> str:
    """Encode PIL image as a base64 JPEG string for the Groq API."""
    buf = BytesIO()
    img = img.convert("RGB")
    img.save(buf, format="JPEG", quality=92)
    return base64.b64encode(buf.getvalue()).decode("utf-8")


# ── Document Loading ────────────────────────────────────────────────────────────

def load_document(path: str) -> list:
    """
    Load an image or PDF and return a list of PIL Images (one per page).
    Uses PyMuPDF for PDFs — no poppler / system install required.
    """
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"File not found: {path}")

    suffix = p.suffix.lower()

    if suffix == ".pdf":
        doc = fitz.open(str(p))
        images = []
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            mat  = fitz.Matrix(150 / 72, 150 / 72)   # 150 DPI render
            pix  = page.get_pixmap(matrix=mat)
            img  = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            images.append(img)
        return images

    elif suffix in (".png", ".jpg", ".jpeg", ".tiff", ".tif", ".bmp", ".webp"):
        return [Image.open(str(p))]

    else:
        raise ValueError(f"Unsupported file type: {suffix}")


# ── Groq Vision Analysis ────────────────────────────────────────────────────────

def analyze_page(img: Image.Image, page_num: int = 1, total_pages: int = 1) -> dict:
    """
    Send one page image to Groq vision model.
    Returns a dict with: doc_type, confidence, ocr_quality, raw_text, extracted_fields.
    """
    doc_type_list = ", ".join(DOCUMENT_SCHEMAS.keys())
    field_hints   = "\n".join(f"  - {k}: {v}" for k, v in FIELD_HINTS.items())

    prompt = f"""You are an expert document analysis AI. Carefully examine this document image (page {page_num} of {total_pages}).

TASKS:
1. Extract ALL visible text exactly as it appears (OCR).
2. Classify the document into ONE of these types: {doc_type_list}
3. Extract structured fields specific to that document type.
4. Rate OCR quality (0.0–1.0) based on image clarity and text legibility.
5. Rate your classification confidence (0.0–1.0).

FIELD EXTRACTION GUIDE (only include fields actually present):
{field_hints}

IMPORTANT RULES:
- Never invent data. Only extract what is visibly present.
- For arrays, return proper JSON arrays.
- If a field is missing from the document, omit it entirely.

Return ONLY a valid JSON object with this exact structure:
{{
  "doc_type": "<one of: {doc_type_list}>",
  "confidence": <float 0.0–1.0>,
  "ocr_quality": <float 0.0–1.0>,
  "raw_text": "<complete extracted text>",
  "extracted_fields": {{ ... }}
}}"""

    img_b64 = image_to_base64(img)

    response = client.chat.completions.create(
        model=VISION_MODEL,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type":      "image_url",
                        "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"},
                    },
                    {"type": "text", "text": prompt},
                ],
            }
        ],
        temperature=0.05,
        max_tokens=2500,
        response_format={"type": "json_object"},
    )

    raw = response.choices[0].message.content
    return json.loads(raw)


# ── Multi-page Merge ────────────────────────────────────────────────────────────

def merge_pages(results: list) -> dict:
    """Merge per-page analysis results into a single cohesive document record."""
    if len(results) == 1:
        return results[0]

    doc_types  = [r["doc_type"] for r in results]
    doc_type   = max(set(doc_types), key=doc_types.count)
    confidence = round(sum(r.get("confidence", 0)  for r in results) / len(results), 3)
    ocr_quality= round(sum(r.get("ocr_quality", 0) for r in results) / len(results), 3)
    raw_text   = "\n\n--- PAGE BREAK ---\n\n".join(r.get("raw_text", "") for r in results)

    merged_fields: dict = {}
    for r in results:
        for key, val in r.get("extracted_fields", {}).items():
            if key not in merged_fields:
                merged_fields[key] = val
            elif isinstance(val, list) and isinstance(merged_fields[key], list):
                # Extend arrays across pages (e.g. transaction lists)
                merged_fields[key] = merged_fields[key] + val

    return {
        "doc_type":        doc_type,
        "confidence":      confidence,
        "ocr_quality":     ocr_quality,
        "raw_text":        raw_text,
        "extracted_fields": merged_fields,
    }


# ── Main Pipeline ───────────────────────────────────────────────────────────────

def process_document(path: str, output_path: str = None) -> dict:
    """
    Full pipeline:
      load document → preprocess → Groq vision analysis → merge pages → save JSON

    Args:
        path:        Path to image (PNG/JPG/TIFF) or PDF.
        output_path: Where to save the JSON (default: same folder as input).

    Returns:
        The result dict.
    """
    p = Path(path)
    print(f"\n[Loading]: {p.name}")

    pages       = load_document(str(p))
    total_pages = len(pages)
    print(f"    {total_pages} page(s) detected")

    page_results = []
    for i, img in enumerate(pages, 1):
        print(f"[Analyzing] page {i}/{total_pages} ...")
        img    = preprocess_image(img)
        result = analyze_page(img, page_num=i, total_pages=total_pages)
        page_results.append(result)

    final = merge_pages(page_results)

    # Attach metadata
    final["source_file"]          = p.name
    final["pages_processed"]      = total_pages
    final["human_review_required"] = final.get("ocr_quality", 1.0) < OCR_QUALITY_THRESHOLD

    # Save JSON output
    if output_path is None:
        output_path = p.parent / f"{p.stem}_classified.json"

    with open(str(output_path), "w", encoding="utf-8") as f:
        json.dump(final, f, indent=2, ensure_ascii=False)

    # Print summary
    flag = "[!] YES - flagged for human review" if final["human_review_required"] else "[OK] No"
    print(f"\n[Done!]")
    print(f"    Doc type   : {final['doc_type'].upper()}")
    print(f"    Confidence : {final['confidence']:.0%}")
    print(f"    OCR quality: {final['ocr_quality']:.0%}")
    print(f"    Human review needed: {flag}")
    print(f"    Saved to   : {output_path}\n")

    return final


# ── CLI Entry Point ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage:  python pipeline.py <path/to/document> [output.json]")
        sys.exit(1)

    inp = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else None
    process_document(inp, out)
