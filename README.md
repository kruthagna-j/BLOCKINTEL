# BLOCKINTEL VASP Finder

A full-stack VASP directory and indicative risk-review prototype, based on the uploaded Employee Management System reference architecture. The EMS business domain has been replaced with VASP discovery, provider records, filters, profiles, an indicative risk model and CSV export.

## Stack
- Frontend: React, Vite, CSS, Recharts, Lucide icons
- Backend: Python, FastAPI, SQLAlchemy
- Database: SQLite by default
- Authentication: JWT bearer tokens

## Windows quick start
1. Install Python 3.12+ and Node.js LTS.
2. Extract the ZIP to a writable folder.
3. Double-click `START_BACKEND.bat`. First run creates a Python virtual environment, installs backend dependencies, creates `.env`, seeds the demo admin and sample VASP records, then starts the API.
4. Double-click `START_FRONTEND.bat`. First run installs npm dependencies and starts Vite.
5. Open `http://localhost:5173`.
6. API docs: `http://127.0.0.1:8000/docs`.

Keep both terminal windows open while using the app.

## Local demo login (development only)
- Email: `admin@blockintel.demo`
- Password: `Blockintel@123`

These fixed credentials are for local demonstration only. Do not use them in a public deployment. The production seed script is disabled; create a unique administrator with the bootstrap instructions in [DEPLOYMENT.md](DEPLOYMENT.md). Sample records are fictional/illustrative and are not claims about real businesses.

## Implemented features
- Login and authenticated API requests
- Overview dashboard with provider, country, risk and sanctions counters
- VASP directory with search and filters for risk, country, registration status and service type
- Create, edit, view and delete provider records
- Provider profiles with jurisdiction, regulator, license, flags, source notes and review date
- Automatic indicative risk score recalculation when records are saved
- Risk intelligence page explaining the scoring model and thresholds
- CSV export of the provider directory
- Persistent SQLite database
- FastAPI health endpoint and interactive API documentation

## Risk score (demonstration only)
The model starts at 10 points, then adds:
- Pending registration: +12
- Unknown registration: +20
- Unregistered: +32
- Sanctions exposure flag: +35
- Adverse media flag: +15
- Transparency adjustment: round((100 - transparency score) / 5), from 0 to 20

The total is capped at 100. Low = 0–34, Medium = 35–64, High = 65–100.

This is intentionally a transparent software demonstration, not a validated AML/CFT methodology, sanctions screening system, regulatory determination, legal opinion, or investment recommendation. A flag not recorded is not proof of absence. Do not make compliance decisions using the sample data or score alone. Verify every record against primary official sources and document evidence, dates and analyst review.

## Configuration
Backend settings are read from `backend/.env`:
- `DATABASE_URL` defaults to `sqlite:///./blockintel.db`
- `SECRET_KEY` must be replaced with a long random secret before deployment
- `CORS_ORIGINS` controls allowed frontend origins

Frontend API URL can be set in `frontend/.env` as `VITE_API_URL=http://127.0.0.1:8000` for local development. For the Vercel single-domain setup, leave `VITE_API_URL` unset so the frontend calls the same-origin `/api` routes.

See [DEPLOYMENT.md](DEPLOYMENT.md) for Vercel Services, managed PostgreSQL, environment variables and production admin setup.

## Production work still required
Before public or commercial deployment, add database migrations, hardened secret management, HTTPS, rate limiting, audit trails, backups, user/tenant administration, official registry integrations, source provenance and review workflows, sanctions/adverse-media provider integrations, a validated risk methodology, and security testing. This ZIP is a functional local prototype, not a production compliance platform.
