# DPP API — to‘liq tushuntirish (presentation)

Bu fayl presentation va o‘zing o‘qib o‘rganish uchun.  
Maqsad: high-leveldan low-levelgacha — nima nima uchun, qanday run, test, Docker, CI/CD.

---

## 0. Loyiha nima?

Notarify technical task: **Digital Product Passport (DPP)** backend.

Qisqa biznes:
1. Kompaniya (Organization) ochiladi
2. Admin user chiqadi, keyin Editor yaratadi
3. Product yig‘iladi (material, sustainability, sertifikat, fayl)
4. Admin publish qiladi → `public_id`
5. Odamlar public passportni ochadi (auth yo‘q)
6. Har ochilishda Scan yoziladi
7. Org analytics ko‘radi

Texnologiya: Django + DRF + JWT + PostgreSQL + Docker + Swagger.

---

## 1. High-level arxitektura

```text
Client (Swagger / Admin / keyin Frontend)
        │
        ▼
   Django web (port 8000)
        │
        ├── accounts app  → org, user, login, roles
        ├── products app  → product, passport, scan, analytics
        └── PostgreSQL
```

**Multi-tenant qoida:** har user bitta `organization`ga tegishli.  
Barcha private ma’lumot `organization` bo‘yicha filterlanadi.

**Rollar:**
- `admin` — users, products, **publish**, analytics
- `editor` — products tayyorlash, analytics; **publish YO‘Q** (403)

---

## 2. Papkalar va fayllar (nima vazifa)

```text
apps/
  accounts/          # autentifikatsiya va tenant
  products/          # DPP domain
config/              # Django project sozlamalari
tests/               # pytest
docs/                # task, ERD, flow, screenshotlar
.github/workflows/   # CI
Dockerfile
docker-compose.yml
manage.py
requirements.txt
.env.example
.gitignore
.dockerignore
README.md
TAHLIL.md
```

### 2.1 `manage.py`
Django CLI kirish nuqtasi.  
`migrate`, `runserver`, `createsuperuser`, `pytest` Django settings bilan ishlashi shundan.

### 2.2 `config/`
| Fayl | Vazifa |
|---|---|
| `settings.py` | DB, apps, JWT, CORS, throttle, Jazzmin, Spectacular |
| `urls.py` | `/` → docs, `/admin/`, `/api/...` |
| `wsgi.py` / `asgi.py` | server entry (gunicorn/runserver) |
| `slack.py` | Extra: Slack webhook yuborish |
| `middleware.py` | Extra: 500 bo‘lsa Slack |
| `throttling.py` | Extra: anon 30/min + Slack |

### 2.3 `apps/accounts/`
| Fayl | Vazifa |
|---|---|
| `models.py` | `Organization`, custom `User` (email + role + org) |
| `serializers.py` | org create, user CRUD body |
| `views.py` | org create, login, me, users |
| `permissions.py` | `IsAdmin`, `IsAdminOrEditor` |
| `urls.py` | `/api/organizations/`, `/api/auth/...`, `/api/users/` |
| `admin.py` | admin panelda ko‘rinish |

**Nima uchun custom User?**  
Task: email login, role, har user orgga bog‘langan. Default Django User buni to‘g‘ridan bermaydi.

### 2.4 `apps/products/`
| Fayl | Vazifa |
|---|---|
| `models.py` | Product, Material, Certification, ProductDocument, ScanEvent |
| `serializers.py` | API JSON/form shape |
| `views.py` | CRUD, publish, passport, scan, analytics |
| `urls.py` | product/passport/analytics route’lar |
| `admin.py` | admin ro‘yxatlar |

**Status:** `draft` → `ready` → `published` (yoki `archived`).  
**Publish:** `public_id` beriladi. Public URL shu id bilan.

### 2.5 `tests/test_api.py`
Biznes qoidalarini avtomatik tekshiradi (pastda alohida).

### 2.6 `docs/`
- task PDF
- ERD PDF
- High Level Design (flow)
- `imgs/` — swagger/admin screenshotlar (README uchun)

### 2.7 `.env` / `.env.example`
Secret va DB sozlamalari.  
`.env` gitga **kirmaydi**. `.env.example` — shablon.

### 2.8 `.gitignore`
Gitga kerakmas narsalar: `.venv`, `.env`, `__pycache__`, `media`, ...

### 2.9 `.dockerignore`
Docker image ichiga kerakmas narsalar (venv, .git, pdf/png, ...).  
Build tezroq/kichikroq bo‘ladi.

