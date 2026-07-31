# CLAUDE.md — Project Memory: Predictive Maintenance Platform

> Read this first. Purpose: let any future Claude Code session understand this project
> immediately, without another full repository analysis. Written 2026-07-31, after a complete
> repo analysis and roadmap-approval conversation, but **before any implementation milestone has
> started**. This document supersedes `CLAUDE_CONTEXT.md` (its content is preserved and expanded
> below) as the canonical project-memory file. Companion documents: `docs/PROJECT_ANALYSIS.md`
> (full original analysis) and `ROADMAP.md` (30-milestone enterprise implementation plan). If
> you're picking this up later, re-verify anything specific (file contents, line numbers, git
> state) with Read/Grep before acting — this is a snapshot, not a live source of truth.

---

## 1. Project Overview

An explainable AI predictive-maintenance system: predicts industrial machine failure from
operating parameters (AI4I 2020 dataset) using XGBoost, explains predictions with SHAP, and
generates LLM-written maintenance reports (Groq/Llama-3.3-70B) as downloadable PDFs. Built as a
Streamlit app. The developer's own framing (README) is an academic/learning project (B.Tech EEE
internship project, VIT Vellore) — the roadmap in `ROADMAP.md` charts an approved path to evolve
it into a production-grade enterprise platform, but that work has not yet begun.

## 2. Current Project Status

**No implementation work has been done yet.** Only analysis and planning:
- Full repository analysis completed (architecture, structure, data flow, ML pipeline, technical
  debt, known issues).
- `docs/PROJECT_ANALYSIS.md` created — the full original analysis.
- `CLAUDE_CONTEXT.md` created — fast-resume context (now superseded by this file; kept in place,
  not deleted).
- `ROADMAP.md` created — 30-milestone enterprise implementation plan (M1–M30, four phases,
  releases v1.0/v1.5/v2.0/v3.0).
- This file (`CLAUDE.md`) created — canonical project memory.
- **Zero source files, models, or data have been modified.** The repository is unchanged from its
  original state.

**Before doing anything else:** confirm with the user which milestone (per `ROADMAP.md`) to start
on — do not assume Milestone 1 is greenlit just because the roadmap was approved conceptually.

## 3. Architecture Summary

Single-process Streamlit application. No API layer, no database, no containerization, no CI/CD.

```
Data (data/ai4i2020.csv, AI4I 2020 dataset)
        │
        ▼
notebook/EDA.ipynb  ← ALL training logic lives here (EDA, RandomForest baseline,
        │              XGBoost, class-imbalance experiments, SHAP, manual pickle.dump)
        ▼
models/xgb_tuned.pkl  (the only non-empty model artifact)
        │
        ├── src/predict.py       — loads model at import time, predict_motor_health()
        ├── src/explain.py       — SHAP TreeExplainer + waterfall plot
        ├── src/ai_assistant.py  — Groq (Llama-3.3-70B) prompt → maintenance narrative
        └── src/report.py        — ReportLab PDF builder
        │
        ▼
app.py (root, monolithic legacy page)  +  pages/1–6 (Streamlit native multipage app)
        │
        ▼
reports/history.csv  (append-only log, doubles as the "database")
reports/latest_report.pdf (overwritten each run)
```

Key architectural facts:
- **Frontend/backend are the same process.** Streamlit re-runs the whole script top-to-bottom on
  every interaction; no API layer, no persistence layer beyond a flat CSV.
- **"Database" is `reports/history.csv`**, opened/appended directly by UI code. No schema
  enforcement, no locking.
- **Two parallel UIs exist and have diverged**: `app.py` (single-file dashboard + predict + batch
  + analytics) and `pages/1-6` (the intended Streamlit multipage split, and the planned long-term
  structure — see §16). They overlap almost entirely.
- **Model loading is duplicated**: `src/predict.py` loads `models/xgb_tuned.pkl` unconditionally
  at import time via a hardcoded relative path; `src/explain.py::load_model` loads it again per
  page via `st.cache_resource`. Two independent in-memory copies.
