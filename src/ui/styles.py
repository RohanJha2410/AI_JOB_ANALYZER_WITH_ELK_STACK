"""Design system styles and HTML/SVG helpers for the AI Job Analyzer UI."""

from html import escape


CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

:root {
    --ja-bg: #070B14;
    --ja-surface: rgba(15, 23, 42, 0.72);
    --ja-surface-solid: #0E1526;
    --ja-surface-elevated: rgba(22, 33, 58, 0.78);
    --ja-border: rgba(148, 163, 184, 0.14);
    --ja-border-hover: rgba(99, 102, 241, 0.45);
    --ja-text: #F1F5F9;
    --ja-text-muted: #94A3B8;
    --ja-text-dim: #64748B;
    --ja-primary: #6366F1;
    --ja-violet: #8B5CF6;
    --ja-cyan: #06B6D4;
    --ja-emerald: #10B981;
    --ja-amber: #F59E0B;
    --ja-rose: #F43F5E;
}

/* Global canvas with subtle ambient aurora glow */
.stApp {
    background:
        radial-gradient(ellipse 70% 45% at 15% -5%, rgba(99, 102, 241, 0.18), transparent 60%),
        radial-gradient(ellipse 60% 40% at 85% 0%, rgba(6, 182, 212, 0.12), transparent 55%),
        radial-gradient(ellipse 50% 35% at 50% 100%, rgba(139, 92, 246, 0.08), transparent 60%),
        var(--ja-bg);
    color: var(--ja-text);
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}

/* Keep main container well-proportioned */
.block-container {
    max-width: 1220px !important;
    padding-top: 1.8rem !important;
    padding-bottom: 3rem !important;
}

/* Clean typography without breaking Streamlit Material icon fonts */
.stApp h1, .stApp h2, .stApp h3, .stApp h4,
.stApp .stMarkdown p,
.stApp label,
.stApp textarea,
.stApp input,
.stApp button,
.ja-root,
.ja-root * {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
}

.ja-mono {
    font-family: 'JetBrains Mono', ui-monospace, SFMono-Regular, monospace !important;
}

/* Hide default chrome accents while keeping header toggle functional */
header[data-testid="stHeader"] {
    background: rgba(7, 11, 20, 0.55) !important;
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border-bottom: 1px solid rgba(148, 163, 184, 0.06);
}
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }

/* Sidebar styling */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, rgba(11, 17, 32, 0.96) 0%, rgba(7, 11, 20, 0.98) 100%) !important;
    border-right: 1px solid rgba(148, 163, 184, 0.10) !important;
}
section[data-testid="stSidebar"] .block-container {
    padding-top: 1.6rem !important;
}

/* Subtle custom scrollbar */
::-webkit-scrollbar { width: 8px; height: 8px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(148, 163, 184, 0.2); border-radius: 999px; }
::-webkit-scrollbar-thumb:hover { background: rgba(148, 163, 184, 0.35); }

