# Claude Context — AI-Powered Predictive Maintenance System

> Read this first. Purpose: let a new Claude Code session resume work on this project with
> minimal re-analysis. Written 2026-07-31, after a full repo analysis and roadmap-approval
> conversation but **before any implementation work has started**. If you're picking this up
> later, re-verify anything specific (file contents, line numbers) with Read/Grep before acting —
> this file is a snapshot, not a live source of truth. See also `docs/PROJECT_ANALYSIS.md` for the
> full original analysis this was distilled from.

## 1. Project Purpose

An explainable AI predictive-maintenance system: predicts industrial machine failure from
operating parameters (AI4I 2020 dataset) using XGBoost, explains predictions with SHAP, and
generates LLM-written maintenance reports (Groq/Llama-3.3-70B) as downloadable PDFs. Built as a
Streamlit app. Developer's own framing (README): an academic/learning project (B.Tech EEE
internship project, VIT Vellore), not a production deployment — but the roadmap below treats it
as something to harden toward production-quality practices.

## 2. Current Status

**No implementation work has been done yet.** Only analysis and planning:
- Full repository analysis completed and delivered to the user.
- A 10-milestone implementation roadmap was proposed, in dependency order, and **approved in
  concept** by the user (they asked for the roadmap to be written, have not yet said "go" on
  Milestone 1).
- `docs/PROJECT_ANALYSIS.md` was created — the full analysis (architecture, structure, data flow,
  ML pipeline, tech debt, known issues, roadmap, decisions).
- This file (`CLAUDE_CONTEXT.md`) was created as a faster-resume companion to that doc.
- **Zero source files have been modified.** The repo is in its original state.

**Before doing anything else:** confirm with the user which milestone to start on — do not assume
Milestone 1 is greenlit just because the roadmap was approved conceptually.

## 3. Completed Work

- [x] Full architecture, structure, data-flow, and ML-pipeline analysis.
- [x] Technical debt and known-issues inventory (see §11 and `docs/PROJECT_ANALYSIS.md` §5-6 for
      full detail).
- [x] 10-milestone roadmap with goals/files/complexity/risks/dependencies/acceptance criteria per
      milestone.
- [x] `docs/PROJECT_ANALYSIS.md` written.
- [x] `CLAUDE_CONTEXT.md` (this file) written.
- [ ] Nothing else. No code changes, no file deletions, no git commits beyond what already existed.

## 4. Pending Milestones

In approved order (highest impact / lowest risk first; full detail in
`docs/PROJECT_ANALYSIS.md` §7 — reproduced in summary here):

1. **Install & Repo Hygiene** — fix `requirements.txt` (currently UTF-16, breaks installs), delete
   `app copy.py` and empty `models/best_model.pkl` / `models/scaler.pkl`, untrack runtime-generated
   `reports/history.csv` and `reports/latest_report.pdf`. *Not started.*
2. **History Log Schema Hardening** — guaranteed CSV header on first write, ISO-8601 timestamps,
   single schema module for `reports/history.csv` shared by all readers/writers. *Not started.*
3. **Fault Isolation & Error Handling** — remove bare `except:` blocks, decouple the Groq API call
   from PDF export so one failure can't silently break the other. *Not started.*
4. **Path & Config Centralization** — replace hardcoded relative paths (`"models/..."`,
   `"reports/..."`, `"sample/..."`) with a shared config module. *Not started.*
5. **Type-Encoding Correctness Fix** — verify and persist the actual `Type` category→integer
   mapping used at training time; align UI to it. **This is a "verify first" item, not a confirmed
   bug** — see §11. *Not started.*
6. **Reproducible Training Pipeline** — implement `src/train.py` and `src/evaluate.py` for real
   (currently both are empty files); persist metrics to a file. *Not started.*
7. **App Consolidation** — make `pages/` the single source of truth, shrink `app.py` to a landing
   page, wire PDF export + AI assistant into the actual single-prediction page flow. *Not started.*
8. **Automated Tests & CI** — pytest coverage with Groq mocked; replace `test_ai.py`; GitHub
   Actions workflow. *Not started.*
9. **Persistence Upgrade (CSV → SQLite)** — internal data-access layer; CSV export stays as a
   user-facing feature. *Not started.*
10. **Documentation & Release Hygiene** — update README and in-app "About" page to match the
    stabilized system. *Not started.*

## 5. Architecture Decisions

