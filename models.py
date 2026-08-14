from datetime import datetime

from sqlalchemy import Column, DateTime, Float, Integer, String, Text

from app.database import Base


class ScanReport(Base):
    """A single crop/livestock scan and its diagnosis result."""

    __tablename__ = "scan_reports"

    id = Column(Integer, primary_key=True, index=True)
    subject_type = Column(String(20), nullable=False)      # crop | poultry | livestock | fish
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    diagnosis = Column(String(255), nullable=False)
    confidence = Column(Float, nullable=False)
    severity = Column(String(20), nullable=False)           # low | medium | high
    recommendation = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    def as_dict(self):
        return {
            "id": self.id,
            "subject_type": self.subject_type,
            "filename": self.filename,
            "diagnosis": self.diagnosis,
            "confidence": self.confidence,
            "severity": self.severity,
            "recommendation": self.recommendation,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
