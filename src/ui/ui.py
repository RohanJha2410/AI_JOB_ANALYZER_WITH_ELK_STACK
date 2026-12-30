"""Beautiful, modern Streamlit UI components for AI Job Analyzer."""

import io
import json
import os
from datetime import datetime
from typing import Dict, List, Optional, Tuple

import pandas as pd
import streamlit as st

from src.ui.charts import (
    build_history_chart,
    build_skill_bar_chart,
    build_tier_donut_chart,
)
from src.ui.styles import (
    CUSTOM_CSS,
    brand_svg,
    escape_text,
    score_ring_svg,
    skill_tier,
)


def _compact_html(content: str) -> str:
    """Collapse leading/trailing whitespace per line so Markdown never treats HTML as code blocks."""
    return " ".join(line.strip() for line in content.splitlines() if line.strip())


def _html(content: str) -> None:
    """Render raw HTML safely in Streamlit without Markdown code-block escaping."""
    st.markdown(_compact_html(content), unsafe_allow_html=True)


def _format_bytes(num_bytes: int) -> str:
    if num_bytes < 1024:
        return f"{num_bytes} B"
    if num_bytes < 1024 * 1024:
        return f"{num_bytes / 1024:.1f} KB"
    return f"{num_bytes / (1024 * 1024):.2f} MB"


class _TextUploadAdapter:
    """File-like wrapper for pasted JD text compatible with ResumeAnalysisAgent.extract_text."""

    def __init__(self, text: str, name: str = "job_description.txt"):
        self.name = name
        self._data = text.encode("utf-8")
        self.size = len(self._data)

    def getvalue(self) -> bytes:
        return self._data

    def read(self) -> bytes:
        return self._data


