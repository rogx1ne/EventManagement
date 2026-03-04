# Demo Walkthrough (Invigilator)

This project includes a demo dataset generator so you can show a complete flow quickly.

## 1) Start the app

### Option A: Docker (recommended)

```bash
docker compose up --build
```

### Option B: Local

```bash
source .venv/bin/activate
export DJANGO_ENV=dev
python manage.py migrate
python manage.py runserver
```

Windows (PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
$env:DJANGO_ENV="dev"
py manage.py migrate
py manage.py runserver
```

App: `http://127.0.0.1:8000/`

## 2) Seed demo data

In another terminal:

```bash
docker compose exec web python manage.py seed_demo
```

If you're running locally (non-docker):

```bash
python manage.py seed_demo
```

If you want to reset and re-seed:

```bash
docker compose exec web python manage.py seed_demo --reset
docker compose exec web python manage.py seed_demo
```

Local reset:

```bash
python manage.py seed_demo --reset
python manage.py seed_demo
```

## 3) Demo accounts (password: `demo12345`)

- Admin: `demo_admin`
- Organizer: `demo_organizer`
- Participant: `demo_participant`
- Participant 2: `demo_participant2`

Login: `http://127.0.0.1:8000/accounts/login/`

## 4) Suggested demo flow (5–7 minutes)

1. **Admin**
   - Login as `demo_admin`
   - Show Admin dashboard totals + event list + search/pagination
   - Open an event → Participants page → update payment/attendance

2. **Organizer**
   - Logout, login as `demo_organizer`
   - Show organizer’s events + revenue
   - Create a new event (free or paid) and save
   - Open Participants list for an event

3. **Participant**
   - Logout, login as `demo_participant`
   - Use Search & Filter to find an event
   - Register for an event (shows “Registered” badge)
   - Cancel registration (confirm dialog)
