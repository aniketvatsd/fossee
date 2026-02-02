# Django Backend - Chemical Equipment Parameter Visualizer

Single Django REST backend consumed by both the **Web Dashboard** (React) and **Desktop App** (PyQt5).

## Tech Stack

- Python 3.x
- Django 4.2
- Django REST Framework (Token Authentication)
- Pandas (CSV processing & analytics)
- SQLite
- ReportLab (PDF reports)
- django-cors-headers (for web frontend)

## Setup

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate

pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Server runs at **http://localhost:8000**

## API Endpoints

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/api/auth/login/` | Get auth token | No |
| POST | `/api/upload/` | Upload CSV dataset | Token |
| GET | `/api/summary/?dataset_id=<uuid>` | Get dataset analytics (latest if no id) | Token |
| GET | `/api/history/` | Get last 5 datasets | Token |
| GET | `/api/report/?dataset_id=<uuid>` | Download PDF report | Token |

## Authentication

- **Login:** `POST /api/auth/login/` with `{"username": "...", "password": "..."}`  
- Response: `{"token": "...", "user": {"id", "username", "email"}}`  
- Use header: `Authorization: Token <your-token>` for protected endpoints.

## CSV Upload Rules

- **Accepted:** CSV files only  
- **Required columns:** `Equipment Name`, `Type`, `Flowrate`, `Pressure`, `Temperature`  
- Numeric fields (Flowrate, Pressure, Temperature) are converted safely; invalid values become 0.  
- Only the **last 5** uploaded datasets are kept; older ones are deleted automatically.

## Caching

- Summary responses are cached for 5 minutes per dataset to reduce DB load.

## Default Credentials

Create a superuser during setup to log in from web or desktop:

```bash
python manage.py createsuperuser
```
