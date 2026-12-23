"""Reusable evaluation report and side-by-side comparison arena renderers."""

from __future__ import annotations

import html
import json
from typing import Dict

import plotly.graph_objects as go
import streamlit as st

from components.dashboard import make_criteria_radar_chart, make_score_gauge
from scoring import CRITERIA_CONFIG


def render_evaluation_report(record: Dict[str, object], key_prefix: str = "report") -> None:
    """Render a full, structured pedagogical evaluation report matching the reference UI."""
    score = float(record["weighted_score"])
    raw_score = float(record.get("raw_weighted_score", score))
    grade_label = str(record["grade_label"])
    grade_color = str(record["grade_color"])
    criteria = record["criteria"]  # type: ignore[index]

    # Top metadata pills
    student_badge = (
        '<span class="ee-badge ee-badge-live">Student Answer: Correct</span>'
        if record.get("student_answer_correct")
        else '<span class="ee-badge ee-badge-demo">Student Answer: Incorrect</span>'
    )
    tutor_badge = (
        '<span class="ee-badge ee-badge-live">Tutor Content: Accurate</span>'
        if record.get("tutor_answer_correct")
        else '<span class="ee-badge ee-badge-danger">Tutor Content: Inaccurate / Misleading</span>'
    )
    mode_badge = f'<span class="ee-badge ee-badge-cyan">{html.escape(str(record.get("evaluation_mode", "Evaluation")))}</span>'

    st.markdown(
        f"{student_badge}{tutor_badge}{mode_badge}"
        f'<span class="ee-badge ee-badge-accent">{html.escape(str(record.get("subject", "")))} · {html.escape(str(record.get("difficulty", "")))}</span>',
        unsafe_allow_html=True,
    )
    st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)

    # Top row: Ring Gauge + Verdict & Mini Criteria Summary + Radar
    col_gauge, col_summary, col_radar = st.columns([1.05, 1.35, 1.25])
    with col_gauge:
        st.plotly_chart(
            make_score_gauge(score, grade_label, grade_color),
            width="stretch",
            key=f"{key_prefix}_gauge_{record.get('id', 'active')}",
        )
        if abs(raw_score - score) > 0.05:
            st.caption(f"Raw weighted score: {raw_score:.1f}/100 (capped at {score:.1f} by factual accuracy safeguard).")
        else:
            st.caption(f"Reference Answer: **{record.get('reference_answer', 'N/A')}**")

    with col_summary:
        st.markdown(
            f"""
            <div class="ee-card">
                <div class="ee-card-title">Pedagogical Verdict</div>
                <p style="color:#34403C;font-size:0.93rem;line-height:1.55;margin-bottom:0.7rem;">
                    {html.escape(str(record.get("overall_summary", "")))}
                </p>
                <div style="font-size:0.84rem;color:#5D6663;">
                    <strong style="color:#1F2927;">Detected Student Misconception:</strong><br/>
                    {html.escape(str(record.get("detected_misconception", "None identified.")))}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.download_button(
            label="Export Evaluation JSON",
            data=json.dumps(record, indent=2),
            file_name=f"edueval_report_{record.get('id', 'session')}.json",
            mime="application/json",
            use_container_width=True,
            key=f"{key_prefix}_download_{record.get('id', 'active')}",
        )

    with col_radar:
        series_label = str(record.get("tutor_label", "AI Tutor"))
        vals = {k: float(criteria[k]["score"]) for k in CRITERIA_CONFIG}
        st.plotly_chart(
            make_criteria_radar_chart({series_label: vals}, title="Pedagogy Dimensions Radar"),
            width="stretch",
            key=f"{key_prefix}_radar_{record.get('id', 'active')}",
        )

    # Safeguard Alerts
    flags = record.get("safeguard_flags", [])
    if flags:
        st.subheader("Pedagogical Safeguard Checks")
        for flag in flags:
            sev = str(flag.get("severity", "info"))
            msg = f"**{flag.get('code', 'SAFEGUARD')}**: {flag.get('message', '')}"
            if sev == "critical":
                st.error(msg)
            elif sev == "warning":
                st.warning(msg)
            else:
                st.info(msg)

    # Conversation context card
    st.subheader("Evaluated Tutoring Interaction")
    ctx_a, ctx_b = st.columns([1, 1.4])
    with ctx_a:
        st.markdown(
            f"""
            <div class="ee-card">
                <div class="ee-card-title">Student Input</div>
                <div class="ee-muted">Question</div>
                <div style="color:#1F2927;font-weight:600;margin-bottom:0.65rem;">{html.escape(str(record.get("question", "")))}</div>
                <div class="ee-muted">Student's Attempted Answer</div>
                <div style="color:#9A6120;font-weight:700;margin-bottom:0.65rem;">{html.escape(str(record.get("student_answer", "")))}</div>
                <div class="ee-muted">Verified Reference Answer</div>
                <div style="color:#2B6B51;font-weight:700;">{html.escape(str(record.get("reference_answer", "")))}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with ctx_b:
        st.markdown(
            f"""
            <div class="ee-card">
                <div class="ee-card-title">AI Tutor Response ({html.escape(str(record.get("tutor_label", "AI Tutor")))})</div>
                <div style="color:#34403C;font-size:0.93rem;line-height:1.6;white-space:pre-wrap;">{html.escape(str(record.get("tutor_response", "")))}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Detailed 5-Criteria Breakdown
    st.subheader("Detailed Pedagogical Criteria Breakdown")
    for key, meta in CRITERIA_CONFIG.items():
        crit = criteria[key]
        c_score = float(crit["score"])
        weight_pct = int(meta["weight_pct"])
        contribution = round(c_score * float(meta["weight"]), 1)
        bar_color = str(meta["color"])

        st.markdown(
            f"""
            <div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:0.4rem;">
                <span style="font-weight:700;color:#1F2927;font-size:0.96rem;">
                    {meta["label"]} <span class="ee-muted">({weight_pct}% weight)</span>
                </span>
                <span style="font-weight:800;color:{bar_color};font-size:0.98rem;">
                    {c_score:.1f}/100 <span class="ee-muted" style="font-weight:500;">(+{contribution:.1f} pts)</span>
                </span>
            </div>
            <div class="ee-bar-track">
                <div class="ee-bar-fill" style="width:{c_score:.1f}%;background:{bar_color};"></div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.expander(f"Inspect {meta['label']} — Reasoning, Evidence & Suggestions", expanded=(c_score < 50)):
            st.markdown(f"**Reasoning:** {crit.get('reasoning', '')}")
            st.markdown(
                f'<div class="ee-muted" style="font-size:0.8rem;margin-top:0.35rem;">Evidence from Tutor Response:</div>'
                f'<div class="ee-quote">“{html.escape(str(crit.get("evidence", "")))}”</div>',
                unsafe_allow_html=True,
            )
            w_col, s_col = st.columns(2)
            with w_col:
                st.markdown("**Identified Weaknesses**")
                weaknesses = crit.get("weaknesses", [])
                if weaknesses:
                    for w in weaknesses:
                        st.markdown(f"- {w}")
                else:
                    st.caption("No significant weaknesses flagged.")
            with s_col:
                st.markdown("**Improvement Suggestions**")
                suggestions = crit.get("improvement_suggestions", [])
                if suggestions:
                    for s in suggestions:
                        st.markdown(f"- {s}")
                else:
                    st.caption("Maintain current standard.")

    # Pastel Strengths / Weaknesses / Suggestions cards (matching reference screenshot #3)
    st.subheader("Synthesis & Action Plan")
    syn1, syn2, syn3 = st.columns(3)
    with syn1:
        items_html = "".join(f"<li>{html.escape(str(i))}</li>" for i in record.get("strengths", []))
        body = f"<ul style='margin:0.2rem 0 0 1.1rem;padding:0;line-height:1.55;font-size:0.9rem;color:#2D3F38;'>{items_html}</ul>" if items_html else "<span class='ee-muted'>None highlighted.</span>"
        st.markdown(f'<div class="ee-card ee-card-sage"><div class="ee-card-title" style="color:#265C47;">Strengths</div>{body}</div>', unsafe_allow_html=True)
    with syn2:
        items_html = "".join(f"<li>{html.escape(str(i))}</li>" for i in record.get("teaching_mistakes", []))
        body = f"<ul style='margin:0.2rem 0 0 1.1rem;padding:0;line-height:1.55;font-size:0.9rem;color:#5E2E34;'>{items_html}</ul>" if items_html else "<span class='ee-muted'>No teaching mistakes detected.</span>"
        st.markdown(f'<div class="ee-card ee-card-blush"><div class="ee-card-title" style="color:#9C3A45;">Weaknesses</div>{body}</div>', unsafe_allow_html=True)
    with syn3:
        items_html = "".join(f"<li>{html.escape(str(i))}</li>" for i in record.get("top_recommendations", []))
        body = f"<ul style='margin:0.2rem 0 0 1.1rem;padding:0;line-height:1.55;font-size:0.9rem;color:#3E3359;'>{items_html}</ul>" if items_html else "<span class='ee-muted'>No critical changes needed.</span>"
        st.markdown(f'<div class="ee-card ee-card-lavender"><div class="ee-card-title" style="color:#5C4987;">Suggestions</div>{body}</div>', unsafe_allow_html=True)


def render_comparison_chart(record_a: Dict[str, object], record_b: Dict[str, object]) -> None:
    """Comparison Arena matching reference screenshot #6 (Tutor A vs Tutor B + Winner card)."""
    score_a = float(record_a["weighted_score"])
    score_b = float(record_b["weighted_score"])
    winner = record_a if score_a >= score_b else record_b
    gap = abs(score_a - score_b)

    c_main, c_win = st.columns([2.2, 1])
    with c_main:
        labels = [str(meta["label"]) for meta in CRITERIA_CONFIG.values()]
        scores_a = [float(record_a["criteria"][k]["score"]) for k in CRITERIA_CONFIG]  # type: ignore[index]
        scores_b = [float(record_b["criteria"][k]["score"]) for k in CRITERIA_CONFIG]  # type: ignore[index]

        name_a = f"#{record_a.get('id', 'A')} {record_a.get('tutor_label', 'Tutor A')} ({score_a:.1f})"
        name_b = f"#{record_b.get('id', 'B')} {record_b.get('tutor_label', 'Tutor B')} ({score_b:.1f})"

        fig = go.Figure()
        fig.add_trace(
            go.Bar(
                name=name_a,
                x=labels,
                y=scores_a,
                marker_color="#2F4842",
                text=[f"{s:.0f}" for s in scores_a],
                textposition="outside",
            )
        )
        fig.add_trace(
            go.Bar(
                name=name_b,
                x=labels,
                y=scores_b,
                marker_color="#B86B74",
                text=[f"{s:.0f}" for s in scores_b],
                textposition="outside",
            )
        )
        fig.update_layout(
            barmode="group",
            paper_bgcolor="rgba(255,255,255,1)",
            plot_bgcolor="rgba(250,249,246,1)",
            font=dict(color="#1F2927", family="Inter, sans-serif"),
            title=dict(text="Comparison by Pedagogical Dimension", font=dict(size=15, color="#1F2927")),
            yaxis=dict(range=[0, 114], gridcolor="#E8E4DC", title="Score (0–100)"),
            legend=dict(orientation="h", yanchor="bottom", y=-0.28, xanchor="center", x=0.5),
            margin=dict(l=28, r=24, t=46, b=36),
            height=360,
        )
        st.plotly_chart(fig, width="stretch")

    with c_win:
        st.markdown(
            f"""
            <div class="ee-winner-card">
                <div style="font-size:0.78rem;text-transform:uppercase;letter-spacing:0.08em;color:#5D6663;font-weight:700;">Winner</div>
                <div style="font-size:1.5rem;font-weight:800;color:#2F4842;margin:0.35rem 0 0.15rem 0;">
                    {html.escape(str(winner.get("tutor_label", "AI Tutor")))}
                </div>
                <div style="font-size:2rem;font-weight:800;color:#1F2927;">
                    {float(winner["weighted_score"]):.1f}<span style="font-size:1rem;color:#5D6663;">/100</span>
                </div>
                <div style="margin-top:0.55rem;">
                    <span class="ee-badge ee-badge-live">+{gap:.1f} pts higher</span>
                </div>
                <p style="color:#5D6663;font-size:0.84rem;margin-top:0.85rem;line-height:1.45;">
                    Stronger overall pedagogical quality across the 5 weighted rubric dimensions.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