/* ---------------- Hero Header ---------------- */
.ja-hero {
    position: relative;
    overflow: hidden;
    background: linear-gradient(135deg, rgba(15, 23, 42, 0.88) 0%, rgba(19, 27, 52, 0.82) 55%, rgba(12, 24, 41, 0.86) 100%);
    border: 1px solid var(--ja-border);
    border-radius: 22px;
    padding: 1.85rem 2.1rem;
    margin-bottom: 1.35rem;
    box-shadow: 0 20px 50px -24px rgba(0, 0, 0, 0.7), inset 0 1px 0 rgba(255, 255, 255, 0.05);
}
.ja-hero::before {
    content: "";
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, transparent 5%, #6366F1 30%, #8B5CF6 55%, #06B6D4 80%, transparent 95%);
    opacity: 0.9;
}
.ja-hero::after {
    content: "";
    position: absolute;
    width: 340px; height: 340px;
    right: -80px; top: -120px;
    background: radial-gradient(circle, rgba(99, 102, 241, 0.16) 0%, transparent 65%);
    pointer-events: none;
}
.ja-hero-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 1rem;
    position: relative;
    z-index: 1;
}
.ja-brand {
    display: flex;
    align-items: center;
    gap: 1rem;
}
.ja-logo {
    width: 52px;
    height: 52px;
    border-radius: 15px;
    background: linear-gradient(135deg, #6366F1 0%, #8B5CF6 55%, #06B6D4 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 10px 26px -8px rgba(99, 102, 241, 0.65);
    flex-shrink: 0;
}
.ja-hero-title {
    margin: 0;
    font-size: 1.78rem;
    font-weight: 800;
    letter-spacing: -0.03em;
    line-height: 1.15;
    background: linear-gradient(120deg, #FFFFFF 20%, #CBD5E1 65%, #93C5FD 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.ja-hero-sub {
    margin: 0.28rem 0 0 0;
    color: var(--ja-text-muted);
    font-size: 0.94rem;
    line-height: 1.45;
}
.ja-live-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    padding: 0.38rem 0.85rem;
    border-radius: 999px;
    background: rgba(16, 185, 129, 0.10);
    border: 1px solid rgba(16, 185, 129, 0.28);
    color: #6EE7B7;
    font-size: 0.76rem;
    font-weight: 600;
    letter-spacing: 0.02em;
}
.ja-live-pill.warn {
    background: rgba(245, 158, 11, 0.10);
    border-color: rgba(245, 158, 11, 0.3);
    color: #FCD34D;
}
.ja-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #10B981;
    box-shadow: 0 0 10px #10B981;
    animation: ja-pulse 2.2s ease-in-out infinite;
}
.ja-dot.warn {
    background: #F59E0B;
    box-shadow: 0 0 10px #F59E0B;
}
@keyframes ja-pulse {
    0%, 100% { opacity: 1; transform: scale(1); }
    50% { opacity: 0.55; transform: scale(0.85); }
}
.ja-pipeline-row {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
    margin-top: 1.15rem;
    position: relative;
    z-index: 1;
}
.ja-chip {
    display: inline-flex;
    align-items: center;
    gap: 0.38rem;
    padding: 0.3rem 0.72rem;
    border-radius: 999px;
    font-size: 0.75rem;
    font-weight: 500;
    color: #CBD5E1;
    background: rgba(30, 41, 59, 0.55);
    border: 1px solid rgba(148, 163, 184, 0.14);
}
.ja-chip-dot {
    width: 5px;
    height: 5px;
    border-radius: 50%;
    background: #818CF8;
}

/* ---------------- Sidebar Brand & Cards ---------------- */
.ja-sb-brand {
    display: flex;
    align-items: center;
    gap: 0.65rem;
    padding-bottom: 0.85rem;
    margin-bottom: 0.85rem;
    border-bottom: 1px solid rgba(148, 163, 184, 0.12);
}
.ja-sb-title {
    font-size: 0.96rem;
    font-weight: 700;
    color: #F8FAFC;
    letter-spacing: -0.01em;
}
.ja-sb-tag {
    font-size: 0.7rem;
    color: var(--ja-text-dim);
    font-weight: 500;
}
.ja-sb-label {
    font-size: 0.72rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--ja-text-dim);
    margin: 0.9rem 0 0.4rem 0;
}
.ja-sb-card {
    background: rgba(15, 23, 42, 0.65);
    border: 1px solid rgba(148, 163, 184, 0.12);
    border-radius: 12px;
    padding: 0.75rem 0.9rem;
    margin-top: 0.6rem;
    font-size: 0.8rem;
    color: var(--ja-text-muted);
    line-height: 1.5;
}
.ja-sb-kv {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.22rem 0;
    font-size: 0.78rem;
}
.ja-sb-kv span:first-child { color: var(--ja-text-dim); }
.ja-sb-kv span:last-child { color: #E2E8F0; font-weight: 600; }

/* ---------------- Upload Studio Cards ---------------- */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--ja-surface) !important;
    border: 1px solid var(--ja-border) !important;
    border-radius: 18px !important;
    padding: 0.35rem 0.45rem !important;
    box-shadow: 0 12px 32px -20px rgba(0, 0, 0, 0.65) !important;
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
}
div[data-testid="stVerticalBlockBorderWrapper"]:hover {
    border-color: rgba(148, 163, 184, 0.24) !important;
}

