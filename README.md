<div align="center">

# ⚡ AI Job Analyzer with ELK Stack

**Precision Resume-to-JD Skill Scoring powered by LangChain, Parallel LLM Agents, Kubernetes & Centralized ELK Observability**

[![Python 3.11](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![OpenAI gpt-4.1-mini](https://img.shields.io/badge/OpenAI-gpt--4.1--mini-412991?style=for-the-badge&logo=openai&logoColor=white)](https://platform.openai.com/)
[![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)
[![Kubernetes](https://img.shields.io/badge/Kubernetes-Deployed-326CE5?style=for-the-badge&logo=kubernetes&logoColor=white)](https://kubernetes.io/)
[![ELK Stack](https://img.shields.io/badge/ELK-Observability-005571?style=for-the-badge&logo=elastic&logoColor=white)](https://www.elastic.co/elastic-stack)

</div>

---

## Architecture Overview

![AI Job Analyzer — Architecture & ELK LLMOps Flowchart](docs/architecture_flowchart_linkedin.png)

> Editable diagram source: [`docs/architecture_flowchart.html`](docs/architecture_flowchart.html)

---

## Key Features

- **Smart Document Parsing** — Accepts candidate resumes (`PDF` / `TXT`) and job descriptions (`PDF` / `TXT` upload **or** pasted text via `_TextUploadAdapter`).
- **Two-Stage LLM Agent (`ResumeAnalysisAgent`)** —
  1. Extracts core technical skills from the job description using LangChain `ChatOpenAI` (`gpt-4.1-mini`, `temperature=0`, strict JSON output).
  2. Evaluates each skill concurrently against the resume (first 2,500 characters) using a `ThreadPoolExecutor(max_workers=3)`.
- **Configurable Shortlist Cutoff** — Adjustable sidebar slider (`40–95`, default `75/100`) for instant **Shortlisted** vs **Below Cutoff** verdicts.
- **Executive Streamlit Dashboard** — Custom dark aurora design system (`src/ui/styles.py`, `.streamlit/config.toml`) with:
  - SVG Score Ring, KPI cards, and coverage breakdown
  - Interactive **Altair** charts (Skill Proficiency Bar with 7/10 target line, Readiness Donut, Session History)
  - Filterable & searchable **Skill Matrix** (cards + sortable DataFrame table)
  - Prioritized **Action Plan** tailored to Skill Gaps and Developing skills
- **Structured Exports** — One-click downloads in **JSON**, **CSV Scorecard**, and **Markdown Summary** formats.
- **End-to-End ELK Observability** — Structured Python file logging (`logs/log_*.log`) with detailed `CustomException` tracebacks, live log tail viewer inside the app, and full Kubernetes manifests for **Filebeat → Logstash → Elasticsearch → Kibana**.

---

## How Scoring Works

Every extracted skill is scored from `0` to `10` against the resume text.

$$\text{Overall Score} = \left\lfloor \frac{\sum_{i=1}^{N} \text{score}_i}{10 \times N} \times 100 \right\rfloor$$

| Skill Tier | Score Range | Meaning |
| :--- | :---: | :--- |
| **Strong** | `7 – 10` | Clear proficiency evidenced on the resume |
| **Developing** | `6` | Visible foundation; close to target threshold |
| **Skill Gap** | `0 – 5` | Weak or missing evidence; priority growth area |

A candidate is marked **Shortlisted** when `overall_score >= cutoff_score` (default `75/100`).

---

## Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Frontend & Visuals** | Streamlit, Altair, Pandas, custom CSS/SVG (`src/ui/`) |
| **AI & Document Processing** | LangChain (`langchain-openai`), OpenAI `gpt-4.1-mini` (`temperature=0`), `pypdf`, `ThreadPoolExecutor` |
| **Logging & Error Handling** | Python `logging` (`logs/*.log`), custom `CustomException` with file & line metadata |
| **Containerization** | Docker (`python:3.11-slim`, port `8501`) |
| **Orchestration** | Kubernetes (`streamlit-app` Deployment, `LoadBalancer` Service `:80 → :8501`) |
| **Observability (ELK Stack)** | Filebeat `7.17.28` (DaemonSet), Logstash `7.17.0`, Elasticsearch `8.11.1` (2Gi PVC), Kibana `7.17.0` (`NodePort :30601`) |

---

## Project Structure

```text
3-JOB ANALYSER WITH ELK STACK/
├── app.py                        # Streamlit entry point & session orchestration
├── setup.py                      # Package metadata (v1.0.0)
├── requirements.txt              # Python dependencies (streamlit, langchain-openai, pypdf)
├── Dockerfile                    # Container image definition (python:3.11-slim, :8501)
├── k8s-deployment.yaml           # Streamlit Deployment & LoadBalancer Service
├── elasticsearch.yaml            # ES 8.11.1 PVC, Deployment & Service (logging ns)
├── logstash.yaml                 # Logstash 7.17.0 ConfigMap, Deployment & Service
├── filebeat.yaml                 # Filebeat 7.17.28 ConfigMap, DaemonSet & RBAC
├── kibana.yaml                   # Kibana 7.17.0 Deployment & NodePort Service (:30601)
├── .streamlit/
│   └── config.toml               # Dark theme & Streamlit client configuration
├── docs/
│   ├── architecture_flowchart.html
│   └── architecture_flowchart_linkedin.png
├── logs/                         # Timestamped runtime log files (log_*.log)
└── src/
    ├── common/
    │   ├── logger.py             # File logger factory
    │   └── custom_exception.py   # Detailed exception wrapper (file & line info)
    ├── core/
    │   └── agents.py             # ResumeAnalysisAgent (PDF/TXT, LLM extraction, parallel scoring)
    └── ui/
        ├── ui.py                 # JobAnalyzerUI (Control Deck, Upload Studio, tabs, exports)
        ├── charts.py             # Altair skill bar, readiness donut & history charts
        └── styles.py             # Custom CSS design system & SVG helpers
```

---

## Quick Start (Local)

### 1. Clone & Install

```bash
git clone <your-repo-url>
cd "3-JOB ANALYSER WITH ELK STACK"

python -m venv .venv
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# macOS / Linux
# source .venv/bin/activate

pip install --no-cache-dir -e .
```

### 2. Run the Application

```bash
# Optional: pre-populate the sidebar API key from the environment
export OPENAI_API_KEY="sk-your-openai-api-key"     # Windows PowerShell: $env:OPENAI_API_KEY="sk-..."

streamlit run app.py
```

Open `http://localhost:8501` in your browser, enter your OpenAI API key in the **Control Deck** sidebar (if not set via `OPENAI_API_KEY`), upload a resume and job description (or paste JD text), and click **Analyze Resume vs Job Description**.

---

## Docker Deployment

```bash
# Build the image
docker build -t streamlit-app:latest .

# Run locally on port 8501
docker run --rm -p 8501:8501 \
  -e OPENAI_API_KEY="sk-your-openai-api-key" \
  streamlit-app:latest
```

---

## Kubernetes & ELK Stack Deployment

### 1. Create the `logging` Namespace

```bash
kubectl create namespace logging
```

### 2. Deploy the ELK Observability Stack

```bash
kubectl apply -f elasticsearch.yaml
kubectl apply -f logstash.yaml
kubectl apply -f filebeat.yaml
kubectl apply -f kibana.yaml
```

### 3. Deploy the Streamlit Application

Ensure the `streamlit-app:latest` image is available to your cluster (e.g., Minikube / Kind / local registry — `k8s-deployment.yaml` uses `imagePullPolicy: IfNotPresent`), then apply:

```bash
kubectl apply -f k8s-deployment.yaml
```

### 4. Verify Pods & Services

```bash
kubectl get pods,svc
kubectl get pods,svc,pvc -n logging
```

### Service & Port Summary

| Component | Namespace | Kind | Port(s) | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `streamlit-service` | `default` | `LoadBalancer` | `80 → 8501` | Main AI Job Analyzer web UI |
| `filebeat` | `logging` | `DaemonSet` | → `5044` | Tails `/var/log/containers/*.log` with K8s/host/cloud metadata |
| `logstash` | `logging` | `Deployment` | `5044`, `9600` | Beats input (`:5044`), outputs index `filebeat-%{+YYYY.MM.DD}` |
| `elasticsearch` | `logging` | `Deployment` | `9200` | Single-node (`-Xms512m -Xmx512m`), `2Gi` `elasticsearch-pvc` |
| `kibana` | `logging` | `NodePort` | `5601 → 30601` | Connects to `http://elasticsearch:9200` |

> **Note:** For local clusters (e.g. Minikube), you can reach the services via `minikube service streamlit-service` and `minikube service kibana -n logging`.

---

## Observability & Logging Pipeline

1. Application events and errors are recorded through `src/common/logger.py` into timestamped files under `logs/log_YYYY-MM-DD_HH-MM-SS.log` (and surfaced live in the **History & ELK Logs** tab inside the UI).
2. In Kubernetes, **Filebeat** runs as a `DaemonSet` with RBAC permissions to collect `/var/log/containers/*.log` and attach Kubernetes, host, and cloud metadata.
3. Logs are shipped over Beats protocol to `logstash.logging.svc.cluster.local:5044`.
4. **Logstash** processes events via its ConfigMap pipeline (`logstash.conf`) and indexes them into **Elasticsearch** under `filebeat-%{+YYYY.MM.DD}`.
5. **Kibana** (`NodePort 30601`) queries Elasticsearch for real-time log exploration, filtering, and monitoring dashboards.

---

## Configuration & Security Notes

- **API Key Handling:** `OPENAI_API_KEY` is read from the environment as an optional default and can be entered directly in the sidebar. It is kept only in session memory.
- **No Secrets in Git:** Keep `.env` files out of version control (already listed in `.gitignore`).
- **Dev/Local ELK Defaults:** `elasticsearch.yaml` configures `discovery.type=single-node` with `xpack.security.enabled="false"` for straightforward local/demo Kubernetes setups. Enable TLS, authentication, and multi-node replication before exposing Elasticsearch in production.

---

## Author

**Rohan Jha**

- Project: `JOB ANALYSER WITH ELK STACK` (`v1.0.0`)
- Built with Streamlit, LangChain, OpenAI `gpt-4.1-mini`, Docker, Kubernetes, and the Elastic (ELK) Stack.
