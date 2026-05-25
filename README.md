# Document Classification Pipeline

A Python pipeline that accepts any image or PDF, reads it using Groq's vision AI, classifies the document type, extracts structured fields, and outputs a JSON file. Includes a Streamlit web UI with drag-and-drop upload.

No Tesseract or other system installs required — the Groq vision model handles all OCR.

---

## Features

- Accepts images (PNG, JPG, TIFF, BMP, WEBP) and PDFs as input
- Preprocesses images (contrast and sharpness enhancement, upscaling) before analysis
- Uses Groq's `llama-4-scout` vision model to perform OCR, classification, and field extraction in a single API call
- Handles multi-page PDFs — each page is processed separately and results are merged
- Outputs a structured JSON file for every document
- Flags documents for human review when OCR quality is low
- Streamlit web UI with drag-and-drop upload, live metrics, and JSON download

---

## Supported Document Types

| Type | Extracted Fields |
|---|---|
| invoice | vendor_name, invoice_number, date, due_date, bill_to, line_items, subtotal, tax, total_amount, currency |
| contract | parties, effective_date, expiry_date, governing_law, key_clauses, signatures |
| receipt | merchant_name, date, items, subtotal, tax, total, payment_method |
| id_card | full_name, date_of_birth, id_number, expiry_date, issuing_country, nationality |
| bank_statement | account_holder, account_number, bank_name, statement_period, transactions, closing_balance |
| resume | full_name, email, phone, skills, education, work_experience |
| other | key_value_pairs, main_topics |

---

## Output JSON Schema

```json
{
  "doc_type": "invoice",
  "confidence": 0.97,
  "ocr_quality": 0.95,
  "human_review_required": false,
  "source_file": "invoice.png",
  "pages_processed": 1,
  "extracted_fields": {
    "vendor_name": "Acme Corporation",
    "invoice_number": "INV-2024-0087",
    "date": "May 20, 2024",
    "due_date": "June 19, 2024",
    "total_amount": "$13,824.00",
    "currency": "USD"
  },
  "raw_text": "..."
}
```

---

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/Tano-17/doc-classifier.git
cd doc-classifier
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

All dependencies are pure Python — no system-level installs needed.

### 3. Set your Groq API key

Create a `.env` file in the project root:

```
GROQ_API_KEY=your_key_here
```

Get a free API key at https://console.groq.com

---

## Usage

### Command Line

```bash
python pipeline.py path/to/document.png
python pipeline.py path/to/document.pdf
python pipeline.py path/to/document.jpg output.json
```

The classified JSON is saved alongside the input file by default, or at the path you specify.

### Web UI

```bash
streamlit run app.py
```

Open http://localhost:8501 in your browser. Drag and drop any image or PDF to classify it.

### Generate Test Documents

```bash
python generate_samples.py
```

Creates 5 synthetic test documents (invoice, contract, receipt, ID card, bank statement) in the `sample_docs/` folder.

---

## Project Structure

```
doc-classifier/
├── pipeline.py          # Core pipeline — load, preprocess, classify, output JSON
├── app.py               # Streamlit web UI
├── generate_samples.py  # Synthetic test document generator
├── test_all.py          # Runs the pipeline on all sample documents
├── requirements.txt     # Python dependencies
├── .env                 # API key (not committed)
└── sample_docs/         # Generated test images and output JSONs
```

---

## Dependencies

| Package | Purpose |
|---|---|
| groq | Groq API client for vision model inference |
| Pillow | Image loading and preprocessing |
| pymupdf | PDF rendering (no poppler required) |
| streamlit | Web UI |
| python-dotenv | Load API key from .env file |
| numpy | Numerical utilities |

---

## How It Works

1. The document (image or PDF) is loaded. PDFs are rendered page-by-page using PyMuPDF.
2. Each page image is lightly preprocessed — contrast and sharpness are boosted, and small images are upscaled.
3. The image is base64-encoded and sent to Groq's `meta-llama/llama-4-scout-17b-16e-instruct` vision model.
4. A single prompt instructs the model to extract all text, classify the document, and return structured fields as JSON.
5. Multi-page results are merged — array fields (e.g. transactions) are concatenated across pages.
6. The final JSON is saved to disk. If OCR quality is below 0.60, the `human_review_required` flag is set to `true`.
