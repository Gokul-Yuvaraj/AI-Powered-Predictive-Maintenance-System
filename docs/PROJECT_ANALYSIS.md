# Project Analysis — AI-Powered Predictive Maintenance System

> Purpose: this document exists so a future Claude Code session (or any new contributor) can
> understand this project's architecture, state, and known problems in one read, without having
> to re-derive them from scratch. Written 2026-07-31. Treat file paths and line numbers as
> accurate as of that date — re-verify with Read/Grep before acting on anything specific, since
> the roadmap below assumes ongoing changes.

## 1. Architecture Overview

Single-user Streamlit ML web app that predicts industrial machine failure from operating
parameters (AI4I 2020 dataset), explains predictions with SHAP, and generates an LLM-written
maintenance report via Groq. It is a "notebook → pickle → app" project, not a productionized
pipeline: there is no training service, no database, no API layer — everything runs inside the
Streamlit process.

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
  + analytics) and `pages/1-6` (the intended Streamlit multipage split). They overlap almost
  entirely.
- **Model loading is duplicated**: `src/predict.py` loads `models/xgb_tuned.pkl` unconditionally
  at import time via a hardcoded relative path; `src/explain.py::load_model` loads it again per
  page via `st.cache_resource`. Two independent in-memory copies.
- **Training/serving are disconnected**: `src/train.py` and `src/evaluate.py` are empty files.
  There is no reproducible, runnable training pipeline — only scratch notebook code produced the
  shipped model.

## 2. Current Project Structure

```
Predictive_Maintenance/
├── app.py                     # Legacy monolithic entry point (dashboard+predict+batch+analytics)
├── app copy.py                # Dead duplicate of app.py — should not exist, not deleted yet
├── requirements.txt           # UTF-16 encoded (installation hazard), untrimmed dev deps
├── test_ai.py                 # Manual script, not an automated test; hits live Groq API
├── .env                       # GROQ_API_KEY, correctly gitignored, not committed
├── .gitignore
├── README.md
│
├── data/
│   └── ai4i2020.csv            # Source dataset (10k rows), committed to git
│
├── models/
│   ├── xgb_tuned.pkl           # The only real, non-empty model artifact (~572 KB)
│   ├── best_model.pkl          # 0 bytes — broken/dead artifact
│   └── scaler.pkl              # 0 bytes — broken/dead artifact, unused (no scaling in pipeline)
│
├── notebook/
│   └── EDA.ipynb                # The actual ML pipeline lives here: EDA → RandomForest baseline
│                                 # → XGBoost → scale_pos_weight/SMOTE experiments → tuned XGBoost
│                                 # → manual pickle.dump → SHAP exploration. Messy, iterative,
│                                 # duplicated cells; not meant to be re-run top-to-bottom reliably.
│
├── pages/                       # Streamlit native multipage app (the "intended" structure)
│   ├── 1_Single_Prediction.py   # Duplicates app.py's predict flow; does NOT wire up PDF/AI report
│   ├── 2_Batch_Prediction.py    # Best-behaved page: validates required CSV columns before use
│   ├── 3_Analytics.py           # Filterable dashboard over reports/history.csv
│   ├── 4_AI_Assistant.py        # Re-generates a report from a selected history row (fake "top
│   │                             # features" — raw input values, not real SHAP impacts)
│   ├── 5_Prediction_History.py  # Table view + CSV export + "clear history" button
│   └── 6_About.py               # Static project description page
│
├── src/
│   ├── __init__.py               # empty
│   ├── preprocess.py             # preprocess(df): drops failure-mode columns, LabelEncodes
│   │                              # "Type", renames columns to match inference-time names.
│   │                              # Used only in the notebook, NOT reused at inference time.
│   ├── predict.py                # predict_motor_health(): loads model at import time,
│   │                              # builds a 1-row DataFrame, returns (prediction, probability)
│   ├── explain.py                # load_model(), create_explainer(), get_shap_values(),
│   │                              # get_waterfall_plot() — SHAP TreeExplainer wrapper
│   ├── ai_assistant.py           # generate_ai_advice(): builds a long prompt, calls Groq
│   │                              # (llama-3.3-70b-versatile), returns markdown report text
│   ├── report.py                 # generate_pdf_report(): ReportLab-based PDF builder
│   ├── train.py                  # EMPTY — no training pipeline exists outside the notebook
│   └── evaluate.py               # EMPTY — no evaluation pipeline exists outside the notebook
│
├── reports/
│   ├── history.csv               # Runtime-generated prediction log, committed to git (shouldn't be)
│   └── latest_report.pdf         # Runtime-generated, overwritten each run, committed to git
│
├── sample/
│   └── sample_batch.csv          # Sample CSV offered for batch-prediction download
│
├── docs/
│   └── PROJECT_ANALYSIS.md       # This file
│
└── venv/                          # Local virtualenv — gitignored, not tracked (confirmed)
```