.ja-card-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.75rem;
    margin-bottom: 0.55rem;
}
.ja-card-head-left {
    display: flex;
    align-items: center;
    gap: 0.7rem;
}
.ja-step-icon {
    width: 36px;
    height: 36px;
    border-radius: 11px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1rem;
    font-weight: 700;
    flex-shrink: 0;
}
.ja-step-icon.indigo {
    background: rgba(99, 102, 241, 0.14);
    border: 1px solid rgba(99, 102, 241, 0.32);
    color: #A5B4FC;
}
.ja-step-icon.cyan {
    background: rgba(6, 182, 212, 0.14);
    border: 1px solid rgba(6, 182, 212, 0.32);
    color: #67E8F9;
}
.ja-card-title {
    font-size: 1.02rem;
    font-weight: 700;
    color: #F8FAFC;
    margin: 0;
    line-height: 1.25;
}
.ja-card-desc {
    font-size: 0.8rem;
    color: var(--ja-text-muted);
    margin: 0.1rem 0 0 0;
}
.ja-status-badge {
    font-size: 0.71rem;
    font-weight: 600;
    padding: 0.22rem 0.62rem;
    border-radius: 999px;
    border: 1px solid rgba(148, 163, 184, 0.2);
    color: var(--ja-text-muted);
    background: rgba(30, 41, 59, 0.5);
    white-space: nowrap;
}
.ja-status-badge.ready {
    color: #6EE7B7;
    background: rgba(16, 185, 129, 0.12);
    border-color: rgba(16, 185, 129, 0.32);
}

/* File uploader polish */
div[data-testid="stFileUploader"] section[data-testid="stFileUploaderDropzone"] {
    background: rgba(7, 11, 20, 0.48) !important;
    border: 1.5px dashed rgba(99, 102, 241, 0.32) !important;
    border-radius: 14px !important;
    padding: 1.2rem 1rem !important;
    transition: all 0.2s ease !important;
}
div[data-testid="stFileUploader"] section[data-testid="stFileUploaderDropzone"]:hover {
    border-color: rgba(129, 140, 248, 0.72) !important;
    background: rgba(99, 102, 241, 0.06) !important;
}

.ja-file-pill {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 0.6rem;
    margin-top: 0.55rem;
    padding: 0.55rem 0.85rem;
    border-radius: 11px;
    background: rgba(16, 185, 129, 0.08);
    border: 1px solid rgba(16, 185, 129, 0.22);
    font-size: 0.8rem;
    color: #D1FAE5;
}
.ja-file-pill-name {
    font-weight: 600;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    max-width: 72%;
}
.ja-file-pill-meta {
    font-size: 0.72rem;
    color: #6EE7B7;
    white-space: nowrap;
}

/* ---------------- Primary & Secondary Buttons ---------------- */
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #6366F1 0%, #7C3AED 55%, #4F46E5 100%) !important;
    color: #FFFFFF !important;
    border: 1px solid rgba(165, 180, 252, 0.32) !important;
    border-radius: 12px !important;
    font-weight: 650 !important;
    font-size: 0.94rem !important;
    padding: 0.68rem 1.35rem !important;
    box-shadow: 0 10px 28px -10px rgba(99, 102, 241, 0.72), inset 0 1px 0 rgba(255, 255, 255, 0.16) !important;
    transition: transform 0.16s ease, box-shadow 0.2s ease, filter 0.2s ease !important;
}
.stButton > button[kind="primary"]:hover:not(:disabled) {
    transform: translateY(-1px) !important;
    box-shadow: 0 16px 34px -10px rgba(99, 102, 241, 0.88) !important;
    filter: brightness(1.06) !important;
}
.stButton > button[kind="primary"]:disabled {
    background: rgba(51, 65, 85, 0.55) !important;
    border-color: rgba(148, 163, 184, 0.14) !important;
    color: rgba(203, 213, 225, 0.45) !important;
    box-shadow: none !important;
}
.stButton > button[kind="secondary"],
.stDownloadButton > button {
    background: rgba(30, 41, 59, 0.55) !important;
    color: #E2E8F0 !important;
    border: 1px solid rgba(148, 163, 184, 0.2) !important;
    border-radius: 12px !important;
    font-weight: 600 !important;
    padding: 0.58rem 1.05rem !important;
    transition: all 0.18s ease !important;
}
.stButton > button[kind="secondary"]:hover,
.stDownloadButton > button:hover {
    background: rgba(51, 65, 85, 0.7) !important;
    border-color: rgba(99, 102, 241, 0.5) !important;
    color: #FFFFFF !important;
}

