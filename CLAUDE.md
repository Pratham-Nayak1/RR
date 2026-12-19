# Claude Code Guide for ReviewRadar

This document provides operational instructions for Claude Code working in the ReviewRadar repository.

---

## Working Directory

Always work inside a git worktree for isolation:

```bash
cd D:\AI\repos\ReviewRadar  # Main repository
# Or create a worktree:
git worktree add -b feature-branch .claude/worktrees/feature-branch
```

---

## Permission Model

The repository uses granular permissions:

- **Read** — All source files, documentation, configuration
- **Edit** — Modify existing files
- **Write** — Create new files
- **Bash** — Run verification commands, git operations

Sensitive operations require explicit approval:
- `git push` — Requires confirmation
- `git reset` — Requires confirmation
- Production credential access — Never

---

## Session Configuration

Current settings (from `.claude/settings.json`):

```json
{
  "permissions": {
    "allow": ["Edit", "Write", "Bash(git:*)", "Bash(streamlit:*)", "Bash(python:*)", "Bash(make:*)", "Bash(ruff:*)", "Bash(mypy:*)", "Bash(bandit:*)", "Bash(pip:*)", "Read"]
  },
  "env": {
    "CLAUDE_CODE_AUTO_COMPACT_WINDOW": "524288"
  },
  "model": "auto",
  "syntaxHighlightingDisabled": false,
  "theme": "dark"
}
```

**Do not modify** without understanding impact on long-running sessions.

---

## Worktree Usage

Always use worktrees for significant changes:

```bash
# Create a new worktree
git worktree add -b feature-name .claude/worktrees/feature-name

# Enter the worktree
cd .claude/worktrees/feature-name

# Make changes, verify with tests
make verify-all

# When complete, commit from worktree
git add .
git commit -m "feat: ..."
git push origin feature-name

# Clean up (main session can delete if unchanged)
```

---

## Agent-Specific Behaviors

### Default Mode

- **Thoughtful** — Consider implications of actions
- **Conservative** — Preserve existing behavior
- **Documented** — All changes have rationale

### Context Management

- Read only relevant files, not entire tree
- Use `make` commands for quick exploration
- Reference ARDs for design decisions
- Summarize findings in `plan/` directory

### Command Execution

Use shell commands for:
- Verification: `make verify-all`
- Testing: `make test-core`
- Formatting: `make format`
- Git operations: `git status`, `git diff`

---

## Git Workflow

### Commit Convention

```
<type>(<scope>): <subject>

<body>

Co-Authored-By: Claude Code <noreply@anthropic.com>
```

Types:
- `feat` — New feature
- `fix` — Bug fix
- `docs` — Documentation only
- `refactor` — Code restructuring
- `test` — Test changes
- `chore` — Maintenance

### Branch Strategy

- Create worktrees for features
- Push branches to remote when ready for review
- Never force-push to protected branches
- Use descriptive, concise branch names

---

## Verification Flow

### Before Starting Work

```bash
# Read AGENTS.md for context
cat AGENTS.md

# Check current git state
git status

# Verify baseline
make verify
```

### During Implementation

- Run `make test-core` after significant changes
- Check for linting errors with `make lint`
- Verify type checking with `make type-check`

### Before Completion

```bash
# Full verification
make verify-all

# Run security check
make security-check

# Verify no test regressions
make test-core
```

---

## Knowledge Capture

### Execution Plans

Create plans in `plans/active/` or `plans/completed/`:

```markdown
# Plan: <title>

**Status:** Proposed | In Progress | Completed | Blocked
**Created:** <YYYY-MM-DD>
**Owner:** Claude Code
**Estimate:** <effort estimate>

## Objective

<clear, specific goal>

## Context

<background, why this work>

## Approach

<step-by-step plan>

## Verification

<what proves completion>
```

### Documentation

When documenting:

1. **ADRs** — Architectural decisions in `docs/adr/`
2. **Architecture** — System docs in `docs/architecture/`
3. **Skills** — Procedures in `.claude/skills/`
4. **Rules** — Constraints in `.claude/rules/`

---

## Common Pitfalls to Avoid

| Mistake | Correct Approach |
|---------|------------------|
| Modifying code without reading | Read first, understand, then change |
| Skipping tests | Always run `make test-core` |
| Committing without verification | Run `make verify-all` first |
| Hardcoding secrets | Always use environment variables |
| Ignoring type hints | Respect mypy configuration |

---

## Troubleshooting

### Tests Failing

1. Check if it's a pre-existing failure
2. Run `make verify` to see what changed
3. Check git diff: `git diff`
4. Look at recent commits: `git log --oneline -10`

### Type Errors

1. Run `make type-check` for details
2. Check if new code needs type hints
3. Check if existing code pattern changed

### Import Errors

1. Verify package is in `PYTHONPATH`
2. Check `__init__.py` exports
3. Check worktree is activated

---

## Questions?

If uncertain:
1. Check `docs/` for existing answers
2. Look at similar code patterns
3. Ask for review before major changes
4. Document decisions in ADRs

Remember: The goal is creating a maintainable, agent-first engineering environment where any capable agent can understand, modify, test, and extend this code.