## 3. Data Flow

**Training-time (manual, notebook-only):**
`data/ai4i2020.csv` → `src/preprocess.py::preprocess()` (drop UDI/Product ID/failure-mode flags,
LabelEncode `Type`, rename columns to `Air_temperature`, `Process_temperature`,
`Rotational_speed`, `Torque`, `Tool_wear`) → `train_test_split` → several XGBoost variants tried
(plain, `scale_pos_weight`-balanced, SMOTE-balanced, hyperparameter-tuned) → the **plain tuned
XGBoost** (no SMOTE, no scale_pos_weight — see cell 61/66 in the notebook) is the one actually
`pickle.dump`'d to `models/xgb_tuned.pkl`. The `LabelEncoder` fit on `Type` is never persisted.

**Inference-time (app):**
User input (Streamlit form fields, in raw physical units + integer `Type` 0/1/2) →
`src/predict.py::predict_motor_health()` builds a 1-row DataFrame with the exact column names the
model expects → `model.predict()` / `model.predict_proba()` → `(prediction, probability)`.
Separately, `src/explain.py` builds a SHAP `TreeExplainer` over the same model and produces a
waterfall plot + per-feature impact values for the same input row.

**Logging:**
Every prediction (single or, in `app.py` only, part of a batch) appends a row to
`reports/history.csv` via `csv.writer` — positionally, not through pandas, and with no header
written if the file doesn't already exist.

**Downstream consumption of history.csv:**
`pages/3_Analytics.py`, `pages/4_AI_Assistant.py`, `pages/5_Prediction_History.py`, and `app.py`'s
own dashboard section all independently `pd.read_csv("reports/history.csv")` and access columns
by hardcoded name (`Timestamp`, `Type`, `AirTemp`, `ProcessTemp`, `RPM`, `Torque`, `ToolWear`,
`Prediction`, `Probability`). There is no shared schema module — column names are duplicated
string literals across five+ files.

**Reporting:**
`app.py` (only) additionally sends the prediction + SHAP top-3 features + input data to
`src/ai_assistant.py::generate_ai_advice()` (Groq LLM call) and then to
`src/report.py::generate_pdf_report()` to produce `reports/latest_report.pdf`. This flow does
**not** exist in `pages/1_Single_Prediction.py`, so the multipage nav's "real" single-prediction
page cannot produce a PDF or AI report — only the legacy root page can.

## 4. ML Pipeline

