"""Quick test: run pipeline on all 5 sample documents."""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

from pipeline import process_document
from pathlib import Path

docs = sorted(Path("sample_docs").glob("*.png"))
print(f"Found {len(docs)} documents to test\n")

for doc in docs:
    try:
        result = process_document(str(doc))
        fields = list(result.get("extracted_fields", {}).keys())
        print(f"  Extracted fields: {fields}\n")
    except Exception as e:
        print(f"  ERROR: {e}\n")