/* ---------------- Results Verdict Banner ---------------- */
.ja-verdict {
    position: relative;
    overflow: hidden;
    border-radius: 22px;
    padding: 1.75rem 2rem;
    border: 1px solid var(--ja-border);
    background: linear-gradient(135deg, rgba(15, 23, 42, 0.90) 0%, rgba(17, 25, 48, 0.86) 100%);
    box-shadow: 0 22px 50px -24px rgba(0, 0, 0, 0.75);
    display: flex;
    align-items: center;
    gap: 2rem;
    flex-wrap: wrap;
    margin-bottom: 1.25rem;
}
.ja-verdict.selected {
    border-color: rgba(16, 185, 129, 0.34);
    background:
        radial-gradient(ellipse 50% 90% at 0% 50%, rgba(16, 185, 129, 0.14), transparent 70%),
        linear-gradient(135deg, rgba(11, 23, 30, 0.92) 0%, rgba(15, 23, 42, 0.90) 100%);
}
.ja-verdict.rejected {
    border-color: rgba(244, 63, 94, 0.32);
    background:
        radial-gradient(ellipse 50% 90% at 0% 50%, rgba(244, 63, 94, 0.13), transparent 70%),
        linear-gradient(135deg, rgba(28, 14, 24, 0.92) 0%, rgba(15, 23, 42, 0.90) 100%);
}
.ja-verdict-body {
    flex: 1;
    min-width: 240px;
}
.ja-verdict-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.42rem;
    padding: 0.32rem 0.85rem;
    border-radius: 999px;
    font-size: 0.76rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    margin-bottom: 0.65rem;
}
.ja-verdict-badge.selected {
    background: rgba(16, 185, 129, 0.16);
    color: #6EE7B7;
    border: 1px solid rgba(16, 185, 129, 0.38);
}
.ja-verdict-badge.rejected {
    background: rgba(244, 63, 94, 0.15);
    color: #FDA4AF;
    border: 1px solid rgba(244, 63, 94, 0.38);
}
.ja-verdict-title {
    margin: 0;
    font-size: 1.55rem;
    font-weight: 800;
    color: #F8FAFC;
    letter-spacing: -0.025em;
    line-height: 1.2;
}
.ja-verdict-text {
    margin: 0.48rem 0 0 0;
    font-size: 0.92rem;
    color: #CBD5E1;
    line-height: 1.55;
    max-width: 640px;
}
.ja-verdict-meta {
    display: flex;
    flex-wrap: wrap;
    gap: 0.55rem;
    margin-top: 0.95rem;
}
.ja-meta-pill {
    font-size: 0.76rem;
    color: #CBD5E1;
    background: rgba(30, 41, 59, 0.62);
    border: 1px solid rgba(148, 163, 184, 0.16);
    border-radius: 9px;
    padding: 0.28rem 0.68rem;
}
.ja-meta-pill strong { color: #F8FAFC; font-weight: 650; }

/* ---------------- Circular Score Ring ---------------- */
.ja-ring-wrap {
    position: relative;
    width: 152px;
    height: 152px;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: center;
}
.ja-ring-svg {
    width: 152px;
    height: 152px;
    transform: rotate(-90deg);
}
.ja-ring-center {
    position: absolute;
    inset: 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
}
.ja-ring-score {
    font-size: 2.35rem;
    font-weight: 800;
    line-height: 1;
    letter-spacing: -0.04em;
    color: #FFFFFF;
}
.ja-ring-label {
    font-size: 0.7rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--ja-text-muted);
    margin-top: 0.25rem;
}

