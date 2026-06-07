from __future__ import annotations
import json
import logging
import httpx
from ..models import Detection

OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "llama3.2"
logger = logging.getLogger(__name__)


async def arbitrate(text: str, context: str) -> Detection | None:
    prompt = (
        f"You are a data loss prevention system. Analyze if the following message contains "
        f"sensitive information that should not be sent to an external AI service.\n"
        f"Message: '{text}'\n"
        f"Context hint: '{context}'\n"
        f"Respond ONLY with valid JSON in this exact format: "
        f'{{ "is_sensitive": true or false, "reason": "one sentence explanation", "severity": "low or medium or high or critical" }}'
    )
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.post(
                OLLAMA_URL,
                json={"model": OLLAMA_MODEL, "prompt": prompt, "stream": False},
            )
            response.raise_for_status()
            data = response.json()
            raw = data.get("response", "")
            start = raw.find("{")
            end = raw.rfind("}") + 1
            if start == -1 or end == 0:
                return None
            parsed = json.loads(raw[start:end])
            if not parsed.get("is_sensitive"):
                return None
            return Detection(
                stage=3,
                type="LLM_ARBITRATION",
                value="",
                reason=parsed.get("reason", "LLM determined message is sensitive"),
                confidence=0.85,
                severity=parsed.get("severity", "high"),
            )
    except (httpx.ConnectError, httpx.TimeoutException):
        logger.warning("Ollama not available — Stage 3 arbitration skipped")
        return None
    except Exception as e:
        logger.warning(f"Stage 3 arbitration error: {e}")
        return None
