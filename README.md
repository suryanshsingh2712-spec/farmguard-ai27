# FarmGuard AI

AI-powered crop and livestock disease scanning — upload a photo, get a
diagnosis, severity level, and treatment recommendation. Installable as a
PWA (works offline for the shell UI).

## Project structure

```
.
├── .python-version
├── requirements.txt
├── render.yaml
├── app/
│   ├── __init__.py
│   ├── main.py            # FastAPI app + routes
│   ├── database.py        # SQLAlchemy engine/session (Postgres or SQLite)
│   ├── models.py          # ScanReport table
│   ├── detector.py        # Pluggable disease-detection engine (mock by default)
│   ├── video_report.py    # Text/video summary report generator
│   └── static/            # PWA frontend (index.html, manifest, service worker, icons)
└── generated_videos/      # Local file storage for uploaded images/reports
```

## Run locally

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Visit http://127.0.0.1:8000

No environment variables are required locally — it falls back to a local
SQLite database (`farmguard.db`).

## Deploying to Render

See the deployment walkthrough your assistant gave you, or:

1. Push this repo to GitHub.
2. On Render: **New > Blueprint**, point it at this repo. `render.yaml`
   provisions the web service and a free Postgres database automatically.
3. Health check path is `/api/health`.

## Swapping in a real AI model

`app/detector.py` ships with a deterministic mock classifier so the app
is fully functional out of the box. To use a real model or vision API,
implement a class with an `analyze(image_bytes, subject_type)` method and
return it from `get_detector()`, then set `DETECTOR_BACKEND` accordingly.
