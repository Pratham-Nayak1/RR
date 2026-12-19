# Repository Inventory - Phase 6

## Complete File Inventory by Category

### Core Application Entry Points

| File | Classification | Purpose |
|------|---------------|---------|
| `product_app.py` | Core | Streamlit UI entry point (ReviewRadar 2.0) |
| `app.py` | Research | Legacy ApacheJIT Streamlit app |

### Core Package: reviewradar_ai/

| File | Classification | Purpose |
|------|---------------|---------|
| `__init__.py` | Core | Package exports |
| `adjudication.py` | Core | Blinded packet generation |
| `aggregation.py` | Core | Finding aggregation |
| `benchmark.py` | Core | Benchmark runner |
| `benchmark_calibrated.py` | Core | Calibrated benchmarks |
| `campaign.py` | Core | Campaign management |
| `context.py` | Core | Context builder |
| `contracts.py` | Core | Immutable data contracts |
| `corpus.py` | Core | Corpus management |
| `dry_run.py` | Core | Dry run support |
| `identity.py` | Core | Blob identity |
| `orchestration.py` | Core | 7-stage pipeline |
| `provider.py` | Core | OpenRouter/FakeProvider |
| `retry.py` | Core | **NEW** Retry engine |
| `reviewers.py` | Core | Bug/security + architecture reviewers |
| `verification.py` | Core | Mechanical verification |

### Core Package: reviewradar_github/

| File | Classification | Purpose |
|------|---------------|---------|
| `__init__.py` | Core | Package marker |
| `app_jwt.py` | Core | JWT signing |
| `client.py` | Core | GitHub API client |
| `config.py` | Core | Configuration |
| `errors.py` | Core | Error classes |
| `models.py` | Core | Data models |
| `service.py` | Core | Service layer |
| `token_manager.py` | Core | Token management |

### Core Package: reviewradar_analysis/

| File | Classification | Purpose |
|------|---------------|---------|
| `__init__.py` | Core | Package marker |
| `bandit.py` | Core | Security analyzer |
| `evidence.py` | Core | Evidence builder |
| `ruff.py` | Core | Linter integration |

### Core Package: reviewradar_ui/

| File | Classification | Purpose |
|------|---------------|---------|
| `__init__.py` | Core | Package marker |
| `about.py` | Core | About page |
| `components.py` | Core | UI components |
| `demo_lab.py` | Core | Demo lab page |
| `live_data.py` | Core | LIVE data fetching |
| `live_reviews.py` | Core | LIVE review rendering |
| `mock_data.py` | Core | Mock data fixtures |
| `model_performance.py` | Core | Model performance page |
| `overview.py` | Core | Overview dashboard |
| `pull_requests.py` | Core | PR list page |
| `reviews.py` | Core | Review detail page |
| `settings.py` | Core | Settings page |

### Core Package: reviewradar_evaluation/

| File | Classification | Purpose |
|------|---------------|---------|
| `__init__.py` | Core | Package marker |
| `evaluate.py` | Core | Evaluation harness |

### Core Package: reviewradar_observability/

| File | Classification | Purpose |
|------|---------------|---------|
| *(Not in cleanup-branch)* | Missing | Observability module not present |

### Test Files

| Category | Files |
|----------|-------|
| Unit tests | `test_ai_*.py`, `test_bandit.py`, `test_evidence.py`, `test_ruff.py`, `test_orchestration.py`, `test_openrouter_provider.py`, `test_p0_security.py`, etc. |
| Integration tests | `test_github_integration.py`, `test_github_smoke_test.py`, `test_phase21_hardening.py`, `test_phase34_evaluation.py`, `test_phase34_ui.py` |
| Legacy tests | `test_demo.py`, `test_predict.py`, `test_predict_failures.py` |
| Legacy ApacheJIT tests | `test_data_split_pipeline.py`, `test_distribution_shift.py`, `test_external_audit.py`, etc. |

### Test Fixtures

| Category | Files |
|----------|-------|
| ReviewRadar corpus | `tests/fixtures/reviewradar_corpus_v1/` (240+ files) |
| Evaluation fixtures | `tests/fixtures/reviewradar_evaluation/` (20+ files) |
| Python ingestion | `tests/reviewradar_python_ingestion_fixture.py` |

### Legacy Research Code (src/)

| Category | Files |
|----------|-------|
| ApacheJIT ML | `src/` (24 files - data.py, demo.py, train.py, predict.py, evaluate.py, etc.) |
| Experiments | `src/experiments.py`, `src/f1_research.py`, etc. |
| Audits | `src/final_audit.py`, `src/feature_signal_audit.py`, etc. |
| Benchmarks | `src/jit_defect4j_benchmark.py`, `src/hgb_robustness.py`, etc. |

### Documentation

| File | Status |
|------|--------|
| `README.md` | Created |
| `ARCHITECTURE.md` | Created |
| `CONTRIBUTING.md` | Created |
| `AGENTS.md` | Created |
| `CLAUDE.md` | Created |
| `PROJECT_STATUS.md` | Existing |
| `docs/superpowers/plans/` | Existing |
| `docs/superpowers/specs/` | Existing |

### Configuration & Tooling

| File | Status |
|------|--------|
| `pyproject.toml` | Created |
| `requirements.txt` | Created |
| `Makefile` | Created |
| `.gitignore` | Existing |
| `.gitattributes` | Existing |
| `.github/workflows/ci.yml` | **Missing** (need to verify) |

### Audit Documentation

| Directory | Status |
|-----------|--------|
| `audit/phase6/` | Created |
| `audit/phase6/INITIAL_REPOSITORY_STATE.md` | Created |
| `audit/cleanup/` | Existing |
| `audit/reconciliation/` | Existing |

### Models & Data

| File | Classification |
|------|---------------|
| `models/reviewradar_selected.joblib` | Research asset |
| `data/` | Research data (gitignored) |

### Scripts

| File | Classification |
|------|---------------|
| `scripts/github_smoke_test.py` | Development tooling |

## Summary Statistics

| Category | Count |
|----------|-------|
| Core Python modules | ~50 |
| Test files | ~40 |
| Test fixture files | ~260 |
| Legacy research files | ~24 |
| Documentation files | ~10 |
| Configuration files | ~5 |
| Audit files | ~15 |
| Total tracked Python files | ~130 |

## Classification Summary

| Classification | Examples |
|----------------|----------|
| **Core** | All `reviewradar_*` packages, `product_app.py`, `tests/` |
| **Research** | `src/`, `models/`, `data/`, `tests/fixtures/` |
| **Test** | All `tests/test_*.py`, fixtures |
| **Documentation** | `README.md`, `ARCHITECTURE.md`, etc. |
| **Development tooling** | `Makefile`, `scripts/`, `pyproject.toml` |
| **Generated** | None currently present |
| **Redundant** | None identified yet |
| **Unknown** | None - all files categorized |

---

*Generated: 2026-12-19*