- **Training/serving are disconnected**: `src/train.py` and `src/evaluate.py` are empty files.
  There is no reproducible, runnable training pipeline — only scratch notebook code produced the
  shipped model.

## 4. Folder Structure

```
Predictive_Maintenance/
├── app.py                 # Legacy monolithic entry point — planned to shrink (Roadmap M7)
├── app copy.py             # Dead duplicate — scheduled for deletion (Roadmap M1)
├── requirements.txt         # UTF-16 encoded — needs re-saving as UTF-8 (Roadmap M1)
├── test_ai.py               # Manual script, not a real test — replaced in Roadmap M8
├── .env                     # GROQ_API_KEY — gitignored, correct, do not touch
├── CLAUDE.md                # This file — canonical project memory
├── CLAUDE_CONTEXT.md        # Earlier fast-resume doc, superseded by this file, kept for history
├── ROADMAP.md               # 30-milestone enterprise implementation plan
├── docs/
│   └── PROJECT_ANALYSIS.md   # Full original analysis (architecture/data-flow/ML/debt/issues)
├── data/ai4i2020.csv        # Source dataset, committed
├── models/
│   ├── xgb_tuned.pkl          # The real, shipped model artifact (~572 KB)
│   ├── best_model.pkl         # 0 bytes, dead — delete in Roadmap M1
│   └── scaler.pkl             # 0 bytes, dead — delete in Roadmap M1 (XGBoost needs no scaler)
├── notebook/EDA.ipynb        # The actual (messy, non-reproducible) training pipeline lives here
├── pages/                    # Intended long-term UI structure
│   ├── 1_Single_Prediction.py  # Missing PDF/AI wiring — fixed in Roadmap M7
│   ├── 2_Batch_Prediction.py   # Best-behaved page (has input validation) — model to follow
│   ├── 3_Analytics.py
│   ├── 4_AI_Assistant.py       # Currently fakes "top features" — see §17
│   ├── 5_Prediction_History.py
│   └── 6_About.py
├── src/
│   ├── __init__.py             # empty
│   ├── preprocess.py            # Used only in notebook, NOT reused at inference time (drift risk)
│   ├── predict.py                # Loads model at import time, hardcoded path
│   ├── explain.py                # SHAP wrapper — used for real in the app, not decorative
│   ├── ai_assistant.py           # Groq call, unguarded (fixed in Roadmap M3)
│   ├── report.py                  # ReportLab PDF builder
│   ├── train.py                    # EMPTY — implement in Roadmap M6
│   └── evaluate.py                 # EMPTY — implement in Roadmap M6
├── reports/
│   ├── history.csv                 # Runtime data, committed (shouldn't be) — untrack in Roadmap M1
│   └── latest_report.pdf           # Runtime data, committed — untrack in Roadmap M1
├── sample/sample_batch.csv
└── venv/                            # Gitignored, not tracked — confirmed correct, no action needed
```

## 5. Technology Stack

Core runtime (per `requirements.txt`, which currently needs re-encoding to UTF-8 — it's UTF-16
with CRLF line endings, a confirmed installation blocker on many toolchains):

- **Streamlit** — UI framework, multipage app
- **XGBoost** — the prediction model
- **scikit-learn** — `LabelEncoder`, `train_test_split`, metrics (training-time only)
- **SHAP** — model explainability (`TreeExplainer`, waterfall plots)
- **imbalanced-learn (SMOTE)** — explored in notebook, **not** used in the shipped model
- **Pandas / NumPy** — data handling throughout
- **Plotly** — interactive charts (Analytics pages, dashboard)
- **Matplotlib / Seaborn** — SHAP waterfall rendering, notebook EDA plots
- **Groq SDK (`groq`)** — LLM client for the AI maintenance assistant (`llama-3.3-70b-versatile`)
- **python-dotenv** — loads `GROQ_API_KEY` from `.env`
- **ReportLab** — PDF report generation
- **Jupyter/IPython stack** — notebook only, not a runtime dependency of the app (candidate for
  trimming from `requirements.txt` in Roadmap M1)

