"""
Streamlit UI for the Document Classification Pipeline
Drag-and-drop upload → live JSON results with human review alerts.
"""

import json
import os
import tempfile
from pathlib import Path

import streamlit as st
from pipeline import process_document, DOCUMENT_SCHEMAS

# ── Page Config ─────────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="DocClassify AI",
    page_icon="[Doc]",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Custom CSS ──────────────────────────────────────────────────────────────────

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

* { font-family: 'Inter', sans-serif; }

/* Dark gradient background */
[data-testid="stAppViewContainer"] {
    background: linear-gradient(135deg, #0f0c29 0%, #141428 50%, #0d0d1a 100%);
    min-height: 100vh;
}

[data-testid="stHeader"] { background: transparent; }

/* Hero section */
.hero-title {
    text-align: center;
    padding: 2.5rem 0 0.5rem;
    font-size: 3.2rem;
    font-weight: 800;
    background: linear-gradient(90deg, #a78bfa, #60a5fa, #34d399);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    letter-spacing: -1px;
}

.hero-sub {
    text-align: center;
    color: #94a3b8;
    font-size: 1.1rem;
    margin-bottom: 2rem;
}

/* Upload zone */
[data-testid="stFileUploader"] {
    border: 2px dashed #3b3b6b !important;
    border-radius: 16px !important;
    background: rgba(255,255,255,0.03) !important;
    padding: 1rem;
    transition: all 0.3s ease;
}
[data-testid="stFileUploader"]:hover {
    border-color: #a78bfa !important;
    background: rgba(167, 139, 250, 0.05) !important;
}

/* Result card */
.result-card {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 16px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    backdrop-filter: blur(10px);
}

/* Doc type badge */
.doc-badge {
    display: inline-block;
    padding: 0.35rem 1rem;
    border-radius: 50px;
    font-size: 0.85rem;
    font-weight: 700;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    margin-bottom: 0.5rem;
}

/* Metric cards */
.metric-row {
    display: flex;
    gap: 1rem;
    margin: 1rem 0;
}
.metric-box {
    flex: 1;
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 12px;
    padding: 1rem;
    text-align: center;
}
.metric-label {
    font-size: 0.75rem;
    color: #64748b;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}
.metric-value {
    font-size: 1.8rem;
    font-weight: 700;
    margin-top: 0.25rem;
}

/* Human review alert */
.review-alert {
    background: linear-gradient(135deg, rgba(251,146,60,0.15), rgba(239,68,68,0.1));
    border: 1px solid rgba(251,146,60,0.4);
    border-radius: 12px;
    padding: 1rem 1.5rem;
    color: #fb923c;
    font-weight: 600;
    display: flex;
    align-items: center;
    gap: 0.75rem;
}

/* JSON output */
.json-container {
    background: #0d1117;
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 12px;
    padding: 1.25rem;
    font-family: 'JetBrains Mono', 'Fira Code', monospace;
    font-size: 0.82rem;
    overflow-x: auto;
    max-height: 500px;
    overflow-y: auto;
}

/* Section headers */
.section-title {
    font-size: 0.75rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: #64748b;
    margin: 1.5rem 0 0.75rem;
}

/* Field table */
.field-table {
    width: 100%;
    border-collapse: collapse;
}
.field-table td {
    padding: 0.5rem 0.75rem;
    border-bottom: 1px solid rgba(255,255,255,0.05);
    vertical-align: top;
}
.field-key {
    color: #a78bfa;
    font-weight: 600;
    width: 35%;
    font-size: 0.85rem;
}
.field-val {
    color: #e2e8f0;
    font-size: 0.85rem;
    word-break: break-word;
}

/* Streamlit overrides */
.stSpinner > div { border-top-color: #a78bfa !important; }
div[data-testid="stMarkdownContainer"] p { color: #cbd5e1; }
h1, h2, h3 { color: #f1f5f9 !important; }
.stButton > button {
    background: linear-gradient(135deg, #7c3aed, #2563eb) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    padding: 0.6rem 1.5rem !important;
    transition: opacity 0.2s ease !important;
}
.stButton > button:hover { opacity: 0.85 !important; }
</style>
""", unsafe_allow_html=True)


# ── Doc-type colour map ──────────────────────────────────────────────────────────

BADGE_COLORS = {
    "invoice":       ("#6366f1", "#1e1b4b"),
    "contract":      ("#8b5cf6", "#1e1333"),
    "receipt":       ("#10b981", "#052e16"),
    "id_card":       ("#f59e0b", "#1c1303"),
    "bank_statement":("#06b6d4", "#031320"),
    "resume":        ("#ec4899", "#2d0a1e"),
    "other":         ("#64748b", "#0f172a"),
}


def badge_html(doc_type: str) -> str:
    fg, bg = BADGE_COLORS.get(doc_type, ("#94a3b8", "#0f172a"))
    label  = doc_type.replace("_", " ")
    return f'<span class="doc-badge" style="background:{bg};color:{fg};border:1px solid {fg}44;">{label}</span>'


def confidence_color(val: float) -> str:
    if val >= 0.85: return "#34d399"
    if val >= 0.65: return "#fbbf24"
    return "#f87171"


def render_value(v) -> str:
    if isinstance(v, list):
        if not v:
            return "<em style='color:#475569'>—</em>"
        if isinstance(v[0], dict):
            return "<br>".join(
                "• " + ", ".join(f"<strong>{k}</strong>: {val}" for k, val in item.items())
                for item in v
            )
        return "<br>".join(f"• {item}" for item in v)
    if isinstance(v, dict):
        return "<br>".join(f"<strong>{k}</strong>: {val}" for k, val in v.items())
    return str(v) if v else "<em style='color:#475569'>—</em>"


# ── App Layout ──────────────────────────────────────────────────────────────────

st.markdown('<div class="hero-title">DocClassify AI</div>', unsafe_allow_html=True)
st.markdown('<p class="hero-sub">Drop any document — invoice, contract, receipt, ID card, and more — get instant structured data.</p>', unsafe_allow_html=True)

# Supported types pill list
supported = " &nbsp; ".join(
    f'<span style="background:rgba(255,255,255,0.05);color:#94a3b8;padding:3px 10px;border-radius:20px;font-size:0.78rem;">{t}</span>'
    for t in DOCUMENT_SCHEMAS.keys()
)
st.markdown(f'<div style="text-align:center;margin-bottom:2rem;">{supported}</div>', unsafe_allow_html=True)

# ── Upload ───────────────────────────────────────────────────────────────────────

uploaded = st.file_uploader(
    "Drag & drop your document here, or click to browse",
    type=["png", "jpg", "jpeg", "tiff", "tif", "bmp", "webp", "pdf"],
    label_visibility="visible",
)

if uploaded:
    col_img, col_res = st.columns([1, 1.6], gap="large")

    with col_img:
        st.markdown('<p class="section-title">Uploaded Document</p>', unsafe_allow_html=True)
        if uploaded.type == "application/pdf":
            st.info(f"PDF: **{uploaded.name}**")
        else:
            st.image(uploaded, caption=uploaded.name, use_container_width=True)

    with col_res:
        st.markdown('<p class="section-title">Analysis</p>', unsafe_allow_html=True)

        analyse_btn = st.button("Classify Document", key="classify_btn", use_container_width=True)

        if analyse_btn or st.session_state.get("last_file") == uploaded.name:
            if analyse_btn:
                st.session_state["last_file"] = uploaded.name
                # Save to temp file and run pipeline
                suffix = Path(uploaded.name).suffix
                with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                    tmp.write(uploaded.read())
                    tmp_path = tmp.name

                with st.spinner("Groq AI is reading and classifying your document..."):
                    try:
                        result = process_document(tmp_path)
                        st.session_state["result"] = result
                        os.unlink(tmp_path)
                    except Exception as e:
                        st.error(f"Error: {e}")
                        os.unlink(tmp_path)
                        st.stop()

            result = st.session_state.get("result")
            if not result:
                st.stop()

            # ── Human Review Alert ──────────────────────────────────────────────
            if result.get("human_review_required"):
                st.markdown(
                    '<div class="review-alert">Warning: Low OCR quality detected — this document should be reviewed by a human.</div>',
                    unsafe_allow_html=True,
                )

            # ── Summary Metrics ─────────────────────────────────────────────────
            st.markdown(badge_html(result["doc_type"]), unsafe_allow_html=True)

            conf_col, ocr_col, pages_col = st.columns(3)
            conf_color = confidence_color(result.get("confidence", 0))
            ocr_color  = confidence_color(result.get("ocr_quality",  0))

            with conf_col:
                st.markdown(f"""
                <div class="metric-box">
                  <div class="metric-label">Confidence</div>
                  <div class="metric-value" style="color:{conf_color}">
                    {result.get("confidence", 0):.0%}
                  </div>
                </div>""", unsafe_allow_html=True)

            with ocr_col:
                st.markdown(f"""
                <div class="metric-box">
                  <div class="metric-label">OCR Quality</div>
                  <div class="metric-value" style="color:{ocr_color}">
                    {result.get("ocr_quality", 0):.0%}
                  </div>
                </div>""", unsafe_allow_html=True)

            with pages_col:
                st.markdown(f"""
                <div class="metric-box">
                  <div class="metric-label">Pages</div>
                  <div class="metric-value" style="color:#60a5fa">
                    {result.get("pages_processed", 1)}
                  </div>
                </div>""", unsafe_allow_html=True)

            # ── Extracted Fields ────────────────────────────────────────────────
            st.markdown('<p class="section-title">Extracted Fields</p>', unsafe_allow_html=True)
            fields = result.get("extracted_fields", {})
            if fields:
                rows = "".join(
                    f'<tr><td class="field-key">{k.replace("_"," ").title()}</td>'
                    f'<td class="field-val">{render_value(v)}</td></tr>'
                    for k, v in fields.items()
                )
                st.markdown(
                    f'<div class="result-card"><table class="field-table">{rows}</table></div>',
                    unsafe_allow_html=True,
                )
            else:
                st.info("No structured fields extracted.")

            # ── Raw Text ────────────────────────────────────────────────────────
            with st.expander("Raw Extracted Text"):
                st.text(result.get("raw_text", ""))

            # ── Full JSON ───────────────────────────────────────────────────────
            with st.expander("Full JSON Output"):
                st.code(json.dumps(result, indent=2, ensure_ascii=False), language="json")

            # ── Download Button ─────────────────────────────────────────────────
            json_bytes = json.dumps(result, indent=2, ensure_ascii=False).encode("utf-8")
            st.download_button(
                label="Download JSON",
                data=json_bytes,
                file_name=f"{Path(uploaded.name).stem}_classified.json",
                mime="application/json",
                use_container_width=True,
            )

# ── Footer ───────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    '<p style="text-align:center;color:#334155;font-size:0.8rem;">Powered by Groq · llama-4-scout vision · PyMuPDF · Streamlit</p>',
    unsafe_allow_html=True,
)
