import csv
import io
import json
import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import engine as E
import llm

st.set_page_config(page_title="PedagoScope", page_icon="🌿", layout="wide")
E.init()
S = st.session_state

SUBJECTS = [
    "Mathematics",
    "Physics",
    "Chemistry",
    "Biology",
    "Computer Science",
    "English",
    "History",
    "General",
]
USER_PAGES = [
    "Dashboard",
    "Evaluate Tutor",
    "Insights",
    "Bulk Evaluation",
    "API Integration",
    "Comparison Arena",
    "Response Improvement",
    "Settings",
]
SAMPLE = """Student: I solved 2x + 6 = 14 and got x = 10.
Tutor: Good try! Check the step where you moved the 6. You added it, but what undoes +6? Try that first, then tell me what 2x equals."""

PLOT_STYLE = dict(
    paper_bgcolor="rgba(255,255,255,1)",
    plot_bgcolor="rgba(248,250,250,1)",
    font=dict(color="#1f2d2a", family="Inter, sans-serif"),
    margin=dict(l=16, r=16, t=38, b=24),
)

st.markdown(
    """<style>
.stApp { background: #f5f7f8; }
[data-testid=stSidebar] { background: #0f262b; }
[data-testid=stSidebar] * { color: #ffffff; }
[data-testid=stSidebar] button { background: transparent; border: 0; justify-content: flex-start; border-radius: 10px; }
[data-testid=stSidebar] button:hover { background: rgba(255,255,255,0.1); }
[data-testid=stSidebar] button[kind=primary] { background: #1f5c48 !important; font-weight: 600; }
.stMain button[kind=primary] { background: #154736; border-color: #154736; color: #fff; }
.stMain button[kind=primary]:hover { background: #0f3629; border-color: #0f3629; }
[data-testid=stVerticalBlockBorderWrapper], [data-testid=stMetric] { background: #fff; border-radius: 12px; }
[data-testid=stMetric] { padding: 14px; border: 1px solid #e3e8e8; }
.ps-badge { display: inline-block; padding: 3px 10px; border-radius: 999px; font-size: 0.74rem; font-weight: 700; letter-spacing: 0.04em; }
.ps-admin { background: #fef3c7; color: #92400e; border: 1px solid #f59e0b; }
.ps-user { background: #d1fae5; color: #065f46; border: 1px solid #10b981; }
.ps-live { background: #d1fae5; color: #065f46; }
.ps-off { background: #fef3c7; color: #92400e; }
.ps-card-head { font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.06em; color: #52635e; font-weight: 700; margin-bottom: 4px; }
</style>""",
    unsafe_allow_html=True,
)


def go_to(page: str, result=None) -> None:
    S.page = page
    if result is not None:
        S.result = result


def history() -> list:
    return E.user_evals(S.user)


def role_badge(role: str) -> str:
    if role == "admin":
        return '<span class="ps-badge ps-admin">ADMIN</span>'
    return '<span class="ps-badge ps-user">USER</span>'


def model_status_badge() -> str:
    info = E.get_api_status()
    if info["ready"]:
        return f'<span class="ps-badge ps-live">● Live · {info["provider"]} ({info["model"]})</span>'
    return f'<span class="ps-badge ps-off">● Offline Fallback ({info["provider"]})</span>'


def header(title: str, sub: str) -> None:
    role = S.get("role", E.get_role(S.user) or "user")
    a, b, c = st.columns([6, 1, 2.3])
    a.header(title)
    a.caption(sub)
    with b.popover("🔔"):
        records = E.all_evals_records() if role == "admin" else history()
        low = [r for r in records if float(r.get("score", 0)) < 65]
        st.write(f"**{len(low)}** evaluation(s) need review (< 65).")
        for r in low[:5]:
            st.caption(f"• {r.get('tutor', 'Tutor')} ({r.get('score', 0)}) — {r.get('subject', '')}")
    c.markdown(
        f"<div style='text-align:right;padding-top:12px;'>"
        f"<strong>👤 {S.user}</strong> &nbsp; {role_badge(role)}<br>"
        f"{model_status_badge()}</div>",
        unsafe_allow_html=True,
    )


def login() -> None:
    _, c, _ = st.columns([1, 1.35, 1])
    with c:
        st.markdown("<div style='height:1.5rem;'></div>", unsafe_allow_html=True)
        st.title("🌿 PedagoScope")
        st.caption("AI Tutor Quality Inspector — Role-Based Platform")
        has_admin = E.has_admin()
        if not has_admin:
            st.info(
                "First-time setup: No accounts exist yet. Use **Create account** below "
                "to create the initial **Admin** account."
            )

        user_tab, admin_tab, signup_tab = st.tabs(["👤 User Login", "🛡️ Admin Login", "➕ Create Account"])

        with user_tab, st.form("user_login_form"):
            st.subheader("User Dashboard Sign In")
            st.caption("Access your tutor evaluations, insights, bulk uploads, and improvement tools.")
            n = st.text_input("Username", key="ul_name").strip()
            p = st.text_input("Password", type="password", key="ul_pw")
            if st.form_submit_button("Sign in as User →", type="primary", use_container_width=True):
                ok, msg_or_name, role = E.authenticate(n, p, required_role="user")
                if not ok:
                    st.error(msg_or_name)
                else:
                    S.user = msg_or_name
                    S.role = role
                    S.page = "Dashboard"
                    st.rerun()

        with admin_tab, st.form("admin_login_form"):
            st.subheader("Admin Dashboard Sign In")
            st.caption("Manage user accounts, roles, model configuration, and platform-wide evaluations.")
            n = st.text_input("Admin Username", key="al_name").strip()
            p = st.text_input("Password", type="password", key="al_pw")
            if st.form_submit_button("Sign in as Admin →", type="primary", use_container_width=True):
                ok, msg_or_name, role = E.authenticate(n, p, required_role="admin")
                if not ok:
                    st.error(msg_or_name)
                else:
                    S.user = msg_or_name
                    S.role = role
                    S.page = "Admin Dashboard"
                    st.rerun()

        with signup_tab, st.form("signup_form"):
            st.subheader("Create Account")
            if not has_admin:
                st.caption("The first registered account will be granted the **Admin** role automatically.")
            else:
                st.caption("New self-service accounts receive the **User** role. Admins can promote roles later.")
            n = st.text_input("Choose Username", key="su_name").strip()
            p = st.text_input("Choose Password (min 6 chars)", type="password", key="su_pw")
            p2 = st.text_input("Confirm Password", type="password", key="su_pw2")
            if st.form_submit_button("Create Account", type="primary", use_container_width=True):
                if p != p2:
                    st.error("Passwords do not match.")
                else:
                    intended_role = "admin" if not has_admin else "user"
                    err = E.register(n, p, role=intended_role)
                    if err:
                        st.error(err)
                    else:
                        actual_role = E.get_role(n) or "user"
                        S.user = n
                        S.role = actual_role
                        S.page = "Admin Dashboard" if actual_role == "admin" else "Dashboard"
                        st.rerun()


