"""LexiMap Web — Streamlit test app mirroring the Android client."""

from __future__ import annotations

import os
import time
import uuid
from typing import Any

import requests
import streamlit as st

_API_BASE_DEFAULT = os.environ.get("LEXIMAP_API_BASE", "http://localhost:8000")

# ── Page config ───────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="LexiMap — Legal Intelligence Platform",
    page_icon="⚖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Cyber-Structuralist CSS ───────────────────────────────────────────────────

st.markdown(
    """
<style>
/* ── Root ──────────────────────────────────────── */
html, body, [data-testid="stApp"],
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {
    background-color: #101417 !important;
    color: #e0e2e8 !important;
    font-family: 'Inter', sans-serif;
}

/* ── Sidebar ────────────────────────────────────── */
[data-testid="stSidebar"] {
    background-color: #1c2024 !important;
    border-right: 1px solid #46464a !important;
}
[data-testid="stSidebar"] * { color: #e0e2e8 !important; }

/* ── Headers ────────────────────────────────────── */
h1, h2, h3, h4 { color: #e0e2e8 !important; letter-spacing: 0.05em; }

/* ── Dividers ───────────────────────────────────── */
hr { border-color: #46464a !important; }

/* ── Inputs ─────────────────────────────────────── */
input, textarea, select,
.stTextInput > div > div > input,
.stTextArea textarea {
    background-color: #1c2024 !important;
    color: #e0e2e8 !important;
    border: 1px solid #46464a !important;
    border-radius: 0 !important;
    outline: none !important;
}
input:focus, textarea:focus {
    border-color: #b3c5ff !important;
    box-shadow: none !important;
}
label { color: #c7c6ca !important; font-size: 0.75rem; letter-spacing: 0.08em; }

/* ── Selectbox ──────────────────────────────────── */
.stSelectbox > div > div {
    background-color: #1c2024 !important;
    border: 1px solid #46464a !important;
    border-radius: 0 !important;
    color: #e0e2e8 !important;
}
.stSelectbox svg { fill: #c7c6ca !important; }

/* ── Buttons ────────────────────────────────────── */
.stButton > button {
    background-color: #b3c5ff !important;
    color: #101417 !important;
    border: none !important;
    border-radius: 0 !important;
    font-weight: 700 !important;
    font-size: 0.75rem !important;
    letter-spacing: 0.08em !important;
    box-shadow: 4px 4px 0px #0b0f12 !important;
    transition: transform 0.08s, box-shadow 0.08s !important;
    padding: 0.5rem 1.25rem !important;
}
.stButton > button:hover {
    box-shadow: 6px 6px 0px #0b0f12 !important;
    transform: translate(-1px, -1px) !important;
}
.stButton > button:active {
    transform: translate(2px, 2px) !important;
    box-shadow: 2px 2px 0px #0b0f12 !important;
}

/* secondary button variant via key-based class trick */
.stButton.secondary > button {
    background-color: #272a2e !important;
    color: #b3c5ff !important;
    box-shadow: 4px 4px 0px #0b0f12 !important;
}

/* danger button */
.stButton.danger > button {
    background-color: #690005 !important;
    color: #ffb4ab !important;
    box-shadow: 4px 4px 0px #0b0f12 !important;
}

/* ── Tabs ───────────────────────────────────────── */
[data-baseweb="tab-list"] {
    background-color: #1c2024 !important;
    border-bottom: 1px solid #46464a !important;
    gap: 0 !important;
}
[data-baseweb="tab"] {
    border-radius: 0 !important;
    color: #c7c6ca !important;
    font-size: 0.7rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.1em !important;
    padding: 0.6rem 1.25rem !important;
}
[aria-selected="true"] {
    color: #b3c5ff !important;
    border-bottom: 2px solid #b3c5ff !important;
    background-color: #272a2e !important;
}

/* ── Progress bar ───────────────────────────────── */
.stProgress > div > div > div { background-color: #b3c5ff !important; border-radius: 0 !important; }
.stProgress > div > div { background-color: #272a2e !important; border-radius: 0 !important; }

/* ── Alerts/info ────────────────────────────────── */
.stAlert { border-radius: 0 !important; border-left-width: 3px !important; }

/* ── Expander ───────────────────────────────────── */
[data-testid="stExpander"] {
    background-color: #1c2024 !important;
    border: 1px solid #46464a !important;
    border-radius: 0 !important;
}
[data-testid="stExpanderToggleIcon"] { color: #b3c5ff !important; }

/* ── Metric ─────────────────────────────────────── */
[data-testid="stMetric"] { background-color: #1c2024; padding: 0.75rem; border: 1px solid #46464a; }
[data-testid="stMetricValue"] { color: #b3c5ff !important; }

/* ── Spinner ────────────────────────────────────── */
.stSpinner > div { border-top-color: #b3c5ff !important; }

/* ── File uploader ──────────────────────────────── */
[data-testid="stFileUploader"] {
    background-color: #1c2024 !important;
    border: 1px dashed #46464a !important;
    border-radius: 0 !important;
}

/* ── Dataframe / table ──────────────────────────── */
[data-testid="stDataFrame"] { border: 1px solid #46464a; }

/* ── Chat ───────────────────────────────────────── */
[data-testid="stChatMessage"] {
    background-color: #1c2024 !important;
    border-radius: 0 !important;
    border: 1px solid #46464a !important;
}

/* ── Checkbox ───────────────────────────────────── */
[data-testid="stCheckbox"] > label { color: #c7c6ca !important; }
</style>
""",
    unsafe_allow_html=True,
)

