"""Streamlit entry point for the AI Job Analyzer with ELK Stack."""

import os
from datetime import datetime
from typing import Dict

import streamlit as st

from src.common.logger import get_logger
from src.core.agents import ResumeAnalysisAgent
from src.ui.ui import JobAnalyzerUI

st.set_page_config(
    page_title="AI Job Analyzer · ELK LLMOps",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

logger = get_logger(__name__)


def _init_state() -> None:
    defaults = {
        "analysis_result": None,
        "analysis_meta": {},
        "analysis_history": [],
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def _record_history(result: Dict, meta: Dict[str, str], cutoff: int) -> None:
    overall = int(result.get("overall_score", 0))
    label = meta.get("resume_name") or "Analysis Run"
    st.session_state.analysis_history.append(
        {
            "time": datetime.now().strftime("%H:%M:%S"),
            "label": label,
            "overall_score": overall,
            "cutoff": cutoff,
            "selected": overall >= cutoff,
            "skill_count": len(result.get("skill_scores", {})),
        }
    )


def _run_live_analysis(resume_file, jd_input, api_key: str, cutoff_score: int, meta: Dict[str, str]) -> None:
    os.environ["OPENAI_API_KEY"] = api_key
    agent = ResumeAnalysisAgent(cutoff_score=cutoff_score)

    with st.status("Running AI Resume Analysis...", expanded=True) as status:
        st.write("📄 **Step 1/3** — Extracting text from resume & job description...")
        agent.resume_text = agent.extract_text(resume_file)
        agent.jd_text = agent.extract_text(jd_input)

        if not agent.resume_text or not agent.resume_text.strip():
            raise ValueError("Could not extract readable text from the uploaded resume.")
        if not agent.jd_text or not agent.jd_text.strip():
            raise ValueError("Could not extract readable text from the job description.")

        st.write("🧠 **Step 2/3** — Extracting required technical skills via `gpt-4.1-mini`...")
        agent.extracted_skills = agent.extract_skills_from_jd(agent.jd_text)

        st.write(
            f"⚡ **Step 3/3** — Evaluating **{len(agent.extracted_skills)}** skills across 3 parallel worker threads..."
        )
        result = agent.evaluate_skils()

        status.update(label="Analysis complete!", state="complete", expanded=False)

    st.session_state.analysis_result = result
    st.session_state.analysis_meta = meta
    _record_history(result, meta, cutoff_score)
    logger.info(
        f"Analysis finished | resume={meta.get('resume_name')} | "
        f"score={result.get('overall_score')} | cutoff={cutoff_score} | "
        f"skills={len(result.get('skill_scores', {}))}"
    )


def main() -> None:
    _init_state()

    ui = JobAnalyzerUI()
    ui.apply_theme()

    env_key = os.environ.get("OPENAI_API_KEY", "")
    config = ui.render_sidebar(default_key=env_key)
    api_key = config["api_key"]
    cutoff_score = config["cutoff_score"]

    ui.header(api_configured=bool(api_key))

    resume_file, jd_input, meta = ui.render_upload_studio()

    can_analyze = bool(api_key and resume_file is not None and jd_input is not None)
    has_result = st.session_state.analysis_result is not None

    analyze_clicked, clear_clicked = ui.render_action_bar(
        can_analyze=can_analyze,
        has_result=has_result,
    )

    if not can_analyze and not has_result:
        missing = []
        if not api_key:
            missing.append("OpenAI API key (sidebar)")
        if resume_file is None:
            missing.append("Resume file")
        if jd_input is None:
            missing.append("Job description")
        st.caption("Required to run analysis: " + " · ".join(missing))

    if clear_clicked:
        st.session_state.analysis_result = None
        st.session_state.analysis_meta = {}
        st.rerun()

    if analyze_clicked:
        try:
            _run_live_analysis(resume_file, jd_input, api_key, cutoff_score, meta)
            st.rerun()
        except Exception as exc:
            logger.error("UI analysis execution failed", exc_info=True)
            st.error("Analysis could not be completed. Please verify your API key and uploaded files.")
            with st.expander("Technical error details"):
                st.code(str(exc), language="text")

    if st.session_state.analysis_result is not None:
        ui.show_results(
            result=st.session_state.analysis_result,
            cutoff_score=cutoff_score,
            meta=st.session_state.analysis_meta,
            history=st.session_state.analysis_history,
        )
    else:
        ui.render_empty_state()

    ui.footer()


if __name__ == "__main__":
    main()