def dashboard() -> None:
    header("User Dashboard", "Track your evaluations, trends, and tutoring insights.")
    h = history()
    ins = E.compute_insights(h)
    cols = st.columns(4)
    cols[0].metric("✅ Total Evaluations", len(h))
    cols[1].metric(
        "🏆 Average Score",
        f"{ins['avg_score']:.1f}/100" if h else "—",
        delta=f"{ins['trend_delta']:+.1f} trend" if len(h) >= 2 else None,
    )
    cols[2].metric("👥 Tutors Evaluated", len({r["tutor"] for r in h}))
    cols[3].metric("⚠️ Need Improvement", ins["needs_review"])

    a, b = st.columns([2.2, 1])
    with a.container(border=True):
        st.subheader("Evaluation Performance")
        if h:
            recent = list(reversed(h[:16]))
            fig = go.Figure(
                go.Scatter(
                    x=[f"{r.get('at', '')[5:16]} · {r.get('tutor', '')[:12]}" for r in recent],
                    y=[float(r.get("score", 0)) for r in recent],
                    mode="lines+markers",
                    fill="tozeroy",
                    fillcolor="rgba(31, 111, 82, 0.14)",
                    line=dict(color="#1f6f52", width=3),
                    marker=dict(size=8, color="#0f262b"),
                )
            )
            fig.add_hline(y=65, line_dash="dash", line_color="#d97706", annotation_text="Good (65)")
            fig.update_layout(**PLOT_STYLE, height=260, yaxis=dict(range=[0, 105], title="Score"))
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No evaluations yet. Run your first tutor evaluation to unlock charts and insights.")
    with b.container(border=True):
        st.subheader("Quick Actions")
        st.button("Evaluate Tutor →", type="primary", use_container_width=True, on_click=go_to, args=("Evaluate Tutor",))
        for label, page in [
            ("💡 Open Insights", "Insights"),
            ("📂 Bulk Upload", "Bulk Evaluation"),
            ("⚖️ Compare Tutors", "Comparison Arena"),
            ("✨ Improve Response", "Response Improvement"),
            ("🔌 Connect Tutor API", "API Integration"),
            ("⚙️ Settings", "Settings"),
        ]:
            st.button(label, use_container_width=True, on_click=go_to, args=(page,))

    if h:
        c1, c2 = st.columns([1.4, 1])
        with c1.container(border=True):
            st.subheader("Average by Pedagogy Dimension")
            dims_df = pd.DataFrame(
                [{"Dimension": d, "Average": ins["dim_avgs"][d]} for d in E.DIMS]
            )
            fig_bar = px.bar(
                dims_df,
                x="Average",
                y="Dimension",
                orientation="h",
                color="Average",
                color_continuous_scale=["#b86b74", "#c28342", "#1f6f52"],
                range_color=[0, 100],
                text_auto=".1f",
            )
            fig_bar.update_layout(
                **PLOT_STYLE,
                height=300,
                xaxis=dict(range=[0, 110]),
                yaxis=dict(autorange="reversed", title=""),
                coloraxis_showscale=False,
            )
            st.plotly_chart(fig_bar, use_container_width=True)
        with c2.container(border=True):
            st.subheader("Quick Insights")
            st.write(ins["executive_summary"])
            st.success(f"**Strongest:** {ins['strongest_dim'][0]} ({ins['strongest_dim'][1]:.1f}/100)")
            st.warning(f"**Needs Focus:** {ins['weakest_dim'][0]} ({ins['weakest_dim'][1]:.1f}/100)")
            st.button("View Full Insights →", use_container_width=True, on_click=go_to, args=("Insights",))

    with st.container(border=True):
        st.subheader("Recent Evaluation History")
        if h:
            st.dataframe(
                pd.DataFrame(
                    [
                        {
                            "ID": r.get("id", ""),
                            "Date & Time": str(r.get("at", "")).replace("T", " "),
                            "Tutor": r.get("tutor", ""),
                            "Subject": r.get("subject", ""),
                            "Score": r.get("score", 0),
                            "Status": E.status(float(r.get("score", 0))),
                            "Model": r.get("mode", ""),
                        }
                        for r in h
                    ]
                ),
                hide_index=True,
                use_container_width=True,
                height=240,
            )
            i = st.selectbox(
                "Open a past result",
                range(len(h)),
                format_func=lambda idx: f"{h[idx].get('at', '')} · {h[idx].get('tutor', '')} · {h[idx].get('score', 0)}/100",
            )
            b1, b2 = st.columns([1, 5])
            b1.button("View Result", type="primary", on_click=go_to, args=("Results", h[i]))
        else:
            st.caption("Your saved evaluations will appear here.")