# ── Session state bootstrap ───────────────────────────────────────────────────

_DEFAULTS: dict[str, Any] = {
    "token": None,
    "user_email": None,
    "page": "dashboard",
    "api_base": _API_BASE_DEFAULT,
    # scan flow
    "scan_jurisdiction_id": None,
    "scan_ingest_id": None,
    "scan_done": False,
    # analysis
    "analysis_jurisdiction_id": None,
    "analysis_result": None,
    # chat
    "chat_jurisdiction_id": None,
    "chat_messages": [],
    "chat_plain_english": False,
    # vault
    "vault_confirm_delete": None,
}

for _k, _v in _DEFAULTS.items():
    if _k not in st.session_state:
        st.session_state[_k] = _v


# ── API client ────────────────────────────────────────────────────────────────


class LexiAPI:
    def __init__(self, base: str, token: str | None = None) -> None:
        self.base = base.rstrip("/")
        self._headers = {"Authorization": f"Bearer {token}"} if token else {}

    def _url(self, path: str) -> str:
        return f"{self.base}{path}"

    def get(self, path: str, **kwargs) -> tuple[Any, str | None]:
        try:
            r = requests.get(self._url(path), headers=self._headers, timeout=30, **kwargs)
            if r.ok:
                return r.json(), None
            try:
                return None, str(r.json().get("detail", r.text))
            except Exception:
                return None, r.text or f"HTTP {r.status_code}"
        except Exception as e:
            return None, str(e)

    def post(self, path: str, json: Any = None, **kwargs) -> tuple[Any, str | None]:
        try:
            r = requests.post(self._url(path), headers=self._headers, json=json, timeout=180, **kwargs)
            if r.ok:
                try:
                    return r.json(), None
                except Exception:
                    return {}, None
            try:
                detail = r.json().get("detail", r.text)
                # FastAPI validation errors return detail as a list
                if isinstance(detail, list):
                    detail = "; ".join(str(d.get("msg", d)) for d in detail)
                return None, str(detail)
            except Exception:
                return None, r.text or f"HTTP {r.status_code}"
        except Exception as e:
            return None, str(e)

    def upload(self, path: str, file_bytes: bytes, filename: str, extra: dict | None = None) -> tuple[Any, str | None]:
        try:
            files = {"file": (filename, file_bytes, _mime(filename))}
            data = extra or {}
            r = requests.post(self._url(path), headers=self._headers, files=files, data=data, timeout=120)
            if r.ok:
                return r.json(), None
            return None, r.json().get("detail", r.text)
        except Exception as e:
            return None, str(e)

    def delete(self, path: str) -> str | None:
        try:
            r = requests.delete(self._url(path), headers=self._headers, timeout=30)
            if r.status_code in (200, 204):
                return None
            return r.json().get("detail", r.text)
        except Exception as e:
            return str(e)


def _mime(filename: str) -> str:
    return "application/pdf" if filename.lower().endswith(".pdf") else "text/plain"


def api() -> LexiAPI:
    return LexiAPI(st.session_state.api_base, st.session_state.token)


# ── Helpers ───────────────────────────────────────────────────────────────────


def _risk_color(level: str) -> str:
    lvl = level.upper()
    if lvl == "HIGH":
        return "#ffb4ab"
    if lvl == "MEDIUM":
        return "#FFB74D"
    return "#00e383"


def _risk_emoji(level: str) -> str:
    lvl = level.upper()
    if lvl == "HIGH":
        return "🔴"
    if lvl == "MEDIUM":
        return "🟡"
    return "🟢"


def _detect_risk(text: str) -> str:
    t = text.lower()
    if any(w in t for w in ("high", "risk", "liabilit", "terminat", "penalt", "breach", "void")):
        return "HIGH"
    if any(w in t for w in ("medium", "may ", "should", "reasonable", "discretion")):
        return "MEDIUM"
    return "LOW"


