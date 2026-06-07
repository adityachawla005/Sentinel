from __future__ import annotations
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
import uuid


class Detection(BaseModel):
    stage: int
    type: str
    value: str = ""
    reason: str
    confidence: float
    severity: str  # "low", "medium", "high", "critical"
    needs_arbitration: bool = False


class ScanResult(BaseModel):
    message: str
    direction: str  # "inbound" or "outbound"
    detections: list[Detection] = []
    action: str  # "allow", "redact", "block"
    redacted_message: Optional[str] = None
    risk_score: float = 0.0
    latency_ms: float = 0.0


class DetectionEvent(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    scan_result: ScanResult
