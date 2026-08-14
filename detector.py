"""
Disease detection engine.

This module is intentionally pluggable. By default it uses a lightweight
MOCK detector so the whole app runs end-to-end with zero external
dependencies or API keys. Swap in a real model or API by implementing
`analyze()` in a new class and changing `get_detector()` below.

To wire in a real vision model later (e.g. an Anthropic Claude vision
call, a custom-trained classifier, or a third-party plant-disease API),
create a class with the same `analyze(image_bytes, subject_type) -> dict`
signature and return it from `get_detector()`.
"""
import hashlib
import os
import random
from dataclasses import dataclass

MOCK_LIBRARY = {
    "crop": [
        ("Healthy", "low", "No action needed. Continue routine monitoring."),
        ("Early blight", "medium", "Remove affected leaves and apply a copper-based fungicide. Improve air circulation."),
        ("Powdery mildew", "medium", "Apply sulfur or potassium bicarbonate spray. Avoid overhead watering."),
        ("Bacterial leaf spot", "high", "Remove and destroy infected plants. Rotate crops next season and avoid working in wet fields."),
        ("Nutrient deficiency (nitrogen)", "low", "Apply a balanced nitrogen-rich fertilizer and re-test soil in 2 weeks."),
    ],
    "poultry": [
        ("Healthy", "low", "No action needed. Continue routine monitoring."),
        ("Newcastle disease (suspected)", "high", "Isolate affected birds immediately and contact a veterinarian. Disinfect housing."),
        ("Coccidiosis (suspected)", "medium", "Start a coccidiostat treatment and improve litter dryness/hygiene."),
        ("Respiratory infection (suspected)", "medium", "Isolate symptomatic birds, improve ventilation, and consult a vet for antibiotics if bacterial."),
    ],
    "livestock": [
        ("Healthy", "low", "No action needed. Continue routine monitoring."),
        ("Foot rot (suspected)", "medium", "Isolate the animal, clean and treat the affected hoof, keep bedding dry."),
        ("Mastitis (suspected)", "high", "Contact a veterinarian promptly; consider isolating and treating per vet guidance."),
        ("Skin lesion / possible lumpy skin disease", "high", "Isolate the animal, contact a vet, and report to local animal health authorities if endemic in your region."),
    ],
    "fish": [
        ("Healthy", "low", "No action needed. Continue routine monitoring."),
        ("Fin rot (suspected)", "medium", "Improve water quality, reduce stocking density, and consider an antibacterial treatment."),
        ("Ich / white spot disease (suspected)", "medium", "Raise water temperature gradually and treat the pond/tank per standard ich protocol."),
        ("Fungal infection (suspected)", "medium", "Improve water quality and apply an antifungal treatment appropriate for the species."),
    ],
}


@dataclass
class DetectionResult:
    diagnosis: str
    confidence: float
    severity: str
    recommendation: str


class MockDetector:
    """Deterministic-per-image mock classifier.

    Uses a hash of the image bytes to pick a result, so the same image
    always returns the same diagnosis (useful for demos and testing)
    while different images vary.
    """

    def analyze(self, image_bytes: bytes, subject_type: str) -> DetectionResult:
        subject_type = subject_type if subject_type in MOCK_LIBRARY else "crop"
        options = MOCK_LIBRARY[subject_type]

        digest = hashlib.sha256(image_bytes).hexdigest()
        seed = int(digest[:8], 16)
        rng = random.Random(seed)

        diagnosis, severity, recommendation = rng.choice(options)
        confidence = round(rng.uniform(0.72, 0.98), 2)

        return DetectionResult(
            diagnosis=diagnosis,
            confidence=confidence,
            severity=severity,
            recommendation=recommendation,
        )


def get_detector():
    """Factory so main.py doesn't need to know which implementation is active."""
    backend = os.getenv("DETECTOR_BACKEND", "mock")
    if backend == "mock":
        return MockDetector()
    # Future backends (e.g. "claude_vision", "custom_model") get added here.
    raise ValueError(f"Unknown DETECTOR_BACKEND: {backend}")