def _parse_clauses(response_text: str) -> list[dict]:
    blocks = [b.strip() for b in response_text.split("\n\n") if b.strip()]
    clauses = []
    for i, block in enumerate(blocks):
        lines = block.split("\n")
        risk = "LOW"
        for line in lines:
            upper = line.upper()
            if "HIGH" in upper:
                risk = "HIGH"
                break
            if "MEDIUM" in upper:
                risk = "MEDIUM"
        if risk == "LOW":
            risk = _detect_risk(block)
        clauses.append(
            {
                "section": f"§{i + 1}",
                "text": block,
                "risk": risk,
            }
        )
    return clauses


_CITATION_MIN_SCORE = 0.10


def _render_citations(citations: list) -> None:
    if not citations:
        return
    relevant = [c for c in citations if (c.get("score") or 0) >= _CITATION_MIN_SCORE]
    if not relevant:
        return
    for i, c in enumerate(relevant):
        source  = (c.get("source") or "Unknown")[:40]
        section = c.get("section", "")
        excerpt = c.get("text_excerpt", "") or c.get("text", "")
        score   = c.get("score")
        label   = f"§{i + 1}  {source}" + (f"  ·  {section}" if section else "")
        with st.expander(label, expanded=False):
            if excerpt:
                st.markdown(
                    f"<div style='border-left:3px solid #b3c5ff; padding:0.5rem 0.75rem;"
                    f"background:#1c2024; font-size:0.8rem; color:#e0e2e8;"
                    f"font-style:italic; line-height:1.6;'>{excerpt}</div>",
                    unsafe_allow_html=True,
                )
            meta = []
            if section:
                meta.append(f"**Section:** {section}")
            if score is not None:
                meta.append(f"**Relevance:** {score:.2f}")
            if meta:
                st.markdown("  ·  ".join(meta))


def _jurisdictions() -> list[dict]:
    data, err = api().get("/api/jurisdictions")
    if err:
        st.error(f"Could not load jurisdictions: {err}")
        return []
    return data or []


def _nav_to(page: str) -> None:
    st.session_state.page = page
    st.rerun()


# ── Glass card HTML helper ────────────────────────────────────────────────────


def glass_card(content_html: str, border_color: str = "rgba(255,255,255,0.1)") -> None:
    st.markdown(
        f"""
<div style="
    background: rgba(28,32,36,0.85);
    border: 1px solid {border_color};
    padding: 1rem 1.25rem;
    margin-bottom: 0.5rem;
">
{content_html}
</div>
""",
        unsafe_allow_html=True,
    )


def risk_card(section: str, text: str, risk: str) -> None:
    color = _risk_color(risk)
    short = text[:200] + ("…" if len(text) > 200 else "")
    with st.expander(f"{_risk_emoji(risk)}  {section}  ·  {text[:60]}…" if len(text) > 60 else f"{_risk_emoji(risk)}  {section}  ·  {text}"):
        st.markdown(
            f"""
<div style="border-left: 3px solid {color}; padding-left: 0.75rem;">
    <span style="color:{color}; font-size:0.7rem; font-weight:700; letter-spacing:0.08em;">{section} — {risk}</span><br>
    <span style="color:#e0e2e8; font-size:0.85rem;">{text}</span>
</div>
""",
            unsafe_allow_html=True,
        )


# ── Auth screen ───────────────────────────────────────────────────────────────


def screen_auth() -> None:
    col_l, col_c, col_r = st.columns([1, 1.2, 1])
    with col_c:
        st.markdown(
            """
<div style="text-align:center; padding: 2rem 0 1.5rem;">
    <span style="font-size:2rem; font-weight:700; letter-spacing:0.12em; color:#e0e2e8;">LEXIMAP</span><br>
    <span style="font-size:0.8rem; color:#b3c5ff; letter-spacing:0.1em;">LEGAL INTELLIGENCE PLATFORM</span>
</div>
""",
            unsafe_allow_html=True,
        )

        tab_login, tab_reg = st.tabs(["SIGN IN", "CREATE ACCOUNT"])

        with tab_login:
            st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
            email = st.text_input("EMAIL", key="login_email", placeholder="you@example.com")
            password = st.text_input("PASSWORD", type="password", key="login_pass")
            if st.button("SIGN IN", use_container_width=True, key="btn_login"):
                if not email or not password:
                    st.error("Please enter email and password.")
                else:
                    data, err = LexiAPI(st.session_state.api_base).post(
                        "/auth/login", json={"email": email, "password": password}
                    )
                    if err:
                        st.error(err)
                    else:
                        st.session_state.token = data["access_token"]
                        st.session_state.user_email = email
                        st.session_state.page = "dashboard"
                        st.rerun()

        with tab_reg:
            st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
            r_email = st.text_input("EMAIL", key="reg_email", placeholder="you@example.com")
            r_pass = st.text_input("PASSWORD", type="password", key="reg_pass", help="Minimum 8 characters")
            if st.button("CREATE ACCOUNT", use_container_width=True, key="btn_register"):
                if not r_email or not r_pass:
                    st.error("Please fill all fields.")
                elif len(r_pass) < 8:
                    st.error("Password must be at least 8 characters.")
                else:
                    data, err = LexiAPI(st.session_state.api_base).post(
                        "/auth/register", json={"email": r_email, "password": r_pass}
                    )
                    if err:
                        st.error(err)
                    else:
                        st.success(
                            "Registration successful! Check your email to verify your account, then sign in."
                        )

        st.markdown(
            "<p style='text-align:center; font-size:0.72rem; color:#46464a; margin-top:2rem;'>"
            "Note: account activation requires email verification.</p>",
            unsafe_allow_html=True,
        )


