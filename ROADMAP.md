# ROADMAP.md — Predictive Maintenance Platform

**Master implementation plan for transforming this project from an academic prototype into a
production-grade enterprise platform.**

> Snapshot date: 2026-07-31. Status: analysis and planning complete; **no implementation
> milestones have been started**. This document is self-contained — a future Claude Code session
> should be able to resume work using only this file (companion detail lives in
> `docs/PROJECT_ANALYSIS.md` and `CLAUDE_CONTEXT.md`). Every milestone below is grounded in the
> current repository and the project's own stated future direction (README "Future Improvements"
> and `pages/6_About.py`) — nothing here is speculative feature invention.

---

## 1. Current Project Status

### Completed Work
- Full repository analysis (architecture, data flow, ML pipeline, technical debt, known issues).
- `docs/PROJECT_ANALYSIS.md` — detailed analysis document.
- `CLAUDE_CONTEXT.md` — fast-resume context for future sessions.
- This roadmap.
- **No source code, model, or data files have been modified.** The repository is unchanged from
  its original state.

### Current Architecture
Single-process Streamlit application. No API layer, no database, no containerization, no CI/CD.
Model training happens manually in `notebook/EDA.ipynb`; there is no reproducible training
pipeline (`src/train.py` and `src/evaluate.py` are empty). Prediction history is stored in a flat
CSV (`reports/history.csv`) read and written positionally by five+ independent files. Two
overlapping UIs exist: legacy `app.py` and the intended `pages/1-6` multipage structure.

### Model Performance
As reported in `README.md` (not currently reproducible or persisted to a metrics file — this is
addressed in Milestone 6):

| Metric | Score |
|---|---|
| Accuracy | 98.4% |
| Precision | 83.7% |
| Recall | 74.3% |
| F1 Score | 78.7% |