No formal linter, type-checker, or style-enforcement tool is configured yet (no `pyproject.toml`,
no `setup.cfg`, no `.flake8`). Introducing one is in scope for Roadmap M8.

## 6. ML Pipeline

| Stage | Location | Status |
|---|---|---|
| EDA | `notebook/EDA.ipynb` cells 0-10 | Done, exploratory only |
| Preprocessing | `src/preprocess.py` + notebook | Function exists but is only exercised inside the notebook; inference path builds its DataFrame independently and does not call `preprocess()` |
| Baseline model | RandomForestClassifier, notebook cells 21-28 | Superseded, not saved |
| Model selection | Plain XGBoost → `scale_pos_weight` XGBoost → SMOTE XGBoost → tuned XGBoost | All four trained in-notebook for comparison |
| Threshold tuning | Notebook cell 64 tries a 0.35 decision threshold experimentally | **Not** what's used in the app — `predict.py` uses the model's default `.predict()` (0.5 threshold) |
| Model actually shipped | Tuned XGBoost, **without** SMOTE or `scale_pos_weight` (saved in cell 66, before the SMOTE experiments in cells 86-91 ever ran) | `models/xgb_tuned.pkl` |
| Explainability | `shap.TreeExplainer`, `src/explain.py` | Wired into the app for real (waterfall plot + top-3 features), not just notebook decoration |
| Reproducibility | `src/train.py`, `src/evaluate.py` | **Empty files.** The shipped model cannot currently be regenerated, retrained, or audited without manually re-running notebook cells in the right (non-obvious) order |
| Type encoding | `LabelEncoder` fit fresh in `preprocess()`, mapping never saved | **Unverified whether the UI's "Type 0/1/2" matches the encoder's actual alphabetical mapping** — flagged as a correctness risk, not confirmed either way (see §17, Roadmap M5) |

**Training-time data flow:** `data/ai4i2020.csv` → `preprocess()` (drop UDI/Product
ID/failure-mode flags, LabelEncode `Type`, rename columns to `Air_temperature`,
`Process_temperature`, `Rotational_speed`, `Torque`, `Tool_wear`) → `train_test_split` → several
XGBoost variants trained for comparison → tuned XGBoost `pickle.dump`'d to
`models/xgb_tuned.pkl`.

**Inference-time data flow:** Streamlit form input → `src/predict.py::predict_motor_health()`
builds a 1-row DataFrame with the exact column names the model expects → `model.predict()` /
`model.predict_proba()`. Separately, `src/explain.py` builds a SHAP `TreeExplainer` over the same
model for the same input row.

## 7. Model Information

- **Algorithm:** XGBoost classifier (`XGBClassifier`)
- **Hyperparameters (shipped model):** `n_estimators=300, max_depth=5, learning_rate=0.05,
  subsample=0.8, colsample_bytree=0.8, random_state=42, eval_metric="logloss"`
- **Class imbalance handling:** None applied to the shipped artifact — SMOTE and
  `scale_pos_weight` were both tried in the notebook but the model actually saved predates those
  experiments chronologically (see §6 table).
- **Feature scaling:** None — not required for tree-based models; `models/scaler.pkl` is a dead,
  empty (0-byte) artifact, not a missing feature.
- **Input features:** `Type` (encoded 0/1/2, mapping unverified — see §17), `Air_temperature`,
  `Process_temperature`, `Rotational_speed`, `Torque`, `Tool_wear`
- **Target:** `Machine failure` (binary: 0 = Healthy, 1 = Failure)
- **Artifact location:** `models/xgb_tuned.pkl` (~572 KB), loaded independently by
  `src/predict.py` (module-level, at import time) and `src/explain.py::load_model` (per-page,
  `st.cache_resource`) — two separate in-memory copies, a known inefficiency (see §17).
- **Decision threshold:** Default `.predict()` behavior (0.5), not the 0.35 threshold explored
  experimentally in the notebook.

## 8. Current Performance Metrics