def evaluate() -> None:
    header("Evaluate Tutor", "Paste a student–tutor conversation to inspect its pedagogical quality.")
    api = E.get_api_status()
    if not api["ready"]:
        st.info(
            f"Running in offline keyword-rule mode ({api['reason']}). "
            "Ask an Admin to configure an API key in **Settings** for live AI evaluation."
        )
    a, b = st.columns([2.5, 1])
    with a.container(border=True):
        subject = st.selectbox("Subject", SUBJECTS)
        tutor = st.text_input("Tutor name", "MathGPT")
        st.text_area(
            "Conversation Input",
            key="conv",
            height=230,
            placeholder="Student: I don't understand quadratic equations.\nTutor: Let me explain step by step...",
        )
        x, y, z = st.columns(3)
        x.button("▷ Try Sample Conversation", use_container_width=True, on_click=lambda: S.update(conv=SAMPLE))
        y.button("🗑 Clear", use_container_width=True, on_click=lambda: S.update(conv=""))
        if z.button("Evaluate Conversation →", type="primary", use_container_width=True):
            try:
                with st.spinner("Evaluating tutoring quality..."):
                    r = E.evaluate(S.get("conv", ""), subject, tutor, S.user)
                go_to("Results", r)
                st.rerun()
            except ValueError as e:
                st.error(str(e))
    with b.container(border=True):
        st.subheader("Evaluation Guidelines")
        st.markdown(
            "✅ Start lines with `Student:` and `Tutor:` (also accepts `User:`, `Assistant:`, `Teacher:`, `AI:`)\n\n"
            "✅ Include the complete exchange with explanation, hints, or questions\n\n"
            "✅ Select the matching subject for accurate grading and insights"
        )


def results() -> None:
    r = S.get("result")
    if not r:
        st.info("No evaluation selected yet.")
        st.button("Go to Dashboard", on_click=go_to, args=("Dashboard",))
        return
    s = r["scores"]
    header("Evaluation Results", f"{r.get('tutor', 'Tutor')} · {r.get('subject', 'General')} · {r.get('mode', '')}")
    if r.get("note"):
        st.warning(f"{r['note']} (Offline estimate used where live model output was unavailable.)")

    a, b, c = st.columns([1, 2.1, 1.6])
    with a.container(border=True):
        score = float(r["score"])
        ring = go.Figure(
            go.Pie(
                values=[score, max(0, 100 - score)],
                hole=0.78,
                sort=False,
                textinfo="none",
                marker_colors=["#1f6f52" if score >= 65 else "#b86b74", "#e3eae7"],
            )
        )
        ring.update_layout(
            height=210,
            showlegend=False,
            margin=dict(l=0, r=0, t=0, b=0),
            annotations=[dict(text=f"<b>{score:.1f}</b><br>/100", showarrow=False, font_size=24)],
        )
        st.plotly_chart(ring, use_container_width=True)
        st.success(E.status(score)) if score >= 65 else st.error(E.status(score))
    with b:
        if r.get("summary"):
            with st.container(border=True):
                st.markdown("<div class='ps-card-head'>Pedagogical Verdict</div>", unsafe_allow_html=True)
                st.write(r["summary"])
        grid = st.columns(4)
        for i, k in enumerate(E.DIMS):
            grid[i % 4].metric(k, f"{float(s.get(k, 0)):.0f}")
    with c.container(border=True):
        radar = go.Figure(
            go.Scatterpolar(
                r=[float(s.get(k, 0)) for k in E.DIMS] + [float(s.get(E.DIMS[0], 0))],
                theta=E.DIMS + E.DIMS[:1],
                fill="toself",
                fillcolor="rgba(31, 111, 82, 0.2)",
                line_color="#1f6f52",
            )
        )
        radar.update_layout(height=300, polar_radialaxis_range=[0, 100], margin=dict(l=55, r=55, t=25, b=25))
        st.plotly_chart(radar, use_container_width=True)

    order = sorted(E.DIMS, key=lambda k: float(s.get(k, 0)), reverse=True)
    strengths = r.get("strengths") or [f"Strong {k} ({float(s.get(k, 0)):.0f}/100)" for k in order[:3]]
    weaknesses = r.get("weaknesses") or [f"Needs work on {k} ({float(s.get(k, 0)):.0f}/100)" for k in order[-3:]]
    suggestions = r.get("suggestions") or [f"Improve {k.lower()}." for k in order[-2:]]

    x, y, z = st.columns(3)
    x.success("**Strengths**\n\n" + "\n\n".join(f"✔ {item}" for item in strengths))
    y.error("**Areas for Improvement**\n\n" + "\n\n".join(f"▲ {item}" for item in weaknesses))
    z.info("**Actionable Suggestions**\n\n" + "\n\n".join(f"→ {item}" for item in suggestions))

    b1, b2, b3 = st.columns([1.4, 1.4, 4])
    b1.button("✨ Improve this response", type="primary", on_click=go_to, args=("Response Improvement",))
    b2.button("💡 View Insights", on_click=go_to, args=("Insights",))


