# Event Management System (Django + MySQL)

Web-based Event Management System built using:

- Python (Django)
- MySQL (strict)
- Django Templates (HTML)
- Bootstrap 5 (styling)

## Features

- Custom user model with roles: **Admin**, **Organizer**, **Participant**
- Admin dashboard: all events, total registrations, revenue summary
- Organizer dashboard: own events, participant counts, per-event revenue, attendance updates
- Participant dashboard: search/filter active events, register/cancel, view registrations
- Registration rules:
  - No duplicate registration per event (unique constraint)
  - Capacity enforcement (prevents overbooking)
  - Transactional registration with row lock on the event
- Revenue calculation for paid events (`Paid registrations × ticket price`)

## Project Structure

High-level layout:

```
.
├── event_management/            # Django project (settings/urls/asgi/wsgi)
├── accounts/                    # Custom user model + auth + dashboards
├── events/                      # Event CRUD (organizer/admin)
├── registrations/               # Register/cancel + payment/attendance updates
├── templates/                   # Django templates (Bootstrap)
├── static/                      # Static assets (CSS, etc.)
├── docker-compose.yml           # Local Docker stack (web + mysql)
├── Dockerfile                   # Docker image for web
├── docker/entrypoint.sh         # Docker entrypoint (migrate/optional collectstatic)
├── manage.py                    # Django CLI entrypoint
├── requirements.txt             # Runtime deps (cross-platform)
├── requirements-prod.txt        # Linux-only prod deps (e.g., gunicorn)
├── requirements-dev.txt         # Dev deps (ruff/pytest/pre-commit)
├── DEMO.md                      # Invigilator/demo walkthrough
└── .env.example                 # Example env vars
```

Key code paths:

- Project settings selector: `event_management/settings.py` (`DJANGO_ENV=dev|prod|test`)
  - Base settings: `event_management/settings_base.py`
  - Dev: `event_management/settings_dev.py`
  - Prod: `event_management/settings_prod.py`
  - Test: `event_management/settings_test.py` (SQLite in-memory)
- Main routing: `event_management/urls.py`
- Roles/permissions helpers: `accounts/utils.py`
- Demo seed command: `accounts/management/commands/seed_demo.py`

Templates:

- Base layout + navbar: `templates/base.html`
- Dashboards: `templates/accounts/dashboard_admin.html`, `templates/accounts/dashboard_organizer.html`,
  `templates/accounts/dashboard_participant.html`
- Event pages: `templates/events/*`
- Auth pages: `templates/registration/login.html`, `templates/accounts/register.html`

## Prerequisites

- Python 3.10+ recommended
- MySQL Server 8+ recommended

## Quick Start

### Docker (recommended for “works everywhere”)

```bash
docker compose up --build
docker compose exec web python manage.py seed_demo
```

Open:

- `http://127.0.0.1:8000/` (redirects to dashboard)
- `http://127.0.0.1:8000/admin/` (Django admin)

### Local (Linux/macOS/Windows)

1) Create a venv + install deps

2) Configure MySQL + env vars

3) Run migrations + start server

Detailed steps below.

## Setup (Local)

### 1) Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

Windows (PowerShell):

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2) Install dependencies

```bash
pip install -r requirements.txt
```

Production-only dependency (Linux/docker only; Windows can skip):

```bash
pip install -r requirements-prod.txt
```

Optional (recommended) dev tooling:

```bash
pip install -r requirements-dev.txt
pre-commit install
```

### 3) Create MySQL database + user

Login to MySQL and run:

```sql
CREATE DATABASE event_management CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'event_user'@'localhost' IDENTIFIED BY 'event_pass';
GRANT ALL PRIVILEGES ON event_management.* TO 'event_user'@'localhost';
FLUSH PRIVILEGES;
```

### 4) Configure environment variables

Set these environment variables (example for bash), or copy `.env.example` to `.env`:

```bash
export DJANGO_ENV=dev
export DJANGO_DEBUG=1
export DJANGO_SECRET_KEY="change-this-secret"
export DJANGO_ALLOWED_HOSTS="127.0.0.1,localhost"
export DJANGO_LOG_LEVEL="INFO"

export MYSQL_DATABASE=event_management
export MYSQL_USER=event_user
export MYSQL_PASSWORD=event_pass
export MYSQL_HOST=127.0.0.1
export MYSQL_PORT=3306
```

