# Walk-through Video
https://virginiatech-my.sharepoint.com/:v:/g/personal/achen221_vt_edu/IQAPl-cPbaG6Qp3eSZZxJyg_ASzthvjXMVdJyR23Ut_CjYM?nav=eyJyZWZlcnJhbEluZm8iOnsicmVmZXJyYWxBcHAiOiJPbmVEcml2ZUZvckJ1c2luZXNzIiwicmVmZXJyYWxBcHBQbGF0Zm9ybSI6IldlYiIsInJlZmVycmFsTW9kZSI6InZpZXciLCJyZWZlcnJhbFZpZXciOiJNeUZpbGVzTGlua0NvcHkifX0&e=BiJBcS

# Matcha Studio

Matcha Studio is a Flask application backed by MySQL. Run the application, migrations, and tests through Docker Compose; Python does not need to be installed on the Windows host.

## Local setup

1. Install and start Docker Desktop.
2. In PowerShell, from the project directory, create the local environment file:

   ```powershell
   Copy-Item .env.example .env
   ```

3. Keep the example credentials local and change them in `.env` if needed. `.env` is excluded from Git and the Docker build context.

## Build and start

```powershell
docker compose build
docker compose up -d
docker compose run --rm web flask --app matcha_studio:create_app db upgrade
```

Open [http://localhost:5000](http://localhost:5000). The `web` service waits for the MySQL health check before startup. MySQL data is stored in the `mysql_data` Docker volume.

The curated recipe and controlled-tag seed data is installed by the catalog migration. Browse the catalog at [http://localhost:5000/recipes](http://localhost:5000/recipes); the homepage Discover link also opens it.

## Account email and secrets

Set `SECRET_KEY` to a secret value before starting the web service. Configure SMTP variables to deliver account-verification and password-reset email in a real environment. In local testing, verification and reset links are returned only through test responses and are not sent over SMTP.

## Community recipes

After applying database migrations (see below), register and verify the account that will become the first Admin, then run this one-time bootstrap command:

```powershell
docker compose run --rm web flask --app matcha_studio:create_app admin bootstrap admin@example.com
```

Members can save private drafts at `/community-recipes/mine` and submit them for review. Admins review Pending submissions at `/admin/community-recipes`; only approved recipes appear in public discovery. This release supports initial Admin bootstrap and moderation, but not granting or revoking Admin access for other accounts.

Admins can maintain ingredient aliases and reliable gram-per-unit factors at `/admin/conversions`. Recipe detail pages let visitors switch between the original quantities and supported gram equivalents; unsupported ingredient/unit pairs remain in their original units.

Mass units `g`, `kg`, `oz`, and `lb` use standard mass conversions. Water uses the documented `mL`, `L`, `tsp`, `tbsp`, and `US cup` factors; other volume and count units need an Admin-maintained ingredient factor before a gram equivalent is shown.

## Database readiness

`GET /health/ready` checks an actual MySQL connection. It returns HTTP 200 when MySQL is ready and HTTP 503 when it is unavailable; connection details are not returned to the caller.

## Migrations and tests

Apply migrations to the persistent development database:

```powershell
docker compose run --rm web flask --app matcha_studio:create_app db upgrade
```

To apply migrations to a fresh, disposable MySQL database and run the test suite inside Docker:

```powershell
docker compose --profile test rm --stop --force test-db
docker compose --profile test run --rm test sh -c "flask --app matcha_studio:create_app db upgrade && python -m pytest -q"
```

The test database stores its data in container tmpfs rather than the persistent development volume. Removing the `test-db` container before the command ensures migrations run against a fresh database.

To run one test file in the test container:

```powershell
docker compose --profile test run --rm test python -m pytest -q tests/test_home.py
```

## Logs and shutdown

```powershell
docker compose logs -f web db
docker compose down
```

`docker compose down` stops and removes the containers but preserves the `mysql_data` volume. Do not add `-v` unless you intend to permanently delete the development database.
