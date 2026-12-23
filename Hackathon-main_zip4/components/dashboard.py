"""Interactive Plotly visualizations styled for EduEval AI's soft light SaaS theme."""

from __future__ import annotations

from typing import Dict, List

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from scoring import CRITERIA_CONFIG

PLOT_LAYOUT = dict(
    paper_bgcolor="rgba(255,255,255,1)",
    plot_bgcolor="rgba(250,249,246,1)",
    font=dict(color="#2D3734", family="Inter, sans-serif"),
    margin=dict(l=28, r=24, t=46, b=34),
)

PALETTE = ["#7B66A8", "#3E7C64", "#B86B74", "#C28342", "#2F4842"]


def make_criteria_bar_chart(criteria_avgs: Dict[str, float], title: str = "Average Score by Pedagogical Criterion") -> go.Figure:
    """Horizontal bar chart showing average score per criterion with weights."""
    rows = []
    for key, meta in CRITERIA_CONFIG.items():
        rows.append(
            {
                "Criterion": f"{meta['label']} ({meta['weight_pct']}%)",
                "Score": float(criteria_avgs.get(key, 0.0)),
                "Color": str(meta["color"]),
            }
        )
    df = pd.DataFrame(rows)
    fig = go.Figure(
        go.Bar(
            x=df["Score"],
            y=df["Criterion"],
            orientation="h",
            marker=dict(color=df["Color"], line=dict(width=0)),
            text=[f"{v:.1f}" for v in df["Score"]],
            textposition="outside",
            textfont=dict(color="#1F2927", size=12),
            hovertemplate="%{y}: <b>%{x:.1f}/100</b><extra></extra>",
        )
    )
    fig.update_layout(
        **PLOT_LAYOUT,
        title=dict(text=title, font=dict(size=15, color="#1F2927")),
        xaxis=dict(range=[0, 114], gridcolor="#E8E4DC", title="Score (0–100)"),
        yaxis=dict(autorange="reversed", title=""),
        height=320,
    )
    return fig


def make_criteria_radar_chart(
    series: Dict[str, Dict[str, float]],
    title: str = "Pedagogy Dimensions Radar",
) -> go.Figure:
    """Radar chart comparing one or more evaluation records across the 5 criteria."""
    if not series:
        fig = go.Figure()
        fig.update_layout(**PLOT_LAYOUT, title=dict(text=title, font=dict(size=15, color="#1F2927")), height=360)
        return fig
    categories = [str(meta["label"]) for meta in CRITERIA_CONFIG.values()]

    fig = go.Figure()
    for idx, (label, values_map) in enumerate(series.items()):
        r_vals = [float(values_map.get(k, 0.0)) for k in CRITERIA_CONFIG]
        r_vals.append(r_vals[0])
        theta_vals = categories + [categories[0]]
        color = PALETTE[idx % len(PALETTE)]
        fig.add_trace(
            go.Scatterpolar(
                r=r_vals,
                theta=theta_vals,
                fill="toself",
                name=label,
                line=dict(color=color, width=2.4),
                opacity=0.72,
            )
        )

    fig.update_layout(
        **PLOT_LAYOUT,
        title=dict(text=title, font=dict(size=15, color="#1F2927")),
        polar=dict(
            bgcolor="#FAF9F6",
            radialaxis=dict(
                visible=True,
                range=[0, 100],
                gridcolor="#E2DDD4",
                tickfont=dict(size=10, color="#6B7370"),
            ),
            angularaxis=dict(
                gridcolor="#E2DDD4",
                tickfont=dict(size=11, color="#2D3734"),
            ),
        ),
        legend=dict(orientation="h", yanchor="bottom", y=-0.22, xanchor="center", x=0.5),
        height=360,
    )
    return fig


def make_score_trend_chart(records: List[Dict[str, object]]) -> go.Figure:
    """Soft lavender line chart tracking weighted pedagogical scores over evaluation sessions."""
    if not records:
        fig = go.Figure()
        fig.update_layout(
            **PLOT_LAYOUT,
            title=dict(text="Evaluation Performance Across Sessions", font=dict(size=15, color="#1F2927")),
            height=330,
        )
        return fig
    ordered = sorted(records, key=lambda r: (str(r.get("created_at", "")), int(r.get("id", 0))))
    df = pd.DataFrame(
        [
            {
                "Session": f"#{r.get('id', i+1)} · {str(r.get('tutor_label', 'Tutor'))[:18]}",
                "Timestamp": str(r.get("created_at", "")),
                "Score": float(r["weighted_score"]),
                "Grade": str(r.get("grade_label", "")),
                "Question": str(r.get("question", ""))[:42],
            }
            for i, r in enumerate(ordered)
        ]
    )
    fig = go.Figure(
        go.Scatter(
            x=df["Session"],
            y=df["Score"],
            mode="lines+markers",
            fill="tozeroy",
            fillcolor="rgba(123, 102, 168, 0.14)",
            line=dict(color="#7B66A8", width=3, shape="spline"),
            marker=dict(
                size=10,
                color="#2F4842",
                line=dict(color="#FFFFFF", width=2),
            ),
            customdata=df[["Grade", "Question", "Timestamp"]],
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Weighted Score: <b>%{y:.1f}/100</b><br>"
                "Grade: %{customdata[0]}<br>"
                "Question: %{customdata[1]}<br>"
                "Time: %{customdata[2]}<extra></extra>"
            ),
        )
    )
    fig.add_hline(
        y=75,
        line_dash="dash",
        line_color="rgba(62, 124, 100, 0.55)",
        annotation_text="Proficient (75)",
        annotation_position="top left",
        annotation_font=dict(color="#2F6650", size=11),
    )
    fig.update_layout(
        **PLOT_LAYOUT,
        title=dict(text="Evaluation Performance Across Sessions", font=dict(size=15, color="#1F2927")),
        yaxis=dict(range=[0, 105], gridcolor="#E8E4DC", title="Weighted Score"),
        xaxis=dict(gridcolor="#EFECE6", tickangle=-18),
        height=330,
    )
    return fig