Windows (PowerShell) example:

```powershell
$env:DJANGO_ENV="dev"
$env:DJANGO_DEBUG="1"
$env:DJANGO_SECRET_KEY="change-this-secret"
$env:DJANGO_ALLOWED_HOSTS="127.0.0.1,localhost"
$env:DJANGO_LOG_LEVEL="INFO"

$env:MYSQL_DATABASE="event_management"
$env:MYSQL_USER="event_user"
$env:MYSQL_PASSWORD="event_pass"
$env:MYSQL_HOST="127.0.0.1"
$env:MYSQL_PORT="3306"
```

### Environment Variables (Reference)

- `DJANGO_ENV`: `dev` (default), `prod`, `test`
- `DJANGO_DEBUG`: `1` or `0`
- `DJANGO_SECRET_KEY`: required in real deployments
- `DJANGO_ALLOWED_HOSTS`: comma-separated (e.g. `127.0.0.1,localhost`)
- `DJANGO_LOG_LEVEL`: `DEBUG|INFO|WARNING|ERROR`
- `DJANGO_CSRF_TRUSTED_ORIGINS`: comma-separated full origins (optional; used behind HTTPS/proxies)
- MySQL:
  - `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_HOST`, `MYSQL_PORT`

If you run into `Access denied for user 'root'@'localhost'`, that usually means your MySQL root account uses socket-based auth and cannot be used by Django. Create a dedicated DB user (as shown above) and set `MYSQL_USER`/`MYSQL_PASSWORD`.

### 5) Run migrations

```bash
python manage.py migrate
```

### 6) Create an admin user

```bash
python manage.py createsuperuser
```

Note: superusers automatically behave as **Admin** in dashboards.

### 7) Run the server

```bash
python manage.py runserver
```

Open:

- `http://127.0.0.1:8000/` (redirects to dashboard)
- `http://127.0.0.1:8000/admin/` (Django admin)

## Usage

Routes:

- Register Organizer/Participant: `http://127.0.0.1:8000/accounts/register/`
- Login: `http://127.0.0.1:8000/accounts/login/`
- Dashboard: `http://127.0.0.1:8000/accounts/dashboard/`

Role flows:

- **Admin**
  - Sees all events + global totals
  - Can create/edit/delete any event
  - Can view participants and update payment/attendance
- **Organizer**
  - Can create/manage their own events
  - Can view participants for their events and update payment/attendance
- **Participant**
  - Sees active future events
  - Can register/cancel registrations
  - Shows “Registered” / “Full” states

## Demo Dataset

Seed ready-to-present demo data (users/events/registrations):

Local:

```bash
python manage.py seed_demo
```

Docker:

```bash
docker compose exec web python manage.py seed_demo
```

Reset and re-seed:

```bash
python manage.py seed_demo --reset
python manage.py seed_demo
```

Walkthrough script: `DEMO.md`.

## Notes

- Local app runtime uses MySQL by default (`event_management/settings_base.py`).
- Tests use SQLite in-memory via `event_management/settings_test.py`.
- CSRF protection is enabled by default.
- Access control is role-based; organizers can only manage their own events.

## Linting / Tests

```bash
ruff check .
ruff format .
pytest
```

## Docker (Local)

```bash
docker compose up --build
```

Open `http://127.0.0.1:8000/`.

Common Docker commands:

```bash
docker compose exec web python manage.py migrate
docker compose exec web python manage.py createsuperuser
docker compose exec web python manage.py seed_demo --reset
```

## Production Notes (optional)

- Set `DJANGO_ENV=prod`, `DJANGO_DEBUG=0`
- Consider enabling:
  - `DJANGO_CSRF_TRUSTED_ORIGINS`
  - `DJANGO_SECURE_SSL_REDIRECT=1` (if behind HTTPS)
  - secure cookies/HSTS (see `event_management/settings_prod.py`)
- When using the included Docker image, you can set `DJANGO_COLLECTSTATIC=1` to run `collectstatic` on startup.