# ── Dashboard ─────────────────────────────────────────────────────────────────

_SAMPLE_ALERTS = [
    {"title": "Liability Clause Detected", "desc": "Section 12 contains unlimited liability exposure.", "risk": "HIGH", "ts": "2025-05-09"},
    {"title": "Jurisdiction Mismatch", "desc": "Governing law differs from service territory.", "risk": "MEDIUM", "ts": "2025-05-08"},
    {"title": "Renewal Clause", "desc": "Auto-renewal with 60-day notice window.", "risk": "LOW", "ts": "2025-05-07"},
]


def screen_dashboard() -> None:
    st.markdown(
        "<h2 style='letter-spacing:0.08em; margin-bottom:0.25rem;'>LEGAL PULSE</h2>",
        unsafe_allow_html=True,
    )
    st.markdown("<hr style='margin-top:0;'>", unsafe_allow_html=True)

    col_alerts, col_jurs = st.columns([1, 2])

    with col_alerts:
        st.markdown(
            "<span style='font-size:0.7rem; font-weight:700; letter-spacing:0.1em; color:#c7c6ca;'>RECENT ALERTS</span>",
            unsafe_allow_html=True,
        )
        for alert in _SAMPLE_ALERTS:
            color = _risk_color(alert["risk"])
            glass_card(
                f"""
<div style="display:flex; justify-content:space-between; align-items:center;">
    <span style="font-size:0.7rem; font-weight:700; color:{color};">{alert['risk']}</span>
    <span style="font-size:0.65rem; color:#46464a;">{alert['ts']}</span>
</div>
<div style="font-size:0.85rem; font-weight:600; margin-top:0.25rem;">{alert['title']}</div>
<div style="font-size:0.75rem; color:#c7c6ca; margin-top:0.2rem;">{alert['desc']}</div>
""",
                border_color=color,
            )

    with col_jurs:
        header_col, btn_col = st.columns([3, 1])
        with header_col:
            st.markdown(
                "<span style='font-size:0.7rem; font-weight:700; letter-spacing:0.1em; color:#c7c6ca;'>JURISDICTIONS</span>",
                unsafe_allow_html=True,
            )
        with btn_col:
            if st.button("+ NEW", key="btn_new_j"):
                st.session_state._show_create_j = True

        jurisdictions = _jurisdictions()

        if not jurisdictions:
            st.markdown(
                "<p style='color:#46464a; font-size:0.8rem;'>No jurisdictions yet. Create one to get started.</p>",
                unsafe_allow_html=True,
            )
        else:
            cols = st.columns(min(len(jurisdictions), 3))
            for i, j in enumerate(jurisdictions):
                with cols[i % 3]:
                    color = "#b3c5ff"
                    st.markdown(
                        f"""
<div style="background:#1c2024; border:1px solid #46464a; padding:0.75rem; margin-bottom:0.5rem;">
    <div style="font-size:0.7rem; font-weight:700; letter-spacing:0.08em; color:{color};">
        {j['name'].upper()}
    </div>
    <div style="font-size:0.7rem; color:#c7c6ca; margin-top:0.2rem;">
        {(j.get('description') or '—')[:50]}
    </div>
</div>
""",
                        unsafe_allow_html=True,
                    )
                    if st.button("OPEN CHAT", key=f"dash_chat_{j['id']}", use_container_width=True):
                        st.session_state.chat_jurisdiction_id = j["id"]
                        st.session_state.chat_messages = []
                        _nav_to("chat")

    # Create jurisdiction dialog
    if st.session_state.get("_show_create_j"):
        st.markdown("<hr>", unsafe_allow_html=True)
        st.markdown(
            "<span style='font-size:0.7rem; font-weight:700; letter-spacing:0.1em;'>CREATE JURISDICTION</span>",
            unsafe_allow_html=True,
        )
        c1, c2 = st.columns(2)
        with c1:
            new_name = st.text_input("NAME", key="new_j_name")
        with c2:
            new_desc = st.text_input("DESCRIPTION (optional)", key="new_j_desc")

        b1, b2 = st.columns([1, 3])
        with b1:
            if st.button("CREATE", key="btn_create_j"):
                if not new_name:
                    st.error("Name is required.")
                else:
                    data, err = api().post(
                        "/api/jurisdictions",
                        json={"name": new_name, "description": new_desc or None},
                    )
                    if err:
                        st.error(f"Error: {err}")
                    else:
                        st.success(f"Jurisdiction '{new_name}' created.")
                        st.session_state._show_create_j = False
                        st.rerun()
        with b2:
            if st.button("CANCEL", key="btn_cancel_j"):
                st.session_state._show_create_j = False
                st.rerun()