def insights() -> None:
    is_adm = S.get("role") == "admin"
    header("Insights", "Deep pedagogical analytics and AI-generated coaching insights.")

    scope = "My Evaluations"
    if is_adm:
        scope = st.radio(
            "Data scope",
            ["All Users (Platform)", "My Evaluations"],
            horizontal=True,
            key="insights_scope",
        )
    records = E.all_evals_records() if (is_adm and scope == "All Users (Platform)") else history()

    if not records:
        st.info("No evaluations available yet for this scope. Evaluate a tutor conversation to generate insights.")
        st.button("Evaluate Tutor →", type="primary", on_click=go_to, args=("Evaluate Tutor",))
        return

    # Filters
    with st.container(border=True):
        f1, f2, f3 = st.columns(3)
        all_subjects = sorted({str(r.get("subject", "General")) for r in records})
        all_tutors = sorted({str(r.get("tutor", "AI Tutor")) for r in records})
        sel_subjects = f1.multiselect("Filter by Subject", all_subjects, default=all_subjects)
        sel_tutors = f2.multiselect("Filter by Tutor", all_tutors, default=all_tutors)
        band = f3.selectbox("Score Band", ["All scores", "Excellent (80+)", "Good (65–79)", "Needs Review (<65)"])

    filtered = [
        r
        for r in records
        if str(r.get("subject", "General")) in sel_subjects
        and str(r.get("tutor", "AI Tutor")) in sel_tutors
        and (
            band == "All scores"
            or (band == "Excellent (80+)" and float(r.get("score", 0)) >= 80)
            or (band == "Good (65–79)" and 65 <= float(r.get("score", 0)) < 80)
            or (band == "Needs Review (<65)" and float(r.get("score", 0)) < 65)
        )
    ]

    if not filtered:
        st.warning("No evaluations match your selected filters.")
        return

    ins = E.compute_insights(filtered)
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("📊 Avg Pedagogy Score", f"{ins['avg_score']:.1f}/100", delta=f"{ins['trend_delta']:+.1f} trend" if len(filtered) >= 2 else None)
    k2.metric("🏆 Strongest Dimension", ins["strongest_dim"][0], f"{ins['strongest_dim'][1]:.1f}/100")
    k3.metric("🎯 Weakest Dimension", ins["weakest_dim"][0], f"{ins['weakest_dim'][1]:.1f}/100")
    k4.metric("⚠️ Needs Review (<65)", f"{ins['needs_review']} / {ins['count']}")

    # AI-Powered Coaching Insights panel
    with st.container(border=True):
        top_l, top_r = st.columns([3.5, 1.4])
        top_l.subheader("AI Coaching Insights")
        top_l.caption("Synthesizes trends, dimension scores, and recurring weaknesses into concrete next steps.")
        filter_sig = (scope, tuple(sel_subjects), tuple(sel_tutors), band, len(filtered), round(ins["avg_score"], 1))
        if top_r.button("✨ Generate AI Insights", type="primary", use_container_width=True):
            with st.spinner("Generating insights with configured judge model..."):
                S.ai_insights = E.generate_ai_insights(filtered, scope_label=scope)
                S.ai_insights_sig = filter_sig

        active_ai = S.ai_insights if S.get("ai_insights_sig") == filter_sig else None
        if active_ai:
            if active_ai.get("note"):
                st.warning(active_ai["note"])
            else:
                st.success(f"Generated using **{active_ai['mode']}**")
            st.markdown(f"**Executive Summary:** {active_ai['summary']}")
            c_f, c_a, c_t = st.columns(3)
            with c_f:
                st.markdown("**Key Findings**")
                for item in active_ai.get("key_findings", []):
                    st.markdown(f"- {item}")
            with c_a:
                st.markdown("**Recommended Action Plan**")
                for item in active_ai.get("action_plan", []):
                    st.markdown(f"- {item}")
            with c_t:
                st.markdown("**Tutor Focus**")
                t_focus = active_ai.get("tutor_focus", [])
                if t_focus:
                    for item in t_focus:
                        st.markdown(f"- {item}")
                else:
                    st.caption("Evaluate multiple tutors for tutor-specific comparisons.")
        else:
            st.markdown(f"**Quick Summary:** {ins['executive_summary']}")
            cf, ca = st.columns(2)
            with cf:
                st.markdown("**Key Findings**")
                for item in ins["key_findings"]:
                    st.markdown(f"- {item}")
            with ca:
                st.markdown("**Recommended Actions**")
                for item in ins["action_plan"]:
                    st.markdown(f"- {item}")
            st.caption("Click **Generate AI Insights** above to run the live AI judge model on this filtered dataset.")

    # Charts Row 1
    ch1, ch2 = st.columns(2)
    with ch1.container(border=True):
        dim_df = pd.DataFrame([{"Dimension": d, "Average": ins["dim_avgs"][d]} for d in E.DIMS])
        fig_d = px.bar(
            dim_df,
            x="Average",
            y="Dimension",
            orientation="h",
            color="Average",
            color_continuous_scale=["#b86b74", "#c28342", "#1f6f52"],
            range_color=[0, 100],
            text_auto=".1f",
            title="Average Score by Dimension",
        )
        fig_d.update_layout(
            **PLOT_STYLE,
            height=340,
            xaxis=dict(range=[0, 112]),
            yaxis=dict(autorange="reversed", title=""),
            coloraxis_showscale=False,
        )
        st.plotly_chart(fig_d, use_container_width=True)

    with ch2.container(border=True):
        fig_radar = go.Figure()
        palette = ["#1f6f52", "#7b66a8", "#b86b74", "#c28342", "#1f5fa8"]
        tutor_names = list(ins["tutor_stats"].keys())[:5]
        for idx, tname in enumerate(tutor_names):
            t_recs = [r for r in filtered if str(r.get("tutor", "AI Tutor")) == tname]
            vals = [
                round(
                    sum(float((r.get("scores") or {}).get(d, 0)) for r in t_recs) / len(t_recs),
                    1,
                )
                for d in E.DIMS
            ]
            fig_radar.add_trace(
                go.Scatterpolar(
                    r=vals + [vals[0]],
                    theta=E.DIMS + [E.DIMS[0]],
                    fill="toself",
                    name=tname,
                    line=dict(color=palette[idx % len(palette)], width=2.2),
                    opacity=0.68,
                )
            )
        fig_radar.update_layout(
            **PLOT_STYLE,
            title="Tutor Comparison Radar (Top 5)",
            polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
            legend=dict(orientation="h", y=-0.2),
            height=340,
        )
        st.plotly_chart(fig_radar, use_container_width=True)

    # Charts Row 2
    ch3, ch4 = st.columns(2)
    with ch3.container(border=True):
        sub_df = pd.DataFrame(
            [{"Subject": s, "Average": v["avg"], "Count": v["count"]} for s, v in ins["subject_stats"].items()]
        )
        fig_s = px.bar(
            sub_df,
            x="Subject",
            y="Average",
            color="Average",
            color_continuous_scale=["#b86b74", "#c28342", "#1f6f52"],
            range_color=[0, 100],
            text_auto=".1f",
            title="Average Score by Subject",
        )
        fig_s.update_layout(**PLOT_STYLE, height=310, yaxis=dict(range=[0, 112]), coloraxis_showscale=False)
        st.plotly_chart(fig_s, use_container_width=True)

    with ch4.container(border=True):
        ordered = sorted(filtered, key=lambda r: (str(r.get("at", "")), int(r.get("id", 0))))
        trend_df = pd.DataFrame(
            [
                {
                    "Session": f"{str(r.get('at', ''))[5:16]} · {str(r.get('tutor', ''))[:10]}",
                    "Score": float(r.get("score", 0)),
                }
                for r in ordered
            ]
        )
        fig_t = go.Figure(
            go.Scatter(
                x=trend_df["Session"],
                y=trend_df["Score"],
                mode="lines+markers",
                fill="tozeroy",
                fillcolor="rgba(123, 102, 168, 0.14)",
                line=dict(color="#7b66a8", width=2.8),
                marker=dict(size=8, color="#1f6f52"),
            )
        )
        fig_t.add_hline(y=65, line_dash="dash", line_color="#d97706", annotation_text="Good (65)")
        fig_t.update_layout(**PLOT_STYLE, title="Score Trend Across Filtered Sessions", height=310, yaxis=dict(range=[0, 105]))
        st.plotly_chart(fig_t, use_container_width=True)

    # Recurring weaknesses & suggestions
    w1, w2 = st.columns(2)
    with w1.container(border=True):
        st.subheader("Recurring Weaknesses")
        if ins["top_weaknesses"]:
            for text_w, cnt in ins["top_weaknesses"]:
                st.markdown(f"- **{text_w}** `×{cnt}`")
        else:
            st.caption("No weaknesses recorded yet.")
    with w2.container(border=True):
        st.subheader("Top Suggestions")
        if ins["top_suggestions"]:
            for text_s, cnt in ins["top_suggestions"]:
                st.markdown(f"- {text_s} `×{cnt}`")
        else:
            st.caption("No suggestions recorded yet.")