As reported in `README.md`. **Not currently reproducible or persisted to a metrics file** —
addressed in Roadmap M6, which will persist metrics to `models/metrics.json` traceable to the
exact model artifact.

| Metric | Score |
|---|---|
| Accuracy | 98.4% |
| Precision | 83.7% |
| Recall | 74.3% |
| F1 Score | 78.7% |

Treat these as unverified/undocumented provenance until Roadmap M6 lands — they exist only as
notebook print output today.

## 9. Completed Features

- Single-machine failure prediction with SHAP waterfall explanation.
- Batch prediction via CSV upload (with input-column validation on `pages/2_Batch_Prediction.py`
  — the best-behaved page in the codebase).
- Analytics dashboard (filters, distributions, risk gauge, top-risk table).
- Prediction history log with filtering, export, and clear functionality.
- AI-generated maintenance report (Groq/Llama-3.3-70B).
- PDF report export — currently only reachable from the legacy `app.py`, not from `pages/` (a
  known gap, see §17).

## 10. Pending Milestones

Full detail (goals, files, complexity, risks, dependencies, acceptance criteria, testing
strategy, rollback strategy) lives in `ROADMAP.md`. Summary, in approved dependency order:

**Phase A — Stable Foundation (→ v1.0):**
1. Install & Repo Hygiene — fix `requirements.txt` encoding, delete dead files, untrack runtime CSVs/PDFs
2. History Log Schema Hardening — guaranteed header, ISO-8601 timestamps, shared schema module
3. Fault Isolation & Error Handling — remove bare `except:`, decouple Groq call from PDF export
4. Path & Config Centralization — shared config module, remove hardcoded relative paths
5. Type-Encoding Correctness Fix — verify and persist the actual `Type` mapping
6. Reproducible Training Pipeline — implement `src/train.py` / `src/evaluate.py` for real
7. App Consolidation — `pages/` becomes the single source of truth, `app.py` shrinks
8. Automated Tests & CI — pytest coverage, Groq mocked, GitHub Actions
9. Persistence Upgrade — CSV → SQLite behind a data-access module
10. Documentation Baseline Refresh — README/About page accuracy

**Phase B — Service Architecture & Security (→ v1.5):** M11 Backend API Extraction (FastAPI),
M12 Model Registry & Versioning, M13 Secrets/Config Hardening, M14 Authentication &
Authorization, M15 API Input Validation & Security Review, M16 Frontend Migration to Backend API,
M17 Integration & E2E Testing, M18 API Documentation.

**Phase C — Enterprise Deployment & MLOps (→ v2.0):** M19 Containerization, M20 CI/CD Pipeline
Extension, M21 Cloud Deployment, M22 Automated Retraining & Drift Detection, M23 Application
Logging & Observability, M24 Model Performance Monitoring & Alerting, M25 Load & Performance
Testing.

**Phase D — Extended Intelligence Platform (→ v3.0, all ⏸ Deferred):** M26 IoT Sensor
Integration, M27 Remaining Useful Life Prediction, M28 Digital Twin Integration, M29 Notification
System, M30 Mobile Dashboard.

**Nothing has started.** All 30 milestones are ⬜ Planned or ⏸ Deferred as of this writing.

## 11. Coding Standards

No formal style guide exists in the repo yet (no linter config, no `pyproject.toml`, no
`setup.cfg`). Observed/implicit conventions to follow until Roadmap M8 formalizes tooling:
- Plain functions in `src/`, no classes — keep that pattern unless a milestone specifically
  motivates introducing one (e.g., a data-access class in Roadmap M9, an auth module class in
  M14).
- Docstrings are short and present on most `src/` functions — keep doing that; don't add
  multi-paragraph docstrings.
- Avoid bare `except:` going forward (actively being removed in Roadmap M3) — always catch
  specific exceptions and surface a message.
- Avoid hardcoded relative path string literals in new code — use the config module once Roadmap
  M4 lands; until then, match existing style but flag it.
- No comments explaining *what* code does — match the codebase's existing minimal-comment style;
  comment only non-obvious *why*.
