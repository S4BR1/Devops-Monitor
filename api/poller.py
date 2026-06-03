"""Background health-check logic."""
import asyncio
import httpx

from api.models import Server


async def poll_server(server_id: str, url: str, store: dict[str, Server]) -> None:
    """Check server health and update its status in store."""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"{url}/health")
        status = "UP" if response.status_code == 200 else "DEGRADED"
    except (httpx.ConnectError, httpx.TimeoutException):
        status = "DOWN"

    if server_id in store:
        store[server_id].status = status


async def run_poll_loop(store: dict[str, Server], interval: int = 10) -> None:
    """Continuously poll all servers in store every interval seconds."""
    while True:
        tasks = [
            poll_server(sid, server.base_url(), store)
            for sid, server in store.items()
        ]
        if tasks:
            await asyncio.gather(*tasks)
        await asyncio.sleep(interval)
