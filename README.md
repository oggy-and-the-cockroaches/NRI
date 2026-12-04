# NRI Auth API

A FastAPI + SQLite + bcrypt + JWT authentication service with Pydantic validation and automated `pytest` coverage.

## Endpoints

| Method | Path | Description |
| :--- | :--- | :--- |
| `GET` | `/health` | Health check |
| `POST` | `/register` | Register a new user (`201` / `409` on duplicate) |
| `POST` | `/login` | Authenticate & receive JWT Bearer token |
| `GET` | `/me` | Get current authenticated user (Bearer token required) |
| `POST` | `/reset-password` | Reset password with current password verification |

## Quick Start

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

## Run Tests

```bash
pytest -v
```
