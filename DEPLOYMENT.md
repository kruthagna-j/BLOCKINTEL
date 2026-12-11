# BLOCKINTEL deployment preparation

This fork is configured for a Vercel Services deployment: Vite frontend at `/` and FastAPI backend at `/api/*`. These changes are on the `vercel-deployment-prep` branch; they do not deploy the project.

## Important prerequisites

- Vercel Services must be enabled for your Vercel account/project. Services availability is currently beta and may require access.
- Create a managed PostgreSQL database (Neon is one option). Do not use SQLite for production: Vercel functions do not provide durable local disk storage.
- Keep database credentials and the signing secret out of GitHub.

## Vercel project setup

1. Import `kruthagna-j/BLOCKINTEL` into Vercel and select the `vercel-deployment-prep` branch.
2. Set the project's framework to **Services** if Vercel does not select it automatically. The root `vercel.json` defines both services and their routing.
3. Configure these environment variables for Preview and Production (and Development only if you need them there):
   - `ENVIRONMENT` = `production`
   - `DATABASE_URL` = your managed PostgreSQL connection URL. A standard `postgresql://...` URL is supported and normalized to psycopg 3.
   - `SECRET_KEY` = a unique random value of at least 32 characters.
   - `CORS_ORIGINS` = your deployed site origin, e.g. `https://your-project.vercel.app`. Same-origin frontend API calls do not require CORS, but setting the exact origin is reasonable.
4. Deploy only after the database and environment variables are configured.

Generate a secret locally in PowerShell with:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Do not paste the generated secret into source code or commit it. Add it only in Vercel Environment Variables.

## Create the first admin account

The demo seed account is for local demonstration only. The production seed script now refuses to run when `ENVIRONMENT=production`.

After the database and environment variables are ready, create an admin using the one-time bootstrap command from a trusted machine with Python dependencies installed and network access to the database:

```powershell
cd backend
$env:ENVIRONMENT="production"
$env:DATABASE_URL="YOUR_MANAGED_POSTGRES_URL"
$env:SECRET_KEY="YOUR_SAME_VERCEL_SECRET_KEY"
$env:BOOTSTRAP_ADMIN_EMAIL="you@example.com"
$env:BOOTSTRAP_ADMIN_PASSWORD="A-unique-password-with-14+-chars"
python -m app.bootstrap_admin
```

Use the same database URL and secret as the Vercel project. Do not commit these values. The command creates the admin if missing, or resets that account's password if it already exists. Remove the environment variables from the terminal session when finished.

## Verify after deployment

- Open `https://YOUR-DOMAIN/api/health`; expect JSON with `status: ok` and `database: connected`.
- Open the frontend domain and sign in using the admin account created above.
- Confirm dashboard data, directory search, record creation/editing, and CSV export.
- Check Vercel function logs if health returns an error.

## Notes and limitations

- The frontend uses same-origin `/api` requests by default. `VITE_API_URL` should normally remain unset for this one-domain configuration.
- The backend rejects production startup if the secret is still the placeholder/too short or if the database URL is not PostgreSQL.
- The demo sample VASPs are fictional. The risk score is a demonstration model, not validated AML screening or a regulatory determination. Do not use it as a compliance decision engine.
- Database table creation currently runs at application startup. For a larger production system, add explicit schema migrations before making model changes.
- This branch is prepared but not deployed. Review and merge it into your chosen deployment branch only when ready.
