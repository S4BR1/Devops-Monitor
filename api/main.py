"""FastAPI application entry point."""
import asyncio
import json
import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, HTTPException, WebSocket, WebSocketDisconnect, status
from fastapi.responses import JSONResponse

from api.auth import verify_api_key
from api.metrics import get_system_metrics
from api.models import Server, ServerIn, ServerOut
from api.poller import poll_server, run_poll_loop

# In-memory server store: id -> Server
_servers: dict[str, Server] = {}
_poll_task: asyncio.Task | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Start the background poll loop on startup, cancel on shutdown."""
    global _poll_task
    _poll_task = asyncio.create_task(run_poll_loop(_servers))
    yield
    if _poll_task:
        _poll_task.cancel()
        try:
            await _poll_task
        except asyncio.CancelledError:
            pass


app = FastAPI(title="DevOps Monitor API", lifespan=lifespan)


@app.get("/health")
async def health() -> dict:
    """Public health check."""
    return {"status": "ok"}


@app.get("/metrics")
async def metrics() -> dict:
    """Return current system metrics snapshot."""
    return get_system_metrics()


@app.websocket("/ws/metrics")
async def ws_metrics(websocket: WebSocket):
    """Stream a metrics JSON frame every second."""
    await websocket.accept()
    try:
        while True:
            data = get_system_metrics()
            await websocket.send_text(json.dumps(data))
            await asyncio.sleep(1)
    except WebSocketDisconnect:
        pass


@app.post("/servers", response_model=ServerOut, status_code=status.HTTP_201_CREATED)
async def create_server(
    payload: ServerIn,
    _: str = Depends(verify_api_key),
) -> ServerOut:
    """Register a new server."""
    server_id = str(uuid.uuid4())
    server = Server(
        id=server_id,
        name=payload.name,
        host=payload.host,
        port=payload.port,
    )
    _servers[server_id] = server
    return ServerOut.from_server(server)


@app.get("/servers", response_model=list[ServerOut])
async def list_servers(status: str | None = None) -> list[ServerOut]:
    """List all servers, optionally filtered by status."""
    servers = _servers.values()
    if status:
        servers = (s for s in servers if s.status == status)
    return [ServerOut.from_server(s) for s in servers]


@app.get("/servers/{server_id}", response_model=ServerOut)
async def get_server(server_id: str) -> ServerOut:
    """Return a single server or 404."""
    server = _servers.get(server_id)
    if not server:
        raise HTTPException(status_code=404, detail="Server not found")
    return ServerOut.from_server(server)


@app.delete("/servers/{server_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_server(
    server_id: str,
    _: str = Depends(verify_api_key),
) -> None:
    """Remove a server or 404."""
    if server_id not in _servers:
        raise HTTPException(status_code=404, detail="Server not found")
    del _servers[server_id]


@app.post("/servers/{server_id}/check")
async def check_server(server_id: str) -> dict:
    """Trigger an immediate health check for one server."""
    server = _servers.get(server_id)
    if not server:
        raise HTTPException(status_code=404, detail="Server not found")
    await poll_server(server_id, server.base_url(), _servers)
    return {"id": server_id, "status": _servers[server_id].status}
