# Deletion Candidates Inventory

## Evaluation Criteria

Files are categorized based on:
- **Category A (Safe deletion)**: Clearly generated, disposable, and reproducible artifacts.
- **Category B (Obsolete)**: Proven obsolete with no meaningful remaining purpose.
- **Category C (Uncertain)**: Potentially useful or insufficient evidence for deletion.
- **Category D (Protected)**: Must not be touched.

---

## Candidate 1: CONTRIBUTINGING.md (Typo File)

| Field | Value |
|---|---|
| Path | `CONTRIBUTINGING.md` |
| Type | Duplicate/Typo |
| Git status | Untracked |
| Purpose | Intended to be CONTRIBUTING.md |
| Evidence | Exact duplicate of CONTRIBUTING.md exists with correct spelling |
| References | None |
| Replacement | CONTRIBUTING.md |
| Risk | Low |
| Decision | Delete |
| Category | B - Obsolete |

---

## Candidate 2: audit/final_readiness_report.md (Duplicate Report)

| Field | Value |
|---|---|
| Path | `audit/final_readiness_report.md` |
| Type | Duplicate Report |
| Git status | Untracked |
| Purpose | Final readiness assessment |
| Evidence | `audit/reconciliation/final_readiness_report.md` contains more comprehensive content |
| References | None |
| Replacement | `audit/reconciliation/final_readiness_report.md` |
| Risk | Low |
| Decision | Delete |
| Category | B - Obsolete |

---

## Files NOT Scheduled for Deletion

### Documentation Files (Required for CI)
- `README.md` - Required by CI
- `ARCHITECTURE.md` - Required by CI
- `CONTRIBUTING.md` - Required by CI
- `AGENTS.md` - Required by CI
- `CLAUDE.md` - Agent instructions (useful)
- `pyproject.toml` - Project configuration (required)
- `Makefile` - Build commands (required)
- `requirements.txt` - Dependencies (required)

### Core Implementation
- `reviewradar_ai/retry.py` - New retry engine module
- `reviewradar_ai/provider.py` - Modified with retry integration
- `reviewradar_ai/__init__.py` - Updated exports
- `tests/test_openrouter_provider.py` - Updated tests

### Audit Documentation
- `audit/README.md` - Audit directory overview
- `audit/reconciliation/source_of_truth.md` - Source analysis
- `audit/reconciliation/repository_inventory.md` - File inventory
- `audit/reconciliation/change_recovery_ledger.md` - Change ledger

### Protected Paths (Per Section 6)
- `src/` - Legacy ApacheJIT research
- All `reviewradar_*` packages
- `tests/` directory
- `.github/` directory
- `docs/` directory
- `plans/` directory
- `models/` directory
- Any file under protected paths