---

## 3. Database (0 dan)

### Docker bilan (oson)
`docker compose up --build` qilsang:
1. `db` service Postgres image oladi
2. Env bo‘yicha DB yaratadi: nom/user/password = `dpp`
3. `web` ishga tushadi, `migrate` ishlaydi → jadvallar yaratiladi

Qo‘lda Postgres ochishing shart emas.

### Local Postgres (Docker yo‘q bo‘lsa)
1. Postgres o‘rnatilgan bo‘lsin
2. DB va user yarat:
   - database: `dpp`
   - user: `dpp`
   - password: `dpp`
3. `.env` da `POSTGRES_HOST=localhost`
4. `python manage.py migrate`

### Migration nima?
Model o‘zgarsa:
```bash
python manage.py makemigrations
python manage.py migrate
```
`makemigrations` — SQL reja fayl yozadi (`migrations/`).  
`migrate` — DB ga qo‘llaydi.

---

## 4. Docker qanday ishlaydi

### `Dockerfile` (web image retsepti)
1. Python 3.12 image
2. `libpq-dev` (Postgres client lib)
3. `pip install -r requirements.txt`
4. Kodni copy
5. Default CMD: gunicorn (compose da runserver bilan override)

### `docker-compose.yml`
Ikki service:

**db**
- image: `postgres:16-alpine`
- volume: data saqlanadi (`postgres_data`)
- healthcheck: Postgres tayyormi?

**web**
- `build: .` → Dockerfile
- `env_file: .env`
- `POSTGRES_HOST=db` (compose ichida hostname)
- port `8000:8000`
- command: `migrate` keyin `runserver 0.0.0.0:8000`
- `depends_on: db` (healthy bo‘lguncha kutadi)

### Ishga tushirish
```bash
cp .env.example .env
docker compose up --build
```

To‘xtatish: `Ctrl+C` yoki:
```bash
docker compose down
```

Data saqlansin desang: `down` volume’ni o‘chirmaydi (agar `-v` bermasang).

---

## 5. API flow (bosqichma-bosqich)

Swagger: http://localhost:8000/api/docs/

### 1) Organization (auth yo‘q)
`POST /api/organizations/`  
Body: `organization_name`, `email`, `password`  
Javob: org + user + **access** + refresh

### 2) Authorize
Swagger → Authorize → `Bearer <access>`

### 3) Users (admin)
`POST /api/users/` → editor yaratish

### 4) Product
`POST /api/products/` → draft  
Keyin materials / certifications / documents  
Sustainability: `recycled_content`, `recyclability`, `energy_info`  
Status → `ready`

### 5) Publish (faqat admin)
`POST /api/products/{id}/publish/`  
Editor chaqirsa → 403

### 6) Public
`GET /api/passport/{public_id}/`  
`POST /api/passport/{public_id}/scan/`

### 7) Analytics
`GET /api/analytics/`

Admin UI: http://localhost:8000/admin/  
(superuser kerak bo‘lsa: `python manage.py createsuperuser`)

---

## 6. Muhim kod logikasi (low-level)

### Org isolation
View’larda:
```python
Product.objects.filter(organization=request.user.organization)
```
Boshqa org product id bersa → 404.

### Publish permission
`ProductPublishView` → `IsAdmin`  
Editor token bilan → 403.

### Passport
Faqat `status=published` va to‘g‘ri `public_id`.

### Soft delete
DELETE product → `status=archived` (qator o‘chmaydi).

### Documents upload
`MultiPartParser` + form fields: `file`, `file_type`.

### JWT
Login / org-create → access token.  
Keyingi so‘rovlar: `Authorization: Bearer ...`

---

## 7. Testlar — nima uchun va qanday o‘qiladi

Fayl: `tests/test_api.py`  
Ishga tushirish: `pytest`

### Nima uchun test yoziladi?
Evaluator (odam yoki AI) kodni ochib “ishlaydimi?” deb so‘ramasligi uchun.  
Muhim qoidalar avtomatik tekshiriladi.  
Sen kodni o‘zgartirsang ham `pytest` yashil qolsa — asosiy qoidalar buzilmagan.

### Pytest qanday ishlaydi (sodda)?
1. `pytest` Django’ni yuklaydi (`pytest.ini` → `DJANGO_SETTINGS_MODULE`)
2. Har test oldidan toza DB holati (`@pytest.mark.django_db`)
3. `APIClient` — haqiqiy HTTP o‘rniga test client
4. `assert` — kutgan natija