| Stage | Location | Status |
|---|---|---|
| EDA | `notebook/EDA.ipynb` cells 0-10 | Done, exploratory only |
| Preprocessing | `src/preprocess.py` + notebook | Function exists but is only exercised inside the notebook; inference path builds its DataFrame independently and does not call `preprocess()` |
| Baseline model | RandomForestClassifier, notebook cells 21-28 | Superseded, not saved |
| Model selection | Plain XGBoost → `scale_pos_weight` XGBoost → SMOTE XGBoost → tuned XGBoost (`n_estimators=300, max_depth=5, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8`) | All four trained in-notebook for comparison |
| Threshold tuning | Notebook cell 64 tries a 0.35 decision threshold experimentally | **Not** what's used in the app — `predict.py` uses the model's default `.predict()` (0.5 threshold) |
| Model actually shipped | Tuned XGBoost, **without** SMOTE or `scale_pos_weight** (saved in cell 66, before the SMOTE experiments in cells 86-91 ever ran) | `models/xgb_tuned.pkl` |
| Explainability | `shap.TreeExplainer`, `src/explain.py` | Wired into the app for real (waterfall plot + top-3 features), not just notebook decoration |
| Metrics reported in README | Accuracy 98.4%, Precision 83.7%, Recall 74.3%, F1 78.7% | Only exist as notebook print output — not persisted to any file, not reproducibly traceable to a specific model artifact |
| Reproducibility | `src/train.py`, `src/evaluate.py` | **Empty files.** The shipped model cannot currently be regenerated, retrained, or audited without manually re-running notebook cells in the right (non-obvious) order |
| Type encoding | `LabelEncoder` fit fresh in `preprocess()`, mapping never saved | **Unverified whether the UI's "Type 0/1/2" matches the encoder's actual alphabetical mapping** — flagged as a correctness risk, not confirmed either way |

## 5. Technical Debt

- `app copy.py` — leftover duplicate of `app.py`, tracked in git, should be deleted.
- Large/runtime artifacts committed to git: `data/ai4i2020.csv`, `models/xgb_tuned.pkl` (fine to
  keep, it's a real artifact), but also `reports/history.csv` and `reports/latest_report.pdf`,
  which are **runtime state generated by using the app**, not source — every local run produces
  unrelated git diffs.
- `models/best_model.pkl` and `models/scaler.pkl` are 0-byte dead files.
- Bare `except:` clauses throughout `app.py` (dashboard section, chart rendering) swallow all
  exceptions and hide real failures behind generic "no data yet" messages.
- Hardcoded relative paths everywhere (`"models/xgb_tuned.pkl"`, `"reports/history.csv"`,
  `"sample/sample_batch.csv"`) — the app only works if launched from the repo root.
- Recommendation thresholds (torque > 70, tool_wear > 150, etc.) duplicated verbatim in both
  `app.py` and `pages/1_Single_Prediction.py`.
- No logging framework — nothing but Streamlit UI messages; no server-side record of errors or
  Groq API failures.
- No automated tests, no CI. `test_ai.py` is a manual script with no assertions that costs a real
  Groq API call every time it's run.
- `requirements.txt` is UTF-16 encoded with CRLF line endings — a real installation blocker on
  many toolchains, not just a style issue.
- `src/preprocess.py` is dead code at inference time — training and serving build their feature
  DataFrames independently, so they can silently drift out of sync.

## 6. Known Issues

1. **Type-encoding mismatch risk (unverified, high severity if true).** `preprocess()` fits a
   fresh `LabelEncoder` on `Type` at training time; its category→integer mapping was never saved.
   The UI presents "Motor Type" as raw integers 0/1/2 with no documented mapping back to the
   dataset's L/M/H categories. If the assumed mapping doesn't match the encoder's actual output,
   every prediction is using the wrong machine type. **Needs verification before being treated as
   confirmed** — check by re-running the encoder against the dataset and comparing.
2. **Corrupted `Timestamp` column in `reports/history.csv`.** Confirmed via raw byte inspection:
   rows contain values like `44:31.3`, `08:14.7` — truncated to `MM:SS.f`, missing date/hour.
   Breaks `pd.to_datetime` parsing (silently masked by `errors="coerce"` in
   `pages/3_Analytics.py`, but would raise unguarded in `app.py`'s dashboard section were it not
   inside a bare `except`).
3. **Empty/broken model artifacts shipped.** `models/best_model.pkl` and `models/scaler.pkl` are
   literally 0 bytes.
4. **Unguarded Groq call blocks unrelated features.** `generate_ai_advice()` (`app.py`) has no
   try/except around the network call. A missing/invalid `GROQ_API_KEY` or network failure aborts
   the script *after* SHAP/recommendations render but *before* `generate_pdf_report()` runs — an
   AI/network failure silently kills PDF export too, despite the two being logically unrelated.
5. **`history.csv` has no guaranteed header on first write.** `app.py` appends rows via
   `csv.writer` and never writes a header if the file doesn't exist; the current header was seeded
   manually. A fresh clone that deletes `reports/history.csv` and makes one prediction will
   produce a headerless file that breaks every downstream `df["ColumnName"]` access.
6. **`app.py`'s scatter/metric code depends on `history.csv`'s column names coincidentally**
   matching in-memory variable names (`RPM`, `ToolWear`) rather than referencing them
   consistently — fragile, easy to break silently if the CSV schema changes.
7. **`requirements.txt` UTF-16 encoding** will cause `pip install -r requirements.txt` to fail or
   misparse on many standard toolchains — confirmed via `file` inspection, not just theoretical.
8. **`pages/1_Single_Prediction.py` never calls `generate_pdf_report()` or
   `generate_ai_advice()`.** The README advertises PDF report generation and an AI assistant as
   core features, but they are only reachable through the legacy root `app.py`, not through the
   actual multipage navigation's prediction flow.
9. **`pages/4_AI_Assistant.py` fabricates "top features"** using raw input values
   (`[["Torque", selected["Torque"]], ...]`) instead of real SHAP impact values — cosmetically
   similar to the real explanation but not actually SHAP output.

## 7. Recommended Roadmap

Full milestone-level detail (goals, files affected, complexity, risks, dependencies, acceptance
criteria) was produced separately and approved for execution in this order. Summary:

1. **Install & Repo Hygiene** — fix `requirements.txt` encoding, delete `app copy.py` and the
   empty `.pkl` files, untrack runtime-generated `reports/` files. *Highest impact, lowest risk —
   unblocks everything else.*
2. **History Log Schema Hardening** — guaranteed header on first write, consistent ISO-8601
   timestamps, single schema module shared by all readers/writers.
3. **Fault Isolation & Error Handling** — remove bare `except:`, decouple the Groq call from PDF
   export so one failing feature can't silently break another.
4. **Path & Config Centralization** — replace hardcoded relative paths with a single config
   module; verify the app works regardless of launch directory.
5. **Type-Encoding Correctness Fix** — determine and persist the actual `Type` mapping used at
   training time; align the UI to it. Resolves Known Issue #1.
6. **Reproducible Training Pipeline** — implement `src/train.py` and `src/evaluate.py` for real,
   using the corrected encoding contract from step 5; persist metrics to a file.
7. **App Consolidation** — make `pages/` the single source of truth, reduce `app.py` to a lean
   landing page, wire PDF export + AI assistant into the actual single-prediction flow, dedupe
   recommendation-threshold logic into a shared module.
8. **Automated Tests & CI** — pytest coverage (preprocessing, prediction, PDF generation, the
   Type-encoding contract) with Groq mocked; replace `test_ai.py`; add a CI workflow.
9. **Persistence Upgrade (CSV → SQLite)** — data-access module behind a single interface,
   preserving CSV export as a feature rather than the storage format.
10. **Documentation & Release Hygiene** — bring README and the in-app "About" page in line with
    the stabilized system; document model provenance and metrics.

Ordering rationale: safe, high-value fixes first (1-4); the one confirmed-risky correctness fix
next once the app is stable enough to validate it against (5); bigger structural builds only
after the underlying bugs are fixed, so consolidation (7) and persistence (9) are pure
refactoring exercises rather than bug-fixing-while-restructuring.

## 8. Important Implementation Decisions

Decisions already made (and why), to avoid relitigating them in future sessions:

- **`pages/` is the intended long-term structure, not `app.py`.** `app.py` is legacy/duplicate and
  should shrink to a landing page rather than pages/ being merged back into it.
- **CSV remains the export format even after a persistence upgrade** (Milestone 9) — SQLite (or
  similar) is planned only as the *internal* store; download buttons that produce CSV are a
  user-facing feature to keep, not a data-layer implementation detail to remove.
- **The shipped model is the plain tuned XGBoost, not the SMOTE or scale_pos_weight variants.**
  Any retraining work (Milestone 6) needs an explicit decision about whether to keep that choice
  or switch — don't assume SMOTE/balancing should be adopted just because it was explored in the
  notebook.
- **No scaler is used in the pipeline** — `models/scaler.pkl` being empty is not a missing feature
  to restore, XGBoost doesn't require feature scaling. The file is dead and should simply be
  deleted, not repopulated.
- **Secrets handling is already correct** — `.env` + `python-dotenv` + `.gitignore` — do not
  change this pattern when touching `src/ai_assistant.py`.
- **`venv/` is correctly gitignored and untracked** — confirmed via `git check-ignore`; no action
  needed there despite it being large on disk.
- **Type-encoding mismatch (Known Issue #1) is flagged but not yet confirmed as an actual bug** —
  treat it as "verify before fixing," not "known broken." Don't change UI labels or retrain
  based on an assumption; confirm the encoder's real output first.
- **No code should be written until the user explicitly approves starting a milestone** — this
  document and the roadmap were produced as analysis/planning only; nothing in the repo has been
  modified as of this writing.
