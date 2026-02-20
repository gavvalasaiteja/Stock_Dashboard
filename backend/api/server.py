from fastapi import FastAPI, WebSocket
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from backend.api.routes import router
import asyncio

app = FastAPI()
app.include_router(router)

# -------------------------------
# FRONTEND SERVING
# -------------------------------
app.mount("/static", StaticFiles(directory="frontend"), name="static")

@app.get("/")
def dashboard():
    return FileResponse("frontend/index.html")

# -------------------------------
# WEBSOCKET
# -------------------------------
clients = set()

@app.websocket("/ws/live")
async def live_ws(ws: WebSocket):
    await ws.accept()
    clients.add(ws)
    try:
        while True:
            await asyncio.sleep(1)
    except:
        clients.remove(ws)

async def broadcast(data: dict):
    dead = []
    for ws in clients:
        try:
            await ws.send_json(data)
        except:
            dead.append(ws)
    for ws in dead:
        clients.remove(ws)

