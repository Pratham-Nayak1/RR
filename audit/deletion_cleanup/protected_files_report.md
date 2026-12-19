# Protected Files Report

## Definition of Protected Paths

Per Section 6 of the deletion instructions, the following paths must not be touched:

1. `src/` - Legacy ApacheJIT research code
2. Core application packages (`reviewradar_ai/`, `reviewradar_github/`, etc.)
3. Test suite (`tests/`)
4. CI workflows (`.github/`)
5. Research assets and model files
6. Documentation and architecture decision records
7. Existing audit reports (except for new ones created)

---

## Protected Files Inventory

### Core Packages

| Package | Key Files | Status |
|---------|-----------|--------|
| `reviewradar_ai/` | `__init__.py`, `provider.py`, `retry.py`, `orchestration.py`, `contracts.py`, etc. | PROTECTED |
| `reviewradar_github/` | `client.py`, `config.py`, `service.py`, `models.py`, etc. | PROTECTED |
| `reviewradar_analysis/` | `ruff.py`, `bandit.py`, `evidence.py` | PROTECTED |
| `reviewradar_ui/` | `components.py`, `mock_data.py`, `product_app.py` | PROTECTED |
| `reviewradar_evaluation/` | `evaluate.py` | PROTECTED |
| `reviewradar_observability/` | All modules | PROTECTED |

### Configuration Files

| File | Status |
|------|--------|
| `pyproject.toml` | PROTECTED |
| `requirements.txt` | PROTECTED |
| `.gitignore` | PROTECTED |
| `.gitattributes` | PROTECTED |

### CI/CD Files

| File | Status |
|------|--------|
| `.github/workflows/ci.yml` | PROTECTED |
| `.github/copilot-instructions.md` | PROTECTED |

### Documentation Files

| File | Status |
|------|--------|
| `docs/` directory | PROTECTED |
| `docs/adr/` | PROTECTED |
| `docs/architecture/` | PROTECTED |
| `AGENTS.md` | PROTECTED |
| `CLAUDE.md` | PROTECTED |

### Test Files

| File | Status |
|------|--------|
| `tests/test_openrouter_provider.py` | PROTECTED |
| All other `tests/` files | PROTECTED |

### Research/Legacy Files

| File | Status |
|------|--------|
| `src/` directory | PROTECTED |
| `models/reviewradar_selected.joblib` | PROTECTED |
| `data/raw/apachejit_*.csv` | PROTECTED |

### Build/Test Artifacts

| Pattern | Status |
|---------|--------|
| `__pycache__/` | Protected (not deleted, just doesn't exist) |
| `.pytest_cache/` | Protected (not deleted, just doesn't exist) |
| `*.pyc` | Protected (not deleted, just doesn't exist) |

### Audit/Docs Created This Session

| File | Reason |
|------|--------|
| `audit/deletion_cleanup/baseline.md` | Created as part of this cleanup |
| `audit/deletion_cleanup/deletion_candidates.md` | Created as part of this cleanup |
| `audit/deletion_cleanup/deletion_log.md` | Created as part of this cleanup |
| `audit/deletion_cleanup/final_verification.md` | Created as part of this cleanup |
| `audit/deletion_cleanup/protected_files_report.md` | Created as part of this cleanup |
| `audit/deletion_cleanup/remaining_recommendations.md` | Created as part of this cleanup |

---

## Files NOT Deleted (Protected)

- `reviewradar_ai/retry.py` - New retry engine module
- `reviewradar_ai/provider.py` - Integrated with retry
- `reviewradar_ai/__init__.py` - Updated exports
- `tests/test_openrouter_provider.py` - Updated tests

These files were modified (not deleted) as part of integrating the retry engine.