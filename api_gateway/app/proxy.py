"""
API Gateway Proxy - Routes requests to backend services
========================================================
This module forwards incoming requests to the appropriate microservice.

PATTERN: Reverse Proxy
    Client → Gateway → Backend Service → Gateway → Client
    
    The client only talks to the gateway.
    The gateway forwards the request to the correct service.
    The response travels back the same path.
"""

import httpx
from fastapi import APIRouter, Request, HTTPException, status
from fastapi.responses import StreamingResponse, JSONResponse

from app.config import settings


router = APIRouter()

# Timeout for inter-service communication (seconds)
REQUEST_TIMEOUT = 30.0


async def proxy_request(
    request: Request,
    target_url: str,
) -> JSONResponse:
    """
    Forward a request to a backend service and return its response.
    
    This is the core of the API Gateway pattern:
    1. Receive request from client
    2. Forward to the correct backend service (with same method, headers, body)
    3. Return the backend service's response to the client
    """
    # Build the target URL
    # Get headers (pass through authorization)
    headers = dict(request.headers)
    headers.pop("host", None)  # Remove host header (will be wrong for backend)
    
    # Get request body
    body = await request.body()
    
    try:
        async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT, follow_redirects=True) as client:
            response = await client.request(
                method=request.method,
                url=target_url,
                headers=headers,
                content=body,
                params=request.query_params,
            )
        
        # Handle empty responses (204 No Content)
        if response.status_code == 204 or not response.content:
            return JSONResponse(
                content=None,
                status_code=response.status_code,
                headers={"X-Proxied-By": "API-Gateway"},
            )
        
        return JSONResponse(
            content=response.json() if response.headers.get("content-type", "").startswith("application/json") else {"raw": response.text},
            status_code=response.status_code,
            headers={"X-Proxied-By": "API-Gateway"},
        )
    except httpx.TimeoutException:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail="Backend service timed out",
        )
    except httpx.ConnectError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Backend service unavailable",
        )


# ══════════════════════════════════════════════════════════════════════════════
# AUTH SERVICE ROUTES
# ══════════════════════════════════════════════════════════════════════════════

@router.api_route("/auth/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def auth_proxy(path: str, request: Request):
    """Proxy requests to the Auth Service."""
    target_url = f"{settings.AUTH_SERVICE_URL}/auth/{path}"
    return await proxy_request(request, target_url)


# ══════════════════════════════════════════════════════════════════════════════
# DATA SERVICE ROUTES
# ══════════════════════════════════════════════════════════════════════════════

@router.api_route("/data/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def data_proxy(path: str, request: Request):
    """Proxy requests to the Data Service."""
    target_url = f"{settings.DATA_SERVICE_URL}/{path}"
    return await proxy_request(request, target_url)


# ══════════════════════════════════════════════════════════════════════════════
# STORAGE SERVICE ROUTES
# ══════════════════════════════════════════════════════════════════════════════

@router.api_route("/storage/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def storage_proxy(path: str, request: Request):
    """Proxy requests to the Storage Service."""
    target_url = f"{settings.STORAGE_SERVICE_URL}/{path}"
    return await proxy_request(request, target_url)


# ══════════════════════════════════════════════════════════════════════════════
# SERVICE HEALTH CHECKS
# ══════════════════════════════════════════════════════════════════════════════

@router.get("/services/health", tags=["Service Discovery"])
async def check_all_services():
    """Check health of all backend services."""
    services = {
        "auth": settings.AUTH_SERVICE_URL,
        "data": settings.DATA_SERVICE_URL,
        "storage": settings.STORAGE_SERVICE_URL,
    }
    
    results = {}
    async with httpx.AsyncClient(timeout=5.0) as client:
        for name, url in services.items():
            try:
                response = await client.get(f"{url}/health")
                results[name] = {
                    "status": "healthy" if response.status_code == 200 else "unhealthy",
                    "url": url,
                    "response_code": response.status_code,
                }
            except Exception:
                results[name] = {
                    "status": "unreachable",
                    "url": url,
                    "response_code": None,
                }
    
    return {"gateway": "healthy", "services": results}
