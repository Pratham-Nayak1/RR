# Repository Inventory

## Overview

Complete inventory of all files in the ReviewRadar repository at commit 86d4348, organized by category.

## Core Python Packages

### reviewradar_ai/ (Core AI Review Foundation)
| File | Lines | Purpose | Status |
|------|-------|---------|--------|
| `__init__.py` | 114 | Package exports | Modified - added retry exports |
| `adjudication.py` | 24k | Blinded packet generation | Active |
| `aggregation.py` | 2.4k | Finding aggregation | Active |
| `benchmark.py` | 2.4k | Benchmark runner | Active |
| `benchmark_calibrated.py` | 11.6k | Calibrated benchmarks | Active |
| `campaign.py` | 16.8k | Campaign management | Active |
| `context.py` | 6.1k | Context builder | Active |
| `contracts.py` | 10.4k | Immutable data contracts | Active |
| `corpus.py` | 29.3k | Corpus management | Active |
| `dry_run.py` | 6.8k | Dry run support | Active |
| `identity.py` | 2.0k | Blob identity | Active |
| `orchestration.py` | 8.1k | 7-stage pipeline | Active |
| `provider.py` | 24k | OpenRouter/FakeProvider | Modified - retry integration |
| `retry.py` | NEW | Centralized retry engine | Active - Phase 5b |
| `reviewers.py` | 3.5k | Bug/security + architecture reviewers | Active |
| `verification.py` | 2.4k | Mechanical verification | Active |

### reviewradar_github/ (GitHub Integration)
| File | Lines | Purpose | Status |
|------|-------|---------|--------|
| `__init__.py` | 0.9k | Package marker | Active |
| `app_jwt.py` | - | JWT signing | Active |
| `client.py` | 23.7k | API client | Active |
| `config.py` | 6.5k | Configuration | Active |
| `errors.py` | 0.5k | Error classes | Active |
| `models.py` | 9.1k | Data models | Active |
| `service.py` | 6.1k | Service layer | Active |
| `token_manager.py` | 9.1k | Token management | Active |

### reviewradar_analysis/ (Static Analysis)
| File | Lines | Purpose | Status |
|------|-------|---------|--------|
| `__init__.py` | 0.9k | Package marker | Active |
| `bandit.py` | 13.4k | Security analyzer | Active |
| `evidence.py` | 13.4k | Evidence builder | Active |
| `ruff.py` | 13.9k | Linter integration | Active |

### reviewradar_ui/ (Streamlit UI)
| File | Lines | Purpose | Status |
|------|-------|---------|--------|
| `__init__.py` | 1.1k | Package marker | Active |
| `about.py` | - | About page | Active |
| `components.py` | 37.6k | UI components | Active |
| `demo_lab.py` | 5.7k | Demo lab page | Active |
| `live_data.py` | 1.7k | LIVE data fetching | Active |
| `live_reviews.py` | 6.7k | LIVE review rendering | Active |
| `mock_data.py` | 9.6k | Mock data fixtures | Active |
| `model_performance.py` | 7.1k | Model performance page | Active |
| `overview.py` | 16.9k | Overview dashboard | Active |
| `pull_requests.py` | 5.4k | PR list page | Active |
| `reviews.py` | 4.3k | Review detail page | Active |
| `settings.py` | 5.4k | Settings page | Active |

### reviewradar_evaluation/ (Benchmarking)
| File | Lines | Purpose | Status |
|------|-------|---------|--------|
| `__init__.py` | 0.7k | Package marker | Active |
| `evaluate.py` | 19.4k | Evaluation harness | Active |

### reviewradar_observability/ (Phase 4 Observability) - NEW
| File | Lines | Purpose | Status |
|------|-------|---------|--------|
| `__init__.py` | 2.5k | Package exports | Active |
| `correlation.py` | 74 | Correlation IDs | Active |
| `cost.py` | 179 | Token/cost accounting | Active |
| `logging_config.py` | 160 | Structured logging | Active |
| `metrics.py` | 118 | Metrics collection | Active |
| `persistence.py` | 288 | SQLite persistence | Active |
| `retry_instrumentation.py` | 202 | Retry instrumentation | Active |
| `sanitization.py` | 104 | Log sanitization | Active |
| `tracing.py` | 113 | Execution tracing | Active |