# ── Scan ──────────────────────────────────────────────────────────────────────


def screen_scan() -> None:
    st.markdown(
        "<h2 style='letter-spacing:0.08em; margin-bottom:0.25rem;'>SCAN & INGEST</h2>",
        unsafe_allow_html=True,
    )
    st.markdown("<hr style='margin-top:0;'>", unsafe_allow_html=True)

    jurisdictions = _jurisdictions()
    if not jurisdictions:
        st.warning("No jurisdictions available. Create one on the Dashboard first.")
        return

    j_options = {j["name"]: j["id"] for j in jurisdictions}

    col_form, col_status = st.columns([1, 1])

    with col_form:
        selected_j_name = st.selectbox("JURISDICTION", list(j_options.keys()), key="scan_j_select")
        selected_j_id = j_options[selected_j_name]

        uploaded = st.file_uploader(
            "DOCUMENT (PDF or TXT)",
            type=["pdf", "txt"],
            key="scan_file",
        )

        if st.button("UPLOAD & ANALYZE", use_container_width=True, key="btn_scan_upload"):
            if not uploaded:
                st.error("Please select a file first.")
            else:
                st.session_state.scan_jurisdiction_id = selected_j_id
                st.session_state.scan_ingest_id = None
                st.session_state.scan_done = False

                with st.spinner("Uploading…"):
                    data, err = api().upload(
                        f"/api/jurisdictions/{selected_j_id}/ingest/pdf",
                        uploaded.read(),
                        uploaded.name,
                    )
                if err:
                    st.error(f"Upload failed: {err}")
                else:
                    st.session_state.scan_ingest_id = data["ingest_id"]
                    st.rerun()

    with col_status:
        if st.session_state.scan_ingest_id and not st.session_state.scan_done:
            ingest_id = st.session_state.scan_ingest_id
            j_id = st.session_state.scan_jurisdiction_id

            st.markdown(
                "<span style='font-size:0.7rem; font-weight:700; letter-spacing:0.1em; color:#c7c6ca;'>PROCESSING</span>",
                unsafe_allow_html=True,
            )
            progress_bar = st.progress(0)
            status_text = st.empty()
            metrics = st.empty()

            for _ in range(120):  # max ~3 min polling
                status_data, err = api().get(
                    f"/api/jurisdictions/{j_id}/ingest/status/{ingest_id}"
                )
                if err:
                    status_text.error(f"Status error: {err}")
                    break

                status = (status_data.get("status") or "").lower()
                progress = float(status_data.get("progress") or 0)
                chunks = status_data.get("chunk_count", 0)
                entities = status_data.get("entity_count", 0)
                filename = status_data.get("filename", "")

                progress_bar.progress(min(progress, 1.0))
                status_text.markdown(
                    f"<span style='color:#b3c5ff; font-size:0.8rem;'>{status.upper()} — {filename}</span>",
                    unsafe_allow_html=True,
                )
                metrics.markdown(
                    f"<span style='font-size:0.75rem; color:#c7c6ca;'>{chunks} chunks · {entities} entities</span>",
                    unsafe_allow_html=True,
                )

                if status in ("done", "completed", "ready"):
                    st.session_state.scan_done = True
                    break
                if status in ("failed", "error"):
                    st.error(f"Ingestion failed: {status_data.get('error', 'Unknown error')}")
                    break

                time.sleep(1.5)

        if st.session_state.scan_done:
            st.success("Ingestion complete!")
            st.markdown(
                "<span style='font-size:0.75rem; color:#c7c6ca;'>Document is now indexed in the RAG pipeline.</span>",
                unsafe_allow_html=True,
            )
            if st.button("VIEW ANALYSIS", use_container_width=True, key="btn_view_analysis"):
                st.session_state.analysis_jurisdiction_id = st.session_state.scan_jurisdiction_id
                st.session_state.analysis_result = None
                _nav_to("analysis")

    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown(
        "<p style='color:#46464a; font-size:0.72rem;'>"
        "⚠ Uploading documents requires an admin account (is_admin=True in the database).</p>",
        unsafe_allow_html=True,
    )


# ── Analysis ──────────────────────────────────────────────────────────────────