def parse(f) -> list:
    text = f.getvalue().decode("utf-8-sig")
    if f.name.endswith(".json"):
        data = json.loads(text)
        return [x if isinstance(x, str) else x["conversation"] for x in data]
    if f.name.endswith(".csv"):
        return [row["conversation"] for row in csv.DictReader(io.StringIO(text)) if row.get("conversation")]
    return [p.strip() for p in text.split("---") if p.strip()]


def bulk() -> None:
    header("Bulk Evaluation", "Upload multiple conversations for batch evaluation.")
    c1, c2 = st.columns(2)
    default_subject = c1.selectbox("Default Subject", SUBJECTS, key="bulk_subj")
    default_tutor = c2.text_input("Default Tutor Name", "Bulk upload", key="bulk_tutor")
    f = st.file_uploader("Drag & drop your file here (JSON, CSV, TXT)", type=["json", "csv", "txt"])
    st.caption("JSON: list of strings (or objects with 'conversation'). CSV: a 'conversation' column. TXT: separate with ---")
    if f:
        try:
            items = parse(f)
        except Exception as exc:
            return st.error(f"Could not read this file: {exc}")
        st.success(f"{f.name}: {len(items)} conversation(s) detected")
        if st.button("Start Bulk Evaluation →", type="primary") and items:
            S.bulk = []
            skipped = []
            bar = st.progress(0.0)
            for i, t in enumerate(items):
                try:
                    S.bulk.append(E.evaluate(t, subject=default_subject, tutor=default_tutor, user=S.user))
                except ValueError as e:
                    skipped.append(f"Row {i + 1}: {e}")
                bar.progress((i + 1) / len(items))
            if skipped:
                with st.expander(f"{len(skipped)} conversation(s) skipped"):
                    for msg in skipped:
                        st.warning(msg)
    if S.get("bulk"):
        df_bulk = pd.DataFrame(
            [
                {
                    "Tutor": r["tutor"],
                    "Subject": r["subject"],
                    "Score": r["score"],
                    "Status": E.status(r["score"]),
                    "Mode": r["mode"],
                    "Preview": r["text"][:100],
                }
                for r in S.bulk
            ]
        )
        st.download_button(
            "⬇️ Export Bulk Results CSV",
            df_bulk.to_csv(index=False),
            "bulk_evaluations.csv",
            mime="text/csv",
        )
        for i, r in enumerate(S.bulk):
            a, b, c, d = st.columns([5, 1, 1.5, 1])
            a.write(r["text"][:80].replace("\n", " "))
            b.write(f"**{r['score']}/100**")
            c.write(E.status(r["score"]))
            d.button("View", key=f"v{i}", on_click=go_to, args=("Results", r))


