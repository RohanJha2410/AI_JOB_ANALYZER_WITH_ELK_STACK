"""Interactive Altair charts themed for the AI Job Analyzer dark dashboard."""

from typing import Dict, List

import altair as alt
import pandas as pd

from src.ui.styles import skill_tier


def _transparent_config(chart: alt.Chart) -> alt.Chart:
    """Apply consistent dark, transparent styling to an Altair chart."""
    return (
        chart.configure(background="transparent")
        .configure_view(strokeWidth=0, fill="transparent")
        .configure_axis(
            labelColor="#94A3B8",
            titleColor="#64748B",
            labelFont="Inter, sans-serif",
            titleFont="Inter, sans-serif",
            labelFontSize=12,
            titleFontSize=11,
            domainColor="rgba(148, 163, 184, 0.16)",
            tickColor="rgba(148, 163, 184, 0.12)",
            gridColor="rgba(148, 163, 184, 0.08)",
        )
        .configure_legend(
            labelColor="#CBD5E1",
            titleColor="#94A3B8",
            labelFont="Inter, sans-serif",
            titleFont="Inter, sans-serif",
            orient="bottom",
            direction="horizontal",
        )
    )


def build_skill_bar_chart(skill_scores: Dict[str, float]) -> alt.Chart:
    """Horizontal bar chart of every extracted skill score (0–10) with target line."""
    rows = []
    for skill, score in skill_scores.items():
        tier_label, _, _ = skill_tier(score)
        rows.append(
            {
                "Skill": skill,
                "Score": float(score),
                "Tier": tier_label,
                "Percent": f"{int(score * 10)}%",
            }
        )

    df = pd.DataFrame(rows).sort_values("Score", ascending=False)
    height = max(260, len(df) * 34 + 36)

    color_scale = alt.Scale(
        domain=["Strong", "Developing", "Gap"],
        range=["#10B981", "#F59E0B", "#F43F5E"],
    )

    bars = (
        alt.Chart(df)
        .mark_bar(cornerRadiusEnd=7, height=20)
        .encode(
            x=alt.X(
                "Score:Q",
                scale=alt.Scale(domain=[0, 10]),
                axis=alt.Axis(values=[0, 2, 4, 6, 8, 10], title="Proficiency Score (0–10)"),
            ),
            y=alt.Y("Skill:N", sort="-x", title=None, axis=alt.Axis(labelLimit=180)),
            color=alt.Color("Tier:N", scale=color_scale, title="Tier"),
            tooltip=[
                alt.Tooltip("Skill:N", title="Skill"),
                alt.Tooltip("Score:Q", title="Score", format=".0f"),
                alt.Tooltip("Percent:N", title="Match"),
                alt.Tooltip("Tier:N", title="Category"),
            ],
        )
    )

    labels = (
        alt.Chart(df)
        .mark_text(align="left", dx=7, color="#E2E8F0", fontSize=11.5, fontWeight=600)
        .encode(
            x=alt.X("Score:Q"),
            y=alt.Y("Skill:N", sort="-x"),
            text=alt.Text("Score:Q", format=".0f"),
        )
    )

    target_df = pd.DataFrame([{"target": 7, "label": "Strong (7+)"}])
    target_line = (
        alt.Chart(target_df)
        .mark_rule(color="#818CF8", strokeDash=[5, 4], strokeWidth=1.6)
        .encode(x="target:Q")
    )
    target_text = (
        alt.Chart(target_df)
        .mark_text(
            text="Target: 7/10",
            color="#A5B4FC",
            fontSize=10.5,
            fontWeight=600,
            align="left",
            dx=5,
            dy=-8,
        )
        .encode(x="target:Q", y=alt.value(8))
    )

    chart = (bars + labels + target_line + target_text).properties(height=height)
    return _transparent_config(chart)


def build_tier_donut_chart(skill_scores: Dict[str, float]) -> alt.Chart:
    """Donut chart showing proportion of Strong, Developing, and Gap skills."""
    strong = sum(1 for v in skill_scores.values() if v >= 7)
    mid = sum(1 for v in skill_scores.values() if 6 <= v < 7)
    gap = sum(1 for v in skill_scores.values() if v <= 5)
    total = max(strong + mid + gap, 1)

    df = pd.DataFrame(
        [
            {"Tier": "Strong (7–10)", "Count": strong, "Share": f"{round(strong / total * 100)}%"},
            {"Tier": "Developing (6)", "Count": mid, "Share": f"{round(mid / total * 100)}%"},
            {"Tier": "Skill Gap (0–5)", "Count": gap, "Share": f"{round(gap / total * 100)}%"},
        ]
    )
    df = df[df["Count"] > 0]

    color_scale = alt.Scale(
        domain=["Strong (7–10)", "Developing (6)", "Skill Gap (0–5)"],
        range=["#10B981", "#F59E0B", "#F43F5E"],
    )

    arc = (
        alt.Chart(df)
        .mark_arc(innerRadius=68, outerRadius=100, cornerRadius=6, padAngle=0.03)
        .encode(
            theta=alt.Theta("Count:Q", stack=True),
            color=alt.Color("Tier:N", scale=color_scale, title=None),
            tooltip=[
                alt.Tooltip("Tier:N", title="Tier"),
                alt.Tooltip("Count:Q", title="Skills"),
                alt.Tooltip("Share:N", title="Share"),
            ],
        )
    )

    center_top = (
        alt.Chart(pd.DataFrame([{"txt": str(total)}]))
        .mark_text(
            text=str(sum(1 for _ in skill_scores)),
            fontSize=30,
            fontWeight=800,
            color="#F8FAFC",
            dy=-6,
        )
    )
    center_bot = (
        alt.Chart(pd.DataFrame([{"txt": "SKILLS"}]))
        .mark_text(
            text="SKILLS SCORED",
            fontSize=10,
            fontWeight=600,
            color="#94A3B8",
            dy=16,
        )
    )

    chart = (arc + center_top + center_bot).properties(height=255)
    return _transparent_config(chart)


def build_history_chart(history: List[Dict]) -> alt.Chart:
    """Comparison bar chart of analyzed runs in the current session."""
    df = pd.DataFrame(
        [
            {
                "Run": f"#{i + 1} {item['label'][:18]}",
                "Score": item["overall_score"],
                "Status": "Shortlisted" if item["selected"] else "Below Cutoff",
                "Cutoff": item["cutoff"],
                "FullLabel": item["label"],
            }
            for i, item in enumerate(history)
        ]
    )

    color_scale = alt.Scale(
        domain=["Shortlisted", "Below Cutoff"],
        range=["#10B981", "#F43F5E"],
    )

    bars = (
        alt.Chart(df)
        .mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6, size=36)
        .encode(
            x=alt.X("Run:N", title=None, axis=alt.Axis(labelAngle=-12)),
            y=alt.Y("Score:Q", scale=alt.Scale(domain=[0, 100]), title="Overall Match Score"),
            color=alt.Color("Status:N", scale=color_scale, title="Decision"),
            tooltip=[
                alt.Tooltip("FullLabel:N", title="Analysis"),
                alt.Tooltip("Score:Q", title="Score (/100)"),
                alt.Tooltip("Cutoff:Q", title="Cutoff"),
                alt.Tooltip("Status:N", title="Decision"),
            ],
        )
    )

    text = (
        alt.Chart(df)
        .mark_text(dy=-8, color="#E2E8F0", fontSize=11.5, fontWeight=700)
        .encode(x="Run:N", y="Score:Q", text=alt.Text("Score:Q", format=".0f"))
    )

    chart = (bars + text).properties(height=240)
    return _transparent_config(chart)
