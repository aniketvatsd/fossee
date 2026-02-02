# Chemical Equipment Parameter Visualizer

A **production-grade hybrid analytics application** for visualizing chemical equipment parameters — real-time data processing, interactive dashboards, and cross-platform support (Web + Desktop).

![Python](https://img.shields.io/badge/Python-3.9+-blue?logo=python)
![Django](https://img.shields.io/badge/Django-4.2-green?logo=django)
![React](https://img.shields.io/badge/React-18-blue?logo=react)
![PyQt5](https://img.shields.io/badge/PyQt5-5.15-purple)

---

## 🚀 How to run (quick)

1. **Backend** (from project root):
   ```bash
   cd backend && python -m venv venv && venv\Scripts\activate
   pip install -r requirements.txt && python manage.py migrate && python manage.py createsuperuser
   python manage.py runserver
   ```
   → Backend: **http://localhost:8000**

2. **Web** (new terminal):
   ```bash
   cd web-frontend && npm install && npm run dev
   ```
   → Open **http://localhost:5173** and log in with the superuser you created.

3. **Sample data:** Use `sample_equipment_data.csv` in the project root to upload from the dashboard.

**Run backend tests:** From `backend/`, with venv activated: `python manage.py test equipment`

---

## Why this stands out

- **Single backend, two clients** — Same Django REST API powers both the web dashboard and the desktop app; no mock APIs or placeholders.
- **Lab-themed design** — Teal & amber palette, Plus Jakarta Sans typography, glassmorphism, dark/light theme with smooth transitions.
- **Premium UX** — Skeleton loaders, staggered animations, toast notifications, export to CSV & PDF, theme toggle, responsive layout.
- **Production-ready** — Token auth, API caching, health endpoint, graceful errors, validated CSV uploads, last-5-datasets retention.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     Chemical Equipment Visualizer                │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────────┐              ┌──────────────────┐         │
│  │   Web Frontend   │              │  Desktop App     │         │
│  │   (React 18)     │              │  (PyQt5)         │         │
│  │   • Chart.js     │              │  • Matplotlib    │         │
│  │   • Tailwind CSS │              │  • Dark Theme    │         │
│  │   • Framer Motion│              │  • Threaded API  │         │
│  └────────┬─────────┘              └────────┬─────────┘         │
│           │                                  │                   │
│           │       REST API (JSON)            │                   │
│           └────────────┬─────────────────────┘                   │
│                        ▼                                         │
│           ┌────────────────────────┐                            │
│           │    Django Backend      │                            │
│           │    • REST Framework    │                            │
│           │    • Token Auth        │                            │
│           │    • Pandas Analytics  │                            │
│           │    • PDF Generation    │                            │
│           └────────────┬───────────┘                            │
│                        ▼                                         │
│           ┌────────────────────────┐                            │
│           │      SQLite DB         │                            │
│           └────────────────────────┘                            │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

---

## ✨ Features

### Backend
- ✅ Health check endpoint (`GET /api/health/`)
- ✅ Token-based authentication
- ✅ CSV upload with column validation
- ✅ Pandas-powered analytics
- ✅ Auto-cleanup (keeps last 5 datasets)
- ✅ PDF report generation with ReportLab
- ✅ API response caching

### Web Dashboard
- ✅ **Guest access** — One-click "Continue as Guest", no signup
- ✅ **Google Sign-In** — Optional (set `VITE_GOOGLE_CLIENT_ID` + `GOOGLE_CLIENT_ID`)
- ✅ Animated login page with glassmorphism
- ✅ Dark / light theme toggle (persisted)
- ✅ Skeleton loaders while data loads
- ✅ Real-time KPI cards (teal, cyan, green, amber)
- ✅ Interactive Chart.js (bar, doughnut, line)
- ✅ Drag & drop CSV upload with progress
- ✅ Export current dataset as CSV
- ✅ Dataset history panel
- ✅ Framer Motion animations
- ✅ Toast notifications
- ✅ Responsive design

### Desktop Application
- ✅ **Guest login** — One-click "Continue as Guest"
- ✅ **Configurable API URL** — Connect to deployed backend (env `EQUIPMENT_API_URL` or in-app field)
- ✅ Native PyQt5 interface
- ✅ Matplotlib embedded charts
- ✅ Threaded API calls (no UI freeze)
- ✅ Export charts as PNG
- ✅ Download PDF reports
- ✅ Dark theme styling

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|------------|
| **Backend** | Django 4.2, Django REST Framework, Pandas, ReportLab |
| **Web Frontend** | React 18, Vite, Chart.js, Framer Motion, Tailwind CSS |
| **Desktop** | PyQt5, Matplotlib, Requests |
| **Database** | SQLite |
| **Auth** | Token Authentication |

---

## 📁 Project Structure

```
fossee-project/
├── backend/                    # Django REST API
│   ├── backend/               # Django project settings
│   │   ├── settings.py
│   │   └── urls.py
│   ├── equipment/             # Main app
│   │   ├── models.py          # Dataset model
│   │   ├── views.py           # API endpoints
│   │   ├── serializers.py     # DRF serializers
│   │   ├── utils.py           # CSV processing
│   │   └── pdf_generator.py   # Report generation
│   ├── manage.py
│   └── requirements.txt
│
├── web-frontend/              # React Dashboard
│   ├── src/
│   │   ├── components/        # UI components
│   │   ├── pages/             # Login & Dashboard
│   │   ├── context/           # Auth context
│   │   └── services/          # API client
│   ├── package.json
│   └── vite.config.js
│
├── desktop-frontend/          # PyQt5 Application
│   ├── main.py               # Entry point
│   ├── api/                  # REST client
│   ├── ui/                   # Windows & widgets
│   ├── utils/                # Worker threads
│   └── requirements.txt
│
├── sample_equipment_data.csv  # Test data
└── README.md
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Node.js 18+
- pip & npm

### 1. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Create admin user
python manage.py createsuperuser

# Start server
python manage.py runserver
```

Backend runs at: `http://localhost:8000`

### 2. Web Frontend Setup

```bash
cd web-frontend

# Optional: set API URL (default: http://localhost:8000/api)
# cp .env.example .env.local

npm install
npm run dev
```

Web app runs at: `http://localhost:5173`

### 3. Desktop App Setup

```bash
cd desktop-frontend

# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run application
python main.py
```

---

## 📡 API Endpoints

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| `GET` | `/api/health/` | Health check | No |
| `POST` | `/api/auth/login/` | Login (username/password) | No |
| `POST` | `/api/auth/guest/` | Create guest user, get token | No |
| `POST` | `/api/auth/google/` | Login with Google credential | No |
| `POST` | `/api/upload/` | Upload CSV dataset | Yes |
| `GET` | `/api/summary/?dataset_id=` | Get analytics | Yes |
| `GET` | `/api/history/` | List recent datasets | Yes |
| `GET` | `/api/report/?dataset_id=` | Download PDF | Yes |

### Authentication

All protected endpoints require the header:
```
Authorization: Token <your-token>
```

### CSV Format

Required columns:
- `Equipment Name` - Name of the equipment
- `Type` - Equipment type (e.g., Pump, Valve)
- `Flowrate` - Flow rate in m³/h
- `Pressure` - Pressure in bar
- `Temperature` - Temperature in °C

---

## 📸 Screenshots

Add your own screenshots here (e.g. after running the app):

| Login (dark) | Dashboard |
|--------------|-----------|
| *Screenshot: `docs/screenshot-login.png`* | *Screenshot: `docs/screenshot-dashboard.png`* |

- **Web:** Login page (glassmorphism, theme toggle), Dashboard (KPI cards, charts, history panel).
- **Desktop:** Login window, Dashboard with Matplotlib charts.

---

## 🎥 Demo Video

Record a short screen recording (e.g. 1–2 min): login → upload `sample_equipment_data.csv` → view charts → export CSV/PDF.  
Upload to YouTube/Loom and add the link here.

---

## 📝 License

This project was created for the **FOSSEE Internship Screening**.

---

## 👤 Author

**Aniket**

---

## 🙏 Acknowledgments

- [FOSSEE](https://fossee.in/) - For the internship opportunity
- Django & React communities
- Chart.js & Matplotlib for visualization libraries