- Prefer small, focused functions over large multi-responsibility ones (the app.py duplication
  problem is partly a symptom of not having done this).

## 12. Naming Conventions

Derived from the existing codebase — follow these when adding new code:
- **Files:** `snake_case.py` for modules in `src/`; `pages/` files use a numeric-prefix + PascaseCase-ish
  pattern to control Streamlit's sidebar ordering (e.g., `1_Single_Prediction.py`,
  `4_AI_Assistant.py`) — preserve this numbering convention for any new page.
- **Functions:** `snake_case`, verb-first and descriptive (`predict_motor_health`,
  `generate_ai_advice`, `generate_pdf_report`, `create_explainer`).
- **Variables:** `snake_case` throughout (`motor_type`, `air_temp`, `rotational_speed`).
- **DataFrame columns at inference time:** `Type`, `Air_temperature`, `Process_temperature`,
  `Rotational_speed`, `Torque`, `Tool_wear` — must exactly match what the model was trained on;
  do not rename without updating both `src/preprocess.py` and every inference call site.
- **`reports/history.csv` columns:** `Timestamp, Type, AirTemp, ProcessTemp, RPM, Torque,
  ToolWear, Prediction, Probability` — note these are **different names** from the inference-time
  DataFrame columns above (e.g., `RPM` here vs. `Rotational_speed` there). This inconsistency is
  existing/known, not something to "fix" opportunistically — it's formally addressed in Roadmap
  M2 via `src/history_schema.py`. Don't rename one without the other outside that milestone.
- **Constants/config keys (future):** `UPPER_SNAKE_CASE`, to be introduced in `src/config.py`
  (Roadmap M4).

## 13. Git Workflow

- **Branch:** `main` only, no other branches currently exist locally or on `origin`.
- **Commit style observed in history:** short, plain, imperative-ish subject lines, no
  conventional-commit prefixes (`feat:`, `fix:`, etc.) currently in use — e.g. `Add project
  README`, `Initial commit`. Match this plain style unless the user asks to adopt conventional
  commits.
- **Author:** Gokul Yuvaraj (`yuvagokul0111@gmail.com`).
- **No CI currently gates commits or pushes** — Roadmap M8 introduces the first CI workflow; until
  then, nothing automated blocks a bad commit from landing on `main`.
- **General repo-safety rules that apply regardless of roadmap milestone:**
  - Only commit when explicitly asked.
  - Always create new commits rather than amending, unless explicitly told to amend.
  - Never force-push, never rewrite history (`git filter-branch`/`BFG`), never skip hooks, unless
    explicitly requested and understood.
  - Review `git status`/`git diff` before committing broad changes (e.g., after untracking
    `reports/` files in Roadmap M1) to avoid accidentally including secrets or unrelated files.

## 14. Testing Strategy

- **Current state: no automated tests exist.** `test_ai.py` is a manual script that calls the
  live Groq API and prints output — it has no assertions and is not wired into any test runner or
  CI. Do not treat it as a real test.
- **Planned strategy (Roadmap M8 onward):**
  - Unit tests (`pytest`) for `src/preprocess.py`, `src/predict.py`, `src/report.py`, and the
    Type-encoding contract (Roadmap M5), with the Groq client mocked — no live API calls in
    automated tests.
  - Integration/E2E tests (Roadmap M17) once a backend API exists, covering the full
    login → predict → explain → history → PDF-export flow against a disposable test database.
  - Load/performance testing (Roadmap M25) once the platform is deployed, establishing documented
    p50/p95/p99 latency baselines.
  - CI (GitHub Actions, Roadmap M8) runs the automated suite on every push/PR; nothing merges to
    `main` with a failing build once this lands.
- **Manual QA checklists** are the interim testing strategy for UI-facing changes (e.g., full
  click-through of all six pages) until automation exists — always perform these before declaring
  a milestone's acceptance criteria met.

## 15. Security Rules

