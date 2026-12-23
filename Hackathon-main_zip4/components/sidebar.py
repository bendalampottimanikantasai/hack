"""Sidebar button navigation (no radio buttons) and status indicator for EduEval AI."""

from __future__ import annotations

import streamlit as st

from gemini_client import get_api_status

PAGES = [
    ("Home Dashboard", "⊞"),
    ("AI Tutor", "✦"),
    ("Evaluate Tutor", "✓"),
    ("Evaluation Report", "▤"),
    ("Analytics", "◔"),
    ("Evaluation History", "⇄"),
    ("About Project", "ⓘ"),
]

VALID_PAGE_NAMES = [p[0] for p in PAGES]


def render_sidebar(total_evaluations: int, avg_score: float) -> str:
    """Render clean button-based sidebar navigation (no radio buttons)."""
    api_status = get_api_status()

    with st.sidebar:
        dot_color = "#22C55E" if api_status["ready"] else "#F59E0B"
        dot_title = "Live Gemini Mode" if api_status["ready"] else "Demo Mode"

        st.markdown(
            f"""
            <div class="ee-brand">
                <div class="ee-brand-icon-wrap">
                    <div class="ee-brand-icon">EE</div>
                    <span class="ee-status-dot" style="background:{dot_color};" title="{dot_title}"></span>
                </div>
                <div>
                    <div class="ee-brand-name">EduEval <span style="color:#2F4842;">AI</span></div>
                    <div class="ee-brand-tag">AI Tutor Quality Inspector</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        current_page = st.session_state.get("nav_page", "Home Dashboard")
        if current_page not in VALID_PAGE_NAMES:
            current_page = "Home Dashboard"

        # Clean button-based navigation list (no st.radio)
        for page_name, icon in PAGES:
            is_active = page_name == current_page
            label = f"{icon}   {page_name}"
            if page_name == "Evaluation History" and total_evaluations > 0:
                label = f"{icon}   {page_name}  ({total_evaluations})"

            if st.button(
                label,
                key=f"nav_btn_{page_name}",
                type="primary" if is_active else "secondary",
                use_container_width=True,
            ):
                if not is_active:
                    st.session_state["nav_page"] = page_name
                    st.rerun()

        st.markdown("<div style='height:0.6rem;'></div>", unsafe_allow_html=True)
        st.divider()

        if api_status["ready"]:
            st.markdown(
                f'<span class="ee-badge ee-badge-live">● Live Gemini Mode</span>'
                f'<div class="ee-muted" style="margin-top:0.28rem;font-size:0.74rem;">Model: <code>{api_status["model"]}</code></div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<span class="ee-badge ee-badge-demo">● Demo Mode Active</span>'
                '<div class="ee-muted" style="margin-top:0.28rem;font-size:0.74rem;">'
                'Add <code>GEMINI_API_KEY</code> in secrets for live AI.</div>',
                unsafe_allow_html=True,
            )

        col1, col2 = st.columns(2)
        with col1:
            st.metric("Sessions", total_evaluations)
        with col2:
            st.metric("Avg", f"{avg_score:.1f}" if total_evaluations else "—")

        st.markdown(
            """
            <div style="font-size:0.76rem;color:#666F6C;line-height:1.45;font-weight:600;padding-top:0.5rem;">
                Better Tutors.<br/>Brighter Learners.
            </div>
            """,
            unsafe_allow_html=True,
        )

    return st.session_state.get("nav_page", "Home Dashboard")
