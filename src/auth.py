from fastapi import HTTPException, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import os
from typing import Optional


class APIKeyAuth:
    def __init__(self):
        # In a real application, you'd load this from a secure configuration
        self.api_key = os.getenv("RAG_CHATBOT_API_KEY", "")
        self.security = HTTPBearer(auto_error=False)

    async def authenticate(self, request: Request) -> bool:
        """
        Authenticate the request using API key from header or query parameter.
        For the RAG chatbot, this could be used to control access to the API.
        """
        # Check for API key in Authorization header
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header[7:]  # Remove "Bearer " prefix
            if token == self.api_key:
                return True

        # Check for API key in X-API-Key header
        api_key_header = request.headers.get("X-API-Key")
        if api_key_header and api_key_header == self.api_key:
            return True

        # Check for API key as query parameter (less secure, but sometimes needed)
        query_api_key = request.query_params.get("api_key")
        if query_api_key and query_api_key == self.api_key:
            return True

        # If no valid API key found
        return False


# Initialize the authentication system
auth = APIKeyAuth()


async def require_api_key(request: Request) -> bool:
    """
    Dependency to require API key authentication for protected endpoints.
    This can be added to any route that needs authentication.
    """
    if not await auth.authenticate(request):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return True


# For endpoints that should be public (like health checks), we don't require authentication
def is_public_endpoint(request: Request) -> bool:
    """
    Determine if the requested endpoint should be public (no auth required).
    """
    public_paths = ["/health", "/", "/docs", "/redoc", "/openapi.json"]
    return request.url.path in public_paths