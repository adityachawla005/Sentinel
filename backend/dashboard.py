from __future__ import annotations
import json
from fastapi import WebSocket, WebSocketDisconnect
from .models import DetectionEvent

_dashboard_clients: set[WebSocket] = set()


async def dashboard_ws_endpoint(websocket: WebSocket):
    await websocket.accept()
    _dashboard_clients.add(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        _dashboard_clients.discard(websocket)


async def broadcast_event(event: DetectionEvent):
    if not _dashboard_clients:
        return
    data = event.model_dump_json()
    dead = set()
    for client in list(_dashboard_clients):
        try:
            await client.send_text(data)
        except Exception:
            dead.add(client)
    _dashboard_clients.difference_update(dead)
