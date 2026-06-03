"""Pydantic schemas and Server dataclass."""
from dataclasses import dataclass, field
from pydantic import BaseModel, Field


@dataclass
class Server:
    """Represents a monitored server."""

    id: str
    name: str
    host: str
    port: int
    status: str = "unknown"

    def base_url(self) -> str:
        """Return the base HTTP URL for this server."""
        return f"http://{self.host}:{self.port}"


class ServerIn(BaseModel):
    """Payload for registering a new server."""

    name: str
    host: str
    port: int = Field(..., ge=1, le=65535)


class ServerOut(BaseModel):
    """Server representation returned by the API."""

    id: str
    name: str
    host: str
    port: int
    status: str

    @classmethod
    def from_server(cls, server: Server) -> "ServerOut":
        """Build a ServerOut from a Server dataclass."""
        return cls(
            id=server.id,
            name=server.name,
            host=server.host,
            port=server.port,
            status=server.status,
        )