def ask_tutor(t: dict, question: str) -> str:
    return llm.chat(t["kind"], t["url"], t["key"], t["model"], question)


def api() -> None:
    header("API Integration", "Connect ChatGPT, Claude, or your own OpenAI-compatible AI tutor.")
    a, b = st.columns(2)
    kind = a.selectbox("Tutor type", ["ChatGPT", "Claude", "Custom (OpenAI-compatible)"])
    preset = llm.URLS.get(kind, "")
    with a.form("api"):
        name = st.text_input("Tutor Name *", kind if preset else "", key="nm" + kind)
        url = st.text_input("API Endpoint *", preset, key="url" + kind)
        key = st.text_input("API Key", type="password", key="key" + kind)
        model = st.text_input("Model", llm.PROVIDERS[kind][2] if preset else "", key="mod" + kind)
        if st.form_submit_button("⚡ Test & Connect", type="primary"):
            t = dict(kind=kind, url=url.strip(), key=key.strip(), model=model.strip())
            try:
                if not name.strip() or not t["url"].startswith(("http://", "https://")):
                    raise ValueError("Enter a tutor name and a valid http(s) endpoint.")
                ask_tutor(t, "Say hello in one sentence.")
                S.tutors[name.strip()] = t
                st.success(f"Connected **{name.strip()}** successfully!")
            except Exception as e:
                st.error(f"Connection failed: {e}")
    with b.container(border=True):
        st.subheader("Connected Tutors")
        for n in list(S.tutors):
            c1, c2 = st.columns([3, 1])
            c1.markdown(f"**{n}** · `{S.tutors[n]['model']}`")
            c2.button("Remove", key="rm_" + n, on_click=S.tutors.pop, args=(n,))
        if not S.tutors:
            st.caption("None yet. Connections last until you log out.")


def arena() -> None:
    header("Comparison Arena", "Compare two AI tutors side by side on the exact same question.")
    subject = st.selectbox("Subject", SUBJECTS, key="arena_subj")
    q = st.text_input("Student question")
    answers = []
    for col, side in zip(st.columns(2), "AB"):
        src = col.selectbox(f"Tutor {side} source", ["Paste reply"] + list(S.tutors), key="src" + side)
        if src == "Paste reply":
            name = col.text_input("Name", f"Tutor {side}", key="n" + side)
            answers.append((name, col.text_area("Reply", key="r" + side, height=150)))
        else:
            answers.append((src, None))
    if st.button("Compare Tutors →", type="primary"):
        try:
            out = []
            with st.spinner("Evaluating both tutors..."):
                for n, reply in answers:
                    if reply is None:
                        reply = ask_tutor(S.tutors[n], q)
                    if not q.strip() or not reply.strip():
                        raise ValueError("Enter the student question and both tutor replies.")
                    out.append(E.evaluate(f"Student: {q}\nTutor: {reply}", subject=subject, tutor=n, user=S.user))
            S.cmp = out
        except Exception as e:
            st.error(str(e))
    if "cmp" in S and len(S.cmp) == 2:
        x, y = S.cmp
        for col, r in zip(st.columns(2), S.cmp):
            col.metric(r["tutor"], f"{r['score']}/100", E.status(r["score"]))
        if x["score"] == y["score"]:
            st.success("🏆 It's a tie!")
        else:
            winner = max(S.cmp, key=lambda r: r["score"])
            st.success(f"🏆 Winner: **{winner['tutor']}** (+{abs(x['score'] - y['score']):.1f} pts)")
        fig = go.Figure(
            [
                go.Bar(
                    name=f"{r['tutor']} ({s})",
                    y=E.DIMS,
                    x=[float(r["scores"].get(k, 0)) for k in E.DIMS],
                    orientation="h",
                    marker_color=c,
                )
                for r, s, c in zip(S.cmp, "AB", ["#1f5fa8", "#1f6f52"])
            ]
        )
        fig.update_layout(**PLOT_STYLE, height=420, barmode="group", yaxis_autorange="reversed", xaxis_range=[0, 100])
        st.plotly_chart(fig, use_container_width=True)


def improve() -> None:
    header("Response Improvement", "Rewrite weak tutor replies into scaffolded, empathetic guidance.")
    a, b = st.columns(2)
    prior = [x for w, x in E.turns(S.get("result", {}).get("text", "")) if w == "tutor"]
    default_text = prior[-1] if prior else "Here's the answer: x = 4. Hope this helps!"
    original = a.text_area("Original Tutor Response", default_text, height=210, key="improve_input")
    if a.button("Improve Response →", type="primary") and original.strip():
        with st.spinner("Generating improved response..."):
            reply, source, err = E.improve(original)
            S.better = (reply, source, err, original)
    if "better" in S and S.better[3] == original:
        reply, source, err, _ = S.better
        b.markdown("**Improved Response**")
        if err:
            b.warning(f"Live model unavailable ({err}). Showing offline template.")
        b.success(reply)
        b.caption(source)
        if b.button("Re-evaluate Improved Reply →", type="primary"):
            go_to("Results", E.evaluate(f"Student: Can you help me understand this?\nTutor: {reply}", tutor="Improved Tutor", user=S.user))
            st.rerun()