def make_mistakes_bar_chart(mistake_counts: Dict[str, int]) -> go.Figure:
    """Bar chart of most frequently detected teaching mistakes."""
    if not mistake_counts:
        fig = go.Figure()
        fig.update_layout(**PLOT_LAYOUT, title="Frequently Detected Teaching Mistakes", height=280)
        return fig

    sorted_items = sorted(mistake_counts.items(), key=lambda x: x[1], reverse=True)[:8]
    labels = [item[0][:55] + ("…" if len(item[0]) > 55 else "") for item in sorted_items]
    counts = [item[1] for item in sorted_items]

    fig = go.Figure(
        go.Bar(
            x=counts,
            y=labels,
            orientation="h",
            marker=dict(color="#B86B74"),
            text=counts,
            textposition="outside",
            textfont=dict(color="#1F2927"),
            hovertemplate="%{y}<br>Occurrences: <b>%{x}</b><extra></extra>",
        )
    )
    fig.update_layout(
        **PLOT_LAYOUT,
        title=dict(text="Frequently Detected Teaching Mistakes", font=dict(size=15, color="#1F2927")),
        xaxis=dict(title="Frequency", gridcolor="#E8E4DC", dtick=1),
        yaxis=dict(autorange="reversed", title=""),
        height=320,
    )
    return fig


def make_subject_breakdown_chart(records: List[Dict[str, object]]) -> go.Figure:
    """Grouped bar chart of average weighted score by subject."""
    if not records:
        fig = go.Figure()
        fig.update_layout(
            **PLOT_LAYOUT,
            title=dict(text="Average Pedagogical Score by Subject", font=dict(size=15, color="#1F2927")),
            height=320,
        )
        return fig
    df = pd.DataFrame(
        [
            {
                "Subject": str(r["subject"]),
                "Score": float(r["weighted_score"]),
            }
            for r in records
        ]
    )
    grouped = df.groupby("Subject", as_index=False)["Score"].mean().sort_values("Score", ascending=False)
    fig = px.bar(
        grouped,
        x="Subject",
        y="Score",
        color="Score",
        color_continuous_scale=["#B86B74", "#C28342", "#7B66A8", "#3E7C64"],
        range_color=[0, 100],
        text_auto=".1f",
    )
    fig.update_layout(
        **PLOT_LAYOUT,
        title=dict(text="Average Pedagogical Score by Subject", font=dict(size=15, color="#1F2927")),
        yaxis=dict(range=[0, 108], gridcolor="#E8E4DC"),
        xaxis=dict(title=""),
        coloraxis_showscale=False,
        height=320,
    )
    return fig


def make_score_gauge(score: float, grade_label: str, color: str) -> go.Figure:
    """Soft ring gauge for an individual evaluation report."""
    ring_color = "#2F4842" if score >= 75 else ("#C28342" if score >= 50 else "#B86B74")
    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            number=dict(suffix="/100", font=dict(size=32, color="#1F2927")),
            title=dict(text=f"Overall Score · {grade_label}", font=dict(size=14, color="#5D6663")),
            gauge=dict(
                axis=dict(range=[0, 100], tickcolor="#8B9390", tickfont=dict(size=10, color="#6B7370")),
                bar=dict(color=ring_color, thickness=0.28),
                bgcolor="#EDEAE3",
                borderwidth=0,
                steps=[
                    dict(range=[0, 40], color="#F6E6E8"),
                    dict(range=[40, 60], color="#F8EEE1"),
                    dict(range=[60, 75], color="#F2EEF7"),
                    dict(range=[75, 100], color="#E6F0EA"),
                ],
            ),
        )
    )
    fig.update_layout(
        paper_bgcolor="rgba(255,255,255,1)",
        font=dict(color="#1F2927", family="Inter, sans-serif"),
        margin=dict(l=18, r=18, t=40, b=12),
        height=245,
    )
    return fig
