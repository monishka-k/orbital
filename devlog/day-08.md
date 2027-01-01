# Day 08 — Auth Foundation: SQLite Users, Password Hashing & JWT

- **Date:** 2027-01-01
- **Phase:** Phase 4 / Backend Security — Authentication foundation & user registration

## What I Did Today
- Added `.env` and `orbital_users.db` to [.gitignore](../.gitignore) so local secrets and the SQLite database stay out of Git history.
- Created [auth.py](../api/auth.py) implementing authentication primitives:
  - Loads `ORBITAL_SECRET_KEY` from the environment via `python-dotenv` (`load_dotenv()`) and fails loudly with `RuntimeError` if missing.
  - Manages a local SQLite database (`orbital_users.db`) with `init_auth_db()`, creating a `users` table (`id`, unique `username`, `hashed_password`).
  - Uses `pwdlib.PasswordHash.recommended()` for password hashing and verification (`hash_password`, `verify_password`).
  - Implements `create_user`, `get_user_by_username`, and `authenticate_user` (raising `ValueError` on duplicate usernames via `sqlite3.IntegrityError`).
  - Implements JWT token creation (`create_access_token`, `HS256`, 30-minute expiry) and FastAPI bearer token validation (`get_current_user` using `OAuth2PasswordBearer(tokenUrl="/auth/token")`).
- Wired initial registration into [main.py](../api/main.py):
  - Calls `init_auth_db()` at startup.
  - Adds Pydantic `UserRegister` schema (`username` 3–30 chars, `password` ≥ 8 chars).
  - Adds `POST /auth/register` returning HTTP `201` on success and HTTP `409` on duplicate usernames.
  - Restored accidentally removed `orbital_engine` imports (`SatelliteCatalogue`, `fetch_omm_group`, `calculate_omm_position_at_time`, `generate_omm_trajectory`) after `pytest` flagged 4 `AttributeError` failures.
- Ran `pytest -v` inside `orbital/`: **57 passed in 5.01s** (Python 3.15.3, pytest 9.2.0, anyio 4.17.0).

## What I Learned
- Never commit `.env` or local SQLite user databases — adding both to `.gitignore` keeps secrets and user hashes safe while letting `python-dotenv` load configuration locally.
- Using `pwdlib` for salted password hashing plus parameterized SQLite queries (`?` placeholders) avoids plaintext passwords and SQL injection.
- Running `pytest` before committing caught accidentally deleted imports in `api/main.py` immediately.

## Decisions Made
- Use SQLite + `pwdlib` + PyJWT (`HS256`) for a lightweight self-contained authentication layer before adding external database services.
- Keep `ORBITAL_SECRET_KEY` required via environment variables with no insecure hardcoded default.

## Blockers / Open Questions
- `authenticate_user`, `create_access_token`, `get_current_user`, `OAuth2PasswordRequestForm`, and `Depends` are imported in [main.py](../api/main.py) but not yet wired to endpoints (`POST /auth/token` and protected routes such as `GET /auth/me` or `POST /satellites/refresh`).
- No `pytest` unit/API tests yet for [auth.py](../api/auth.py) or `POST /auth/register` (tests currently import `api.main`, which requires `ORBITAL_SECRET_KEY` in the environment and creates `orbital_users.db` at import time).
- Consider moving `init_auth_db()` into FastAPI's `lifespan` handler and adding a `.env.example` template so collaborators know which variable to set.
- New dependencies (`pyjwt`, `pwdlib`, `python-dotenv`, `python-multipart` for `OAuth2PasswordRequestForm`) are not yet recorded in a `requirements.txt`.

## Next Steps
- Add `POST /auth/token` (login returning a JWT bearer token) and `GET /auth/me` (protected via `Depends(get_current_user)`), and decide whether `POST /satellites/refresh` should require authentication.
- Add `tests/test_auth.py` using a temporary SQLite path (`monkeypatch` on `DB_PATH`) covering registration, duplicate usernames (`409`), login, invalid credentials, and JWT verification.
- Add `.env.example` and a `requirements.txt` covering all runtime and test dependencies.