def screen_analysis() -> None:
    st.markdown(
        "<h2 style='letter-spacing:0.08em; margin-bottom:0.25rem;'>DOCUMENT ANALYSIS</h2>",
        unsafe_allow_html=True,
    )
    st.markdown("<hr style='margin-top:0;'>", unsafe_allow_html=True)

    jurisdictions = _jurisdictions()
    if not jurisdictions:
        st.warning("No jurisdictions available.")
        return

    j_options = {j["name"]: j["id"] for j in jurisdictions}

    # Pre-select from scan flow if available
    default_j_id = st.session_state.get("analysis_jurisdiction_id")
    default_j_name = next((j["name"] for j in jurisdictions if j["id"] == default_j_id), list(j_options.keys())[0])

    col_ctrl, col_toggle = st.columns([2, 1])
    with col_ctrl:
        selected_j_name = st.selectbox("JURISDICTION", list(j_options.keys()), index=list(j_options.keys()).index(default_j_name), key="analysis_j_select")
        selected_j_id = j_options[selected_j_name]
    with col_toggle:
        plain_english = st.checkbox("Plain English", key="analysis_plain", value=False)

    if st.button("ANALYZE DOCUMENT", use_container_width=True, key="btn_analyze"):
        st.session_state.analysis_result = None
        prompt = (
            "Analyze this document and identify all clauses with their risk levels. "
            "For each clause, provide a section number (§1, §2, etc.), the clause text, "
            "and the risk level (HIGH, MEDIUM, or LOW). "
            "Separate each clause with a blank line."
        )
        if plain_english:
            prompt += " Use simple, plain English. Avoid legal jargon."

        with st.spinner("Querying RAG pipeline…"):
            data, err = api().post(
                f"/api/jurisdictions/{selected_j_id}/query",
                json={"message": prompt, "stream": False},
            )

        if err:
            st.error(f"Query error: {err}")
        else:
            st.session_state.analysis_result = data
            st.session_state.analysis_jurisdiction_id = selected_j_id

    result = st.session_state.get("analysis_result")
    if not result:
        st.markdown(
            "<p style='color:#46464a; font-size:0.8rem; margin-top:1rem;'>Select a jurisdiction and click ANALYZE DOCUMENT to begin.</p>",
            unsafe_allow_html=True,
        )
        return

    response_text = result.get("response", "")
    citations = result.get("citations", [])
    task_type = result.get("task_type", "")

    if task_type:
        st.markdown(
            f"<span style='font-size:0.65rem; color:#b3c5ff; letter-spacing:0.1em;'>TASK: {task_type}</span>",
            unsafe_allow_html=True,
        )

    # Citations row — only if at least one passes the relevance threshold
    if any((c.get("score") or 0) >= _CITATION_MIN_SCORE for c in (citations or [])):
        st.markdown("<span style='font-size:0.7rem; font-weight:700; letter-spacing:0.08em; color:#c7c6ca;'>SOURCES</span>", unsafe_allow_html=True)
        _render_citations(citations)

    tab_analysis, tab_document = st.tabs(["ANALYSIS", "DOCUMENT"])

    with tab_analysis:
        clauses = _parse_clauses(response_text)
        if not clauses:
            st.info("No clauses detected in the response.")
        else:
            st.markdown(
                f"<span style='font-size:0.7rem; color:#c7c6ca; letter-spacing:0.06em;'>CLAUSES ({len(clauses)})</span>",
                unsafe_allow_html=True,
            )
            for clause in clauses:
                risk_card(clause["section"], clause["text"], clause["risk"])

    with tab_document:
        st.text_area("RAW RESPONSE", value=response_text, height=400, key="analysis_raw", disabled=True)


# ── Chat ──────────────────────────────────────────────────────────────────────


def screen_chat() -> None:
    st.markdown(
        "<h2 style='letter-spacing:0.08em; margin-bottom:0.25rem;'>PROACTIVE CHAT</h2>",
        unsafe_allow_html=True,
    )
    st.markdown("<hr style='margin-top:0;'>", unsafe_allow_html=True)

    jurisdictions = _jurisdictions()
    if not jurisdictions:
        st.warning("No jurisdictions available.")
        return

    j_options = {j["name"]: j["id"] for j in jurisdictions}

    # Pre-select from dashboard navigation
    pre_jid = st.session_state.get("chat_jurisdiction_id")
    default_name = next((j["name"] for j in jurisdictions if j["id"] == pre_jid), list(j_options.keys())[0])

    col_j, col_pe = st.columns([3, 1])
    with col_j:
        selected_j_name = st.selectbox("JURISDICTION", list(j_options.keys()), index=list(j_options.keys()).index(default_name), key="chat_j_select")
        selected_j_id = j_options[selected_j_name]
        if selected_j_id != st.session_state.chat_jurisdiction_id:
            st.session_state.chat_jurisdiction_id = selected_j_id
            st.session_state.chat_messages = []
    with col_pe:
        plain_english = st.checkbox("Plain English", value=st.session_state.chat_plain_english, key="chat_pe")
        st.session_state.chat_plain_english = plain_english

    st.markdown("<hr>", unsafe_allow_html=True)

    # Message history
    messages = st.session_state.chat_messages
    chat_container = st.container()

    with chat_container:
        if not messages:
            st.markdown(
                "<p style='color:#46464a; font-size:0.8rem; text-align:center; padding: 2rem 0;'>"
                "Ask a legal question about this jurisdiction.</p>",
                unsafe_allow_html=True,
            )
        for msg in messages:
            with st.chat_message("user" if msg["is_user"] else "assistant"):
                st.markdown(msg["content"])
                if not msg["is_user"] and msg.get("citations"):
                    _render_citations(msg["citations"])

    # Input
    user_input = st.chat_input("Ask a legal question…")
    if user_input:
        st.session_state.chat_messages.append({"is_user": True, "content": user_input, "citations": []})

        msg = user_input
        if plain_english:
            msg += " Please explain in simple, plain English without legal jargon."

        with st.spinner("Thinking…"):
            data, err = api().post(
                f"/api/jurisdictions/{selected_j_id}/query",
                json={"message": msg, "stream": False},
            )

        if err:
            st.session_state.chat_messages.append(
                {"is_user": False, "content": f"Error: {err}", "citations": []}
            )
        else:
            st.session_state.chat_messages.append(
                {
                    "is_user": False,
                    "content": data.get("response", ""),
                    "citations": data.get("citations", []),
                }
            )
        st.rerun()


