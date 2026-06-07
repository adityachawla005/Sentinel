from __future__ import annotations
import re
from presidio_analyzer import AnalyzerEngine, RecognizerRegistry, PatternRecognizer, Pattern
from ..models import Detection

_analyzer: AnalyzerEngine | None = None

_CUSTOM_PATTERNS = [
    ("API_KEY_OPENAI", r"sk-[a-zA-Z0-9]{32,}"),
    ("API_KEY_AWS", r"AKIA[0-9A-Z]{16}"),
    ("API_KEY_GITHUB", r"ghp_[a-zA-Z0-9]{36}"),
    ("API_KEY_SLACK", r"xox[baprs]-[0-9A-Za-z\-]{10,}"),
    ("JWT_TOKEN", r"eyJ[a-zA-Z0-9_-]+\.[a-zA-Z0-9_-]+\.[a-zA-Z0-9_-]+"),
    ("PRIVATE_KEY", r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    ("ENV_VAR_SECRET", r"(?i)(?:password|secret|token|api_key|apikey)\s*[=:]\s*['\"]?[^\s'\"]{8,}"),
]

_PRESIDIO_ENTITIES = [
    "EMAIL_ADDRESS",
    "PHONE_NUMBER",
    "CREDIT_CARD",
    "US_SSN",
    "CRYPTO",
    "US_BANK_NUMBER",
    "IP_ADDRESS",
    "PERSON",
    "LOCATION",
    "NRP",
]


def _get_analyzer() -> AnalyzerEngine:
    global _analyzer
    if _analyzer is None:
        registry = RecognizerRegistry()
        registry.load_predefined_recognizers()
        for name, pattern in _CUSTOM_PATTERNS:
            recognizer = PatternRecognizer(
                supported_entity=name,
                patterns=[Pattern(name=name, regex=pattern, score=0.9)],
            )
            registry.add_recognizer(recognizer)
        _analyzer = AnalyzerEngine(registry=registry)
    return _analyzer


def scan(text: str) -> list[Detection]:
    analyzer = _get_analyzer()
    results = analyzer.analyze(text=text, language="en", entities=_PRESIDIO_ENTITIES + [p[0] for p in _CUSTOM_PATTERNS])
    detections = []
    for result in results:
        severity = "medium"
        if result.entity_type in ("US_SSN", "CREDIT_CARD", "PRIVATE_KEY", "API_KEY_OPENAI", "API_KEY_AWS"):
            severity = "critical"
        elif result.entity_type in ("API_KEY_GITHUB", "API_KEY_SLACK", "JWT_TOKEN", "ENV_VAR_SECRET"):
            severity = "high"
        elif result.entity_type in ("EMAIL_ADDRESS", "PHONE_NUMBER", "PERSON"):
            severity = "medium"
        else:
            severity = "low"

        detected_value = text[result.start:result.end]
        detections.append(Detection(
            stage=1,
            type=result.entity_type,
            value=detected_value,
            reason=f"Detected {result.entity_type.lower().replace('_', ' ')} in message",
            confidence=result.score,
            severity=severity,
        ))
    return detections
