# AGENTS.md

## Cursor Cloud specific instructions

### Overview

Airline Offer Rule Engine — a Python/FastAPI application with a static HTML/CSS/JS frontend served by the same process. No external databases or services are required; data is persisted to a local JSON file (`app/data/rules.json`).

### Running the application

```bash
python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

The UI is served at `/` and API docs at `/docs`. See `README.md` for the full API reference.

### Running tests

```bash
python3 -m pytest -v
```

Tests require `pytest` and `httpx` (not listed in `requirements.txt`). The update script installs them.

### Linting

No lint tooling (ruff, flake8, mypy, pylint) is configured in this repo. Code uses Python 3.10+ type hints.

### Non-obvious notes

- On first startup the app copies `app/data/seed_rules.json` → `app/data/rules.json`. If `rules.json` already exists it is reused. Delete it to reset to seed data.
- The `--reload` flag enables hot-reloading; however, changes to `requirements.txt` or newly installed packages are **not** picked up by the reloader — restart the server manually after `pip install`.
- The test suite swaps out the repository instance for CRUD tests (`test_create_update_and_delete_rule`) using `tmp_path`, so tests do not mutate the real data file.