- `pages/` (Streamlit native multipage) is the **intended long-term UI structure**. `app.py` is
  legacy/duplicate and is planned to shrink to a thin landing/dashboard page (Milestone 7) — do
  not merge `pages/` logic back into `app.py`.
- Persistence stays **CSV-shaped from the user's perspective** even after Milestone 9 — SQLite (or
  similar) is planned only as the internal store; CSV download buttons are a feature to preserve,
  not an implementation detail to remove.
- No feature scaling in the ML pipeline — XGBoost doesn't require it. `models/scaler.pkl` being a
  0-byte dead file is not a gap to fill; it should just be deleted (Milestone 1).
- The shipped model is the **plain tuned XGBoost** (no SMOTE, no `scale_pos_weight`) — confirmed
  from notebook cell order (saved in cell 66, before SMOTE experiments in cells 86-91). Any
  retraining work (Milestone 6) needs an explicit decision about whether to keep that choice; don't
  assume SMOTE/balancing should be adopted just because it exists in the notebook.
- Secrets handling (`.env` + `python-dotenv` + `.gitignore`) is already correct — preserve this
  pattern, don't change it when touching `src/ai_assistant.py`.

## 6. Coding Standards

No formal style guide exists in the repo yet (no linter config, no `pyproject.toml`, no
`setup.cfg`). Observed/implicit conventions to follow until Milestone 8 formalizes tooling:
- Plain functions in `src/`, no classes — keep that pattern unless a milestone specifically
  motivates introducing one (e.g., a data-access class in Milestone 9).
- Docstrings are short and present on most `src/` functions — keep doing that.
- Avoid bare `except:` going forward (actively being removed in Milestone 3) — always catch
  specific exceptions and surface a message.
- Avoid hardcoded relative path string literals in new code — use the config module once
  Milestone 4 lands; until then, match existing style but flag it.
- No comments explaining *what* code does — match the codebase's existing minimal-comment style.

## 7. Folder Structure

```
Predictive_Maintenance/
├── app.py                # Legacy monolithic entry point — planned to shrink (Milestone 7)
├── app copy.py            # Dead duplicate — scheduled for deletion (Milestone 1)
├── requirements.txt        # UTF-16 encoded — needs re-saving as UTF-8 (Milestone 1)
├── test_ai.py              # Manual script, not a real test — replaced in Milestone 8
├── .env                    # GROQ_API_KEY — gitignored, correct, do not touch
├── docs/
│   └── PROJECT_ANALYSIS.md # Full original analysis (architecture/data-flow/ML/debt/issues/roadmap)
├── CLAUDE_CONTEXT.md       # This file
├── data/ai4i2020.csv       # Source dataset, committed
├── models/
│   ├── xgb_tuned.pkl        # The real, shipped model artifact
│   ├── best_model.pkl       # 0 bytes, dead — delete in Milestone 1
│   └── scaler.pkl           # 0 bytes, dead — delete in Milestone 1
├── notebook/EDA.ipynb       # The actual (messy, non-reproducible) training pipeline lives here
├── pages/                   # Intended long-term UI structure
│   ├── 1_Single_Prediction.py  # Missing PDF/AI wiring — fixed in Milestone 7
│   ├── 2_Batch_Prediction.py   # Best-behaved page (has input validation) — model to follow
│   ├── 3_Analytics.py
│   ├── 4_AI_Assistant.py       # Currently fakes "top features" — see §11
│   ├── 5_Prediction_History.py
│   └── 6_About.py
├── src/
│   ├── preprocess.py        # Used only in notebook, NOT reused at inference time (drift risk)
│   ├── predict.py            # Loads model at import time, hardcoded path
│   ├── explain.py            # SHAP wrapper — used for real in the app, not decorative
│   ├── ai_assistant.py       # Groq call, unguarded (fixed in Milestone 3)
│   ├── report.py             # ReportLab PDF builder
│   ├── train.py               # EMPTY — implement in Milestone 6
│   └── evaluate.py            # EMPTY — implement in Milestone 6
├── reports/
│   ├── history.csv            # Runtime data, committed (shouldn't be) — untrack in Milestone 1
│   └── latest_report.pdf      # Runtime data, committed — untrack in Milestone 1
├── sample/sample_batch.csv
└── venv/                       # Gitignored, not tracked — confirmed correct, no action needed
```

## 8. Libraries Used

