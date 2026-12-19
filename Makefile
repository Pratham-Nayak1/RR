# ReviewRadar 2.0 - Build and Verification Commands
# Invoke via: make <target>

.PHONY: help install install-dev test test-core test-legacy test-ci clean clean-all format lint type-check security-check verify verify-all

# =============================================================================
# Installation
# =============================================================================

help:
	@echo "ReviewRadar 2.0 - Available targets:"
	@echo ""
	@echo "Installation:"
	@echo "  install        - Install core dependencies"
	@echo "  install-dev    - Install development dependencies"
	@echo ""
	@echo "Testing:"
	@echo "  test           - Run all tests (excluding legacy)"
	@echo "  test-core      - Run core tests only"
	@echo "  test-legacy    - Run legacy tests (may fail without artifacts)"
	@echo "  test-ci        - Run test suite for CI (same as test-core)"
	@echo ""
	@echo "Code Quality:"
	@echo "  format         - Format code with ruff"
	@echo "  format-check   - Check if code is formatted"
	@echo "  lint           - Run ruff linter"
	@echo "  lint-fix       - Auto-fix lint issues"
	@echo "  type-check     - Run mypy type checking"
	@echo "  security-check - Run bandit security analysis"
	@echo ""
	@echo "Verification:"
	@echo "  verify         - Run quick verification (format, lint, type-check)"
	@echo "  verify-all     - Run full verification (format, lint, type-check, security, tests)"
	@echo ""
	@echo "Cleanup:"
	@echo "  clean          - Remove __pycache__ and .pytest_cache"
	@echo "  clean-all      - Remove all generated files"
	@echo "  clean-build    - Remove build artifacts and .venv"
	@echo ""
	@echo "UI:"
	@echo "  ui-demo        - Launch Streamlit demo mode"
	@echo "  ui-live        - Launch Streamlit live mode (requires GitHub config)"
	@echo ""
	@echo "Development:"
	@echo "  dev-setup      - Full development environment setup"

install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements.txt
	pip install -e ".[dev]"

# =============================================================================
# Testing
# =============================================================================

test: test-core
	@echo "✅ Core tests passed"

test-core:
	pytest tests/ -v --ignore=tests/test_demo.py --ignore=tests/test_predict.py --ignore=tests/test_predict_failures.py --ignore=tests/legacy

test-legacy:
	pytest tests/test_demo.py tests/test_predict.py tests/test_predict_failures.py -v || true

test-ci:
	pytest tests/ \
		--ignore=tests/test_demo.py \
		--ignore=tests/test_predict.py \
		--ignore=tests/test_predict_failures.py \
		--ignore=tests/legacy \
		--cov=reviewradar_ai,reviewradar_analysis,reviewradar_evaluation,reviewradar_github,reviewradar_ui \
		--cov-report=term-missing \
		--cov-report=xml \
		-v

test-coverage:
	pytest tests/ --cov=reviewradar_ai,reviewradar_analysis,reviewradar_evaluation,reviewradar_github,reviewradar_ui --cov-report=html -v

# =============================================================================
# Code Quality
# =============================================================================

format:
	ruff format reviewradar_ai reviewradar_analysis reviewradar_evaluation reviewradar_github reviewradar_ui

format-check:
	ruff format reviewradar_ai reviewradar_analysis reviewradar_evaluation reviewradar_github reviewradar_ui --check

lint:
	ruff check reviewradar_ai reviewradar_analysis reviewradar_evaluation reviewradar_github reviewradar_ui

lint-fix:
	ruff check --fix reviewradar_ai reviewradar_analysis reviewradar_evaluation reviewradar_github reviewradar_ui

type-check:
	mypy reviewradar_ai reviewradar_analysis reviewradar_evaluation reviewradar_github reviewradar_ui

security-check:
	bandit -r reviewradar_ai reviewradar_analysis reviewradar_evaluation reviewradar_github reviewradar_ui -c pyproject.toml

# =============================================================================
# Verification
# =============================================================================

verify: format-check lint type-check
	@echo "✅ Basic verification passed"

verify-all: verify security-check test-core
	@echo "✅ Full verification passed"

# =============================================================================
# Cleanup
# =============================================================================

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	find . -type f -name "*.pyo" -delete 2>/dev/null || true

clean-build:
	rm -rf build/ dist/ *.egg-info .eggs/ .venv venv .tox/ .mypy_cache/ .pytest_cache/ htmlcov/ .coverage coverage.xml coverage.json

clean-all: clean clean-build
	@echo "✅ All generated files removed"

# =============================================================================
# UI
# =============================================================================

ui-demo:
	streamlit run product_app.py --server.headless=true

ui-live:
	streamlit run product_app.py --server.headless=true

# =============================================================================
# Development
# =============================================================================

dev-setup: install-dev
	$(MAKE) verify
	@echo "✅ Development environment ready"