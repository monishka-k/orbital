# Day 09 — Complete Auth Flow: JWT Login, Protected Route & Isolated Auth Tests

- **Date:** 2027-01-02
- **Phase:** Phase 4 / Backend Security — Full registration, login & bearer-protected endpoint flow

## What I Did Today
- Completed the JWT authentication endpoints in [main.py](../api/main.py):
  - `POST /auth/token` — accepts `OAuth2PasswordRequestForm` (`Depends()`), authenticates credentials via `authenticate_user`, returns HTTP `401` (`WWW-Authenticate: Bearer`) on mismatch, or issues `{"access_token": ..., "token_type": "bearer"}` via `create_access_token`.
  - `GET /users/me` — protected endpoint via `Depends(get_current_user)` returning `{"id": current_user["id"], "username": current_user["username"]}`.
- Expanded [test_api.py](../tests/test_api.py) with an isolated `auth_database` fixture (`tmp_path` + `monkeypatch` on `auth_module.DB_PATH`) and **6 new auth tests**:
  - `test_user_registration` (`201`, returns `username`)
  - `test_duplicate_registration` (`409`)
  - `test_login` (`200`, `access_token` + `token_type == "bearer"`)
  - `test_login_with_wrong_password` (`401`)
  - `test_protected_endpoint_without_token` (`401`)
  - `test_protected_endpoint_with_token` (`200`, authenticated `Authorization: Bearer ...` header)
- Added [try_password_hash.py](../tests/try_password_hash.py) to manually inspect `hash_password` and `verify_password` output for matching vs. wrong passwords.
- Ran `pytest -v` inside `orbital/`: **63 passed in 4.74s** (Python 3.15.3, pytest 9.2.0, anyio 4.17.0).

## What I Learned
- Patching `auth_module.DB_PATH` to a `tmp_path` SQLite file in a `pytest` fixture keeps auth tests isolated, repeatable, and completely separate from the local `orbital_users.db`.
- OAuth2 password flow (`OAuth2PasswordRequestForm`) expects form-encoded `data={...}` rather than JSON `json={...}` when posting to `/auth/token`.
- Returning `WWW-Authenticate: Bearer` on `401` responses follows standard Bearer auth conventions.

## Decisions Made
- Expose `GET /users/me` as the first JWT-protected endpoint while keeping public satellite read endpoints accessible without login.
- Test the entire register → login → bearer request cycle in-process via `TestClient` and temporary SQLite databases.

## Blockers / Open Questions
- No tests yet for malformed/expired JWT tokens, deleted-user tokens, or short username/password validation (`422`).
- `POST /satellites/refresh` is still unauthenticated — decide whether to protect it with `Depends(get_current_user)`.
- [try_password_hash.py](../tests/try_password_hash.py) is a manual print script sitting inside `tests/` (can be moved to `scripts/` or removed later).
- Carry-over items remain: `.env.example`, `requirements.txt`, moving `init_auth_db()` to FastAPI `lifespan`, removing duplicate/debug lines (e.g., `print` in `test_api.py`), `?q=` search & multi-group API support, `models.py` `catalogue_id: int` annotations, and updating root [README.md](../README.md).

## Next Steps
- Add tests for invalid/expired JWT tokens and registration validation errors (`422`).
- Decide whether to protect `POST /satellites/refresh` and add user-specific features (e.g., favourite/watchlist satellites stored in SQLite).
- Add `.env.example` and `requirements.txt`, and update root [README.md](../README.md) with architecture, setup, and auth instructions.