class JobAnalyzerUI:
    """Executive-grade Streamlit UI for Resume vs Job Description analysis."""

    def apply_theme(self) -> None:
        """Inject the custom design system CSS."""
        st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    def header(self, api_configured: bool = False) -> None:
        """Render the hero banner with brand mark, live status pill, and pipeline chips."""
        status_cls = "" if api_configured else "warn"
        status_txt = "OpenAI Key Ready" if api_configured else "API Key Required"

        _html(
            f"""
            <div class="ja-hero ja-root">
                <div class="ja-hero-top">
                    <div class="ja-brand">
                        <div class="ja-logo">{brand_svg(28)}</div>
                        <div>
                            <h1 class="ja-hero-title">AI Job Analyzer</h1>
                            <p class="ja-hero-sub">
                                Precision Resume-to-JD skill scoring powered by LLM agents &amp; ELK-ready observability.
                            </p>
                        </div>
                    </div>
                    <div class="ja-live-pill {status_cls}">
                        <span class="ja-dot {status_cls}"></span>
                        <span>{escape_text(status_txt)}</span>
                    </div>
                </div>
                <div class="ja-pipeline-row">
                    <span class="ja-chip"><span class="ja-chip-dot"></span>PDF &amp; TXT Parsing</span>
                    <span class="ja-chip"><span class="ja-chip-dot" style="background:#38BDF8;"></span>gpt-4.1-mini Extraction</span>
                    <span class="ja-chip"><span class="ja-chip-dot" style="background:#10B981;"></span>Parallel Skill Scoring</span>
                    <span class="ja-chip"><span class="ja-chip-dot" style="background:#A78BFA;"></span>Structured ELK Logs</span>
                </div>
            </div>
            """
        )

    def sidebar(self) -> str:
        """Backward-compatible sidebar returning only the OpenAI API key."""
        config = self.render_sidebar()
        return config["api_key"]

    def render_sidebar(self, default_key: str = "") -> Dict:
        """Render the sleek control deck sidebar and return configuration dict."""
        with st.sidebar:
            _html(
                f"""
                <div class="ja-sb-brand ja-root">
                    <div class="ja-logo" style="width:36px;height:36px;border-radius:10px;">{brand_svg(20)}</div>
                    <div>
                        <div class="ja-sb-title">Control Deck</div>
                        <div class="ja-sb-tag">LLMOps · ELK Pipeline</div>
                    </div>
                </div>
                """
            )

            st.markdown('<div class="ja-sb-label">OpenAI Authentication</div>', unsafe_allow_html=True)
            api_key = st.text_input(
                "OpenAI API Key",
                value=default_key,
                type="password",
                placeholder="sk-...",
                help="Stored only in this session's memory to invoke gpt-4.1-mini.",
            )

            key_ok = bool(api_key and api_key.strip())
            if key_ok:
                st.caption("● Connected for analysis")
            else:
                st.caption("○ Enter your OpenAI API key to begin")

            st.markdown('<div class="ja-sb-label">Evaluation Threshold</div>', unsafe_allow_html=True)
            cutoff_score = st.slider(
                "Shortlist Cutoff Score",
                min_value=40,
                max_value=95,
                value=75,
                step=5,
                format="%d / 100",
                help="Candidates scoring at or above this threshold are marked Shortlisted.",
            )

            st.markdown('<div class="ja-sb-label">Engine Specs</div>', unsafe_allow_html=True)
            _html(
                f"""
                <div class="ja-sb-card ja-root">
                    <div class="ja-sb-kv"><span>Model</span><span class="ja-mono">gpt-4.1-mini</span></div>
                    <div class="ja-sb-kv"><span>Temperature</span><span class="ja-mono">0.0</span></div>
                    <div class="ja-sb-kv"><span>Workers</span><span class="ja-mono">3 threads</span></div>
                    <div class="ja-sb-kv"><span>Shortlist Cutoff</span><span class="ja-mono">{cutoff_score}/100</span></div>
                    <div class="ja-sb-kv"><span>Accepted Files</span><span class="ja-mono">PDF · TXT</span></div>
                </div>
                """
            )

            _html('<div class="ja-sb-label">Skill Tier Rules</div>')
            _html(
                """
                <div class="ja-sb-card ja-root">
                    <div style="display:flex;justify-content:space-between;margin-bottom:4px;">
                        <span style="color:#6EE7B7;font-weight:600;">● Strong</span>
                        <span class="ja-mono" style="color:#E2E8F0;">7 – 10</span>
                    </div>
                    <div style="display:flex;justify-content:space-between;margin-bottom:4px;">
                        <span style="color:#FCD34D;font-weight:600;">● Developing</span>
                        <span class="ja-mono" style="color:#E2E8F0;">6</span>
                    </div>
                    <div style="display:flex;justify-content:space-between;">
                        <span style="color:#FDA4AF;font-weight:600;">● Skill Gap</span>
                        <span class="ja-mono" style="color:#E2E8F0;">0 – 5</span>
                    </div>
                </div>
                """
            )

            st.markdown("")
            log_files = self._list_log_files()
            _html(
                f"""
                <div class="ja-sb-card ja-root" style="margin-top:0.2rem;">
                    <div class="ja-sb-kv">
                        <span>ELK Log Files</span>
                        <span class="ja-mono">{len(log_files)} active</span>
                    </div>
                </div>
                """
            )

        return {
            "api_key": api_key.strip() if api_key else "",
            "cutoff_score": int(cutoff_score),
        }

    def upload_resume(self):
        """Upload candidate resume (PDF or TXT)."""
        return st.file_uploader(
            "Drop your resume here or click to browse",
            type=["pdf", "txt"],
            key="resume_uploader",
            label_visibility="collapsed",
        )

    def upload_jd(self):
        """Upload job description file (PDF or TXT)."""
        return st.file_uploader(
            "Drop the job description here or click to browse",
            type=["pdf", "txt"],
            key="jd_uploader",
            label_visibility="collapsed",
        )

    def render_upload_studio(self) -> Tuple[Optional[object], Optional[object], Dict[str, str]]:
        """Render a balanced two-column upload studio supporting file upload or pasted JD."""
        col_left, col_right = st.columns(2, gap="medium")
        meta: Dict[str, str] = {"resume_name": "", "jd_name": ""}
        resume_file = None
        jd_input = None

        with col_left:
            with st.container(border=True):
                resume_ready_placeholder = st.empty()
                resume_file = self.upload_resume()
                if resume_file is not None:
                    size_txt = _format_bytes(getattr(resume_file, "size", 0))
                    ext = resume_file.name.split(".")[-1].upper()
                    meta["resume_name"] = resume_file.name
                    resume_ready_placeholder.markdown(
                        self._card_header_html(
                            "1", "indigo", "Candidate Resume", "Upload a PDF or TXT resume", ready=True
                        ),
                        unsafe_allow_html=True,
                    )
                    _html(
                        f"""
                        <div class="ja-file-pill ja-root">
                            <span class="ja-file-pill-name">📄 {escape_text(resume_file.name)}</span>
                            <span class="ja-file-pill-meta ja-mono">{escape_text(ext)} · {escape_text(size_txt)}</span>
                        </div>
                        """
                    )
                else:
                    resume_ready_placeholder.markdown(
                        self._card_header_html(
                            "1", "indigo", "Candidate Resume", "Upload a PDF or TXT resume", ready=False
                        ),
                        unsafe_allow_html=True,
                    )

        with col_right:
            with st.container(border=True):
                jd_ready_placeholder = st.empty()
                jd_mode = st.segmented_control(
                    "Job Description Input Mode",
                    options=["Upload File", "Paste Text"],
                    default="Upload File",
                    label_visibility="collapsed",
                    key="jd_input_mode",
                )

                if jd_mode == "Paste Text":
                    jd_text = st.text_area(
                        "Paste Job Description",
                        height=136,
                        placeholder="Paste the full job description including required technical skills, tools, and experience...",
                        label_visibility="collapsed",
                        key="jd_text_input",
                    )
                    if jd_text and jd_text.strip():
                        jd_input = _TextUploadAdapter(jd_text.strip(), name="pasted_job_description.txt")
                        word_count = len(jd_text.strip().split())
                        meta["jd_name"] = f"Pasted JD ({word_count} words)"
                        jd_ready_placeholder.markdown(
                            self._card_header_html(
                                "2", "cyan", "Job Description", "Upload file or paste requirements", ready=True
                            ),
                            unsafe_allow_html=True,
                        )
                        _html(
                            f"""
                            <div class="ja-file-pill ja-root">
                                <span class="ja-file-pill-name">📝 Pasted job description</span>
                                <span class="ja-file-pill-meta ja-mono">{word_count} words</span>
                            </div>
                            """
                        )
                    else:
                        jd_ready_placeholder.markdown(
                            self._card_header_html(
                                "2", "cyan", "Job Description", "Upload file or paste requirements", ready=False
                            ),
                            unsafe_allow_html=True,
                        )
                else:
                    jd_file = self.upload_jd()
                    if jd_file is not None:
                        jd_input = jd_file
                        size_txt = _format_bytes(getattr(jd_file, "size", 0))
                        ext = jd_file.name.split(".")[-1].upper()
                        meta["jd_name"] = jd_file.name
                        jd_ready_placeholder.markdown(
                            self._card_header_html(
                                "2", "cyan", "Job Description", "Upload file or paste requirements", ready=True
                            ),
                            unsafe_allow_html=True,
                        )
                        _html(
                            f"""
                            <div class="ja-file-pill ja-root">
                                <span class="ja-file-pill-name">📋 {escape_text(jd_file.name)}</span>
                                <span class="ja-file-pill-meta ja-mono">{escape_text(ext)} · {escape_text(size_txt)}</span>
                            </div>
                            """
                        )
                    else:
                        jd_ready_placeholder.markdown(
                            self._card_header_html(
                                "2", "cyan", "Job Description", "Upload file or paste requirements", ready=False
                            ),
                            unsafe_allow_html=True,
                        )

        return resume_file, jd_input, meta

    def _card_header_html(
        self, step: str, tone: str, title: str, desc: str, ready: bool
    ) -> str:
        badge_cls = "ready" if ready else ""
        badge_txt = "✓ Ready" if ready else "Waiting"
        return _compact_html(
            f"""
        <div class="ja-card-head ja-root">
            <div class="ja-card-head-left">
                <div class="ja-step-icon {tone} ja-mono">{escape_text(step)}</div>
                <div>
                    <div class="ja-card-title">{escape_text(title)}</div>
                    <div class="ja-card-desc">{escape_text(desc)}</div>
                </div>
            </div>
            <span class="ja-status-badge {badge_cls}">{badge_txt}</span>
        </div>
        """
        )

    def render_action_bar(
        self, can_analyze: bool, has_result: bool
    ) -> Tuple[bool, bool]:
        """Render primary Analyze button and optional Clear button."""
        if has_result:
            col_main, col_clear = st.columns([4.2, 0.9], gap="small")
            with col_main:
                analyze_clicked = st.button(
                    "⚡  Analyze Resume vs Job Description",
                    type="primary",
                    width="stretch",
                    disabled=not can_analyze,
                    help="Upload both documents and enter an OpenAI API key to run analysis."
                    if not can_analyze
                    else "Run skill extraction and parallel proficiency scoring.",
                )
            with col_clear:
                clear_clicked = st.button(
                    "↺  Clear",
                    type="secondary",
                    width="stretch",
                )
            return analyze_clicked, clear_clicked

        analyze_clicked = st.button(
            "⚡  Analyze Resume vs Job Description",
            type="primary",
            width="stretch",
            disabled=not can_analyze,
            help="Upload both documents and enter an OpenAI API key to run analysis."
            if not can_analyze
            else "Run skill extraction and parallel proficiency scoring.",
        )
        return analyze_clicked, False

    def render_empty_state(self) -> None:
        """Render an inviting, minimalist 3-step onboarding strip before results exist."""
        _html(
            """
            <div class="ja-empty-grid ja-root">
                <div class="ja-feature-card">
                    <div class="ja-feature-num ja-mono">STEP 01</div>
                    <div class="ja-feature-title">Smart Document Parsing</div>
                    <div class="ja-feature-desc">
                        Drop in a PDF or TXT resume alongside any job description file — or paste JD text straight into the editor.
                    </div>
                </div>
                <div class="ja-feature-card">
                    <div class="ja-feature-num ja-mono">STEP 02</div>
                    <div class="ja-feature-title">Parallel LLM Scoring</div>
                    <div class="ja-feature-desc">
                        Extracts core technical skills with <code>gpt-4.1-mini</code> and evaluates each proficiency across 3 worker threads.
                    </div>
                </div>
                <div class="ja-feature-card">
                    <div class="ja-feature-num ja-mono">STEP 03</div>
                    <div class="ja-feature-title">Visuals &amp; Action Plan</div>
                    <div class="ja-feature-desc">
                        Explore interactive score charts, filterable skill matrices, exportable reports, and live ELK-ready execution logs.
                    </div>
                </div>
            </div>
            """
        )

    def show_results(
        self,
        result: Dict,
        cutoff_score: int = 75,
        meta: Optional[Dict[str, str]] = None,
        history: Optional[List[Dict]] = None,
    ) -> None:
        """Render the full executive analysis dashboard."""
        meta = meta or {}
        skill_scores: Dict[str, float] = result.get("skill_scores", {})
        overall_score: int = int(result.get("overall_score", 0))
        selected: bool = overall_score >= cutoff_score
        delta = overall_score - cutoff_score

        strengths = [k for k, v in skill_scores.items() if v >= 7]
        developing = [k for k, v in skill_scores.items() if 6 <= v < 7]
        gaps = [k for k, v in skill_scores.items() if v <= 5]

        st.markdown("<div style='height: 0.65rem;'></div>", unsafe_allow_html=True)

        # ---- Verdict Hero Band ----
        verdict_cls = "selected" if selected else "rejected"
        verdict_badge = "✓ Shortlisted Candidate" if selected else "✕ Below Cutoff Threshold"
        verdict_title = (
            "Strong Match — Recommended for Interview"
            if selected
            else "Partial Match — Targeted Skill Gaps Identified"
        )
        delta_str = f"+{delta} pts above" if delta >= 0 else f"{abs(delta)} pts below"
        verdict_copy = (
            f"Candidate scored <strong>{overall_score}/100</strong> ({delta_str} the {cutoff_score}-point cutoff) "
            f"across <strong>{len(skill_scores)}</strong> extracted technical skills."
        )
        resume_label = meta.get("resume_name") or "Resume"
        jd_label = meta.get("jd_name") or "Job Description"
        avg_skill = (sum(skill_scores.values()) / len(skill_scores)) if skill_scores else 0.0

        _html(
            f"""
            <div class="ja-verdict {verdict_cls} ja-root">
                {score_ring_svg(overall_score, selected, cutoff_score)}
                <div class="ja-verdict-body">
                    <div class="ja-verdict-badge {verdict_cls}">{verdict_badge}</div>
                    <h2 class="ja-verdict-title">{verdict_title}</h2>
                    <p class="ja-verdict-text">{verdict_copy}</p>
                    <div class="ja-verdict-meta">
                        <span class="ja-meta-pill">📄 <strong>{escape_text(resume_label)}</strong></span>
                        <span class="ja-meta-pill">📋 <strong>{escape_text(jd_label)}</strong></span>
                        <span class="ja-meta-pill">🎯 Cutoff <strong class="ja-mono">{cutoff_score}/100</strong></span>
                        <span class="ja-meta-pill">📊 Avg Skill <strong class="ja-mono">{avg_skill:.1f}/10</strong></span>
                    </div>
                </div>
            </div>
            """
        )

        # ---- KPI Stat Cards ----
        total_skills = len(skill_scores)
        coverage_pct = round(len(strengths) / total_skills * 100) if total_skills else 0
        _html(
            f"""
            <div class="ja-kpi-grid ja-root">
                <div class="ja-kpi-card" style="--accent:#6366F1;">
                    <div class="ja-kpi-label">Skills Evaluated</div>
                    <div class="ja-kpi-val ja-mono">{total_skills}</div>
                    <div class="ja-kpi-sub">Extracted from JD</div>
                </div>
                <div class="ja-kpi-card" style="--accent:#10B981;">
                    <div class="ja-kpi-label">Strengths (7–10)</div>
                    <div class="ja-kpi-val ja-mono" style="color:#6EE7B7;">{len(strengths)}</div>
                    <div class="ja-kpi-sub">{coverage_pct}% strong coverage</div>
                </div>
                <div class="ja-kpi-card" style="--accent:#F59E0B;">
                    <div class="ja-kpi-label">Developing (6)</div>
                    <div class="ja-kpi-val ja-mono" style="color:#FCD34D;">{len(developing)}</div>
                    <div class="ja-kpi-sub">Close to target level</div>
                </div>
                <div class="ja-kpi-card" style="--accent:#F43F5E;">
                    <div class="ja-kpi-label">Skill Gaps (0–5)</div>
                    <div class="ja-kpi-val ja-mono" style="color:#FDA4AF;">{len(gaps)}</div>
                    <div class="ja-kpi-sub">Priority growth areas</div>
                </div>
            </div>
            """
        )

        # ---- Tabbed Analytics Workspace ----
        tab_overview, tab_matrix, tab_action, tab_logs = st.tabs(
            [
                "📊  Overview & Visuals",
                "🧩  Skill Matrix",
                "🚀  Action Plan & Export",
                "📜  History & ELK Logs",
            ]
        )

        with tab_overview:
            self._render_overview_tab(skill_scores, strengths, developing, gaps)

        with tab_matrix:
            self._render_matrix_tab(skill_scores)

        with tab_action:
            self._render_action_tab(
                result, skill_scores, strengths, developing, gaps, cutoff_score, meta
            )

        with tab_logs:
            self._render_history_and_logs_tab(history or [])

    def _render_overview_tab(
        self,
        skill_scores: Dict[str, float],
        strengths: List[str],
        developing: List[str],
        gaps: List[str],
    ) -> None:
        if not skill_scores:
            st.info("No technical skills were returned from the job description.")
            return

        c_bar, c_donut = st.columns([1.65, 1.0], gap="medium")
        with c_bar:
            with st.container(border=True):
                _html(
                    """
                    <div class="ja-section-title">Skill Proficiency Profile</div>
                    <div class="ja-section-sub">Scored 0–10 against resume evidence · Dashed line marks Strong threshold (7/10)</div>
                    """
                )
                st.altair_chart(build_skill_bar_chart(skill_scores), width="stretch")

        with c_donut:
            with st.container(border=True):
                _html(
                    """
                    <div class="ja-section-title">Readiness Distribution</div>
                    <div class="ja-section-sub">Breakdown across Strong, Developing &amp; Gap tiers</div>
                    """
                )
                st.altair_chart(build_tier_donut_chart(skill_scores), width="stretch")

        # Highlight strips for Top Strengths vs Top Gaps
        col_s, col_g = st.columns(2, gap="medium")
        with col_s:
            with st.container(border=True):
                st.markdown('<div class="ja-section-title">🏆 Top Strengths</div>', unsafe_allow_html=True)
                sorted_s = sorted(strengths, key=lambda k: skill_scores[k], reverse=True)
                if sorted_s:
                    items_html = "".join(
                        f"""
                        <div class="ja-action-item strong">
                            <span class="ja-action-title">{escape_text(s)}</span>
                            <span class="ja-tier-pill ja-tier-strong ja-mono">{skill_scores[s]}/10</span>
                        </div>
                        """
                        for s in sorted_s[:6]
                    )
                    _html(f'<div class="ja-action-list ja-root">{items_html}</div>')
                else:
                    st.caption("No skills scored 7/10 or higher yet.")

        with col_g:
            with st.container(border=True):
                _html('<div class="ja-section-title">🎯 Priority Skill Gaps</div>')
                priority_list = sorted(gaps + developing, key=lambda k: skill_scores[k])
                if priority_list:
                    items_html = "".join(
                        f"""
                        <div class="ja-action-item {'gap' if skill_scores[s] <= 5 else 'mid'}">
                            <span class="ja-action-title">{escape_text(s)}</span>
                            <span class="ja-tier-pill {'ja-tier-gap' if skill_scores[s] <= 5 else 'ja-tier-mid'} ja-mono">{skill_scores[s]}/10</span>
                        </div>
                        """
                        for s in priority_list[:6]
                    )
                    _html(f'<div class="ja-action-list ja-root">{items_html}</div>')
                else:
                    st.caption("No major skill gaps found — excellent coverage!")

    def _render_matrix_tab(self, skill_scores: Dict[str, float]) -> None:
        if not skill_scores:
            st.info("No skill scores available.")
            return

        f1, f2, f3 = st.columns([1.8, 1.3, 0.9], gap="small")
        with f1:
            tier_filter = st.pills(
                "Filter by tier",
                options=["All", "Strong", "Developing", "Gap"],
                default="All",
                label_visibility="collapsed",
                key="skill_tier_filter",
            )
        with f2:
            search = st.text_input(
                "Search skills",
                placeholder="Search skill name...",
                label_visibility="collapsed",
                key="skill_search_input",
            )
        with f3:
            sort_mode = st.selectbox(
                "Sort order",
                options=["High → Low", "Low → High", "A → Z"],
                label_visibility="collapsed",
                key="skill_sort_mode",
            )

        items = []
        for name, score in skill_scores.items():
            tier_label, tier_cls, _ = skill_tier(score)
            if tier_filter and tier_filter != "All" and tier_label != tier_filter:
                continue
            if search and search.strip().lower() not in name.lower():
                continue
            items.append((name, score, tier_label, tier_cls))

        if sort_mode == "High → Low":
            items.sort(key=lambda x: (-x[1], x[0].lower()))
        elif sort_mode == "Low → High":
            items.sort(key=lambda x: (x[1], x[0].lower()))
        else:
            items.sort(key=lambda x: x[0].lower())

        if not items:
            st.info("No skills match the active filters.")
            return

        cards_html = "".join(
            f"""
            <div class="ja-skill-card">
                <div class="ja-skill-top">
                    <span class="ja-skill-name">{escape_text(name)}</span>
                    <span class="ja-tier-pill ja-tier-{tier_cls}">{tier_label}</span>
                </div>
                <div class="ja-bar-track">
                    <div class="ja-bar-fill {tier_cls}" style="width: {max(0, min(100, int(score * 10)))}%;"></div>
                </div>
                <div class="ja-skill-foot">
                    <span>Proficiency</span>
                    <strong class="ja-mono">{score}/10 ({int(score * 10)}%)</strong>
                </div>
            </div>
            """
            for name, score, tier_label, tier_cls in items
        )
        _html(f'<div class="ja-skill-grid ja-root">{cards_html}</div>')

        with st.expander("View as sortable table"):
            df = pd.DataFrame(
                [
                    {
                        "Skill": name,
                        "Score (0–10)": float(score),
                        "Tier": tier_label,
                        "Match %": int(score * 10),
                    }
                    for name, score, tier_label, _ in items
                ]
            )
            st.dataframe(
                df,
                width="stretch",
                hide_index=True,
                column_config={
                    "Score (0–10)": st.column_config.ProgressColumn(
                        "Proficiency",
                        min_value=0,
                        max_value=10,
                        format="%.0f / 10",
                    ),
                    "Match %": st.column_config.NumberColumn("Match %", format="%d%%"),
                },
            )

    def _render_action_tab(
        self,
        result: Dict,
        skill_scores: Dict[str, float],
        strengths: List[str],
        developing: List[str],
        gaps: List[str],
        cutoff_score: int,
        meta: Dict[str, str],
    ) -> None:
        with st.container(border=True):
            _html(
                """
                <div class="ja-section-title">Prioritized Improvement Roadmap</div>
                <div class="ja-section-sub">Concrete recommendations to lift resume signal against job requirements</div>
                """
            )

            recommendations = []
            for skill in sorted(gaps, key=lambda k: skill_scores[k]):
                score = skill_scores[skill]
                tip = (
                    "Add a quantified project bullet, certification, or hands-on architecture example showing production usage."
                    if score <= 2
                    else "Clarify depth of experience — mention specific tools, scale, metrics, and outcomes involving this skill."
                )
                recommendations.append((skill, score, "gap", "High Priority", tip))

            for skill in sorted(developing, key=lambda k: skill_scores[k]):
                recommendations.append(
                    (
                        skill,
                        skill_scores[skill],
                        "mid",
                        "Quick Win",
                        "Already visible on the resume. Highlight measurable impact to push this skill into the Strong tier (7+).",
                    )
                )

            if recommendations:
                html = "".join(
                    f"""
                    <div class="ja-action-item {cls}">
                        <div>
                            <div class="ja-action-title">{escape_text(skill)}</div>
                            <div class="ja-action-tip">{escape_text(tip)}</div>
                        </div>
                        <span class="ja-tier-pill ja-tier-{'gap' if cls == 'gap' else 'mid'} ja-mono" style="white-space:nowrap;">
                            {priority} · {score}/10
                        </span>
                    </div>
                    """
                    for skill, score, cls, priority, tip in recommendations
                )
                _html(f'<div class="ja-action-list ja-root">{html}</div>')
            else:
                st.success("Every extracted skill is already in the Strong tier (7–10/10). Resume is well-aligned!")

        # Export reports
        st.markdown("<div style='height:0.8rem;'></div>", unsafe_allow_html=True)
        with st.container(border=True):
            _html(
                """
                <div class="ja-section-title">Export Analysis Report</div>
                <div class="ja-section-sub">Download structured results for hiring reviews, pipelines, or ELK ingestion</div>
                """
            )

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            export_payload = {
                "timestamp": datetime.now().isoformat(),
                "resume": meta.get("resume_name", "unknown"),
                "job_description": meta.get("jd_name", "unknown"),
                "cutoff_score": cutoff_score,
                "overall_score": result.get("overall_score", 0),
                "selected": result.get("overall_score", 0) >= cutoff_score,
                "skill_scores": skill_scores,
                "strengths": strengths,
                "developing_skills": developing,
                "missing_skills": gaps,
            }

            csv_buf = io.StringIO()
            pd.DataFrame(
                [
                    {"Skill": k, "Score": v, "Tier": skill_tier(v)[0]}
                    for k, v in sorted(skill_scores.items(), key=lambda x: -x[1])
                ]
            ).to_csv(csv_buf, index=False)

            md_lines = [
                "# AI Job Analyzer Report",
                f"- **Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                f"- **Resume**: {meta.get('resume_name', 'N/A')}",
                f"- **Job Description**: {meta.get('jd_name', 'N/A')}",
                f"- **Overall Score**: **{result.get('overall_score', 0)}/100** (Cutoff: {cutoff_score}/100)",
                f"- **Decision**: {'Shortlisted' if result.get('overall_score', 0) >= cutoff_score else 'Below Cutoff'}",
                "",
                "## Skill Scores",
            ]
            for k, v in sorted(skill_scores.items(), key=lambda x: -x[1]):
                md_lines.append(f"- **{k}**: {v}/10 ({skill_tier(v)[0]})")

            e1, e2, e3 = st.columns(3, gap="small")
            with e1:
                st.download_button(
                    "⬇  Download JSON",
                    data=json.dumps(export_payload, indent=2),
                    file_name=f"job_analysis_{timestamp}.json",
                    mime="application/json",
                    width="stretch",
                )
            with e2:
                st.download_button(
                    "⬇  Download CSV Scorecard",
                    data=csv_buf.getvalue(),
                    file_name=f"skill_scores_{timestamp}.csv",
                    mime="text/csv",
                    width="stretch",
                )
            with e3:
                st.download_button(
                    "⬇  Download Markdown Summary",
                    data="\n".join(md_lines),
                    file_name=f"job_analysis_{timestamp}.md",
                    mime="text/markdown",
                    width="stretch",
                )

    def _render_history_and_logs_tab(self, history: List[Dict]) -> None:
        with st.container(border=True):
            _html(
                """
                <div class="ja-section-title">Session Analysis History</div>
                <div class="ja-section-sub">Compare multiple resumes or JDs analyzed during this session</div>
                """
            )
            if history:
                st.altair_chart(build_history_chart(history), width="stretch")
                hist_df = pd.DataFrame(
                    [
                        {
                            "Time": h["time"],
                            "Resume / Run": h["label"],
                            "Score": f"{h['overall_score']}/100",
                            "Cutoff": f"{h['cutoff']}/100",
                            "Skills": h["skill_count"],
                            "Decision": "Shortlisted" if h["selected"] else "Below Cutoff",
                        }
                        for h in reversed(history)
                    ]
                )
                st.dataframe(hist_df, width="stretch", hide_index=True)
            else:
                st.caption("No completed analyses recorded in this session yet.")

        with st.container(border=True):
            _html(
                """
                <div class="ja-section-title">ELK-Ready Pipeline Logs</div>
                <div class="ja-section-sub">Live tail of the latest log file inside <code>logs/</code> (ingested by Filebeat / Logstash)</div>
                """
            )
            log_files = self._list_log_files()
            if not log_files:
                st.caption("No log files generated yet.")
                return

            selected_log = st.selectbox(
                "Select log file",
                options=log_files,
                index=0,
                label_visibility="collapsed",
                key="elk_log_selector",
            )
            log_path = os.path.join("logs", selected_log)
            try:
                with open(log_path, "r", encoding="utf-8", errors="replace") as f:
                    lines = f.readlines()
                tail = "".join(lines[-40:]) if lines else "(Log file is empty)"
                st.code(tail, language="log")
            except OSError as exc:
                st.warning(f"Unable to read log file: {exc}")

    def footer(self) -> None:
        """Render a clean minimal footer."""
        _html(
            """
            <div class="ja-footer ja-root">
                <span>AI Job Analyzer · Built with Streamlit, LangChain &amp; OpenAI</span>
                <span class="ja-mono">ELK Observability Ready</span>
            </div>
            """
        )

    @staticmethod
    def _list_log_files() -> List[str]:
        logs_dir = "logs"
        if not os.path.isdir(logs_dir):
            return []
        files = [f for f in os.listdir(logs_dir) if f.endswith(".log")]
        files.sort(reverse=True)
        return files
