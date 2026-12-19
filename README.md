# ReviewRadar 2.0

AI-powered pull request review system with static analysis and GitHub integration.

## Overview

ReviewRadar is a portfolio/demo-ready AI-powered pull request review system that:

- **Integrates with GitHub** via JWT App authentication
- **Runs static analysis** (Ruff + Bandit) on pull request diffs
- **Uses AI** to identify bugs, security issues, and architecture concerns
- **Supports offline testing** with deterministic fixtures (DEMO mode)
- **Demonstrates secure coding practices** and agent-first design

## Key Features

| Feature | Description |
|---------|-------------|
| Multi-reviewer AI | Bug/Security and Architecture reviewers |
| Static Analysis | Ruff linter + Bandit security analyzer |
| Evidence-Based | Each finding traceable to source code |
| Mechanical Verification | No LLM judging - evidence-based validation |
| DEMO/LIVE Toggle | Offline testing with deterministic fixtures |
| GitHub Integration | Read-only GitHub App with JWT authentication |
| Observability | Correlation IDs, metrics, structured logging |
| Resilience | Retry engine with exponential backoff |

## Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        Streamlit UI (reviewradar_ui)                 │
└───────────────────────────────┬───────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    Orchestration (reviewradar_ai)                   │
│  7-Stage Pipeline: PR → Snapshot → Diff → Ruff → Bandit → Evidence → AI Review │
└─────────────────────────────────────────────────────────────────────┘
                                │
       ┌────────────────────────┼────────────────────────┐
       ▼                        ▼                        ▼
┌───────────────┐    ┌───────────────┐    ┌───────────────┐
│  GitHub       │    │  Ruff         │    │  OpenRouter   │
│  API          │    │  Linter       │    │  Provider     │
└───────────────┘    └───────────────┘    └───────────────┘
                                         │
                                 ┌───────▼───────┐
                                 │  Bandit       │
                                 │  Security     │
                                 │  Analyzer     │
                                 └───────────────┘
```

## Repository Structure

```
reviewradar_ai/           # Core AI review foundation
reviewradar_github/       # GitHub App integration
reviewradar_analysis/     # Ruff and Bandit analyzers
reviewradar_ui/           # Streamlit product UI
reviewradar_evaluation/   # Benchmarking and evaluation
reviewradar_observability/ # Phase 4 observability components
tests/                    # Comprehensive test suite
docs/                     # Architecture, ADRs, engineering docs
plans/                    # Execution plans
```

## Quick Start (DEMO Mode)

```bash
# Install dependencies
pip install -e ".[dev]"

# Run tests
make test-core

# Launch demo UI
streamlit run product_app.py --server.headless=true
```

## Development Setup

```bash
# Full development environment
pip install -e ".[dev]"

# Run verification
make verify-all
```

## Testing

```bash
# Core tests (366+ tests)
make test-core

# Full verification
make verify-all

# Individual checks
make format      # Format code
make lint        # Run linter
make type-check  # Run mypy
make security-check  # Run bandit
```

## Documentation

- [docs/architecture/system-overview.md](docs/architecture/system-overview.md) - System overview
- [docs/architecture/data-flows.md](docs/architecture/data-flows.md) - Data flow diagrams
- [docs/architecture/component-responsibilities.md](docs/architecture/component-responsibilities.md) - Component details
- [docs/adr/](docs/adr/) - Architecture Decision Records
- [AGENTS.md](AGENTS.md) - Agent instructions

## License

MIT License

---

**Note:** This is ReviewRadar 2.0 - a modern, production-ready code review system with a clean architecture. The legacy ApacheJIT prediction code has been separated into Phase 5 worktrees for historical research purposes.