Core runtime (per `requirements.txt`, which currently needs re-encoding to UTF-8):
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
  trimming from `requirements.txt` in Milestone 1, since it bloats the install for something that
  isn't needed to *run* the app)

## 9. Environment Setup

- Platform: Windows (repo lives at `C:\Users\Gokul\Desktop\Predictive_Maintenance`), PowerShell
  primary shell.
- Python virtual environment at `venv/` — gitignored, not tracked, must be created locally
  (`python -m venv venv` + `pip install -r requirements.txt`).
- **Known blocker as of this writing:** `requirements.txt` is UTF-16 encoded with CRLF line
  endings — confirmed via `file` inspection — `pip install -r requirements.txt` may fail or
  misparse depending on toolchain. Fixing this is Milestone 1's first task.
- Run the app with `streamlit run app.py` from the repo root — **paths are currently hardcoded
  relative to the repo root**, so the app breaks if launched from elsewhere (fixed in Milestone 4).
- Requires a `.env` file at repo root with `GROQ_API_KEY=<key>` for the AI assistant feature to
  work; everything else (prediction, SHAP, batch, analytics, PDF minus AI section) works without
  it once Milestone 3's fault isolation lands — currently, a missing/invalid key can crash the
  whole predict flow (see §11).

## 10. Important Constraints

- **Do not modify files without explicit user go-ahead on a specific milestone.** The user has
  approved the roadmap conceptually but has not authorized starting implementation as of this
  writing — check current conversation state before writing code.
- **Do not delete or rewrite `reports/history.csv` destructively.** It currently contains real
  (if partially corrupted) prediction history; Milestone 2 repairs it, doesn't discard it, unless
  the user explicitly agrees historical rows are worth losing.
- **Do not commit `.env`** or any secret value under any circumstances.
- **Do not assume the Type-encoding mismatch (§11) is a confirmed bug** — verify against the
  actual fitted `LabelEncoder` behavior before changing UI labels or retraining anything.
- **Milestone order matters for minimizing rework** — e.g., don't do App Consolidation (7) before
  the underlying bugs in Milestones 2-5 are fixed, or you'll be fixing bugs and refactoring
  structure in the same pass, which the roadmap was explicitly designed to avoid.
- **This is a Windows environment** — use PowerShell-compatible commands/paths when touching
  environment setup or scripts; don't assume a POSIX shell is the default execution context.

## 11. Next Recommended Milestone

**Milestone 1 — Install & Repo Hygiene.**
Rationale: highest impact (a broken `requirements.txt` blocks literally everyone from running the
project at all) combined with the lowest risk (mostly deletions and an encoding fix, no logic
changes). It also has zero dependencies on anything else, so it's safe to start immediately once
the user says go.

Scope reminder (full detail in `docs/PROJECT_ANALYSIS.md` §7 and the approved roadmap):
- Re-save `requirements.txt` as UTF-8, trim to actual runtime dependencies.
- Delete `app copy.py`, `models/best_model.pkl`, `models/scaler.pkl` (all dead/empty).
- Untrack `reports/history.csv` and `reports/latest_report.pdf` from git (keep locally, add to
  `.gitignore`).
- Acceptance: fresh clone + fresh venv installs cleanly; `git status` clean after running the app;
  all six pages load without import errors.

## 12. Things That Should Never Be Changed Without Approval

- **`models/xgb_tuned.pkl`** — the only real shipped model artifact. Don't retrain/overwrite it
  outside of Milestone 6, and even then only with explicit sign-off on the before/after metric
  comparison.
- **`.env` and anything in it** — never read its contents into chat/logs, never commit it.
- **`reports/history.csv` content** — may contain the only record of past predictions; repair, do
  not discard, without explicit confirmation.
- **The CSV-export user experience** — even after the SQLite migration (Milestone 9), users must
  still be able to download CSVs; this is a product decision, not just an implementation detail.
- **The decision of which trained model variant ships** (plain tuned XGBoost vs. SMOTE vs.
  scale_pos_weight-balanced) — currently plain tuned XGBoost ships; changing this changes model
  behavior in production and needs explicit user sign-off, not just "the notebook also tried X."
- **Milestone ordering** — don't reorder milestones to "save time" without flagging it; the
  sequence was specifically designed to avoid rework (see §10).
- **Git history rewriting** — even when untracking large/runtime files in Milestone 1, this should
  be a normal removal commit, not a history rewrite (`git filter-branch`/`BFG`) unless the user
  explicitly asks for repo-size reduction and understands the implications.