# ── Vault ─────────────────────────────────────────────────────────────────────


def screen_vault() -> None:
    st.markdown(
        "<h2 style='letter-spacing:0.08em; margin-bottom:0.25rem;'>SECURE VAULT</h2>",
        unsafe_allow_html=True,
    )
    st.markdown("<hr style='margin-top:0;'>", unsafe_allow_html=True)

    search = st.text_input("SEARCH", placeholder="Filter by name…", key="vault_search")
    jurisdictions = _jurisdictions()

    if search:
        jurisdictions = [j for j in jurisdictions if search.lower() in j["name"].lower()]

    if not jurisdictions:
        st.markdown(
            "<p style='color:#46464a; font-size:0.8rem;'>No jurisdictions found.</p>",
            unsafe_allow_html=True,
        )
        return

    # 2-column grid
    cols = st.columns(2)
    for i, j in enumerate(jurisdictions):
        with cols[i % 2]:
            created = (j.get("created_at") or "")[:10]
            desc = (j.get("description") or "—")[:80]
            st.markdown(
                f"""
<div style="background:#1c2024; border:1px solid #46464a; padding:0.75rem; margin-bottom:0.5rem;">
    <div style="font-size:0.85rem; font-weight:700; color:#e0e2e8;">📁 {j['name']}</div>
    <div style="font-size:0.72rem; color:#c7c6ca; margin-top:0.25rem; height:2.2em; overflow:hidden;">{desc}</div>
    <div style="font-size:0.65rem; color:#46464a; margin-top:0.4rem;">{created}</div>
</div>
""",
                unsafe_allow_html=True,
            )
            btn_col, _ = st.columns([1, 3])
            with btn_col:
                if st.button("🗑 DELETE", key=f"vault_del_{j['id']}"):
                    st.session_state.vault_confirm_delete = j["id"]

    # Delete confirmation
    pending = st.session_state.get("vault_confirm_delete")
    if pending:
        match = next((j for j in _jurisdictions() if j["id"] == pending), None)
        if match:
            st.warning(f"Delete **{match['name']}**? This cannot be undone.")
            c1, c2, _ = st.columns([1, 1, 4])
            with c1:
                if st.button("CONFIRM", key="vault_confirm_yes"):
                    err = api().delete(f"/api/jurisdictions/{pending}")
                    st.session_state.vault_confirm_delete = None
                    if err:
                        st.error(f"Delete failed: {err}")
                    else:
                        st.success("Jurisdiction deleted.")
                    st.rerun()
            with c2:
                if st.button("CANCEL", key="vault_confirm_no"):
                    st.session_state.vault_confirm_delete = None
                    st.rerun()

    st.markdown(
        "<p style='color:#46464a; font-size:0.72rem; margin-top:1rem;'>"
        "⚠ Deleting jurisdictions requires an admin account.</p>",
        unsafe_allow_html=True,
    )


# ── Compliance ────────────────────────────────────────────────────────────────