Model: XGBoost (`n_estimators=300, max_depth=5, learning_rate=0.05, subsample=0.8,
colsample_bytree=0.8`), trained without SMOTE or `scale_pos_weight` balancing, despite both being
explored in the notebook. No scaler is used (XGBoost doesn't require one).

### Existing Features
- Single-machine failure prediction with SHAP waterfall explanation.
- Batch prediction via CSV upload.
- Analytics dashboard (filters, distributions, risk gauge, top-risk table).
- Prediction history log with filtering/export/clear.
- AI-generated maintenance report (Groq/Llama-3.3-70B).
- PDF report export (currently only reachable from the legacy `app.py`, not from `pages/`).

### Technical Debt (see `docs/PROJECT_ANALYSIS.md` §5-6 for full detail)
- `requirements.txt` is UTF-16 encoded — installation blocker on many toolchains.
- Duplicate entry points (`app.py` vs. `pages/`) with diverging logic.
- No reproducible training pipeline; model artifacts cannot be regenerated or audited.
- Unpersisted `Type` label-encoding mapping — unverified correctness risk.
- Flat-file "database" with no schema enforcement, corrupted timestamp data, no guaranteed header.
- Bare `except:` blocks that mask real failures.
- Hardcoded relative paths throughout `src/` and `pages/`.
- No automated tests, no CI, no containerization, no deployment pipeline, no monitoring.
- Runtime-generated files (`reports/history.csv`, `reports/latest_report.pdf`) committed to git.

---

## 2. Roadmap Structure

### Status Legend
| Symbol | Meaning |
|---|---|
| ✅ | Completed |
| 🟡 | In Progress |
| ⬜ | Planned |
| ⏸ | Deferred |

### Categories
`Core Infrastructure` · `Machine Learning` · `Backend` · `Frontend` · `MLOps` · `Security` ·
`Deployment` · `Monitoring` · `Documentation` · `Testing` · `Future Enhancements`

### Phases
- **Phase A — Stable Foundation** (M1–M10): fix correctness and reliability issues in the
  existing codebase without changing its shape. Produces release **v1.0**.
- **Phase B — Service Architecture & Security** (M11–M18): decouple logic from UI, add a real
  backend, secure it. Produces release **v1.5**.
- **Phase C — Enterprise Deployment & MLOps** (M19–M25): containerize, deploy, automate
  retraining, monitor. Produces release **v2.0**.
- **Phase D — Extended Intelligence Platform** (M26–M30): the project's own stated long-term
  vision (IoT, RUL, digital twin, alerting, mobile). Produces release **v3.0**.

---

## 3. Dependency Graph

```mermaid
flowchart TD
    subgraph PhaseA["Phase A — Stable Foundation (v1.0)"]
        M1[M1 Install & Repo Hygiene]
        M2[M2 History Schema Hardening]
        M3[M3 Fault Isolation & Error Handling]
        M4[M4 Path & Config Centralization]
        M5[M5 Type-Encoding Correctness Fix]
        M6[M6 Reproducible Training Pipeline]
        M7[M7 App Consolidation]
        M8[M8 Automated Tests & CI]
        M9[M9 Persistence Upgrade: CSV to SQLite]
        M10[M10 Documentation Baseline Refresh]
    end

    subgraph PhaseB["Phase B — Service Architecture & Security (v1.5)"]
        M11[M11 Backend API Extraction]
        M12[M12 Model Registry & Versioning]
        M13[M13 Secrets & Config Hardening]
        M14[M14 Authentication & Authorization]
        M15[M15 API Input Validation & Security Review]
        M16[M16 Frontend Migration to Backend API]
        M17[M17 Integration & E2E Testing]
        M18[M18 API Documentation]
    end

    subgraph PhaseC["Phase C — Enterprise Deployment & MLOps (v2.0)"]
        M19[M19 Containerization]
        M20[M20 CI/CD Pipeline Extension]
        M21[M21 Cloud Deployment]
        M22[M22 Automated Retraining & Drift Detection]
        M23[M23 Application Logging & Observability]
        M24[M24 Model Performance Monitoring & Alerting]
        M25[M25 Load & Performance Testing]
    end

    subgraph PhaseD["Phase D — Extended Intelligence Platform (v3.0)"]
        M26[M26 IoT Sensor Integration]
        M27[M27 Remaining Useful Life Prediction]
        M28[M28 Digital Twin Integration]
        M29[M29 Notification System]
        M30[M30 Mobile Dashboard]
    end

    M1 --> M2 --> M3 --> M4
    M4 --> M5 --> M6
    M4 --> M3
    M2 --> M3
    M6 --> M7
    M3 --> M7
    M4 --> M7
    M6 --> M8
    M7 --> M8
    M2 --> M9
    M7 --> M9
    M8 --> M10
    M9 --> M10
    M6 --> M10

    M9 --> M11
    M6 --> M11
    M11 --> M12
    M11 --> M13
    M13 --> M14
    M11 --> M15
    M14 --> M15
    M11 --> M16
    M15 --> M16
    M16 --> M17
    M11 --> M18
    M15 --> M18

    M17 --> M19
    M18 --> M19
    M19 --> M20
    M20 --> M21
    M12 --> M22
    M21 --> M22
    M21 --> M23
    M22 --> M24
    M23 --> M24
    M21 --> M25
    M24 --> M25

    M22 --> M26
    M21 --> M26
    M22 --> M27
    M26 --> M27
    M27 --> M28
    M24 --> M29
    M18 --> M30
    M21 --> M30
```

---

## 4. Milestones

## Phase A — Stable Foundation

#### M1 — Install & Repo Hygiene
**Category:** Core Infrastructure · **Status:** ⬜ Planned · **Complexity:** Low · **Est. Time:** 1–2 days

- **Objective:** Guarantee a clean install from a fresh clone and remove dead/misleading artifacts.
- **Why It Matters:** A broken `requirements.txt` (currently UTF-16 encoded) blocks every other
  milestone and anyone else from running the project at all. This is the cheapest, highest-leverage
  fix available.
- **Deliverables:**
  - `requirements.txt` re-saved as UTF-8, trimmed to actual runtime dependencies.
  - `app copy.py` deleted.
  - `models/best_model.pkl` and `models/scaler.pkl` deleted (both 0 bytes, unused).
  - `reports/history.csv` and `reports/latest_report.pdf` removed from git tracking (kept
    locally, added to `.gitignore`).
- **Files/Modules Affected:** `requirements.txt`, `.gitignore`, `app copy.py`, `models/best_model.pkl`,
  `models/scaler.pkl`, `reports/`
- **Dependencies:** None
- **Acceptance Criteria:**
  - Fresh clone + fresh venv installs cleanly with no encoding errors.
  - `git status` is clean after running the app locally.
  - All six pages load without import errors.
- **Testing Strategy:** Manual clean-machine install test; `python -m py_compile` on all `.py`
  files to confirm no syntax breakage from file removal.
- **Risks:** Untracking history files could look like data loss in git history if not communicated
  clearly to the user before committing.
- **Rollback Strategy:** All changes are a single, isolated commit (deletions + one file rewrite);
  `git revert` restores the prior state completely with no side effects on other files.

#### M2 — History Log Schema Hardening
**Category:** Core Infrastructure · **Status:** ⬜ Planned · **Complexity:** Medium · **Est. Time:** 2–3 days

- **Objective:** Make `reports/history.csv` a reliable, self-describing data source with a
  guaranteed header, consistent timestamps, and one shared schema definition.
- **Why It Matters:** Five+ files currently read this CSV by hardcoded column name with no
  contract; a header row is never guaranteed on first write. This is the single most-depended-on
  data structure in the app and must be correct before anything else builds on it.
- **Deliverables:**
  - New `src/history_schema.py` defining canonical column names/order.
  - Guaranteed header write on file creation.
  - ISO-8601 timestamp format on every write.
  - Repaired or clearly-flagged handling of existing corrupted timestamp rows.
- **Files/Modules Affected:** `app.py`, `pages/1_Single_Prediction.py`, `pages/2_Batch_Prediction.py`,
  `pages/3_Analytics.py`, `pages/4_AI_Assistant.py`, `pages/5_Prediction_History.py`,
  `reports/history.csv`, new `src/history_schema.py`
- **Dependencies:** M1
- **Acceptance Criteria:**
  - Deleting `history.csv` and making one prediction recreates it with a correct header.
  - `pd.read_csv(..., parse_dates=["Timestamp"])` produces zero coercion failures.
  - Every consumer imports column names from `src/history_schema.py`.
- **Testing Strategy:** Unit test for schema module constants; manual QA across all five consuming
  pages after a fresh history file is generated.
- **Risks:** Existing corrupted rows must be repaired or explicitly discarded — requires a decision
  documented before execution, not silently made mid-implementation.
- **Rollback Strategy:** Keep a backup copy of the original `history.csv` before migration; revert
  by restoring the backup and reverting the code commit.

#### M3 — Fault Isolation & Error Handling
**Category:** Core Infrastructure · **Status:** ⬜ Planned · **Complexity:** Low–Medium · **Est. Time:** 2 days

- **Objective:** Remove bare `except:` blocks and ensure a failure in one feature (e.g., Groq API
  outage) cannot silently break or block an unrelated feature (e.g., PDF export).
- **Why It Matters:** Currently, a missing/invalid `GROQ_API_KEY` crashes the predict flow after
  SHAP renders but before the PDF is generated — two unrelated features are needlessly coupled.
  Bare excepts also hide the very bugs this roadmap needs to be able to detect.
- **Deliverables:**
  - Explicit, narrow exception handling replacing all bare `except:`.
  - Groq API call isolated so its failure doesn't block PDF generation.
  - User-facing error messages for CSV/model load failures.
- **Files/Modules Affected:** `app.py`, `pages/1_Single_Prediction.py`, `pages/3_Analytics.py`,
  `pages/4_AI_Assistant.py`, `src/ai_assistant.py`, `src/report.py`
- **Dependencies:** M2
- **Acceptance Criteria:**
  - Zero bare `except:` in the codebase (verified by grep).
  - Simulated Groq failure still allows SHAP, recommendations, and PDF export to complete.
  - Simulated malformed history file produces a specific, visible error message per page.
- **Testing Strategy:** Unit tests with mocked failures (invalid API key, corrupted CSV, missing
  model file); manual fault-injection QA pass.
- **Risks:** Narrowing exception handling may surface previously hidden failure modes that need
  triage time not originally budgeted.
- **Rollback Strategy:** Isolated commit per file; revert individually if a specific change
  introduces a regression.

#### M4 — Path & Config Centralization
**Category:** Core Infrastructure · **Status:** ⬜ Planned · **Complexity:** Low–Medium · **Est. Time:** 2 days

- **Objective:** Replace hardcoded relative paths with a single configuration module defining
  project root, model path, reports path, and sample path.
- **Why It Matters:** The app currently only works when launched from the repo root. This blocks
  containerization (M19), deployment (M21), and any future backend service (M11) that won't share
  the same working-directory assumptions.
- **Deliverables:** New `src/config.py`; all path string literals replaced with config references.
- **Files/Modules Affected:** `src/predict.py`, `src/explain.py`, `src/report.py`, `app.py`,
  all `pages/*.py`, new `src/config.py`
- **Dependencies:** M3
- **Acceptance Criteria:**
  - App runs correctly when launched from a directory other than the repo root.
  - Grep for raw path literals in `src/` and `pages/` returns zero hits outside `src/config.py`.
  - Full feature walkthrough passes after the refactor.
- **Testing Strategy:** Automated grep-based lint check for path literals (can be added to CI in
  M8); manual run from a different working directory.
- **Risks:** Windows path handling needs explicit verification; a missed call site reintroduces
  the bug piecemeal.
- **Rollback Strategy:** Single revertible commit; no data or model changes involved.

#### M5 — Type-Encoding Correctness Fix
**Category:** Machine Learning · **Status:** ⬜ Planned · **Complexity:** Medium · **Est. Time:** 2–3 days

- **Objective:** Verify the exact `Type` category→integer mapping used at training time, persist
  it as an artifact, and align every UI input to that verified contract.
- **Why It Matters:** `src/preprocess.py` fits a fresh `LabelEncoder` whose mapping was never
  saved. If the UI's assumed 0/1/2 mapping doesn't match reality, every prediction using motor
  type is silently wrong. This must be resolved before any retraining (M6) or model registry work
  (M12) locks in an unverified contract.
- **Deliverables:**
  - Documented, verified `Type` mapping.
  - Persisted encoder/mapping artifact (`models/type_encoder.pkl` or `models/type_mapping.json`).
  - Inference path loads the mapping instead of assuming it.
- **Files/Modules Affected:** `src/preprocess.py`, `src/predict.py`, `app.py`,
  `pages/1_Single_Prediction.py`, new `models/type_mapping.json`
- **Dependencies:** M4
- **Acceptance Criteria:**
  - A known dataset row (e.g., `Type = "L"`) produces an identical prediction through the
    notebook's original model call and the app's `predict_motor_health()`.
  - UI labels are unambiguously mapped and documented.
- **Testing Strategy:** Regression test comparing notebook-derived predictions against app
  predictions for a fixed set of known dataset rows across all three `Type` values.
- **Risks:** If a mismatch is confirmed, all historical predictions and reported accuracy figures
  become suspect — requires explicit user communication, not a silent fix.
- **Rollback Strategy:** Mapping artifact is additive; revert by removing the artifact and the
  loading code, restoring the prior (unverified) assumption.

#### M6 — Reproducible Training Pipeline
**Category:** Machine Learning · **Status:** ⬜ Planned · **Complexity:** Medium–High · **Est. Time:** 4–6 days

- **Objective:** Implement `src/train.py` and `src/evaluate.py` as real, runnable scripts that
  reproduce the shipped model end-to-end using the verified encoding contract from M5.
- **Why It Matters:** Currently the shipped model cannot be regenerated, retrained, or audited
  outside of manually re-running a messy notebook. This is a prerequisite for the model registry
  (M12) and automated retraining (M22) — building those on top of a non-reproducible pipeline
  would require redoing this work later.
- **Deliverables:**
  - `src/train.py`: load → preprocess → split → train → save model + encoder.
  - `src/evaluate.py`: load model → compute metrics → persist to `models/metrics.json`.
  - Documented decision on class-imbalance handling (plain vs. SMOTE vs. `scale_pos_weight`).
- **Files/Modules Affected:** `src/train.py`, `src/evaluate.py`, `src/preprocess.py`,
  `models/xgb_tuned.pkl` (regenerated), new `models/metrics.json`
- **Dependencies:** M5
- **Acceptance Criteria:**
  - `python src/train.py` runs end-to-end with no manual notebook steps.
  - `python src/evaluate.py` reproduces metrics matching or intentionally improving on the
    README's reported figures, with the decision documented.
  - Metrics are traceable to the exact model artifact (hash or timestamp).
  - App runs correctly against the newly trained artifact.
- **Testing Strategy:** Automated test asserting `train.py` + `evaluate.py` run without error and
  produce metrics above a defined minimum threshold; before/after metric comparison report.
- **Risks:** A freshly trained model may perform differently from the currently shipped one;
  library/seed drift could cause small non-reproducibility across environments.
- **Rollback Strategy:** Keep the original `models/xgb_tuned.pkl` as a tagged backup
  (`models/xgb_tuned.legacy.pkl`) until the new model is validated in production use; revert by
  restoring the backup filename.

#### M7 — App Consolidation
**Category:** Frontend · **Status:** ⬜ Planned · **Complexity:** Medium · **Est. Time:** 3–4 days

- **Objective:** Eliminate duplicate logic between `app.py` and `pages/1-3`; make `pages/` the
  single source of truth, with `app.py` reduced to a landing/dashboard page, and PDF/AI reporting
  wired into the actual single-prediction flow.
- **Why It Matters:** Two divergent UIs currently exist. Fixing bugs in one without the other
  causes drift. This should happen only after M2–M6 fix the underlying logic, so consolidation is
  pure structural work, not simultaneous bug-fixing — minimizing rework.
- **Deliverables:**
  - `app.py` reduced to dashboard/landing content only.
  - PDF export and AI assistant wired into `pages/1_Single_Prediction.py`.
  - Shared `src/recommendations.py` for maintenance-threshold logic (currently duplicated).
- **Files/Modules Affected:** `app.py`, `pages/1_Single_Prediction.py`, `pages/4_AI_Assistant.py`,
  new `src/recommendations.py`
- **Dependencies:** M3, M4, M6
- **Acceptance Criteria:**
  - Recommendation thresholds exist in exactly one place.
  - Single Prediction page has full feature parity with the legacy root flow (SHAP, AI report, PDF).
  - Full manual walkthrough of all pages shows no feature regression.
- **Testing Strategy:** Manual click-through QA checklist covering every page pre/post change;
  snapshot comparison of recommendation output for fixed test inputs.
- **Risks:** Highest UX-regression risk so far in the roadmap — navigation and feature placement
  change from the user's perspective.
- **Rollback Strategy:** Feature-flag or branch-based rollout; keep the pre-consolidation `app.py`
  available in git history for a fast revert if usability issues are reported.

#### M8 — Automated Tests & CI
**Category:** Testing · **Status:** ⬜ Planned · **Complexity:** Medium · **Est. Time:** 3–4 days

- **Objective:** Add an automated test suite covering preprocessing, prediction, and report
  generation (Groq mocked), wired into CI so regressions are caught on every push.
- **Why It Matters:** No automated tests currently exist; `test_ai.py` is a manual script that
  hits the live API with no assertions. Every subsequent milestone (especially M11 onward) needs a
  regression safety net to avoid silently breaking the now-stabilized core.
- **Deliverables:**
  - `tests/` directory with unit tests for `preprocess()`, `predict_motor_health()`,
    `generate_pdf_report()`, and the M5 encoding contract.
  - `.github/workflows/ci.yml` running tests on push/PR.
  - `test_ai.py` removed or converted into a mocked test under `tests/`.
- **Files/Modules Affected:** New `tests/`, new `.github/workflows/ci.yml`, `test_ai.py`
- **Dependencies:** M6, M7
- **Acceptance Criteria:**
  - `pytest` runs locally with no network calls and no API key required.
  - CI fails the build on any test failure.
  - Test coverage includes all four areas listed in deliverables.
- **Testing Strategy:** This milestone *is* the testing strategy for the project going forward;
  self-verification via `pytest --collect-only` to confirm all intended tests are discovered.
- **Risks:** Low — additive only. Main risk is incorrectly mocking the Groq client, causing false
  passes.
- **Rollback Strategy:** Tests and CI config are purely additive; revert by removing the workflow
  file with no impact on application behavior.

#### M9 — Persistence Upgrade: CSV → SQLite
**Category:** Backend · **Status:** ⬜ Planned · **Complexity:** Medium–High · **Est. Time:** 4–5 days

- **Objective:** Replace direct flat-file I/O with a SQLite-backed data-access layer behind a
  single module, preserving CSV export as a user-facing feature (not the storage mechanism).
- **Why It Matters:** A flat CSV read/written positionally by multiple files cannot support
  concurrent access, has no transactional integrity, and cannot scale to a backend service (M11)
  or multi-user auth (M14). Doing this after M2 (schema already defined) and M7 (single set of
  call sites) avoids migrating duplicated logic twice.
- **Deliverables:**
  - New `src/history_store.py` (all reads/writes go through this module).
  - Migration script moving existing `history.csv` rows into SQLite with zero data loss.
  - CSV export buttons continue to work, sourced from the new store.
- **Files/Modules Affected:** New `src/history_store.py`, `app.py`, `pages/1,3,4,5`
- **Dependencies:** M2, M7
- **Acceptance Criteria:**
  - No page touches `reports/history.csv` directly.
  - Migrated row count and values match the original CSV exactly (verified programmatically).
  - CSV export buttons still produce correct output.
- **Testing Strategy:** Migration integrity test (row-count and checksum comparison pre/post);
  concurrency smoke test (two simultaneous writes don't corrupt data).
- **Risks:** Most structurally invasive milestone in Phase A; concurrent-write behavior changes
  from the current (single-writer) assumption.
- **Rollback Strategy:** Keep the original CSV file untouched during migration (read-only source);
  if the SQLite store fails validation, revert code changes and continue operating on the CSV.

#### M10 — Documentation Baseline Refresh
**Category:** Documentation · **Status:** ⬜ Planned · **Complexity:** Low · **Est. Time:** 1 day

- **Objective:** Bring `README.md` and `pages/6_About.py` in line with the now-stabilized system.
- **Why It Matters:** Documentation drift compounds every milestone after this one; closing Phase A
  with accurate docs establishes a clean baseline before Phase B introduces new architecture.
- **Deliverables:** Updated README installation steps, updated metrics table (sourced from
  `models/metrics.json`), updated "About" feature list matching the consolidated navigation.
- **Files/Modules Affected:** `README.md`, `pages/6_About.py`
- **Dependencies:** M8, M9, M6
- **Acceptance Criteria:**
  - README installation steps work verbatim on a clean machine.
  - Reported metrics match `models/metrics.json`.
  - No references remain to removed files or unimplemented pipeline stages.
- **Testing Strategy:** Manual doc walkthrough on a clean machine; link/reference check against
  actual repo contents.
- **Risks:** None functional — documentation only.
- **Rollback Strategy:** Trivial single-commit revert.

---

## Phase B — Service Architecture & Security

#### M11 — Backend API Extraction
**Category:** Backend · **Status:** ⬜ Planned · **Complexity:** High · **Est. Time:** 1–2 weeks

- **Objective:** Extract prediction, explanation, and report-generation logic from Streamlit into
  a standalone backend API service (FastAPI), so the Streamlit app becomes a client rather than
  the sole runtime.
- **Why It Matters:** This is the architectural pivot that everything in Phase B/C depends on —
  multi-user auth, containerized deployment, cloud hosting, and future IoT ingestion (M26) all
  require a service boundary that doesn't currently exist. Doing this once, cleanly, after the
  core logic is already correct (Phase A) avoids re-doing the extraction later.
- **Deliverables:**
  - FastAPI service exposing `/predict`, `/predict/batch`, `/explain`, `/report` endpoints.
  - Streamlit app calls the API instead of importing `src/` directly (full cutover in M16).
  - Service reuses the exact `src/` logic already validated in Phase A (no duplicated business logic).
- **Files/Modules Affected:** New `backend/` (or `api/`) package wrapping `src/predict.py`,
  `src/explain.py`, `src/report.py`, `src/history_store.py`; new `backend/main.py`
- **Dependencies:** M6, M9
- **Acceptance Criteria:**
  - All four endpoints return correct responses matching the existing Streamlit behavior for
    identical inputs.
  - Service runs independently of Streamlit (`uvicorn backend.main:app`).
- **Testing Strategy:** Contract tests comparing API responses against the existing direct-call
  behavior for a fixed set of inputs; FastAPI `TestClient` unit tests per endpoint.
- **Risks:** Largest architectural change in the roadmap; risk of subtly changing behavior during
  extraction (e.g., serialization differences between Python objects and JSON).
- **Rollback Strategy:** Streamlit continues functioning on direct `src/` imports until M16
  explicitly cuts over — the API can be developed and validated in parallel with zero risk to the
  running application.

#### M12 — Model Registry & Versioning
**Category:** MLOps · **Status:** ⬜ Planned · **Complexity:** Medium · **Est. Time:** 3–4 days

- **Objective:** Introduce a lightweight model registry (versioned model artifacts + metadata)
  so the backend always serves a known, traceable model version.
- **Why It Matters:** M6 made training reproducible; this milestone makes *serving* traceable —
  a prerequisite for automated retraining (M22) and rollback safety once the app is deployed
  (M21).
- **Deliverables:**
  - Versioned model storage convention (e.g., `models/registry/v{n}/model.pkl` + `metadata.json`).
  - Backend loads the model version pinned in configuration, not always "latest."
  - CLI or script to promote a newly trained model to the registry.
- **Files/Modules Affected:** New `models/registry/`, `backend/main.py` (model loading), `src/config.py`
- **Dependencies:** M11
- **Acceptance Criteria:**
  - Backend startup logs the exact model version and metadata in use.
  - Rolling back to a previous model version requires only a config change, no code change.
- **Testing Strategy:** Test that pinning a specific version loads exactly that artifact; test
  that an invalid/missing version fails startup with a clear error rather than falling back silently.
- **Risks:** Registry conventions adopted early are hard to change later — validate the schema
  against anticipated M22 (automated retraining) needs before finalizing.
- **Rollback Strategy:** Registry is additive metadata around existing model files; revert by
  pointing the backend config back at the single legacy model path.

#### M13 — Secrets & Configuration Management Hardening
**Category:** Security · **Status:** ⬜ Planned · **Complexity:** Low–Medium · **Est. Time:** 2 days

- **Objective:** Extend the existing `.env`-based secrets pattern to a deployment-ready
  configuration approach (environment-variable driven, no plaintext secrets in logs or error
  messages) suitable for containerized/cloud environments.
- **Why It Matters:** The current `.env` pattern is correct for local development but insufficient
  for the multi-environment (staging/production) deployment planned in M21. Fixing this before
  authentication (M14) is added avoids retrofitting secret handling around an auth system.
- **Deliverables:**
  - Configuration loader supporting environment variables as the source of truth in deployed
    environments, `.env` only for local development.
  - Audit confirming no secret values are ever logged, including in error handling from M3.
- **Files/Modules Affected:** `src/config.py`, `src/ai_assistant.py`, `backend/main.py`
- **Dependencies:** M11
- **Acceptance Criteria:**
  - Backend starts correctly using only environment variables (no `.env` file present).
  - Grep across logging/error-handling code confirms no secret values are ever interpolated into
    log output.
- **Testing Strategy:** Test startup with `.env` absent and required env vars set directly;
  negative test confirming missing required secrets fail fast with a non-sensitive error message.
- **Risks:** Low — mostly a pattern extension of an already-correct approach.
- **Rollback Strategy:** `.env` loading remains supported as a fallback; revert by removing the
  environment-variable-priority logic.

#### M14 — Authentication & Authorization
**Category:** Security · **Status:** ⬜ Planned · **Complexity:** High · **Est. Time:** 1–2 weeks

- **Objective:** Add multi-user authentication and role-based access to the backend API (this is
  the project's own stated future item — "Multi-user Authentication" — not an invented feature).
- **Why It Matters:** Without auth, the API cannot be safely exposed beyond a single trusted user,
  blocking cloud deployment (M21) and any real enterprise usage.
- **Deliverables:**
  - Token-based authentication (e.g., JWT) on all backend endpoints.
  - Basic role model (e.g., viewer vs. operator) gating batch prediction / history clearing.
  - User management (creation, at minimum via admin CLI/script — full self-service UI is optional
    and can be deferred).
- **Files/Modules Affected:** `backend/main.py`, new `backend/auth.py`, `src/history_store.py`
  (attribute predictions to users)
- **Dependencies:** M13
- **Acceptance Criteria:**
  - Unauthenticated requests to protected endpoints are rejected.
  - Role restrictions are enforced and covered by tests (e.g., viewer cannot clear history).
- **Testing Strategy:** Automated tests for authenticated/unauthenticated/wrong-role request
  scenarios per endpoint; manual penetration-style spot check of token expiry/invalid-token handling.
- **Risks:** Highest security-sensitivity milestone so far — incorrect implementation could create
  an access-control vulnerability rather than close one.
- **Rollback Strategy:** Auth middleware is added as a togglable layer in configuration; disable
  via config flag to revert to open access during troubleshooting, with the flag itself gated to
  non-production environments only.

#### M15 — API Input Validation & Security Review
**Category:** Security · **Status:** ⬜ Planned · **Complexity:** Medium · **Est. Time:** 3 days

- **Objective:** Add strict input validation (schema-enforced request bodies) to every backend
  endpoint and perform a focused security review of the batch-upload and prediction paths.
- **Why It Matters:** Batch CSV upload and prediction inputs are current, plausible injection/DoS
  surfaces (e.g., oversized files, malformed numeric fields) once the API is network-exposed.
- **Deliverables:**
  - Pydantic (or equivalent) request models enforcing types/ranges on all endpoints.
  - File-size and row-count limits on batch upload.
  - Documented security review findings and remediations.
- **Files/Modules Affected:** `backend/main.py`, new `backend/schemas.py`
- **Dependencies:** M11, M14
- **Acceptance Criteria:**
  - Malformed/out-of-range requests are rejected with a 4xx response and clear error, not a 500
    or a silent bad prediction.
  - Oversized batch uploads are rejected before processing.
- **Testing Strategy:** Automated tests with malformed/boundary/adversarial inputs per endpoint;
  manual review checklist covering the OWASP API Security Top 10 items relevant to this service.
- **Risks:** Overly strict validation could reject legitimate edge-case inputs — validate ranges
  against the actual training data distribution (from M6/M6's evaluation) rather than guessing.
- **Rollback Strategy:** Validation is additive middleware; revert by relaxing/removing schema
  constraints without touching business logic.

#### M16 — Frontend Migration to Backend API
**Category:** Frontend · **Status:** ⬜ Planned · **Complexity:** Medium–High · **Est. Time:** 4–6 days

- **Objective:** Cut the Streamlit app over from direct `src/` imports to calling the backend API
  built in M11, secured in M13-M15.
- **Why It Matters:** Completes the service-oriented architecture — the UI becomes a thin client,
  which is what makes future clients (mobile in M30, IoT ingestion in M26) additive rather than
  requiring another architectural change.
- **Deliverables:** All `pages/*.py` and `app.py` calls to `src/predict.py` / `src/explain.py` /
  `src/report.py` replaced with HTTP calls to the backend; login flow added to the Streamlit UI.
- **Files/Modules Affected:** `app.py`, all `pages/*.py`, new `src/api_client.py`
- **Dependencies:** M11, M15
- **Acceptance Criteria:**
  - Full feature parity with the pre-migration app, verified against the M7 walkthrough checklist.
  - No page imports `src/predict.py`, `src/explain.py`, or `src/report.py` directly anymore.
- **Testing Strategy:** Full manual regression walkthrough of every page; automated smoke test
  hitting each page's primary action against a running backend instance.
- **Risks:** Network latency/failure handling is a new failure mode the Streamlit UI hasn't had to
  handle before — needs explicit loading/error states.
- **Rollback Strategy:** Keep the pre-migration branch/tag available; the API client module is
  isolated, so reverting is a matter of restoring the direct-import call sites from git history.

#### M17 — Integration & End-to-End Testing
**Category:** Testing · **Status:** ⬜ Planned · **Complexity:** Medium · **Est. Time:** 3–4 days

- **Objective:** Add integration tests covering the full frontend-to-backend-to-database path,
  supplementing the unit tests from M8.
- **Why It Matters:** M8's unit tests validate individual functions; now that a real service
  boundary and auth layer exist, regressions can occur at the integration seams that unit tests
  can't catch.
- **Deliverables:** Test suite exercising real HTTP requests against a test instance of the
  backend with a disposable test database; CI extended to run these on every push.
- **Files/Modules Affected:** `tests/integration/` (new), `.github/workflows/ci.yml`
- **Dependencies:** M16
- **Acceptance Criteria:** Integration suite passes in CI using an ephemeral test database and
  covers login → predict → explain → history → PDF export as one continuous flow.
- **Testing Strategy:** This milestone is itself the testing-strategy expansion; verified via CI
  green build and a documented coverage summary.
- **Risks:** Test flakiness from network/database setup in CI; mitigate with proper test fixtures
  and teardown.
- **Rollback Strategy:** Additive test-only change; revert by removing the new test directory and
  CI step.

#### M18 — API Documentation
**Category:** Documentation · **Status:** ⬜ Planned · **Complexity:** Low · **Est. Time:** 1–2 days

- **Objective:** Publish OpenAPI/Swagger documentation for the backend API, plus a developer guide
  for running the new two-service architecture locally.
- **Why It Matters:** Closes Phase B with the same "no undocumented moving parts" bar Phase A
  closed with (M10); required before any external client (mobile in M30) can be built against
  the API.
- **Deliverables:** FastAPI's auto-generated OpenAPI schema exposed and reviewed for accuracy;
  `docs/API.md` developer guide (local run instructions, auth flow, example requests).
- **Files/Modules Affected:** `backend/main.py` (schema annotations), new `docs/API.md`
- **Dependencies:** M11, M15
- **Acceptance Criteria:** OpenAPI docs accurately reflect every endpoint, request/response shape,
  and auth requirement; a new developer can start both services and make an authenticated request
  using only `docs/API.md`.
- **Testing Strategy:** Manual walkthrough by following the doc from a clean environment.
- **Risks:** None functional — documentation only.
- **Rollback Strategy:** Trivial single-commit revert.

---

## Phase C — Enterprise Deployment & MLOps

#### M19 — Containerization
**Category:** Deployment · **Status:** ⬜ Planned · **Complexity:** Medium · **Est. Time:** 3–4 days

- **Objective:** Containerize both the backend API and the Streamlit frontend with Docker,
  including a `docker-compose` setup for local multi-service development.
- **Why It Matters:** Prerequisite for both CI/CD deployment automation (M20) and cloud deployment
  (M21); also the natural point to finally close out the path-portability work started in M4.
- **Deliverables:** `Dockerfile` for backend, `Dockerfile` for frontend, `docker-compose.yml` for
  local orchestration (including the database from M9).
- **Files/Modules Affected:** New `Dockerfile.backend`, `Dockerfile.frontend`, `docker-compose.yml`
- **Dependencies:** M17, M18
- **Acceptance Criteria:** `docker-compose up` brings up a fully functional stack (frontend +
  backend + database) with no manual setup steps beyond providing secrets.
- **Testing Strategy:** Full feature walkthrough against the containerized stack; image size and
  build-time sanity check.
- **Risks:** Environment parity issues (library versions, OS-level dependencies for
  SHAP/XGBoost/ReportLab) between local venv and container.
- **Rollback Strategy:** Non-containerized local dev workflow (M16's direct `uvicorn`/`streamlit
  run`) remains fully functional and documented as a fallback.

#### M20 — CI/CD Pipeline Extension
**Category:** Deployment · **Status:** ⬜ Planned · **Complexity:** Medium · **Est. Time:** 3 days

- **Objective:** Extend the CI pipeline from M8/M17 to build, test, and push container images, and
  (for staging) auto-deploy on merge to main.
- **Why It Matters:** Manual deployment doesn't scale and is error-prone; this is what makes
  cloud deployment (M21) repeatable and safe.
- **Deliverables:** CI workflow stages: test → build images → push to registry → deploy to
  staging (manual approval gate for production).
- **Files/Modules Affected:** `.github/workflows/ci.yml` (extended) or new `.github/workflows/cd.yml`
- **Dependencies:** M19
- **Acceptance Criteria:** A merge to main automatically produces a deployed, working staging
  environment; production deploys require explicit manual approval.
- **Testing Strategy:** Pipeline dry-run against a staging environment; verify rollback step
  (below) works by intentionally deploying a broken build and confirming automatic/manual recovery.
- **Risks:** Misconfigured deploy credentials/permissions could deploy unintended changes —
  require manual approval gate for anything beyond staging.
- **Rollback Strategy:** Pipeline retains the previous successfully-deployed image tag; rollback
  is a one-step redeploy of that tag.

#### M21 — Cloud Deployment
**Category:** Deployment · **Status:** ⬜ Planned · **Complexity:** High · **Est. Time:** 1–2 weeks

- **Objective:** Deploy the containerized stack to a cloud environment with staging and production
  tiers (this is the project's own stated future item — "Cloud Deployment").
- **Why It Matters:** This is the milestone that makes the platform actually accessible outside a
  single developer's machine — the practical definition of "production" for this project.
- **Deliverables:** Provisioned staging + production environments; managed database (or
  managed-equivalent of the M9 store); DNS/HTTPS; environment-specific secrets configuration
  (built on M13).
- **Files/Modules Affected:** New infrastructure-as-code files (e.g., Terraform or cloud-provider
  config, scope TBD at implementation time), `docker-compose.yml` → cloud deployment manifests
- **Dependencies:** M20
- **Acceptance Criteria:** Production URL serves the full application over HTTPS; staging and
  production are fully isolated (separate databases/secrets); deployment is reproducible from CI.
- **Testing Strategy:** Smoke test suite run against staging before every production promotion;
  manual verification of environment isolation (staging changes never affect production data).
- **Risks:** Highest-blast-radius milestone in the roadmap — cloud costs, misconfiguration
  exposing data publicly, or downtime during cutover.
- **Rollback Strategy:** Blue/green or rolling deployment with the previous version kept warm;
  documented one-command rollback to the last known-good deployment.

#### M22 — Automated Retraining & Drift Detection
**Category:** MLOps · **Status:** ⬜ Planned · **Complexity:** High · **Est. Time:** 1–2 weeks

- **Objective:** Automate periodic retraining using the M6 pipeline, and detect when incoming
  prediction data drifts from the training distribution.
- **Why It Matters:** Closes the loop between the reproducible training pipeline (M6) and the
  model registry (M12) — without this, "reproducible" training still requires a human to notice
  when a retrain is needed.
- **Deliverables:** Scheduled retraining job (using M20's CI/CD infrastructure); drift-detection
  check comparing incoming request feature distributions against the training set; new model
  versions promoted to the M12 registry only after passing evaluation thresholds.
- **Files/Modules Affected:** New `mlops/retrain_job.py`, new `mlops/drift_check.py`,
  `models/registry/`
- **Dependencies:** M12, M21
- **Acceptance Criteria:** A manually-triggered retrain run produces a new registered model
  version with metrics logged; a synthetic drifted-input test correctly flags drift.
- **Testing Strategy:** Unit tests for drift-detection statistics; end-to-end test of the
  scheduled job against a test dataset with known, injected drift.
- **Risks:** Automated promotion of a worse-performing model without adequate evaluation gates
  could degrade production predictions silently.
- **Rollback Strategy:** Registry (M12) versioning means any auto-promoted model can be reverted
  to the previous version via config change; retraining automation includes a required
  evaluation-threshold gate before promotion, not fully unattended promotion.

#### M23 — Application Logging & Observability
**Category:** Monitoring · **Status:** ⬜ Planned · **Complexity:** Medium · **Est. Time:** 3–4 days

- **Objective:** Replace ad-hoc Streamlit messages with structured, centralized logging across
  the backend and frontend, and expose basic operational metrics.
- **Why It Matters:** No server-side log of predictions, errors, or API failures currently exists.
  Once deployed (M21), the team needs visibility that doesn't depend on someone watching a
  terminal.
- **Deliverables:** Structured logging (JSON) in the backend; request/error metrics exposed for
  scraping (e.g., Prometheus-compatible `/metrics` endpoint); centralized log aggregation
  configured for the cloud environment.
- **Files/Modules Affected:** `backend/main.py`, `src/ai_assistant.py`, `src/history_store.py`,
  new `backend/observability.py`
- **Dependencies:** M21
- **Acceptance Criteria:** Every request is logged with a correlation ID; error logs include
  enough context to diagnose without reproducing locally; `/metrics` endpoint returns valid
  scrape-able output.
- **Testing Strategy:** Verify log output format in unit tests; manual validation that a simulated
  failure produces a traceable log entry end-to-end.
- **Risks:** Over-logging could leak sensitive data (must respect M13's no-secrets-in-logs rule)
  or degrade performance under load.
- **Rollback Strategy:** Logging additions are non-blocking and additive; revert by disabling the
  observability middleware without affecting request handling.

#### M24 — Model Performance Monitoring & Alerting
**Category:** Monitoring · **Status:** ⬜ Planned · **Complexity:** Medium–High · **Est. Time:** 4–5 days

- **Objective:** Monitor live prediction quality indicators (prediction distribution, confidence
  scores, drift signals from M22) and alert when thresholds are breached.
- **Why It Matters:** A deployed model degrades silently without this — closes the MLOps loop
  started in M6/M12/M22 with actual production visibility.
- **Deliverables:** Dashboard (or dashboard panel) showing prediction volume, failure-rate trend,
  and drift status; alert rule wired to the notification mechanism (shared groundwork with the
  future M29).
- **Files/Modules Affected:** `mlops/drift_check.py` (extended), new `mlops/monitoring_dashboard.py`
  or equivalent config, `backend/observability.py`
- **Dependencies:** M22, M23
- **Acceptance Criteria:** A synthetic drift/anomaly injection triggers a visible alert within a
  defined time window.
- **Testing Strategy:** Synthetic anomaly injection test; dashboard rendering smoke test.
- **Risks:** Alert fatigue from poorly-tuned thresholds; needs a tuning pass against real
  production-like traffic before being trusted.
- **Rollback Strategy:** Alerting can be muted via configuration without affecting the underlying
  monitoring data collection.

#### M25 — Load & Performance Testing
**Category:** Testing · **Status:** ⬜ Planned · **Complexity:** Medium · **Est. Time:** 3 days

- **Objective:** Establish baseline performance characteristics (latency, throughput) for the
  backend API under realistic load, before declaring the platform production-ready.
- **Why It Matters:** No performance characterization exists today; this is a standard
  production-readiness gate that the roadmap has deferred until the full deployed stack (M21-M24)
  is in place to test against.
- **Deliverables:** Load-test scripts (e.g., Locust or k6) covering `/predict` and
  `/predict/batch`; documented baseline latency/throughput numbers and capacity limits.
- **Files/Modules Affected:** New `tests/load/`
- **Dependencies:** M21, M24
- **Acceptance Criteria:** Documented p50/p95/p99 latency and max sustainable throughput for the
  staging environment, with pass/fail thresholds agreed upon and recorded.
- **Testing Strategy:** This milestone is itself a testing-strategy deliverable; results feed back
  into the Definition of Done (§6).
- **Risks:** Load testing against shared staging infrastructure could disrupt other testing
  activity if not scheduled carefully.
- **Rollback Strategy:** N/A — non-destructive, read/write-load testing only against a disposable
  staging dataset.

---

## Phase D — Extended Intelligence Platform (Future Enhancements)

> Every milestone in this phase is sourced directly from the project's own stated future
> direction (`README.md` "Future Improvements" and `pages/6_About.py`), not invented. All are
> marked deferred until Phase C is complete and production-stable.

#### M26 — IoT Sensor Integration
**Category:** Future Enhancements · **Status:** ⏸ Deferred · **Complexity:** High · **Est. Time:** 2–3 weeks

- **Objective:** Accept real-time sensor data streams (rather than manual form input) as an
  additional prediction input path.
- **Why It Matters:** Explicitly listed in the README's future improvements; the service
  architecture from Phase B (backend API, M11) is what makes this additive rather than another
  architectural rewrite.
- **Deliverables:** Streaming ingestion endpoint or message-queue consumer feeding the existing
  `/predict` logic; documented data-contract for sensor payloads.
- **Files/Modules Affected:** New `backend/ingestion.py`, `backend/main.py`
- **Dependencies:** M22, M21
- **Acceptance Criteria:** A simulated sensor stream produces predictions logged to history with
  the same correctness guarantees as manual input.
- **Testing Strategy:** Integration test with a simulated data stream; load test for sustained
  ingestion rate.
- **Risks:** Real-time ingestion introduces new failure/backpressure modes not present in
  request/response prediction.
- **Rollback Strategy:** Ingestion path is additive and isolated from the existing manual-input
  path; disable the ingestion endpoint without affecting core prediction functionality.

#### M27 — Remaining Useful Life (RUL) Prediction
**Category:** Future Enhancements · **Status:** ⏸ Deferred · **Complexity:** High · **Est. Time:** 3+ weeks

- **Objective:** Extend the ML capability beyond binary failure prediction to estimate remaining
  operational time before failure.
- **Why It Matters:** Explicitly listed in the README's future improvements; a natural evolution
  of the existing XGBoost/SHAP foundation once real-time data (M26) is available.
- **Deliverables:** New regression model (separate from the existing classifier) with its own
  training/evaluation pipeline following the M6 pattern; new API endpoint and UI surface.
- **Files/Modules Affected:** New `src/rul_model.py`, `src/train_rul.py`, `backend/main.py`,
  new frontend page
- **Dependencies:** M26, M22
- **Acceptance Criteria:** RUL model meets a documented minimum accuracy threshold on held-out
  data; predictions are explainable via the same SHAP infrastructure as the failure classifier.
- **Testing Strategy:** Same pattern as M6/M8 — reproducibility test, unit tests, held-out
  evaluation metrics persisted and tracked over time.
- **Risks:** RUL estimation is a fundamentally harder ML problem than binary classification;
  may require substantially more/better labeled data than currently available in the AI4I dataset.
- **Rollback Strategy:** Entirely additive new capability; disable the RUL endpoint/page without
  affecting existing failure-prediction functionality.

#### M28 — Digital Twin Integration
**Category:** Future Enhancements · **Status:** ⏸ Deferred · **Complexity:** High · **Est. Time:** 3+ weeks

- **Objective:** Provide a live, simulated representation of monitored machines combining current
  sensor state, prediction, and RUL estimate in one operational view.
- **Why It Matters:** Explicitly listed in the README's future improvements; the natural
  convergence point of M26 (live data) and M27 (RUL), representing the platform's most advanced
  planned capability.
- **Deliverables:** Digital-twin data model tying a machine identity to its live sensor feed,
  latest prediction, and RUL estimate; visualization surface in the frontend.
- **Files/Modules Affected:** New `backend/digital_twin.py`, new frontend page(s)
- **Dependencies:** M26, M27
- **Acceptance Criteria:** A simulated machine's twin view updates in near-real-time as new sensor
  data arrives and reflects current prediction/RUL state accurately.
- **Testing Strategy:** Integration test simulating a full machine lifecycle (healthy → degrading
  → failure) and verifying the twin view tracks state correctly throughout.
- **Risks:** Highest scope/complexity item in the roadmap; risk of significant scope creep without
  a tightly bounded MVP definition at implementation time.
- **Rollback Strategy:** Additive feature; disable without affecting core prediction/RUL/IoT
  functionality underneath it.

#### M29 — Notification System (Email / SMS Alerts)
**Category:** Future Enhancements · **Status:** ⏸ Deferred · **Complexity:** Medium · **Est. Time:** 1 week

- **Objective:** Notify designated users when a high-risk prediction or monitoring alert (M24)
  occurs.
- **Why It Matters:** Explicitly listed in `pages/6_About.py`'s future improvements list; closes
  the loop between monitoring/alerting infrastructure (M24) and the humans who need to act on it.
- **Deliverables:** Configurable notification channel (email at minimum, SMS optional depending on
  provider cost/availability); user-level notification preferences tied to the M14 auth/user model.
- **Files/Modules Affected:** New `backend/notifications.py`, `backend/auth.py` (preferences)
- **Dependencies:** M24, M14
- **Acceptance Criteria:** A simulated high-risk prediction triggers a delivered notification to
  the configured recipient within a defined time window.
- **Testing Strategy:** Integration test with a mocked notification provider; manual end-to-end
  test with a real provider in a staging environment.
- **Risks:** Third-party provider costs/rate limits; notification spam if not properly
  rate-limited or deduplicated.
- **Rollback Strategy:** Notification dispatch is additive on top of existing alerting (M24);
  disable via configuration without affecting monitoring itself.

#### M30 — Mobile Dashboard
**Category:** Future Enhancements · **Status:** ⏸ Deferred · **Complexity:** High · **Est. Time:** 3+ weeks

- **Objective:** Provide a mobile-accessible view of predictions, history, and alerts, consuming
  the same backend API used by the Streamlit frontend.
- **Why It Matters:** Explicitly listed in `pages/6_About.py`'s future improvements list; only
  feasible as a relatively small effort because the API-first architecture from Phase B (M11,
  M18) already exists as a documented, stable contract for any additional client.
- **Deliverables:** Mobile-responsive web view or lightweight native/PWA client covering the core
  read paths (view predictions, history, alerts) at minimum; write paths (submitting predictions)
  as a stretch goal.
- **Files/Modules Affected:** New `mobile/` client codebase (technology choice — PWA vs. native —
  deferred to implementation time), consumes `backend/main.py` via the documented API from M18
- **Dependencies:** M18, M21
- **Acceptance Criteria:** A mobile user can authenticate and view current predictions/history/
  alerts using only the documented public API.
- **Testing Strategy:** Manual cross-device testing; API contract tests shared with M17's
  integration suite to catch backend changes that would break the mobile client.
- **Risks:** A second client doubles the surface area that any future backend API change must
  consider — requires disciplined API versioning going forward.
- **Rollback Strategy:** Entirely additive client; has no ability to affect backend/core
  functionality regardless of its own state.

---

## 5. Release Roadmap

### Version 1.0 — "Stable Foundation"
*Milestones M1–M10 complete.*
The academic prototype becomes a correct, reliable, single-user application. Installable on a
clean machine, no silent failures, reproducible model training, one consolidated UI, automated
tests, and a real (if still file-based/SQLite) persistence layer. This is the "production-grade
for a single trusted user" bar — suitable for demos, internal use, and portfolio presentation
with full confidence in correctness.

### Version 1.5 — "Service-Oriented & Secured"
*Milestones M11–M18 complete.*
The application is re-architected around a real backend API with authentication, authorization,
input validation, and a documented public contract. The Streamlit frontend becomes a client of
that API rather than the application itself. This is the point at which the system can safely be
exposed to more than one trusted user.

### Version 2.0 — "Enterprise Deployment & MLOps"
*Milestones M19–M25 complete.*
The platform is containerized, deployed to staging and production cloud environments via CI/CD,
monitored with structured logging and model-performance alerting, and supports automated
retraining with drift detection. This is the actual "production-grade enterprise platform" bar
requested for this roadmap — a system a team could operate, trust, and improve over time.

### Version 3.0 — "Extended Intelligence Platform"
*Milestones M26–M30 complete.*
The platform grows into the full vision already stated in the project's own README: real-time IoT
ingestion, Remaining Useful Life prediction, digital-twin visualization, proactive notifications,
and mobile access — all built as additive capabilities on top of the stable, service-oriented,
monitored foundation established in v1.0–v2.0.

---

## 6. Definition of Done

This project is considered **production-ready** (v2.0 bar) when all of the following hold:

- [ ] All Phase A, B, and C milestones (M1–M25) are marked ✅ Completed.
- [ ] `pytest` (unit + integration) passes with 100% success and a documented minimum coverage
      threshold on `src/` and `backend/`.
- [ ] CI is green on the main branch, including build, test, and image-publish stages.
- [ ] No `bare except:` blocks and no hardcoded secrets exist anywhere in the codebase (verified
      by grep/lint in CI).
- [ ] The model is reproducibly trainable (`src/train.py`) and its metrics are persisted and
      traceable to the deployed artifact via the model registry (M12).
- [ ] The Type-encoding correctness question (M5) is resolved and documented, not merely flagged.
- [ ] Authentication and role-based access control are enforced on all backend endpoints (M14).
- [ ] A security review (M15) has been completed with findings remediated.
- [ ] The application is deployed to a production cloud environment with staging isolation,
      HTTPS, and a documented, tested rollback procedure (M20, M21).
- [ ] Structured logging and model-performance monitoring/alerting are operational (M23, M24).
- [ ] Documented load-test results exist with agreed-upon pass/fail thresholds (M25).
- [ ] `README.md`, `docs/API.md`, and `CLAUDE_CONTEXT.md` accurately reflect the deployed system
      with no stale references.
- [ ] Every milestone's rollback strategy has been validated at least once (not just documented).

---

## 7. Progress Checklist

### Phase A — Stable Foundation (v1.0)
- [ ] M1 — Install & Repo Hygiene
- [ ] M2 — History Log Schema Hardening
- [ ] M3 — Fault Isolation & Error Handling
- [ ] M4 — Path & Config Centralization
- [ ] M5 — Type-Encoding Correctness Fix
- [ ] M6 — Reproducible Training Pipeline
- [ ] M7 — App Consolidation
- [ ] M8 — Automated Tests & CI
- [ ] M9 — Persistence Upgrade: CSV → SQLite
- [ ] M10 — Documentation Baseline Refresh

### Phase B — Service Architecture & Security (v1.5)
- [ ] M11 — Backend API Extraction
- [ ] M12 — Model Registry & Versioning
- [ ] M13 — Secrets & Configuration Management Hardening
- [ ] M14 — Authentication & Authorization
- [ ] M15 — API Input Validation & Security Review
- [ ] M16 — Frontend Migration to Backend API
- [ ] M17 — Integration & End-to-End Testing
- [ ] M18 — API Documentation

### Phase C — Enterprise Deployment & MLOps (v2.0)
- [ ] M19 — Containerization
- [ ] M20 — CI/CD Pipeline Extension
- [ ] M21 — Cloud Deployment
- [ ] M22 — Automated Retraining & Drift Detection
- [ ] M23 — Application Logging & Observability
- [ ] M24 — Model Performance Monitoring & Alerting
- [ ] M25 — Load & Performance Testing

### Phase D — Extended Intelligence Platform (v3.0)
- [ ] M26 — IoT Sensor Integration
- [ ] M27 — Remaining Useful Life (RUL) Prediction
- [ ] M28 — Digital Twin Integration
- [ ] M29 — Notification System (Email / SMS Alerts)
- [ ] M30 — Mobile Dashboard

### Release Gates
- [ ] v1.0 shipped (M1–M10 complete)
- [ ] v1.5 shipped (M11–M18 complete)
- [ ] v2.0 shipped (M19–M25 complete) — **production-ready per Definition of Done (§6)**
- [ ] v3.0 shipped (M26–M30 complete)