### Helperlar
- `make_org_admin()` — org + admin user
- `make_editor()` — editor
- `auth(api, email)` — login qilib Bearer qo‘yadi

### 6 ta test nimani tekshiradi?

1. **`test_login`**  
   Login 200, `access`/`refresh` bor.

2. **`test_editor_publish_returns_403`**  
   Editor publish → 403, status o‘zgarmagan.

3. **`test_admin_publish_works`**  
   Admin publish → 200, `public_id` va `published_at` to‘ladi.

4. **`test_org_isolation`**  
   OrgA user OrgB productni ola olmaydi (404).

5. **`test_public_passport_only_published`**  
   Draft passport 404, published 200.

6. **`test_scan_creates_event`**  
   Scan POST → `ScanEvent` yaratiladi.

### Agar “shu testni o‘zgartir” desalar
Masalan publish endi `ready` bo‘lmasa ham ruxsat:
1. View logikasini o‘zgartirasan
2. Testdagi setup/assert ni yangi qoidaga moslab yozasan
3. `pytest` yashil bo‘lishi kerak

Test o‘qish tartibi: **setup → request → assert**.

---

## 8. Requirements / paketlarni nima uchun

- `Django` — framework
- `djangorestframework` — API
- `djangorestframework-simplejwt` — JWT
- `psycopg` — Postgres
- `django-cors-headers` — frontend domain
- `drf-spectacular` — Swagger
- `django-jazzmin` — chiroyliroq admin
- `pytest` + `pytest-django` — test
- `gunicorn` — production server (Dockerfile CMD)
- `python-dotenv` — `.env` o‘qish
- `Pillow` — image/file bilan bog‘liq

---

## 9. GitHub CI/CD (0 dan, presentation uchun)

### Farq
- **CI** = Continuous Integration → push bo‘lganda test avtomatik
- **CD** = Continuous Deployment → serverga chiqarish

Bu loyihada:
- CI: GitHub Actions (`.github/workflows/ci.yml`)
- CD: oddiy VPS + Docker (qo‘lda yoki keyin avtomatlashtirish)

### CI nima qiladi?
`ci.yml`:
1. Push/PR bo‘lsa ishga tushadi
2. Postgres service ochadi
3. Python 3.12 + `pip install`
4. `pytest`

GitHub → repo → **Actions** tabida yashil/qizil ko‘rinadi.

### 0 dan CI yoqish
1. Kod GitHub’da bo‘lsin (`main` branch)
2. `.github/workflows/ci.yml` repo ichida bo‘lsin (allaqachon bor)
3. Push qil:
```bash
git add .
git commit -m "Add CI"
git push -u origin main
```
4. GitHub → Actions → workflow ishlashini ko‘r

### 0 dan oddiy deploy (VPS)
Masalan DigitalOcean / any Linux VPS:

1. Serverda Docker o‘rnat
2. Repo clone:
```bash
git clone https://github.com/AzizbekGulomov2002/product-passport-api.git
cd product-passport-api
cp .env.example .env
```
3. `.env` da `SECRET_KEY`, `ALLOWED_HOSTS=YOUR_IP,localhost` ni to‘g‘rila
4. Ishga tushir:
```bash
docker compose up -d --build
```
5. Brauzer: `http://SERVER_IP:8000/api/docs/`

Yangilash:
```bash
git pull
docker compose up -d --build
```

### Presentationda qanday aytasan
1. Localda Docker bilan ishladi
2. GitHub’ga push
3. Actions CI test yugurdirdi
4. Serverda `docker compose` bilan bir xil stack chiqadi
5. Frontend keyin shu API’ga ulanadi

---

## 10. Extra (taskdan tashqari)

- `SLACK_WEBHOOK_URL` — 500 va anon throttle (30/min) da xabar
- Task talabi emas; README’da Extra deb yozilgan

---

## 11. Tez checklist (demo oldidan)

```bash
docker compose up --build
```
- http://localhost:8000/api/docs/
- org create → Authorize → product → publish → passport → scan → analytics
- `pytest` yashil
- GitHub Actions yashil (pushdan keyin)

---

## 12. Bir jumla

Org ochiladi → JWT → product tayyorlanadi → admin publish qiladi → public passport/scan → analytics; himoya backendda (org filter + role).
