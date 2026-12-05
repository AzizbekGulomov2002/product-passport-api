# Digital Product Passport API

Django + DRF + JWT + PostgreSQL + Docker.

Multi-tenant DPP: org → users (admin/editor) → products → publish → public passport + scans → analytics.

After you start the API, you can try everything yourself in the browser: open Swagger, create an org, log in, and call the endpoints. Admin panel works the same way.

## Screens

Swagger (try the API here):

![Swagger API](docs/imgs/swagger-api.png)

Admin login:

![Admin login](docs/imgs/admin-login-page.png)

Admin panel:

![Admin panel](docs/imgs/admin-panel-page.png)

## Docs

- Flow: [docs/High Level Design.png](docs/High%20Level%20Design.png)
- ERD: [docs/Digital-Product-Passport-ERD.pdf](docs/Digital-Product-Passport-ERD.pdf)
- Task: [docs/Notarify_Python_Django_Full_Stack_DPP_Technical_Task 1.pdf](docs/Notarify_Python_Django_Full_Stack_DPP_Technical_Task%201.pdf)

## Run

```bash
cp .env.example .env
docker compose up --build
```

Open:

- API docs: http://localhost:8000/api/docs/
- Admin: http://localhost:8000/admin/

Local (without Docker):

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Postgres needed (`dpp` / `dpp` / `dpp`).

## Use

1. `POST /api/organizations/` → copy `access`
2. Swagger **Authorize** → Bearer token
3. `POST /api/users/` (admin)
4. `POST /api/products/` → materials / certs / docs → status `ready`
5. `POST /api/products/{id}/publish/` (admin only)
6. `GET /api/passport/{public_id}/` + `POST .../scan/` (no auth)
7. `GET /api/analytics/`

Document upload: `multipart/form-data` → `file` + `file_type` (`file`|`image`).

## Test

```bash
pytest
```

CI runs on GitHub Actions (`.github/workflows/ci.yml`).

## Deploy (simple)

1. Push code to GitHub
2. On a VPS: clone repo, copy `.env`, run `docker compose up -d --build`
3. Open `http://YOUR_SERVER_IP:8000/api/docs/`

Details: see `TAHLIL.md` (CI/CD section).

## Extra

`SLACK_WEBHOOK_URL`, `ANON_THROTTLE_RATE=30/min` — Slack on 500 and anon throttle.
