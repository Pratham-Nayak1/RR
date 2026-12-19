# ReviewRadar Agent Instructions

This document serves as the primary entry point for all coding agents working in the ReviewRadar repository.

---

## Project Purpose

**ReviewRadar** is a portfolio/demo-ready AI-powered pull request review system. It:

- Integrates with GitHub via JWT App authentication
- Runs static analysis (Ruff + Bandit) on pull request diffs
- Uses AI to identify bugs, security issues, and architecture concerns
- Supports offline testing with deterministic fixtures (DEMO mode)
- Demonstrates secure coding practices and agent-first design

---

## Architecture Navigation

### Quick Access

- **System Overview** → `docs/architecture/system-overview.md`
- **Architecture Decisions** → `docs/adr/index.md`
- **Component Responsibilities** → `docs/architecture/component-responsibilities.md`
- **Data Flows** → `docs/architecture/data-flows.md`
- **Integration Boundaries** → `docs/architecture/integration-boundaries.md`

### Package Map

| Package | Purpose | Tests |
|---------|---------|-------|
| `reviewradar_ai` | Core AI review (orchestration, contracts, verification) | `tests/test_ai_*.py` |
| `reviewradar_github` | GitHub App integration (auth, API, models) | `tests/test_github_integration.py` |
| `reviewradar_analysis` | Static analysis (Ruff, Bandit, evidence) | `tests/test_bandit.py`, `tests/test_ruff.py` |
| `reviewradar_ui` | Streamlit product UI | `tests/test_phase34_ui.py` |
| `reviewradar_evaluation` | Benchmarking and evaluation | `tests/test_phase34_evaluation.py` |

### Entry Points

- **Application** → `product_app.py`
- **Tests** → `tests/` (run with `make test-core`)
- **Verification** → `make verify-all`

---

## Important Directories

| Directory | Purpose |
|-----------|---------|
| `docs/` | All documentation (architecture, ADRs, engineering, product, operations) |
| `docs/adr/` | Architecture Decision Records (source of truth for design decisions) |
| `docs/architecture/` | System architecture documentation |
| `docs/engineering/` | Coding practices, testing strategy, security |
| `plans/` | Active and completed execution plans |
| `.claude/skills/` | Reusable agent procedures |
| `.claude/rules/` | Enforceable architectural constraints |
| `.github/workflows/ci.yml` | CI/CD pipeline |
| `legacy/` | Archived legacy code (ApacheJIT, removed in this version) |

---

## Setup Instructions

### Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Verify setup
make verify

# Run tests
make test-core
```

### Development Setup

```bash
# Full development environment
pip install -e ".[dev]"

# Verify everything works
make verify-all
```

---

## Canonical Development Commands

| Command | Purpose |
|---------|---------|
| `make test-core` | Run core test suite (400+ tests) |
| `make test-legacy` | Run legacy tests (may fail without artifacts) |
| `make verify` | Quick check: format, lint, type-check |
| `make verify-all` | Full check: format, lint, type-check, security, tests |
| `make format` | Format all code with ruff |
| `make lint` | Run ruff linter |
| `make type-check` | Run mypy type checking |
| `make security-check` | Run bandit security analysis |
| `streamlit run product_app.py` | Launch demo UI |

---

## Testing Requirements

### Test Types

1. **Unit Tests** — Test individual functions/methods in isolation
2. **Contract Tests** — Test data model validation (contracts.py)
3. **Integration Tests** — Test package interactions
4. **Phase Tests** — Test specific system behaviors (phase-specific test files)

### Test Conventions

- Tests co-located with packages: `tests/test_<package>*.py`
- Use `FakeProvider` for AI review tests (deterministic)
- Use `mock_data` for UI tests (DEMO mode)
- Run `make test-core` before any PR
- Coverage > 80% for new code

### Verification Before Completion

Every change must pass:

```bash
make verify-all
```

---

## Coding Conventions

### Language

- Python 3.11+
- Double quotes for strings
- 4-space indentation
- 100 character line length

### Naming

| Type | Convention | Example |
|------|------------|---------|
| Variables/Functions | `snake_case` | `build_snapshot()` |
| Classes | `PascalCase` | `ReviewOrchestrator` |
| Constants | `UPPER_SNAKE` | `MAX_FINDINGS` |
| Modules | `snake_case.py` | `orchestration.py` |
| Packages | `snake_case` | `reviewradar_ai` |

### Style

- Type hints on all public functions
- Docstrings on all functions/classes
- Validation in `__post_init__` for dataclasses
- Use `ruff format` before committing

---

## Security Requirements

### Never

- Log or expose credentials/secrets
- Commit secrets to version control
- Accept unvalidated user input
- Execute untrusted code

### Always

- Validate inputs at boundaries
- Use allowlists for URLs/URLs
- Fail safely on errors
- Keep secrets in environment or injected

### Security Checks

- Run `make security-check` (bandit)
- Check PRs for secret leaks
- Review `src/` files for sensitive data

---

## Architectural Invariants

### Dependency Boundaries

```
reviewradar_ai
├── ← reviewradar_analysis (uses)
├── ← reviewradar_github (models, errors)
├── ← reviewradar_ui (types only)
└── ← reviewradar_evaluation (types only)

reviewradar_github ← NEVER depends on other reviewradar packages

reviewradar_analysis
├── ← reviewradar_github (models)
└── → ruff, bandit (external tools)

reviewradar_ui ← Uses types from all packages only
```

### Data Model Constraints

- All dataclasses use `@dataclass(frozen=True)`
- SHA-256 canonical hashing for identity
- Strict validation on construction
- No mutation after creation

### Provider Pattern

- AI review must go through `ReviewProvider` protocol
- `FakeProvider` for offline testing
- `OpenRouterProvider` for production
- Provider injected, not instantiated

### Verification Rules

- Mechanical verification only (no LLM judging)
- `location_valid` and `evidence_matches` check findings
- No automated severity upgrades

---

## Documentation Update Requirements

When actual behavior or architecture changes:

1. **Read existing docs** — Don't duplicate, add value
2. **Update ADRs** — Add new decision record if significant
3. **Update ARCHITECTURE.md** — Component relationships, data flows
4. **Update inline comments** — Explain "why" decisions
5. **Link source** — Reference ADR from code

**Never claim completion unless:**
- Tests pass deterministically
- Documentation reflects current state
- No unverified claims

---

## Agent Compatibility

### Codex

- Reads `AGENTS.md` at repository start
- Looks for `.codex/instructions.md` (adapter provided)

### Claude Code

- Reads `CLAUDE.md` at repository start
- Supports `.claude/` directory for settings, skills, rules
- Uses worktrees for isolation

### GitHub Copilot

- Reads `.github/copilot-instructions.md`
- Uses workspace configuration from `copilot-instructions.md`

---

## Consult Deeper Documentation

Before making significant changes:

1. Read relevant ADR in `docs/adr/`
2. Check `docs/architecture/` for component context
3. Review existing code patterns in the package
4. Run `make verify` to establish baseline
5. Create execution plan in `plans/` if substantial

---

## Completion Reporting

When work is complete, verify:

1. ✅ All tests pass (`make test-core`)
2. ✅ Verification complete (`make verify-all`)
3. ✅ No uncommitted changes to unrelated files
4. ✅ Documentation updated
5. ✅ ADRs linked and referenced
6. ✅ Commit with proper attribution: `Co-Authored-By: Claude Code <noreply@anthropic.com>`

**Result:** `<one-line headline of what was accomplished>`