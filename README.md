# Sentinel

A real-time NLP-powered Data Loss Prevention (DLP) WebSocket proxy.

Sentinel sits between your clients and any upstream AI service (ChatGPT, Claude, etc.) and scans every message in real time — redacting or blocking sensitive data before it ever leaves your network.

## How it works

Every message passes through a 3-stage pipeline:

1. **Stage 1 — Pattern Layer**: Microsoft Presidio + custom regex catches emails, API keys, SSNs, tokens, passwords.
2. **Stage 2 — Semantic Layer**: sentence-transformers + ChromaDB compares each message against a sensitivity profile. Catches contextually sensitive content that no regex would find (acquisition talks, HR matters, infrastructure details).
3. **Stage 3 — LLM Arbitration**: Borderline cases are sent to a local Ollama model for a final judgment with a plain-English reason. Optional — degrades gracefully if Ollama is not running.

## Setup

### Backend

```bash
cd backend
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

Optional — for Stage 3 arbitration, install Ollama and pull the model:
```bash
ollama pull llama3.2
```

Start the backend:
```bash
uvicorn backend.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open [http://localhost:5173](http://localhost:5173) to view the live dashboard.

## Usage

Connect your WebSocket client to:
```
ws://localhost:8000/proxy/ws?upstream=wss://your-upstream-service
```

Every message passing through will be scanned. The dashboard at `http://localhost:5173` shows live detections.

### Test it

```python
import asyncio
import websockets

async def test():
    uri = "ws://localhost:8000/proxy/ws?upstream=wss://echo.websocket.org"
    async with websockets.connect(uri) as ws:
        await ws.send("My API key is sk-abc123xyz and email is john@company.com")
        response = await ws.recv()
        print(response)

asyncio.run(test())
```

## API

- `GET /health` — health check
- `GET /api/events` — last 50 detection events
- `GET /api/stats` — scanned/flagged/blocked counts
- `WS /proxy/ws?upstream=<url>` — proxy endpoint
- `WS /ws/dashboard` — live event feed for the dashboard
