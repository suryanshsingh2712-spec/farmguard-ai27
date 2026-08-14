import os
import uuid
from pathlib import Path

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from app.database import get_db, init_db
from app.detector import get_detector
from app.models import ScanReport

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "generated_videos")).resolve()
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_SUBJECT_TYPES = {"crop", "poultry", "livestock", "fish"}
ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp"}
MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB

app = FastAPI(title="FarmGuard AI", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/api/health")
def health_check():
    return {"status": "ok"}


@app.post("/api/analyze")
async def analyze_image(
    subject_type: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    if subject_type not in ALLOWED_SUBJECT_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"subject_type must be one of {sorted(ALLOWED_SUBJECT_TYPES)}",
        )

    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Only JPEG, PNG, or WEBP images are supported.",
        )

    contents = await file.read()
    if len(contents) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=400, detail="File too large (max 10 MB).")
    if not contents:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    # Save the file (local disk by default; swap for S3 by editing this block)
    ext = Path(file.filename or "upload.jpg").suffix or ".jpg"
    safe_name = f"{uuid.uuid4().hex}{ext}"
    dest_path = UPLOAD_DIR / safe_name
    with open(dest_path, "wb") as f:
        f.write(contents)

    detector = get_detector()
    result = detector.analyze(contents, subject_type)

    report = ScanReport(
        subject_type=subject_type,
        filename=file.filename or safe_name,
        file_path=str(dest_path),
        diagnosis=result.diagnosis,
        confidence=result.confidence,
        severity=result.severity,
        recommendation=result.recommendation,
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    return report.as_dict()


@app.get("/api/reports")
def list_reports(limit: int = 50, db: Session = Depends(get_db)):
    limit = max(1, min(limit, 200))
    reports = (
        db.query(ScanReport)
        .order_by(ScanReport.created_at.desc())
        .limit(limit)
        .all()
    )
    return [r.as_dict() for r in reports]


@app.get("/api/reports/{report_id}")
def get_report(report_id: int, db: Session = Depends(get_db)):
    report = db.query(ScanReport).filter(ScanReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return report.as_dict()


@app.delete("/api/reports/{report_id}")
def delete_report(report_id: int, db: Session = Depends(get_db)):
    report = db.query(ScanReport).filter(ScanReport.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    file_path = Path(report.file_path)
    db.delete(report)
    db.commit()
    if file_path.exists():
        file_path.unlink(missing_ok=True)
    return {"deleted": True}


# --- Static PWA frontend (must be mounted last so /api/* routes above win) ---
# StaticFiles serves everything under app/static/, including index.html at "/"
# and sw.js at "/sw.js", automatically.
app.mount("/", StaticFiles(directory=str(STATIC_DIR), html=True), name="static")