/* ---------------- KPI Stat Cards ---------------- */
.ja-kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 0.85rem;
    margin-bottom: 1.3rem;
}
@media (max-width: 900px) {
    .ja-kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
.ja-kpi-card {
    background: var(--ja-surface);
    border: 1px solid var(--ja-border);
    border-radius: 16px;
    padding: 1.05rem 1.2rem;
    position: relative;
    overflow: hidden;
    transition: transform 0.18s ease, border-color 0.2s ease;
}
.ja-kpi-card:hover {
    transform: translateY(-2px);
    border-color: rgba(148, 163, 184, 0.28);
}
.ja-kpi-card::before {
    content: "";
    position: absolute;
    left: 0; top: 0; bottom: 0;
    width: 3px;
    background: var(--accent, #6366F1);
    opacity: 0.85;
}
.ja-kpi-label {
    font-size: 0.74rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--ja-text-muted);
}
.ja-kpi-val {
    font-size: 1.82rem;
    font-weight: 800;
    color: #F8FAFC;
    letter-spacing: -0.03em;
    margin-top: 0.25rem;
    line-height: 1.15;
}
.ja-kpi-sub {
    font-size: 0.77rem;
    color: var(--ja-text-dim);
    margin-top: 0.22rem;
}

/* ---------------- Skill Cards Grid ---------------- */
.ja-skill-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
    gap: 0.8rem;
    margin-top: 0.85rem;
}
.ja-skill-card {
    background: rgba(15, 23, 42, 0.78);
    border: 1px solid rgba(148, 163, 184, 0.14);
    border-radius: 14px;
    padding: 0.95rem 1.05rem;
    transition: transform 0.16s ease, border-color 0.2s ease;
}
.ja-skill-card:hover {
    transform: translateY(-2px);
    border-color: rgba(148, 163, 184, 0.3);
}
.ja-skill-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 0.5rem;
    margin-bottom: 0.58rem;
}
.ja-skill-name {
    font-size: 0.92rem;
    font-weight: 650;
    color: #F1F5F9;
}
.ja-tier-pill {
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    padding: 0.18rem 0.52rem;
    border-radius: 999px;
}
.ja-tier-strong { background: rgba(16, 185, 129, 0.14); color: #6EE7B7; border: 1px solid rgba(16, 185, 129, 0.32); }
.ja-tier-mid    { background: rgba(245, 158, 11, 0.14); color: #FCD34D; border: 1px solid rgba(245, 158, 11, 0.32); }
.ja-tier-gap    { background: rgba(244, 63, 94, 0.14); color: #FDA4AF; border: 1px solid rgba(244, 63, 94, 0.32); }

.ja-bar-track {
    width: 100%;
    height: 7px;
    border-radius: 999px;
    background: rgba(51, 65, 85, 0.55);
    overflow: hidden;
    margin-bottom: 0.45rem;
}
.ja-bar-fill {
    height: 100%;
    border-radius: 999px;
    transition: width 0.5s ease;
}
.ja-bar-fill.strong { background: linear-gradient(90deg, #059669, #34D399); }
.ja-bar-fill.mid    { background: linear-gradient(90deg, #D97706, #FBBF24); }
.ja-bar-fill.gap    { background: linear-gradient(90deg, #E11D48, #FB7185); }

.ja-skill-foot {
    display: flex;
    justify-content: space-between;
    font-size: 0.76rem;
    color: var(--ja-text-dim);
}
.ja-skill-foot strong {
    color: #E2E8F0;
    font-weight: 650;
}

/* ---------------- Section Headers & Action Items ---------------- */
.ja-section-title {
    font-size: 0.96rem;
    font-weight: 700;
    color: #F8FAFC;
    margin: 0 0 0.25rem 0;
}
.ja-section-sub {
    font-size: 0.8rem;
    color: var(--ja-text-muted);
    margin: 0 0 0.75rem 0;
}

.ja-action-list {
    display: flex;
    flex-direction: column;
    gap: 0.58rem;
    margin-top: 0.4rem;
}
.ja-action-item {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 0.85rem;
    padding: 0.82rem 1rem;
    border-radius: 13px;
    background: rgba(15, 23, 42, 0.72);
    border: 1px solid rgba(148, 163, 184, 0.14);
}
.ja-action-item.strong { border-left: 3px solid #10B981; }
.ja-action-item.gap    { border-left: 3px solid #F43F5E; }
.ja-action-item.mid    { border-left: 3px solid #F59E0B; }

.ja-action-title {
    font-size: 0.89rem;
    font-weight: 650;
    color: #F1F5F9;
}
.ja-action-tip {
    font-size: 0.79rem;
    color: var(--ja-text-muted);
    margin-top: 0.18rem;
    line-height: 1.45;
}

/* ---------------- Empty State / Onboarding ---------------- */
.ja-empty-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 0.9rem;
    margin-top: 1.15rem;
}
@media (max-width: 850px) {
    .ja-empty-grid { grid-template-columns: 1fr; }
}
.ja-feature-card {
    background: rgba(15, 23, 42, 0.58);
    border: 1px solid rgba(148, 163, 184, 0.12);
    border-radius: 16px;
    padding: 1.15rem 1.2rem;
}
.ja-feature-num {
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.1em;
    color: #818CF8;
    margin-bottom: 0.4rem;
}
.ja-feature-title {
    font-size: 0.94rem;
    font-weight: 700;
    color: #F1F5F9;
    margin-bottom: 0.28rem;
}
.ja-feature-desc {
    font-size: 0.81rem;
    color: var(--ja-text-muted);
    line-height: 1.5;
}

/* Tabs polish */
button[data-baseweb="tab"] {
    font-weight: 600 !important;
    font-size: 0.88rem !important;
    padding: 0.65rem 1.05rem !important;
    color: #94A3B8 !important;
}
button[data-baseweb="tab"][aria-selected="true"] {
    color: #FFFFFF !important;
}
div[data-baseweb="tab-highlight"] {
    background: linear-gradient(90deg, #6366F1, #06B6D4) !important;
    height: 2.5px !important;
    border-radius: 999px;
}
div[data-baseweb="tab-border"] {
    background-color: rgba(148, 163, 184, 0.14) !important;
}

/* Footer */
.ja-footer {
    margin-top: 2.2rem;
    padding-top: 1rem;
    border-top: 1px solid rgba(148, 163, 184, 0.1);
    display: flex;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 0.5rem;
    font-size: 0.76rem;
    color: var(--ja-text-dim);
}
</style>
"""


def brand_svg(size: int = 26) -> str:
    """Crisp geometric SVG brand mark for AI Job Analyzer."""
    return f"""
    <svg width="{size}" height="{size}" viewBox="0 0 28 28" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect x="4" y="4" width="12" height="16" rx="2.8" stroke="white" stroke-width="2" fill="rgba(255,255,255,0.12)"/>
        <path d="M7.5 9H12.5M7.5 12.5H11" stroke="white" stroke-width="1.8" stroke-linecap="round"/>
        <circle cx="18.5" cy="17.5" r="5" fill="#0E1526" stroke="white" stroke-width="2"/>
        <path d="M22.2 21.2L25 24" stroke="white" stroke-width="2.2" stroke-linecap="round"/>
        <path d="M16.6 17.6L18 19L20.7 16.2" stroke="#6EE7B7" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>
    """


def score_ring_svg(score: int, selected: bool, cutoff: int = 75) -> str:
    """Animated-look circular SVG score gauge with glowing gradient stroke."""
    clamped = max(0, min(100, int(score)))
    radius = 62
    circumference = 2 * 3.14159265 * radius
    dash_offset = circumference * (1 - clamped / 100.0)

    if selected:
        c1, c2, glow = "#10B981", "#34D399", "rgba(16, 185, 129, 0.35)"
    elif clamped >= max(cutoff - 15, 0):
        c1, c2, glow = "#F59E0B", "#FBBF24", "rgba(245, 158, 11, 0.32)"
    else:
        c1, c2, glow = "#E11D48", "#FB7185", "rgba(244, 63, 94, 0.32)"

    grad_id = f"jaRingGrad_{clamped}_{'sel' if selected else 'rej'}"

    return f"""
    <div class="ja-ring-wrap">
        <svg class="ja-ring-svg" viewBox="0 0 152 152">
            <defs>
                <linearGradient id="{grad_id}" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" stop-color="{c1}"/>
                    <stop offset="100%" stop-color="{c2}"/>
                </linearGradient>
                <filter id="glow_{grad_id}" x="-20%" y="-20%" width="140%" height="140%">
                    <feDropShadow dx="0" dy="0" stdDeviation="3.5" flood-color="{glow}"/>
                </filter>
            </defs>
            <circle cx="76" cy="76" r="{radius}" fill="none" stroke="rgba(148,163,184,0.14)" stroke-width="11"/>
            <circle cx="76" cy="76" r="{radius}" fill="none"
                    stroke="url(#{grad_id})" stroke-width="11" stroke-linecap="round"
                    stroke-dasharray="{circumference:.2f}" stroke-dashoffset="{dash_offset:.2f}"
                    filter="url(#glow_{grad_id})"/>
        </svg>
        <div class="ja-ring-center">
            <div class="ja-ring-score ja-mono">{clamped}</div>
            <div class="ja-ring-label">out of 100</div>
        </div>
    </div>
    """


def skill_tier(score: float) -> tuple[str, str, str]:
    """Return (label, css_class, hex_color) matching ResumeAnalysisAgent thresholds."""
    if score >= 7:
        return ("Strong", "strong", "#10B981")
    if score >= 6:
        return ("Developing", "mid", "#F59E0B")
    return ("Gap", "gap", "#F43F5E")


def escape_text(value: str) -> str:
    """Safely HTML-escape dynamic strings."""
    return escape(str(value), quote=True)
