"""API key authentication dependency."""
import os
from fastapi import Security, HTTPException, status
from fastapi.security import APIKeyHeader

API_KEY_NAME = "X-API-Key"
_header_scheme = APIKeyHeader(name=API_KEY_NAME, auto_error=False)

_EXPECTED_KEY = os.getenv("API_KEY", "dev-secret-key")


async def verify_api_key(api_key: str = Security(_header_scheme)) -> str:
    """Raise HTTP 403 if the API key is missing or invalid."""
    if api_key != _EXPECTED_KEY:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid or missing API key",
        )
    return api_key
