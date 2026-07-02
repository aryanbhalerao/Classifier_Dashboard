# Component Classifier Dashboard

## 1. Overview

Built a full-stack dashboard that classifies manufacturing readings (nuts & fasteners) by **type** and **fault result**, then presents them in a results table and live data visualizations. Using a Django REST API for classification and a React single-page app for the UI.

## 2. Tech Stack

| Layer               | Technology                                       |
| ------------------- | ------------------------------------------------ |
| Backend / API       | Django + Django REST Framework                   |
| Data classification | pandas + numpy                                    |
| Data visualization  | Seaborn / matplotlib (server-rendered PNGs)      |
| Frontend            | React.js (Vite)                                  |

**Classification rules** — each reading (`TimeStamp`, `Component`, `Fault`) is mapped to:
- **Result:** `Fault < 7` → `PASS`, `7–30` → `INSPECT`, `> 30` → `FAIL`
- **Type:** `HexNut/CapNut/WingNut/AcornNut` → `Nuts`, `HexBolt/MachineScrew/FlatScrew/WoodScrew` → `Fasteners`, else `Unknown`

## 3. Structure

```
Classifier_Dashboard/
├── backend/                      # Django REST API
│   ├── classifier_backend/       # project settings & URLs
│   ├── api/
│   │   ├── classifier.py         # pandas/numpy classification + metrics
│   │   ├── charts.py             # Seaborn chart rendering (PNG)
│   │   ├── data_store.py         # load/save active dataset
│   │   ├── views.py              # API endpoints
│   │   ├── urls.py
│   │   └── data/Readings.json    # active dataset (replaceable via upload)
│   ├── manage.py
│   └── requirements.txt
└── frontend/                     # React (Vite) single-page app
    ├── src/
    │   ├── components/           # ResultsTable, Dashboard
    │   ├── App.jsx
    │   ├── api.js
    │   └── styles.css
    ├── index.html
    └── package.json
```

## 4. Architecture

The React SPA fetches classified readings and metrics as JSON, and pulls each chart as a server-rendered PNG. Django reads the JSON dataset, classifies it with pandas/numpy on every request, and renders visualizations with Seaborn — no database required.

```mermaid
flowchart LR
    User([User]) --> React[React SPA<br/>Vite]
    React -->|GET /api/dashboard/| API[Django REST API]
    React -->|GET /api/charts/*.png| API
    React -->|POST /api/upload/| API
    API --> Classifier[classifier.py<br/>pandas + numpy]
    API --> Charts[charts.py<br/>Seaborn]
    Classifier --> Data[(Readings.json)]
    Charts --> Data
```

**API endpoints**

| Method | Endpoint                 | Description                                       |
| ------ | ------------------------ | ------------------------------------------------- |
| GET    | `/api/dashboard/`        | Classified readings + summary metrics (JSON)      |
| GET    | `/api/charts/<name>.png` | Seaborn PNG: `result-distribution`, `faults-by-type`, `fault-trend` |
| POST   | `/api/upload/`           | Replace dataset with an uploaded readings JSON    |

## 5. How to Run

**Backend** (Django, in a virtual environment):

```bash
cd backend
python -m venv venv

# Activate the venv:
# Windows (PowerShell):  venv\Scripts\Activate.ps1
# Windows (Git Bash):    source venv/Scripts/activate
# macOS / Linux:         source venv/bin/activate

pip install -r requirements.txt
python manage.py runserver        # http://127.0.0.1:8000
```

**Frontend** (React, separate terminal):

```bash
cd frontend
npm install
npm run dev                       # http://127.0.0.1:5173
```

Open **http://127.0.0.1:5173**. Vite proxies `/api` calls to Django, and the **Browse…** button uploads a different `Readings.json`.

## 6. UI

**Results tab**

![Results tab](docs/screenshots/results.png)

**Dashboard tab**

![Dashboard tab](docs/screenshots/dashboard.png)
