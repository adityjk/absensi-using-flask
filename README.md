# absensi-using-flask

An attendance API: employees register, log in, clock in, clock out, and read their history. JSON in, JSON out — no templates.

Built with Flask + SQLAlchemy, JWT for auth, bcrypt for passwords, Alembic/Flask-Migrate for schema.

## Run it

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env          # fill DATABASE_URL and JWT_SECRET_KEY
.venv/bin/flask --app app db upgrade
.venv/bin/flask --app app run --debug
```

## Endpoints

| Method | Path | Auth | Purpose |
| --- | --- | --- | --- |
| `POST` | `/api/auth/register` | — | create an employee (`employee_id_number`, `full_name`, `position`, `password`) |
| `POST` | `/api/auth/login` | — | returns `access_token`; invalid credentials give `401` |
| `POST` | `/api/attendance/clock-in` | JWT | record the start of the day; a second clock-in the same day returns `400` |
| `PUT` | `/api/attendance/clock-out` | JWT | close today's record; no valid check-in gives `404` |
| `GET` | `/api/attendance/history` | JWT | the caller's attendance records |

```bash
curl -X POST localhost:5000/api/auth/login -H 'content-type: application/json' \
  -d '{"employee_id_number":"EMP001","password":"..."}'
```

## Schema

- `Employee` — employee number (unique), name, position, bcrypt hash, active flag.
- `AttendanceRecord` — one row per employee per day, with clock-in and clock-out timestamps.
- Migrations live in `migrations/versions/`; the empty initial revision is intentional scaffolding — generate the real one with `flask db migrate` once the models settle.

## Known limits

- No tests. The routes are thin, but the "one clock-in per day" rule and the JWT guard are exactly the kind of behaviour that should be pinned before anything else touches it.
- No roles or admin endpoints: every employee sees only their own history, and nobody can correct a mistake.
- Unused imports and `__pycache__` used to live in the repo; the caches are now ignored, the code is unchanged and still needs a cleanup pass.
- `DATABASE_URL` is required; there is no sqlite fallback, so a fresh clone needs a Postgres instance.
