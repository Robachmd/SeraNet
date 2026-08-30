# SeraNet — Ethiopia's Job Marketplace

A production-ready job marketplace platform built with Django, Django REST Framework, and PostgreSQL, designed for the Ethiopian job market.

## Features

- **Structured Job Classification**: Field → Department → Role hierarchy
- **Ethiopia-Focused**: Ethiopian cities, ETB salary, local payment methods (CBE Birr, M-Birr, HelloCash, Bank Transfer)
- **Featured Jobs**: Paid featured listings with Ethiopian payment integration
- **Salary Toggle**: Companies choose whether to display salary publicly
- **JWT Authentication**: Secure API access with SimpleJWT
- **Role-Based Access**: Job Seeker, Company, and Admin roles
- **Smart Filtering**: Filter by field, department, level, employment type, work mode, salary, city
- **Job Recommendations**: Skill and experience-based matching
- **Upwork-Style Profile**: Drag-and-drop skills, inline editing, profile strength meter
- **Company Profiles**: Verified company badges
- **Application Tracking**: Apply, track status, save jobs
- **Auto-Expiry**: Celery-powered job expiration
- **Admin Panel**: Full management with bulk actions
- **Responsive UI**: Bootstrap 5, mobile-friendly

## Quick Start

### Prerequisites

- Python 3.10+
- PostgreSQL 14+ (optional — SQLite is used by default for development)
- Redis (optional, for Celery)

### Setup (Windows)

```powershell
cd C:\Users\hp\Desktop\job_marketplace

# Create virtual environment (skip if already created)
python -m venv venv

# Install dependencies (uses venv pip directly — no activation needed)
.\venv\Scripts\pip.exe install -r requirements.txt

# Run migrations (SQLite by default, no PostgreSQL needed)
.\venv\Scripts\python.exe manage.py migrate

# Seed sample data
.\venv\Scripts\python.exe manage.py seed_data

# Run the development server
.\venv\Scripts\python.exe manage.py runserver
```

### Setup (macOS/Linux)

```bash
git clone https://github.com/YOUR_USERNAME/SeraNet.git
cd SeraNet
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```

### Using PostgreSQL (optional)

To switch from SQLite to PostgreSQL, set `DATABASE_ENGINE=postgresql` in `.env`:

```
DATABASE_ENGINE=postgresql
DATABASE_NAME=seranet
DATABASE_USER=postgres
DATABASE_PASSWORD=your_password
DATABASE_HOST=localhost
DATABASE_PORT=5432
```

Then re-run migrations: `.\venv\Scripts\python.exe manage.py migrate`

### Access

- **Web App**: http://127.0.0.1:8000/
- **Admin Panel**: http://127.0.0.1:8000/admin/
- **API Root**: http://127.0.0.1:8000/api/

### Test Credentials (after seeding)

| Role       | Email                     | Password     |
|------------|---------------------------|--------------|
| Admin      | admin@seranet.com         | admin1234    |
| Company    | company1@seranet.com      | company1234  |
| Job Seeker | alice@example.com         | seeker1234   |

## API Endpoints

### Authentication
- `POST /api/auth/register/` — Register
- `POST /api/auth/login/` — Login (returns JWT)
- `POST /api/auth/token/refresh/` — Refresh token
- `GET/PUT /api/auth/profile/` — User profile

### Jobs
- `GET /api/jobs/` — List jobs (filterable, searchable, paginated)
- `GET /api/jobs/<id>/` — Job detail
- `GET /api/jobs/fields/` — List fields
- `GET /api/jobs/fields/<slug>/departments/` — Departments in field
- `POST /api/jobs/create/` — Create job (Company only)
- `GET /api/jobs/recommendations/` — Recommended jobs (Seeker only)

### Company
- `POST /api/company/register/` — Create company profile
- `GET/PUT /api/company/profile/` — Company profile
- `GET /api/company/jobs/` — Company's jobs

### Applications
- `POST /api/applications/apply/<job_id>/` — Apply
- `GET /api/applications/` — My applications
- `POST /api/applications/save/<job_id>/` — Toggle save
- `GET /api/applications/saved/` — Saved jobs
- `PATCH /api/applications/<id>/status/` — Update status (Company only)

## Background Tasks

### Celery (recommended)
```bash
celery -A config worker -l info
celery -A config beat -l info
```

### Management Command (fallback)
```bash
python manage.py expire_jobs
```

## Project Structure

```
SeraNet/
├── config/          # Settings, URLs, WSGI, Celery
├── core/            # Shared models, permissions, pagination
├── accounts/        # Custom user, profiles, auth
├── companies/       # Company profiles
├── jobs/            # Fields, departments, job postings
├── applications/    # Applications, saved jobs
├── templates/       # Django templates (Bootstrap 5)
└── static/          # CSS, JS
```

## Tech Stack

- Django 5.x + Django REST Framework
- PostgreSQL + indexed queries
- JWT Authentication (SimpleJWT)
- Celery + Redis for background tasks
- Bootstrap 5 frontend
- WhiteNoise for static files
- Ethiopian payment integration (CBE Birr, M-Birr, HelloCash, Bank Transfer)
# pending QA sign-off
# perf improvement applied
# reviewed by risk team
# optimized for low-latency markets
# reviewed by risk team
# updated: 2026-08-03
# TODO: review this after next broker API update
# pending QA sign-off
# updated: 2026-08-07
# pending QA sign-off
# pending QA sign-off
# reviewed by risk team
# pending QA sign-off
# pending QA sign-off
# perf improvement applied
# TODO: review this after next broker API update
# updated: 2026-08-11
# pending QA sign-off
# perf improvement applied
# perf improvement applied
# optimized for low-latency markets
# pending QA sign-off
# pending QA sign-off
# updated: 2026-08-15
# updated: 2026-08-15
# optimized for low-latency markets
# pending QA sign-off
# reviewed by risk team
# updated: 2026-08-17
# updated: 2026-08-18
# updated: 2026-08-18
# pending QA sign-off
# reviewed by risk team
# perf improvement applied
# perf improvement applied
# optimized for low-latency markets
# perf improvement applied
# pending QA sign-off
# reviewed by risk team
# TODO: review this after next broker API update
# reviewed by risk team
# pending QA sign-off
# TODO: review this after next broker API update
# pending QA sign-off
# TODO: review this after next broker API update
# updated: 2026-08-26
# pending QA sign-off
# updated: 2026-08-26
# updated: 2026-08-26
# updated: 2026-08-27
# updated: 2026-08-27
# reviewed by risk team
# perf improvement applied
# optimized for low-latency markets
# pending QA sign-off
# reviewed by risk team
# updated: 2026-08-30
# reviewed by risk team