def screen_compliance() -> None:
    st.markdown(
        "<h2 style='letter-spacing:0.08em; margin-bottom:0.25rem;'>COMPLIANCE CHECK</h2>",
        unsafe_allow_html=True,
    )
    st.markdown("<hr style='margin-top:0;'>", unsafe_allow_html=True)

    jurisdictions = _jurisdictions()
    if not jurisdictions:
        st.warning("No jurisdictions available.")
        return

    j_options = {j["name"]: j["id"] for j in jurisdictions}
    selected_j_name = st.selectbox("JURISDICTION", list(j_options.keys()), key="comp_j_select")
    selected_j_id = j_options[selected_j_name]

    uploaded = st.file_uploader("CONTRACT DOCUMENT (PDF or TXT)", type=["pdf", "txt"], key="comp_file")
    question = st.text_input(
        "COMPLIANCE QUESTION",
        value="Is this document compliant with the applicable regulations?",
        key="comp_question",
    )

    if st.button("RUN COMPLIANCE CHECK", use_container_width=True, key="btn_compliance"):
        if not uploaded:
            st.error("Please upload a document.")
        elif not question:
            st.error("Please enter a compliance question.")
        else:
            with st.spinner("Analyzing compliance…"):
                data, err = api().upload(
                    f"/api/jurisdictions/{selected_j_id}/compliance/check",
                    uploaded.read(),
                    uploaded.name,
                    extra={"question": question},
                )

            if err:
                st.error(f"Compliance check failed: {err}")
            else:
                analysis = data.get("analysis", {})
                compliant = analysis.get("compliant", False)
                summary = analysis.get("summary", "")
                findings = analysis.get("findings", [])
                citations = data.get("citations", [])

                # Summary banner
                if compliant:
                    st.success(f"✓ COMPLIANT — {summary}")
                else:
                    st.error(f"✗ NON-COMPLIANT — {summary}")

                # Citations
                if citations:
                    _render_citations(citations)

                # Findings table
                if findings:
                    st.markdown(
                        "<span style='font-size:0.7rem; font-weight:700; letter-spacing:0.08em; color:#c7c6ca; margin-top:1rem; display:block;'>FINDINGS</span>",
                        unsafe_allow_html=True,
                    )
                    for f in findings:
                        status = f.get("status", "")
                        color = "#ffb4ab" if status == "non_compliant" else "#FFB74D" if status == "needs_review" else "#00e383"
                        emoji = "🔴" if status == "non_compliant" else "🟡" if status == "needs_review" else "🟢"
                        with st.expander(f"{emoji} {f.get('issue', status)}"):
                            c1, c2 = st.columns(2)
                            with c1:
                                st.markdown(f"**Relevant Law:** {f.get('relevant_law', '—')}")
                                st.markdown(f"**Status:** <span style='color:{color}'>{status.upper()}</span>", unsafe_allow_html=True)
                            with c2:
                                st.markdown(f"**Recommendation:** {f.get('recommendation', '—')}")


# ── Sidebar nav ───────────────────────────────────────────────────────────────


def sidebar() -> None:
    with st.sidebar:
        st.markdown(
            """
<div style="padding: 1rem 0 0.5rem;">
    <span style="font-size:1.3rem; font-weight:700; letter-spacing:0.12em; color:#e0e2e8;">LEXIMAP</span><br>
    <span style="font-size:0.6rem; color:#b3c5ff; letter-spacing:0.1em;">LEGAL INTELLIGENCE</span>
</div>
""",
            unsafe_allow_html=True,
        )
        st.markdown("<hr>", unsafe_allow_html=True)

        pages = [
            ("dashboard", "⊞  DASHBOARD"),
            ("scan",      "⊡  SCAN"),
            ("analysis",  "◈  ANALYSIS"),
            ("chat",      "◎  CHAT"),
            ("vault",     "⊟  VAULT"),
            ("compliance","◉  COMPLIANCE"),
        ]

        for page_key, label in pages:
            active = st.session_state.page == page_key
            btn_style = "background:#272a2e; color:#b3c5ff;" if active else ""
            if st.button(label, key=f"nav_{page_key}", use_container_width=True):
                st.session_state.page = page_key
                st.rerun()

        st.markdown("<hr>", unsafe_allow_html=True)

        if st.session_state.user_email:
            st.markdown(
                f"<span style='font-size:0.65rem; color:#46464a; display:block; margin-bottom:0.5rem;'>{st.session_state.user_email}</span>",
                unsafe_allow_html=True,
            )

        if st.button("SIGN OUT", key="nav_signout", use_container_width=True):
            for k in list(st.session_state.keys()):
                del st.session_state[k]
            st.rerun()

        st.markdown("<hr>", unsafe_allow_html=True)
        st.text_input("API BASE URL", value=st.session_state.api_base, key="api_base_input")
        if st.session_state.api_base_input != st.session_state.api_base:
            st.session_state.api_base = st.session_state.api_base_input
            st.rerun()


# ── Router ────────────────────────────────────────────────────────────────────

if not st.session_state.token:
    screen_auth()
else:
    sidebar()

    _screens = {
        "dashboard":  screen_dashboard,
        "scan":       screen_scan,
        "analysis":   screen_analysis,
        "chat":       screen_chat,
        "vault":      screen_vault,
        "compliance": screen_compliance,
    }

    current = st.session_state.get("page", "dashboard")
    _screens.get(current, screen_dashboard)()
