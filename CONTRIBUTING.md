# Contributing to FaceTrack

Thank you for your interest in improving FaceTrack! This guide explains how to get set up and submit quality contributions.

---

## Getting Started

1. **Fork** the repository on GitHub.
2. **Clone** your fork locally:
   ```bash
   git clone https://github.com/YOUR_USERNAME/facetrack.git
   cd facetrack
   ```
3. **Create a virtual environment** and install dependencies:
   ```bash
   python -m venv .venv
   source .venv/bin/activate   # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```
4. **Copy the env file** and set at minimum `SECRET_KEY`:
   ```bash
   cp .env.example .env
   ```
5. **Run tests** to confirm everything works before you make changes:
   ```bash
   pytest tests/ -v
   ```

---

## Branching Convention

| Branch | Purpose |
|--------|---------|
| `main` | Stable, release-ready code |
| `develop` | Integration branch for new work |
| `feat/<name>` | New features |
| `fix/<name>` | Bug fixes |
| `docs/<name>` | Documentation only |

Always branch off `develop`, not `main`.

---

## Code Style

- **Formatter:** We use `ruff format` (replaces Black).
- **Linter:** `ruff check` with rules `E, F, W` (see `pyproject.toml`).
- Run both before committing:
  ```bash
  ruff format .
  ruff check .
  ```

---

## Commit Messages

Follow [Conventional Commits](https://www.conventionalcommits.org/):

```
feat: add Excel export endpoint
fix: prevent duplicate attendance on fast re-scan
docs: update installation steps for macOS
refactor: split recognition_service into encoder + matcher
```

---

## Submitting a Pull Request

1. Push your branch to your fork.
2. Open a PR against `hassansaleem-aptly/facetrack:develop`.
3. Fill in the PR template completely.
4. Ensure all CI checks pass.
5. Request a review – I typically respond within 48 hours.

---

## Reporting Bugs

Use the **Bug Report** issue template. Please include:
- Python version and OS
- Full traceback (not just the last line)
- Minimal steps to reproduce

---

## Questions

Open a **Discussion** on GitHub rather than an issue for general questions or ideas.

---

*Made with ❤️ by [Hassan Saleem](https://github.com/hassansaleem-aptly)*