## Entry Points

| File | Purpose | Status |
|------|---------|--------|
| `product_app.py` | Streamlit product UI | Active |
| `app.py` | Legacy ApacheJIT app | Legacy (src/) |

## Configuration Files

| File | Purpose | Status |
|------|---------|--------|
| `pyproject.toml` | Project configuration | Missing - Created |
| `requirements.txt` | Dependencies | Missing - Created |
| `Makefile` | Build commands | Missing - Created |
| `.gitignore` | Git ignore rules | Active |
| `.gitattributes` | Git attributes | Active |

## Documentation Files

| File | Purpose | Status |
|------|---------|--------|
| `README.md` | Project overview | Missing - Created |
| `PROJECT_STATUS.md` | Project status | Active |
| `ARCHITECTURE.md` | Architecture overview | Missing - Created |
| `CONTRIBUTING.md` | Contribution guide | Missing - Created |
| `AGENTS.md` | Agent instructions | Missing - Created |
| `CLAUDE.md` | Claude Code guide | Missing - Created |
| `docs/architecture/system-overview.md` | System architecture | Active |
| `docs/architecture/component-responsibilities.md` | Component docs | Active |
| `docs/architecture/data-flows.md` | Data flow diagrams | Active |
| `docs/architecture/integration-boundaries.md` | Boundaries doc | Active |
| `docs/adr/index.md` | ADR index | Active |
| `docs/adr/0001-five-package-architecture.md` | ADR 0001 | Active |
| `docs/adr/0002-immutable-contracts-sha256.md` | ADR 0002 | Active |

## Test Files

| Directory | Purpose | Status |
|-----------|---------|--------|
| `tests/test_ai_*.py` | Core package tests | Active |
| `tests/test_openrouter_provider.py` | Provider tests | Modified |
| `tests/test_github_integration.py` | GitHub tests | Active |
| `tests/test_bandit.py` | Bandit tests | Active |
| `tests/test_ruff.py` | Ruff tests | Active |
| `tests/test_phase34_ui.py` | UI tests | Active |
| `tests/test_phase34_evaluation.py` | Evaluation tests | Active |

## Legacy Code (ApacheJIT Research)

| Directory | Purpose | Status |
|-----------|---------|--------|
| `src/` | Research implementation | Preserved |
| `models/reviewradar_selected.joblib` | Trained model | Large file |
| `data/raw/apachejit_*.csv` | Training data | Large files |
| `reports/*.csv` | Evaluation reports | Active |

## Scripts

| File | Purpose | Status |
|------|---------|--------|
| `scripts/github_smoke_test.py` | GitHub integration test | Active |

## Git Worktrees

| Path | Branch | Purpose |
|------|--------|---------|
| `.claude/worktrees/cleanup` | cleanup-branch | Current cleanup work |
| `.claude/worktrees/audit-backlog` | Various | Audit backlog |
| `.claude/worktrees/phase-2-persistence` | Various | Phase 2 work |
| `.claude/worktrees/phase-4-acceptance-audit` | Various | Phase 4 work |
| `.claude/worktrees/phase-5b-retry` | phase-5b-retry | Phase 5b retry work |

## External Data (Ignored)

| Directory | Purpose | Status |
|-----------|---------|--------|
| `data/external/raw/` | External datasets | Git ignored |
| `data/external/raw/jit_smart_data/` | JIT-SMART dataset | Git ignored |

## Generated Files (Should be Ignored)

| Pattern | Reason |
|---------|--------|
| `__pycache__/` | Python bytecode |
| `.pytest_cache/` | pytest cache |
| `.ruff_cache/` | Ruff cache |
| `*.pyc` | Python bytecode |
| `*.pyo` | Python optimized |
| `streamlit.log` | Streamlit logs |
| `tmp/` | Temporary files |
| `models/*.joblib` | Large model artifacts |
| `reports/*.csv` | Generated reports |

## Summary Statistics

- **Total tracked files**: ~150
- **Core Python files**: ~60
- **Test files**: ~40
- **Documentation files**: ~20
- **Configuration files**: ~5
- **Large data files**: ~15 (git ignored)
- **Generated files**: Various (should be ignored)