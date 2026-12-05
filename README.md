# Digital Product Passport API

Stack: Python 3.13  
Framework: Django Rest framework  
Authentication: Json Web Token (JWT)  
Database: PostgreSQL  
Cloud code storage: Github  
Deployment: Docker  

Multi-tenant: org → users (admin/editor) → products → publish → public passport + scans → analytics.

After starting API, can try everything yourself in the browser: open Swagger, create an org, log in, and call the endpoints. Admin panel also works the same way.

## Screens

Swagger page (API here):

![Swagger API](docs/imgs/swagger-api.png)

Admin login (Admin panel build for superadmin with Django Jazzmin tool):

![Admin login](docs/imgs/admin-login-page.png)

Admin panel:

![Admin panel](docs/imgs/admin-panel-page.png)

## Documentations (High Level design & Entity Relations Design)

- Flow: [docs/High Level Design.png](docs/High%20Level%20Design.png)
- ERD: [docs/Digital-Product-Passport-ERD.pdf](docs/Digital-Product-Passport-ERD.pdf)
- Task: [docs/Notarify_Python_Django_Full_Stack_DPP_Technical_Task 1.pdf](docs/Notarify_Python_Django_Full_Stack_DPP_Technical_Task%201.pdf)

## .env.example

```env
SECRET_KEY=dev-secret-key-change-me-please-32b
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

POSTGRES_DB=dpp
POSTGRES_USER=dpp
POSTGRES_PASSWORD=dpp
POSTGRES_HOST=localhost
POSTGRES_PORT=5432

CORS_ALLOWED_ORIGINS=http://localhost:5173

JWT_ACCESS_MINUTES=60
JWT_REFRESH_DAYS=7

SLACK_WEBHOOK_URL=(not necessary)
ANON_THROTTLE_RATE=30/min
```

## Running

### Docker

1. `cp .env.example .env`
2. `docker compose up --build`
3. Open:
   - API: http://localhost:8000/api/docs/
   - Admin: http://localhost:8000/admin/

### Localhost (without Docker)

PostgreSQL needed (`dpp` / `dpp` / `dpp`).

1. `cp .env.example .env`
2. `python -m venv .venv && source .venv/bin/activate`
3. `pip install -r requirements.txt`
4. `python manage.py migrate`
5. `python manage.py runserver`
6. Open http://localhost:8000/api/docs/

## Use

1. `POST /api/organizations/` → copy `access`
2. Swagger **Authorize** → Bearer token
3. `POST /api/users/` (admin)
4. `POST /api/products/` → materials / certs / docs → status `ready`
5. `POST /api/products/{id}/publish/` (admin only)
6. `GET /api/passport/{public_id}/` + `POST .../scan/` (no auth)
7. `GET /api/analytics/`

Document upload: `form-data` → `file` and `file_type`.

## Test

```bash
pytest
```

CI runs on GitHub Actions (`.github/workflows/ci.yml`).

## Deployment

1. Push code to GitHub
2. On a VPS: clone repo, copy `.env`, run `docker compose up -d --build`
3. Open `http://SERVER_IP_ADDRESS:8000/api/docs/`

## Additional features (auto notification sender via Slack)

`SLACK_WEBHOOK_URL`, `ANON_THROTTLE_RATE=30/min` — Slack on 500 and anon throttle.