- **`.env` and `GROQ_API_KEY`:** never commit `.env`, never print/log its contents, never echo the
  key value in chat, tool output, or generated docs. The current `.env` + `python-dotenv` +
  `.gitignore` pattern is correct — preserve it; Roadmap M13 extends it (environment-variable
  priority for deployed environments) rather than replacing it.
- **No authentication currently exists** — the app is single-user/trusted-environment by design
  today. Do not expose it to an untrusted network until Roadmap M14 (Authentication &
  Authorization) is complete.
- **No input validation currently exists on batch CSV upload beyond column-presence checks**
  (`pages/2_Batch_Prediction.py`) — do not treat this as production-hardened; Roadmap M15 adds
  real schema/size/range validation.
- **Never commit secrets, credentials, or API keys** in any file, including scratch/test scripts —
  `test_ai.py` currently relies on `.env`, keep it that way.
- **Bare `except:` blocks are a security-relevant anti-pattern here too** (they can silently
  swallow auth/validation failures once those exist) — Roadmap M3 removes them project-wide, and
  no new bare excepts should be introduced in the meantime.
- **Model/data files are not currently classified as sensitive** (`data/ai4i2020.csv` is a public
  benchmark dataset) — but `reports/history.csv` contains real usage history and should be
  handled as operational data, not committed to git going forward (Roadmap M1).

## 16. Rules for Modifying Code

- **Do not modify files without explicit user go-ahead on a specific milestone.** The user has
  approved `ROADMAP.md` conceptually but has not authorized starting implementation as of this
  writing — check current conversation state before writing code.
- **Do not delete or rewrite `reports/history.csv` destructively.** It currently contains real
  (if partially corrupted) prediction history; Roadmap M2 repairs it, doesn't discard it, unless
  the user explicitly agrees historical rows are worth losing.
- **Do not commit `.env`** or any secret value under any circumstances.
- **Do not assume the Type-encoding mismatch (§17) is a confirmed bug** — verify against the
  actual fitted `LabelEncoder` behavior before changing UI labels or retraining anything.
- **Milestone order matters for minimizing rework** — e.g., don't do App Consolidation (M7) before
  the underlying bugs in M2–M5 are fixed, or you'll be fixing bugs and refactoring structure in
  the same pass, which the roadmap was explicitly designed to avoid.
- **`pages/` is the intended long-term structure, not `app.py`.** Don't merge `pages/` logic back
  into `app.py`; the direction is the opposite (Roadmap M7 shrinks `app.py`).
- **This is a Windows environment** — use PowerShell-compatible commands/paths when touching
  environment setup or scripts; don't assume a POSIX shell is the default execution context.
- **Re-verify this document's claims before acting on specifics** — file line numbers and exact
  contents may drift as work progresses; use Read/Grep to confirm before editing.

## 17. Important Design Decisions

- **`pages/` is the intended long-term UI structure**, not `app.py`. `app.py` is legacy/duplicate
  and is planned to shrink to a thin landing/dashboard page (Roadmap M7).
- **Persistence stays CSV-shaped from the user's perspective** even after the SQLite migration
  (Roadmap M9) — SQLite is planned only as the *internal* store; CSV download buttons are a
  user-facing feature to preserve, not an implementation detail to remove.
- **No feature scaling in the ML pipeline** — XGBoost doesn't require it. `models/scaler.pkl`
  being a 0-byte dead file is not a gap to fill; delete it (Roadmap M1), don't repopulate it.
- **The shipped model is the plain tuned XGBoost** (no SMOTE, no `scale_pos_weight`) — confirmed
  from notebook cell order (saved in cell 66, before the SMOTE experiments in cells 86-91). Any
  retraining work (Roadmap M6) needs an explicit decision about whether to keep that choice; don't
  assume SMOTE/balancing should be adopted just because it exists in the notebook.
- **Secrets handling (`.env` + `python-dotenv` + `.gitignore`) is already correct** — preserve
  this pattern, don't change it when touching `src/ai_assistant.py`.
