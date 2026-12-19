# Contributing to ReviewRadar

Thank you for your interest in contributing to ReviewRadar!

## Development Setup

```bash
# Clone the repository
git clone https://github.com/Pratham-Nayak1/ReviewRadar.git
cd ReviewRadar

# Install development dependencies
pip install -e ".[dev]"

# Verify setup
make verify
```

## Development Workflow

1. **Fork and Branch**
   - Fork the repository on GitHub
   - Create a feature branch: `git checkout -b feature/your-feature-name`

2. **Code Style**
   - Follow PEP 8 conventions
   - Use double quotes for strings
   - 4-space indentation
   - 100 character line length
   - Type hints on all public functions

3. **Commit Messages**
   ```
   <type>(<scope>): <subject>

   <body>

   Co-Authored-By: Claude Code <noreply@anthropic.com>
   ```

   Types: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`

4. **Testing**
   - Run tests before committing: `make test-core`
   - All new code must pass tests
   - Maintain or improve test coverage

5. **Verification**
   - Run full verification: `make verify-all`
   - Includes: format, lint, type-check, security check, tests

## Project Structure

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

## Architecture Constraints

See `.claude/rules/architectural-boundaries.md` for package dependency constraints.

## Security

- Never commit secrets or credentials
- Use environment variables for sensitive data
- Run `make security-check` before PRs
- Review all changes for potential vulnerabilities

## Questions?

1. Check `docs/` for existing answers
2. Look at similar code patterns
3. Ask for review before major changes
4. Document decisions in ADRs

## License

By contributing, you agree that your contributions will be licensed under the MIT License.