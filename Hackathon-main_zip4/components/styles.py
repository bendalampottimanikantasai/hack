"""Soft editorial light SaaS theme styling for EduEval AI (inspired by PedagoScope reference)."""

from __future__ import annotations

import streamlit as st

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}

/* Soft warm off-white app canvas */
.stApp {
    background: linear-gradient(180deg, #F6F4F0 0%, #F2EFEA 100%);
    color: #1F2927;
}

.block-container {
    padding-top: 1.4rem;
    padding-bottom: 2.5rem;
    max-width: 1320px;
}

/* Hide default Streamlit header chrome slightly while keeping sidebar toggle */
[data-testid="stHeader"] {
    background: transparent;
}

/* Warm neutral sidebar with subtle organic accents */
[data-testid="stSidebar"] {
    background:
        radial-gradient(circle at 10% 98%, rgba(184, 107, 116, 0.16) 0%, transparent 40%),
        radial-gradient(circle at 95% 88%, rgba(62, 124, 100, 0.14) 0%, transparent 38%),
        #EFECE6;
    border-right: 1px solid #E3DFD7;
}

/* Brand status dot on icon */
.ee-brand-icon-wrap {
    position: relative;
    flex-shrink: 0;
}
.ee-status-dot {
    position: absolute;
    top: -3px;
    right: -3px;
    width: 11px;
    height: 11px;
    border-radius: 999px;
    border: 2px solid #EFECE6;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.18);
}

/* Clean button-based sidebar navigation matching reference (zero radio buttons) */
[data-testid="stSidebar"] .stButton {
    margin-bottom: 0.18rem;
}
[data-testid="stSidebar"] .stButton > button {
    justify-content: flex-start !important;
    text-align: left !important;
    border-radius: 12px !important;
    padding: 0.56rem 0.9rem !important;
    font-size: 0.92rem !important;
    letter-spacing: 0.005em !important;
    box-shadow: none !important;
    transition:
        background-color 0.2s cubic-bezier(0.22, 1, 0.36, 1),
        border-color 0.2s cubic-bezier(0.22, 1, 0.36, 1),
        color 0.18s ease,
        transform 0.2s cubic-bezier(0.22, 1, 0.36, 1),
        box-shadow 0.2s cubic-bezier(0.22, 1, 0.36, 1) !important;
}
[data-testid="stSidebar"] .stButton > button p {
    text-align: left !important;
    margin: 0 !important;
    font-size: 0.92rem !important;
}
/* Inactive nav link: flat, clean, airy */
[data-testid="stSidebar"] .stButton > button[kind="secondary"] {
    background-color: transparent !important;
    border: 1px solid transparent !important;
    color: #5D6663 !important;
    font-weight: 500 !important;
}
[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {
    background-color: rgba(255, 255, 255, 0.72) !important;
    border-color: #E2DDD4 !important;
    color: #1F2927 !important;
    transform: translateX(4px);
    box-shadow: 0 3px 10px rgba(31, 41, 39, 0.06) !important;
}
[data-testid="stSidebar"] .stButton > button[kind="secondary"]:active {
    transform: translateX(2px) scale(0.99);
}
/* Active nav link: crisp white rounded pill card matching reference screenshot */
[data-testid="stSidebar"] .stButton > button[kind="primary"] {
    background-color: #FFFFFF !important;
    border: 1px solid #DFDBD2 !important;
    color: #1F2927 !important;
    font-weight: 700 !important;
    box-shadow: 0 3px 10px rgba(31, 41, 39, 0.07) !important;
}
[data-testid="stSidebar"] .stButton > button[kind="primary"]:hover {
    background-color: #FFFFFF !important;
    border-color: #2F4842 !important;
    color: #1F2927 !important;
    transform: translateX(3px);
    box-shadow: 0 5px 14px rgba(47, 72, 66, 0.12) !important;
}

/* Primary & secondary buttons */
.stButton > button[kind="primary"],
.stFormSubmitButton > button[kind="primary"] {
    background-color: #2F4842 !important;
    color: #FFFFFF !important;
    border: 1px solid #2F4842 !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    padding: 0.55rem 1.15rem !important;
    box-shadow: 0 2px 6px rgba(47, 72, 66, 0.18);
    transition: background-color 0.18s ease, transform 0.12s ease;
}
.stButton > button[kind="primary"]:hover,
.stFormSubmitButton > button[kind="primary"]:hover {
    background-color: #233732 !important;
    border-color: #233732 !important;
    transform: translateY(-1px);
}
.stButton > button[kind="secondary"],
.stDownloadButton > button {
    background-color: #FFFFFF !important;
    color: #2F4842 !important;
    border: 1px solid #D7D2C8 !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    transition: border-color 0.18s ease, background-color 0.18s ease;
}
.stButton > button[kind="secondary"]:hover,
.stDownloadButton > button:hover {
    background-color: #F4F2EE !important;
    border-color: #2F4842 !important;
}

/* Form inputs */
.stTextInput input, .stTextArea textarea, div[data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    border: 1px solid #DDD8CE !important;
    border-radius: 10px !important;
    color: #1F2927 !important;
}
.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: #2F4842 !important;
    box-shadow: 0 0 0 2px rgba(47, 72, 66, 0.14) !important;
}

/* Hero banner */
.ee-hero {
    background:
        radial-gradient(circle at 92% 20%, rgba(123, 102, 168, 0.12) 0%, transparent 40%),
        radial-gradient(circle at 98% 95%, rgba(184, 107, 116, 0.14) 0%, transparent 38%),
        #FFFFFF;
    border: 1px solid #E5E1D8;
    border-radius: 18px;
    padding: 1.45rem 1.75rem;
    margin-bottom: 1.25rem;
    box-shadow: 0 2px 10px rgba(31, 41, 39, 0.04);
}
.ee-hero-title {
    font-size: 1.75rem;
    font-weight: 800;
    letter-spacing: -0.025em;
    color: #1F2927;
    margin: 0.15rem 0 0.35rem 0;
}
.ee-hero-sub {
    color: #5D6663;
    font-size: 0.96rem;
    margin: 0;
    line-height: 1.5;
    max-width: 820px;
}

/* Pastel KPI cards matching reference screenshot */
.ee-kpi {
    background: #FFFFFF;
    border: 1px solid #E6E2D9;
    border-radius: 16px;
    padding: 1.1rem 1.25rem;
    box-shadow: 0 2px 8px rgba(31, 41, 39, 0.035);
    transition: transform 0.18s ease, box-shadow 0.18s ease;
    height: 100%;
}
.ee-kpi:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 16px rgba(31, 41, 39, 0.07);
}
.ee-kpi-sage { background: #ECF3EE; border-color: #D7E5DC; }
.ee-kpi-lavender { background: #F1EDF8; border-color: #E0D9EE; }
.ee-kpi-blush { background: #F8EEEF; border-color: #EBD8DA; }
.ee-kpi-sand { background: #F9F2E7; border-color: #ECE0CD; }

.ee-kpi-label {
    font-size: 0.77rem;
    text-transform: uppercase;
    letter-spacing: 0.055em;
    color: #5F6865;
    font-weight: 700;
    margin-bottom: 0.35rem;
}
.ee-kpi-value {
    font-size: 1.85rem;
    font-weight: 800;
    color: #1F2927;
    line-height: 1.15;
    letter-spacing: -0.02em;
}
.ee-kpi-sub {
    font-size: 0.8rem;
    color: #666F6C;
    margin-top: 0.28rem;
    font-weight: 500;
}

/* Crisp white content cards */
.ee-card {
    background: #FFFFFF;
    border: 1px solid #E5E1D8;
    border-radius: 16px;
    padding: 1.25rem 1.4rem;
    margin-bottom: 1rem;
    box-shadow: 0 2px 8px rgba(31, 41, 39, 0.035);
}
.ee-card-sage {
    background: #EEF4F0;
    border: 1px solid #D5E4DA;
}
.ee-card-blush {
    background: #F9EFF0;
    border: 1px solid #EBD7D9;
}
.ee-card-lavender {
    background: #F2EFF9;
    border: 1px solid #DFD9EE;
}
.ee-card-title {
    font-size: 1rem;
    font-weight: 700;
    color: #1F2927;
    margin-bottom: 0.45rem;
}
.ee-muted {
    color: #666F6C;
    font-size: 0.87rem;
}

/* Status pills & badges */
.ee-badge {
    display: inline-block;
    padding: 0.24rem 0.7rem;
    border-radius: 999px;
    font-size: 0.74rem;
    font-weight: 700;
    letter-spacing: 0.02em;
    margin-right: 0.35rem;
}
.ee-badge-live {
    background: #E3F0E8;
    color: #265C47;
    border: 1px solid #C4DFCE;
}
.ee-badge-demo {
    background: #F8EFE0;
    color: #8F5A1E;
    border: 1px solid #EBD7B7;
}
.ee-badge-accent {
    background: #EAEFE9;
    color: #2F4842;
    border: 1px solid #D2DBD4;
}
.ee-badge-danger {
    background: #F9E5E7;
    color: #9C3A45;
    border: 1px solid #ECC8CC;
}
.ee-badge-cyan {
    background: #EEEAF6;
    color: #5C4987;
    border: 1px solid #DCD4EC;
}

/* Evidence quote box */
.ee-quote {
    background: #F7F5F1;
    border-left: 3px solid #7B66A8;
    border-radius: 0 10px 10px 0;
    padding: 0.7rem 0.95rem;
    color: #2D3734;
    font-size: 0.9rem;
    font-style: italic;
    margin: 0.4rem 0 0.75rem 0;
}

/* Criterion score progress bar */
.ee-bar-track {
    width: 100%;
    height: 9px;
    border-radius: 999px;
    background: #EAE6DE;
    overflow: hidden;
    margin: 0.35rem 0 0.5rem 0;
}
.ee-bar-fill {
    height: 100%;
    border-radius: 999px;
}

/* Brand block in sidebar */
.ee-brand {
    display: flex;
    align-items: center;
    gap: 0.7rem;
    padding: 0.25rem 0 0.85rem 0;
    border-bottom: 1px solid #DFDBD2;
    margin-bottom: 0.95rem;
}
.ee-brand-icon {
    width: 40px;
    height: 40px;
    border-radius: 12px;
    background: #2F4842;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 800;
    color: #FFFFFF;
    font-size: 1rem;
    box-shadow: 0 3px 8px rgba(47, 72, 66, 0.22);
}
.ee-brand-name {
    font-size: 1.12rem;
    font-weight: 800;
    color: #1F2927;
    line-height: 1.1;
}
.ee-brand-tag {
    font-size: 0.72rem;
    color: #666F6C;
    font-weight: 500;
}

/* Architecture step chips */
.ee-flow-step {
    background: #FFFFFF;
    border: 1px solid #E3DFD7;
    border-radius: 14px;
    padding: 0.9rem 0.75rem;
    text-align: center;
    font-size: 0.83rem;
    font-weight: 600;
    color: #26312E;
    height: 100%;
    box-shadow: 0 2px 6px rgba(31, 41, 39, 0.03);
}
.ee-flow-num {
    display: inline-block;
    font-size: 0.7rem;
    font-weight: 800;
    color: #2F4842;
    background: #E7EFEA;
    border-radius: 999px;
    padding: 0.14rem 0.55rem;
    margin-bottom: 0.4rem;
}

/* Winner card for Comparison Arena */
.ee-winner-card {
    background: linear-gradient(135deg, #EEF4F0 0%, #F4F0FA 100%);
    border: 1px solid #D5E2DA;
    border-radius: 16px;
    padding: 1.25rem 1.4rem;
    text-align: center;
    height: 100%;
}

/* Override dark-mode inline text colors inside app.py HTML blocks */
.ee-card div[style*="color:#E2E8F0"],
.ee-card div[style*="color:#CBD5E1"],
.ee-card p[style*="color:#E2E8F0"],
.ee-card p[style*="color:#CBD5E1"],
.ee-card li,
.ee-card ul[style*="color:#CBD5E1"] {
    color: #34403C !important;
}
.ee-card div[style*="color:#F8FAFC"],
.ee-card strong[style*="color:#CBD5E1"] {
    color: #1F2927 !important;
}
.ee-card div[style*="color:#FBBF24"] {
    color: #9A6120 !important;
}
.ee-card div[style*="color:#34D399"] {
    color: #2B6B51 !important;
}
.ee-card-title[style*="color:#34D399"] { color: #2B6B51 !important; }
.ee-card-title[style*="color:#F87171"] { color: #A6434E !important; }
.ee-card-title[style*="color:#67E8F9"] { color: #5E4B8B !important; }

/* Streamlit expanders & metrics polish */
[data-testid="stExpander"] {
    background: #FFFFFF;
    border: 1px solid #E5E1D8;
    border-radius: 12px;
}
[data-testid="stMetricValue"] {
    color: #1F2927 !important;
    font-weight: 800;
}
[data-testid="stMetricLabel"] {
    color: #666F6C !important;
}
</style>
"""


def inject_styles() -> None:
    """Inject global soft light SaaS CSS into the Streamlit app."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def render_kpi_card(
    label: str,
    value: str,
    subtitle: str = "",
    value_color: str = "#1F2927",
    tone: str = "",
) -> None:
    """Render a pastel editorial KPI metric tile matching the reference UI."""
    # Map legacy dark-theme accent colors to soft pastel card tints
    tone_class = tone
    resolved_color = value_color
    if not tone_class:
        c_upper = value_color.upper()
        if c_upper in {"#22D3EE", "#2F4842", "#10B981"}:
            tone_class = "ee-kpi-sage"
            resolved_color = "#1F3B34"
        elif c_upper in {"#A5B4FC", "#7B66A8"}:
            tone_class = "ee-kpi-lavender"
            resolved_color = "#4B3B70"
        elif c_upper in {"#FBBF24", "#C28342", "#F59E0B"}:
            tone_class = "ee-kpi-blush"
            resolved_color = "#8E3F49"
        else:
            tone_class = "ee-kpi-sand"
            resolved_color = "#1F2927"

    st.markdown(
        f"""
        <div class="ee-kpi {tone_class}">
            <div class="ee-kpi-label">{label}</div>
            <div class="ee-kpi-value" style="color:{resolved_color};">{value}</div>
            <div class="ee-kpi-sub">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_hero(title: str, subtitle: str, badge_text: str = "") -> None:
    """Render a clean, light editorial page header banner."""
    badge_html = (
        f'<span class="ee-badge ee-badge-accent" style="margin-bottom:0.45rem;">{badge_text}</span>'
        if badge_text
        else ""
    )
    st.markdown(
        f"""
        <div class="ee-hero">
            {badge_html}
            <div class="ee-hero-title">{title}</div>
            <p class="ee-hero-sub">{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