- **Future-enhancement milestones (Phase D / v3.0: IoT, RUL prediction, Digital Twin,
  notifications, mobile) are all sourced directly from the project's own README and
  `pages/6_About.py`** — not invented. Treat them as legitimate long-term direction, but firmly
  deferred until Phase C (v2.0) is production-stable.
- **Type-encoding mismatch is flagged but not yet confirmed as an actual bug** — treat it as
  "verify before fixing," not "known broken." Don't change UI labels or retrain based on an
  assumption; confirm the encoder's real output first (Roadmap M5).
- **No code should be written until the user explicitly approves starting a milestone** — all
  work to date has been analysis, documentation, and planning only.

## 18. Known Technical Debt

- `requirements.txt` is UTF-16 encoded — installation blocker on many toolchains (confirmed via
  `file` inspection, not just a style nit).
- Duplicate entry points (`app.py` vs. `pages/`) with diverging logic — `app copy.py` is a dead
  duplicate file tracked in git.
- No reproducible training pipeline — `src/train.py` and `src/evaluate.py` are empty; the shipped
  model cannot currently be regenerated or audited.
- Unpersisted `Type` label-encoding mapping — unverified correctness risk (see §17).
- Flat-file "database" (`reports/history.csv`) with no schema enforcement, a confirmed corrupted
  `Timestamp` column (values truncated to `MM:SS.f`, missing date/hour), and no guaranteed header
  on first write.
- Bare `except:` blocks throughout `app.py` that mask real failures behind generic messages.
- Hardcoded relative paths throughout `src/` and `pages/` — the app only works when launched from
  the repo root.
- No automated tests, no CI, no containerization, no deployment pipeline, no monitoring.
- Runtime-generated files (`reports/history.csv`, `reports/latest_report.pdf`) committed to git.
- `models/best_model.pkl` and `models/scaler.pkl` are 0-byte dead artifacts.
- Unguarded Groq API call in `app.py` couples PDF export to AI-report success — a network/auth
  failure in one silently blocks the other.
- `pages/1_Single_Prediction.py` never wires up PDF export or the AI assistant — those features
  are only reachable via the legacy root `app.py`.
- `pages/4_AI_Assistant.py` fabricates "top features" from raw input values rather than real SHAP
  impact scores.
- Model is loaded twice independently (`src/predict.py` at import time, `src/explain.py` via
  `st.cache_resource`) — redundant memory use, no single source of truth.

## 19. Future Roadmap Summary

Full detail in `ROADMAP.md`. High-level release plan:

- **v1.0 — "Stable Foundation"** (Roadmap M1–M10): correctness and reliability fixes to the
  existing single-user Streamlit app — clean install, correct data, error isolation, path
  portability, verified model encoding, reproducible training, one consolidated UI, automated
  tests, SQLite-backed persistence, accurate docs. No architecture change.
- **v1.5 — "Service-Oriented & Secured"** (M11–M18): extract a FastAPI backend, add a model
  registry, harden secrets/config, add authentication/authorization and input validation, migrate
  the Streamlit frontend to be an API client, add integration/E2E tests and API docs.
- **v2.0 — "Enterprise Deployment & MLOps"** (M19–M25): containerize, build CI/CD deployment
  automation, deploy to staging/production cloud environments, automate retraining with drift
  detection, add structured logging/observability and model-performance alerting, establish load-
  test baselines. This is the actual "production-grade enterprise platform" bar.
- **v3.0 — "Extended Intelligence Platform"** (M26–M30, all currently deferred): real-time IoT
  sensor ingestion, Remaining Useful Life prediction, digital-twin visualization, notification
  system, mobile dashboard — all sourced from the project's own stated future direction.

`ROADMAP.md` §6 ("Definition of Done") defines the exact, checkable bar for calling this project
production-ready (v2.0). `ROADMAP.md` §7 has a full per-milestone progress checklist.

---

*This file should be updated (not replaced) as milestones complete — move items from §10/§19 into
§9 (Completed Features) and §2 (Current Status), update §18 as debt is resolved, and keep §7's
metrics/model info current as Roadmap M6 lands.*
