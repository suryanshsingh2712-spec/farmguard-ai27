"""
Report summary utility.

Named `video_report.py` to match the original project layout. Currently
generates a plain-text summary of recent scans; this is the place to add
real video/slideshow generation later (e.g. with moviepy) without
touching the rest of the app.
"""
from datetime import datetime
from typing import Iterable

from app.models import ScanReport


def build_text_summary(reports: Iterable[ScanReport]) -> str:
    lines = [
        "FarmGuard AI — Scan Summary",
        f"Generated: {datetime.utcnow().isoformat()}Z",
        "-" * 40,
    ]
    count = 0
    for r in reports:
        count += 1
        lines.append(
            f"[{r.created_at}] {r.subject_type.upper()} — {r.diagnosis} "
            f"(confidence {r.confidence:.0%}, severity {r.severity})"
        )
        lines.append(f"  Recommendation: {r.recommendation}")

    if count == 0:
        lines.append("No scans recorded yet.")

    return "\n".join(lines)