def settings() -> None:
    header("Settings", "Account security and judge model configuration.")
    info = E.get_api_status()
    if info["ready"]:
        st.success(f"Active Judge Model: **{info['provider']} · {info['model']}** — {info['reason']}")
    else:
        st.warning(f"Active Judge Model: **{info['provider']} · {info['model']}** (Offline Fallback) — {info['reason']}")

    if S.get("role") == "admin":
        with st.container(border=True):
            st.subheader("Judge Model Configuration (Admin)")
            st.caption(
                "Provider and model name persist locally. For security, API keys are kept in memory or "
                "`.streamlit/secrets.toml` / environment variables — never stored in SQLite."
            )
            providers = list(llm.PROVIDERS)
            p = st.selectbox("Judge model provider", providers, index=providers.index(info["provider"]))
            keyvar, modelvar, default = llm.PROVIDERS[p]
            key = st.text_input(f"{p} API key (optional override)", type="password", key="k_" + p)
            model = st.text_input("Model ID", llm.conf(modelvar, default), key="m_" + p)
            c1, c2 = st.columns(2)
            if c1.button("Save Model Settings", type="primary", use_container_width=True):
                E.save_model_pref("JUDGE_PROVIDER", p)
                E.save_model_pref(modelvar, model.strip() or default)
                if key.strip():
                    os.environ[keyvar] = key.strip()
                st.success("Judge model settings saved.")
                st.rerun()
            if c2.button("⚡ Test Judge Model", use_container_width=True):
                with st.spinner(f"Testing {info['provider']} ({info['model']})..."):
                    ok, msg = llm.test_judge_model()
                st.success(msg) if ok else st.error(msg)

    with st.container(border=True):
        st.subheader("Account Security")
        pw = st.text_input("New password (min 6 chars)", type="password", key="own_pw")
        if st.button("Change Password"):
            if len(pw) < 6:
                st.error("Use at least 6 characters.")
            else:
                E.set_password(S.user, pw)
                st.success("Password updated.")
        if st.checkbox("I want to delete my evaluation history") and st.button("Delete My History"):
            E.sql("DELETE FROM evals WHERE user=?", (S.user,))
            st.success("History deleted.")
            st.rerun()


