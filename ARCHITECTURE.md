# ReviewRadar 2.0 Architecture

This document provides an overview of the ReviewRadar 2.0 architecture.

## System Overview

ReviewRadar is a modular code review system built around a 7-stage orchestrator:

1. **Pull Request** - Fetch PR details from GitHub or load demo fixtures
2. **Snapshot** - Create immutable representation of changed files
3. **Diff** - Extract and normalize changed code segments
4. **Ruff Analysis** - Run Ruff linter for style and bug findings
5. **Bandit Analysis** - Run security analyzer for vulnerability findings
6. **Evidence** - Build unified evidence from analyzer outputs
7. **AI Review** - Bug/Security and Architecture reviewers analyze findings

## Package Architecture

### reviewradar_ai — Core Review Foundation

| Module | Purpose |
|--------|---------|
| `orchestration.py` | 7-stage review pipeline coordination |
| `contracts.py` | Immutable data models with SHA-256 hashing |
| `reviewers.py` | Bug/security and architecture AI reviewers |
| `provider.py` | OpenRouter and FakeProvider implementations |
| `verification.py` | Mechanical finding verification |
| `aggregation.py` | Consolidate findings from multiple reviewers |
| `context.py` | Build review context from PR snapshots |
| `identity.py` | Cryptographic blob identity verification |

### reviewradar_github — GitHub Integration

| Module | Purpose |
|--------|---------|
| `client.py` | GitHub API client with JWT authentication |
| `config.py` | Environment-based configuration |
| `service.py` | High-level GitHub operations |
| `models.py` | GitHub data models |
| `token_manager.py` | Installation token refresh |
| `app_jwt.py` | JWT signing for GitHub App |

### reviewradar_analysis — Static Analysis

| Module | Purpose |
|--------|---------|
| `ruff.py` | Run Ruff linter, parse JSON output |
| `bandit.py` | Run Bandit security analyzer, parse output |
| `evidence.py` | Build unified review from analyzer findings |

### reviewradar_ui — Streamlit User Interface

| Module | Purpose |
|--------|---------|
| `components.py` | Design system (CSS variables, UI components) |
| `mock_data.py` | Deterministic demo fixtures |
| `overview.py` | Dashboard with metrics |
| `pull_requests.py` | PR list and analysis view |
| `reviews.py` | Finding detail views |
| `settings.py` | GitHub App configuration |
| `live_*.py` | LIVE mode data fetching |

### reviewradar_evaluation — Benchmarking

| Module | Purpose |
|--------|---------|
| `evaluate.py` | Run evaluation suites, generate reports |

### reviewradar_observability — Phase 4 Observability

| Module | Purpose |
|--------|---------|
| `correlation.py` | Correlation ID propagation |
| `metrics.py` | Metrics collection |
| `tracing.py` | Stage tracing decorator |
| `persistence.py` | SQLite diagnostic persistence |
| `cost.py` | Token usage and cost accounting |
| `logging_config.py` | Structured logging setup |
| `sanitization.py` | Log sanitization |
| `retry_instrumentation.py` | Retry event instrumentation |

## Design Principles

### Immutable Contracts

All dataclasses use `@dataclass(frozen=True)` with SHA-256 canonical hashing:

```python
def _canonical_hash(self) -> str:
    return hashlib.sha256(json.dumps(self._asdict(), sort_keys=True).encode()).hexdigest()
```

### Provider Boundary

External LLM calls only through `ReviewProvider` protocol:

```python
class ReviewProvider(Protocol):
    def complete(self, request: ReviewRequest) -> str | dict[str, Any]: ...
```

### Bounded I/O

- 200K diff limit
- 1MB source file limit
- 1MB analyzer output limit

### DEMO/LIVE Toggle

Session-state controlled toggle between synthetic fixtures and real GitHub data.

## Dependency Graph

```
reviewradar_ai
├── ← reviewradar_analysis
├── ← reviewradar_github
├── ← reviewradar_ui (types only)
└── ← reviewradar_evaluation (types only)

reviewradar_github ← NEVER depends on other reviewradar packages

reviewradar_analysis
├── ← reviewradar_github (models)
└── → ruff, bandit (external tools)

reviewradar_ui ← Uses types from all packages only
```

## Security Boundaries

1. **Provider Boundary** — External LLM calls only through `ReviewProvider` protocol
2. **GitHub Boundary** — All credentials from environment, never logged
3. **Data Boundary** — Snapshot content treated as untrusted input
4. **Output Boundary** — Provider responses validated against contracts
5. **Execution Boundary** — External tools run in isolated subprocess

## Data Flow (LIVE Mode)

```
User selects PR
    ↓
UI calls GitHub service
    ↓
Orchestration creates snapshot
    ↓
Ruff analyzer runs on changed files
    ↓
Bandit analyzer runs on changed files
    ↓
Evidence builder creates unified review
    ↓
Bug/Security reviewer analyzes with AI
    ↓
Architecture reviewer analyzes with AI
    ↓
Verification checks findings mechanically
    ↓
Aggregation consolidates findings
    ↓
UI displays final review
```

## See Also

- [docs/architecture/system-overview.md](docs/architecture/system-overview.md) - Detailed system overview
- [docs/architecture/data-flows.md](docs/architecture/data-flows.md) - Data flow diagrams
- [docs/adr/](docs/adr/) - Architecture Decision Records