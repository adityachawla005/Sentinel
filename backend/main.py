from __future__ import annotations
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from .pipeline import SentinelPipeline
from . import store, proxy, dashboard


@asynccontextmanager
async def lifespan(app: FastAPI):
    await store.init_db()
    pipeline = SentinelPipeline()
    proxy.set_pipeline(pipeline)
    yield


app = FastAPI(title="Sentinel DLP", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "sentinel"}


@app.websocket("/proxy/ws")
async def proxy_ws(websocket: WebSocket, upstream: str):
    await proxy.proxy_ws_endpoint(websocket, upstream)


@app.websocket("/ws/dashboard")
async def dashboard_ws(websocket: WebSocket):
    await dashboard.dashboard_ws_endpoint(websocket)


@app.get("/api/events")
async def get_events():
    events = await store.get_recent_events(50)
    return [e.model_dump() for e in events]


@app.get("/api/stats")
async def get_stats():
    return await store.get_stats()
