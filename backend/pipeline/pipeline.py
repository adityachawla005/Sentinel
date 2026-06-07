from __future__ import annotations
import asyncio
import re
import time
from ..models import Detection, ScanResult
from . import stage1_pattern, stage2_semantic, stage3_arbitration


def _compute_risk_score(detections: list[Detection]) -> float:
    if not detections:
        return 0.0
    severity_weights = {"low": 15, "medium": 35, "high": 60, "critical": 90}
    score = max(severity_weights.get(d.severity, 0) * d.confidence for d in detections)
    return min(score, 100.0)


def _redact_message(text: str, detections: list[Detection]) -> str:
    result = text
    for d in detections:
        if d.value and d.value in result:
            result = result.replace(d.value, f"[REDACTED_{d.type}]")
    return result


class SentinelPipeline:
    async def scan(self, text: str, direction: str = "outbound") -> ScanResult:
        start = time.monotonic()

        stage1_detections = await asyncio.get_event_loop().run_in_executor(
            None, stage1_pattern.scan, text
        )

        has_critical = any(d.severity == "critical" for d in stage1_detections)

        stage2_detections = []
        if not has_critical:
            stage2_detections = await asyncio.get_event_loop().run_in_executor(
                None, stage2_semantic.scan, text
            )

        stage3_detections = []
        grey_zone = [d for d in stage2_detections if d.needs_arbitration]
        if grey_zone and not has_critical:
            context = grey_zone[0].reason
            result = await stage3_arbitration.arbitrate(text, context)
            if result:
                stage3_detections.append(result)
            stage2_detections = [d for d in stage2_detections if not d.needs_arbitration]

        all_detections = stage1_detections + stage2_detections + stage3_detections
        risk_score = _compute_risk_score(all_detections)

        if risk_score >= 70 or has_critical:
            action = "block"
            redacted = None
        elif risk_score >= 30 or all_detections:
            action = "redact"
            redacted = _redact_message(text, all_detections)
        else:
            action = "allow"
            redacted = None

        latency_ms = (time.monotonic() - start) * 1000

        return ScanResult(
            message=text,
            direction=direction,
            detections=all_detections,
            action=action,
            redacted_message=redacted,
            risk_score=risk_score,
            latency_ms=round(latency_ms, 2),
        )