def admin() -> None:
    if S.get("role") != "admin":
        st.error("Admin access required.")
        return
    header("Admin Dashboard", "Manage users, roles, model health, and platform-wide evaluations.")
    user_rows = E.users()
    users_df = pd.DataFrame(user_rows, columns=["User", "Role", "Created", "Evaluations", "Average Score"])
    ev_rows = E.all_evals()
    ev_df = pd.DataFrame(ev_rows, columns=["ID", "Date & Time", "User", "Tutor", "Subject", "Score"])
    all_records = E.all_evals_records()

    cols = st.columns(5)
    cols[0].metric("👥 Total Users", len(users_df))
    cols[1].metric("🛡️ Admins", int((users_df["Role"] == "admin").sum()) if not users_df.empty else 0)
    cols[2].metric("✅ Evaluations", len(ev_df))
    cols[3].metric("🏆 Avg Score", f"{ev_df['Score'].mean():.1f}/100" if not ev_df.empty else "—")
    cols[4].metric("⚠️ Need Review", int((ev_df["Score"] < 65).sum()) if not ev_df.empty else 0)

    # Quick action shortcuts
    views = ["Overview", "Users & Roles", "Add Account", "All Evaluations"]
    sc = st.columns(6)
    for col, v, label in zip(sc[:4], views, ["📊 Overview", "👥 Users & Roles", "➕ Add Account", "📋 Evaluations"]):
        col.button(label, use_container_width=True, on_click=S.update, kwargs={"admin_view": v})
    safe = ev_df.apply(lambda c: c.map(lambda x: "'" + x if isinstance(x, str) and x.startswith(("=", "+", "-", "@")) else x))
    sc[4].download_button("⬇️ Export CSV", safe.to_csv(index=False), "evaluations.csv", mime="text/csv", use_container_width=True)
    sc[5].button("⚙️ Model Settings", use_container_width=True, on_click=go_to, args=("Settings",))

    view = st.radio("Section", views, key="admin_view", horizontal=True, label_visibility="collapsed")

    if view == "Overview":
        if ev_df.empty:
            st.info("No evaluations yet across the platform.")
            return
        a, b = st.columns(2)
        with a.container(border=True):
            tutor_avg = ev_df.groupby("Tutor", as_index=False)["Score"].mean().sort_values("Score", ascending=False)
            fig_t = px.bar(
                tutor_avg,
                x="Tutor",
                y="Score",
                color="Score",
                color_continuous_scale=["#b86b74", "#c28342", "#1f6f52"],
                range_color=[0, 100],
                text_auto=".1f",
                title="Average Score by Tutor",
            )
            fig_t.update_layout(**PLOT_STYLE, height=320, yaxis=dict(range=[0, 112]), coloraxis_showscale=False)
            st.plotly_chart(fig_t, use_container_width=True)
        with b.container(border=True):
            subj_cnt = ev_df["Subject"].value_counts().reset_index()
            subj_cnt.columns = ["Subject", "Count"]
            fig_s = px.bar(subj_cnt, x="Subject", y="Count", text_auto=True, title="Evaluations by Subject")
            fig_s.update_traces(marker_color="#1f5fa8")
            fig_s.update_layout(**PLOT_STYLE, height=320)
            st.plotly_chart(fig_s, use_container_width=True)

        c1, c2 = st.columns(2)
        with c1.container(border=True):
            daily = ev_df["Date & Time"].astype(str).str[:10].value_counts().sort_index().reset_index()
            daily.columns = ["Date", "Evaluations"]
            fig_d = go.Figure(
                go.Scatter(
                    x=daily["Date"],
                    y=daily["Evaluations"],
                    mode="lines+markers",
                    fill="tozeroy",
                    line=dict(color="#1f6f52", width=2.8),
                )
            )
            fig_d.update_layout(**PLOT_STYLE, title="Daily Evaluation Activity", height=290, yaxis=dict(dtick=1))
            st.plotly_chart(fig_d, use_container_width=True)
        with c2.container(border=True):
            ins = E.compute_insights(all_records)
            st.subheader("Platform Health Snapshot")
            st.write(ins["executive_summary"])
            st.success(f"**Strongest Dimension:** {ins['strongest_dim'][0]} ({ins['strongest_dim'][1]:.1f}/100)")
            st.warning(f"**Weakest Dimension:** {ins['weakest_dim'][0]} ({ins['weakest_dim'][1]:.1f}/100)")
            st.button("Open Platform Insights →", use_container_width=True, on_click=go_to, args=("Insights",))

    elif view == "Users & Roles":
        st.dataframe(users_df, hide_index=True, use_container_width=True)
        st.subheader("Manage Account")
        names = list(users_df["User"])
        if not names:
            return
        selected = st.selectbox("Select user", names)
        sel_role = E.get_role(selected) or "user"
        c1, c2, c3 = st.columns(3)
        with c1.container(border=True):
            st.markdown(f"**Role:** {role_badge(sel_role)}", unsafe_allow_html=True)
            new_role = st.selectbox("Change role to", ["user", "admin"], index=0 if sel_role == "user" else 1)
            if st.button("Update Role", type="primary", use_container_width=True):
                err = E.set_role(selected, new_role)
                if err:
                    st.error(err)
                else:
                    if selected == S.user:
                        S.role = new_role
                    st.success(f"Updated {selected} to **{new_role}**.")
                    st.rerun()
        with c2.container(border=True):
            pw = st.text_input("New password (min 6 chars)", type="password", key="adm_reset_pw")
            if st.button("Reset Password", use_container_width=True):
                if len(pw) < 6:
                    st.error("Use at least 6 characters.")
                else:
                    E.set_password(selected, pw)
                    st.success(f"Password reset for {selected}.")
        with c3.container(border=True):
            if selected == S.user:
                st.caption("You cannot delete your own active session account.")
            elif st.checkbox(f"Confirm delete `{selected}`") and st.button("Delete User", use_container_width=True):
                err = E.delete_user(selected)
                if err:
                    st.error(err)
                else:
                    st.rerun()

    elif view == "Add Account":
        with st.form("add_account_form", clear_on_submit=True):
            st.subheader("Create User or Admin Account")
            n = st.text_input("Username").strip()
            p = st.text_input("Temporary password (min 6 chars)", type="password")
            r = st.selectbox("Role", ["user", "admin"])
            if st.form_submit_button("Create Account", type="primary"):
                err = E.register(n, p, role=r)
                if err:
                    st.error(err)
                else:
                    st.success(f"Created **{n}** ({r}).")
                    st.rerun()

    else:
        st.dataframe(ev_df, hide_index=True, use_container_width=True)
        if all_records:
            idx = st.selectbox(
                "Inspect an evaluation report",
                range(len(all_records)),
                format_func=lambda i: (
                    f"#{all_records[i].get('id', '')} · {all_records[i].get('user', '')} · "
                    f"{all_records[i].get('tutor', '')} · {all_records[i].get('score', 0)}/100"
                ),
            )
            st.button("Open Full Report", type="primary", on_click=go_to, args=("Results", all_records[idx]))


# --- Session & Routing ---
if "user" in S and not E.exists(S.user):
    S.clear()
if "user" not in S:
    login()
    st.stop()

# Keep role synced with database on every rerun
current_role = E.get_role(S.user) or "user"
S.role = current_role
S.setdefault("tutors", {})
S.setdefault("page", "Admin Dashboard" if current_role == "admin" else "Dashboard")

nav_pages = (["Admin Dashboard"] if current_role == "admin" else []) + USER_PAGES
if S.page not in nav_pages and S.page != "Results":
    S.page = "Admin Dashboard" if current_role == "admin" else "Dashboard"

views = {
    "Admin Dashboard": admin,
    "Dashboard": dashboard,
    "Evaluate Tutor": evaluate,
    "Insights": insights,
    "Bulk Evaluation": bulk,
    "API Integration": api,
    "Comparison Arena": arena,
    "Response Improvement": improve,
    "Settings": settings,
    "Results": results,
}

with st.sidebar:
    st.title("🌿 PedagoScope")
    st.caption("AI Tutor Quality Inspector")
    st.markdown(f"**{S.user}** &nbsp; {role_badge(current_role)}", unsafe_allow_html=True)
    st.divider()
    for p in nav_pages:
        active = p == S.page or (p == "Dashboard" and S.page == "Results")
        st.button(
            p,
            key="nav_" + p,
            type="primary" if active else "secondary",
            use_container_width=True,
            on_click=go_to,
            args=(p,),
        )
    st.divider()
    st.markdown("🎓 **Better Tutors. Brighter Learners.**")
    st.button("Log out", use_container_width=True, on_click=S.clear)

views[S.page]()
