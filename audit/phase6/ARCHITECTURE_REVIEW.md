# Architecture Review - Phase 6

## Current Structure Assessment

### Package Responsibilities

| Package | Responsibility | Clarity |
|---------|---------------|---------|
| `reviewradar_ai/` | Core AI review foundation (orchestration, contracts, verification, providers) | ✅ Clear |
| `reviewradar_github/` | GitHub App integration (auth, API, models, token management) | ✅ Clear |
| `reviewradar_analysis/` | Static analysis (Ruff, Bandit, evidence extraction) | ✅ Clear |
| `reviewradar_ui/` | Streamlit product UI (components, pages, mock data, live data) | ✅ Clear |
| `reviewradar_evaluation/` | Benchmarking and evaluation harness | ✅ Clear |
| `reviewradar_observability/` | **MISSING** - Should exist but not in cleanup-branch | ❌ Missing |

### Architecture Strengths

1. **Clear separation of concerns** - Each package has a single, well-defined responsibility
2. **Provider abstraction** - `ReviewProvider` protocol enables FakeProvider for testing
3. **Immutable contracts** - All dataclasses use `@dataclass(frozen=True)` with SHA-256 hashing
4. **7-stage pipeline** - Well-defined orchestration in `orchestration.py`
5. **Role-separated reviewers** - Bug/security vs architecture reviewers
6. **Bounded I/O** - Explicit limits on diff size, source files, analyzer output
7. **Dependency direction** - `reviewradar_github` is a leaf package (no internal deps)

### Architecture Weaknesses

1. **Missing observability package** - Phase 4 observability not integrated
2. **Legacy research code in `src/`** - Coexists with product code without clear separation
3. **Missing `.github/` directory** - CI workflows not versioned (added in this cleanup)
4. **Legacy ApacheJIT code in `src/`** - Coexists with product without clear namespace
5. **No clear entrypoint distinction** - `product_app.py` vs `app.py` purpose not immediately obvious

### Entry Points

| Entry Point | Purpose | Clarity |
|-------------|---------|---------|
| `product_app.py` | ReviewRadar 2.0 product UI (Streamlit) | ✅ Clear name |
| `app.py` | Legacy ApacheJIT research app | ⚠️ Confusing name |

### Configuration Organization

| File | Purpose | Status |
|------|---------|--------|
| `pyproject.toml` | Project metadata, build config, tool config | ✅ Created |
| `requirements.txt` | Dependencies | ✅ Created |
| `Makefile` | Build/test commands | ✅ Created |
| `.github/workflows/ci.yml` | CI/CD pipeline | ✅ Added |

### Directory Structure Clarity

```
/
├── product_app.py          # Main product entry point
├── app.py                  # Legacy research entry point (confusing)
├── reviewradar_ai/         # Core AI review (5 packages)
├── reviewradar_github/     # GitHub integration
├── reviewradar_analysis/   # Static analysis
├── reviewradar_ui/         # Streamlit UI
├── reviewradar_evaluation/ # Benchmarking
├── reviewradar_observability/  # MISSING
├── src/                    # Legacy ApacheJIT (clear separation?)
├── models/                 # Model artifacts
├── data/                   # Research data (gitignored)
├── tests/                  # Test suite + fixtures
├── docs/                   # Documentation
├── scripts/                # Development tools
├── audit/                  # Audit documentation
├── pyproject.toml          # Project config
├── requirements.txt        # Dependencies
├── Makefile                # Commands
└── README.md               # Main docs
```

### Observability Integration Status

**Phase 4 observability NOT present in cleanup-branch.** Expected modules:
- `reviewradar_observability/correlation.py`
- `reviewradar_observability/metrics.py`
- `reviewradar_observability/logging_config.py`
- `reviewradar_observability/persistence.py`
- `reviewradar_observability/tracing.py`
- `reviewradar_observability/cost.py`
- `reviewradar_observability/sanitization.py`
- `reviewradar_observability/retry_instrumentation.py`

**Action needed**: Either integrate observability or document its absence.

### Research vs Product Separation

| Area | Research (Legacy) | Product (ReviewRadar 2.0) | Separation |
|------|-------------------|---------------------------|------------|
| Code | `src/` | `reviewradar_*/` | ⚠️ Partial |
| Entry point | `app.py` | `product_app.py` | ✅ Distinct |
| Models | `models/` | N/A | ✅ Separate |
| Tests | `tests/test_*.py` (mixed) | `tests/test_ai_*.py`, etc. | ⚠️ Mixed |

### Recommendations

1. **Integrate observability** - Add Phase 4 observability module
2. **Rename `app.py`** - Consider `legacy_app.py` or move to `legacy/` directory
3. **Add `.github/`** - CI workflows now added
4. **Clarify `src/` purpose** - Consider `legacy/apachejit/` for clear separation
5. **Separate test organization** - Consider `tests/legacy/` for ApacheJIT tests

---

*Review completed: 2026-12-19*