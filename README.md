# 🌍 Remote Job Aggregator

A modern job aggregator focused on **recently funded startups** and **direct application** opportunities. Built with FastAPI + React.

![Dark Mode](screenshots/dark-mode.png)

## ✨ Features

- 🍊 **YC Startup Jobs** - Fetches from Hacker News "Who's Hiring"
- 📧 **Direct Contact** - Shows HR emails when available
- 🔗 **Company Links** - Research companies before applying
- 🌓 **Light/Dark Mode** - Clean, modern UI
- 🔍 **Smart Search** - Filter by role, source, keywords
- ⏰ **Auto Updates** - Fetches new jobs twice daily

## 📸 Screenshots

<details>
<summary>Light Mode</summary>

![Light Mode](screenshots/light-mode.png)

</details>

<details>
<summary>YC Startup Jobs Filter</summary>

![YC Jobs](screenshots/yc-jobs.png)

</details>

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         FRONTEND                                │
│                    React + Vite (Port 5173)                     │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────────────────┐   │
│  │   Header    │ │  Filters    │ │      Job Cards          │   │
│  │  (Stats)    │ │ (Role/Src)  │ │ (Title, Company, Apply) │   │
│  └─────────────┘ └─────────────┘ └─────────────────────────┘   │
└──────────────────────────┬──────────────────────────────────────┘
                           │ HTTP/REST
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                          BACKEND                                │
│                   FastAPI + SQLite (Port 8000)                  │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────────────────┐   │
│  │  REST API   │ │  Scheduler  │ │     Job Fetcher         │   │
│  │  /jobs      │ │ (8AM & 6PM) │ │  (Remotive, Jobicy, HN) │   │
│  └─────────────┘ └──────┬──────┘ └─────────────────────────┘   │
│                         │                                       │
│                    ┌────▼────┐                                  │
│                    │ SQLite  │                                  │
│                    │ jobs.db │                                  │
│                    └─────────┘                                  │
└─────────────────────────────────────────────────────────────────┘
                           ▲
                           │ Fetch Jobs
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                       JOB SOURCES                               │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────────────────┐   │
│  │  Remotive   │ │   Jobicy    │ │   Hacker News Jobs      │   │
│  │  (Remote)   │ │ (Global)    │ │  (YC Funded Startups)   │   │
│  └─────────────┘ └─────────────┘ └─────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Node.js 18+

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start the server
uvicorn main:app --reload
```

Backend runs at `http://localhost:8000`

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start dev server
npm run dev
```

Frontend runs at `http://localhost:5173`

## 📁 Project Structure

```
project-balcan/
├── backend/
│   ├── main.py              # FastAPI app & endpoints
│   ├── database.py          # SQLite connection
│   ├── models.py            # Job table schema
│   ├── schemas.py           # Request/response validation
│   ├── scheduler.py         # Auto-fetch scheduler (8AM/6PM)
│   └── services/
│       └── rss_fetcher.py   # Job source fetchers
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx          # Main component
│   │   ├── index.css        # Styling (light/dark)
│   │   ├── components/      # UI components
│   │   └── hooks/           # API hooks
│   └── index.html
│
└── screenshots/             # README images
```

## 🔌 API Reference

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/jobs` | GET | List jobs (supports filters) |
| `/jobs?keyword=python` | GET | Search by keyword |
| `/jobs?source=HackerNews` | GET | Filter by source |
| `/jobs/fetch` | POST | Manually trigger fetch |
| `/stats` | GET | Get job statistics |
| `/sources` | GET | List available sources |
| `/role-types` | GET | List job categories |

Interactive docs: `http://localhost:8000/docs`

## 📊 Job Sources

| Source | Type | Best For |
|--------|------|----------|
| **HackerNews** | YC Startups | Funded startup jobs, direct apply |
| **Remotive** | Remote Jobs | Quality remote positions |
| **Jobicy** | Global | International remote jobs with salary |

## 🛠️ Tech Stack

**Backend:**
- FastAPI (Python web framework)
- SQLAlchemy (ORM)
- SQLite (Database)
- APScheduler (Background jobs)

**Frontend:**
- React 18
- Vite (Build tool)
- CSS Variables (Theming)

## 📝 License

MIT
