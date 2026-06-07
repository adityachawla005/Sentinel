from __future__ import annotations
import asyncio
import json
import logging
import websockets
from fastapi import WebSocket, WebSocketDisconnect
from .models import DetectionEvent
from .pipeline import SentinelPipeline
from . import store, dashboard

logger = logging.getLogger(__name__)
_pipeline: SentinelPipeline | None = None


def set_pipeline(p: SentinelPipeline):
    global _pipeline
    _pipeline = p


async def proxy_ws_endpoint(websocket: WebSocket, upstream: str):
    await websocket.accept()
    pipeline = _pipeline

    try:
        async with websockets.connect(upstream) as upstream_ws:
            async def client_to_upstream():
                while True:
                    try:
                        data = await websocket.receive_text()
                    except WebSocketDisconnect:
                        return
                    scan_result = await pipeline.scan(data, direction="outbound")
                    event = DetectionEvent(scan_result=scan_result)
                    asyncio.create_task(store.save_event(event))
                    asyncio.create_task(dashboard.broadcast_event(event))
                    if scan_result.action == "block":
                        block_msg = json.dumps({
                            "sentinel": True,
                            "action": "blocked",
                            "reason": scan_result.detections[0].reason if scan_result.detections else "Sensitive content detected",
                            "risk_score": scan_result.risk_score,
                        })
                        await websocket.send_text(block_msg)
                    else:
                        out = scan_result.redacted_message if scan_result.redacted_message else data
                        await upstream_ws.send(out)

            async def upstream_to_client():
                async for message in upstream_ws:
                    if isinstance(message, bytes):
                        message = message.decode("utf-8", errors="replace")
                    scan_result = await pipeline.scan(message, direction="inbound")
                    event = DetectionEvent(scan_result=scan_result)
                    asyncio.create_task(store.save_event(event))
                    asyncio.create_task(dashboard.broadcast_event(event))
                    if scan_result.action == "block":
                        block_msg = json.dumps({
                            "sentinel": True,
                            "action": "blocked",
                            "reason": scan_result.detections[0].reason if scan_result.detections else "Sensitive content detected",
                            "risk_score": scan_result.risk_score,
                        })
                        await websocket.send_text(block_msg)
                    else:
                        out = scan_result.redacted_message if scan_result.redacted_message else message
                        await websocket.send_text(out)

            await asyncio.gather(client_to_upstream(), upstream_to_client())
    except Exception as e:
        logger.error(f"Proxy error: {e}")
        try:
            await websocket.close()
        except Exception:
            pass
