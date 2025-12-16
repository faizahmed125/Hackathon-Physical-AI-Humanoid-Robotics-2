from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from datetime import datetime, timedelta
import logging
import traceback
import sys
from typing import Callable, Awaitable
import time
import json
import re
from collections import defaultdict, deque
import html


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# Rate limiting storage (in a real app, you'd use Redis or similar)
rate_limit_storage = defaultdict(deque)


class SecurityMiddleware:
    def __init__(self, app, max_requests_per_minute: int = 60):
        self.app = app
        self.max_requests_per_minute = max_requests_per_minute

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)

        request = Request(scope)

        # Input sanitization
        await self.sanitize_request(request)

        # Rate limiting
        client_ip = self.get_client_ip(request)
        if not self.is_allowed_request(client_ip):
            logger.warning(f"Rate limit exceeded for IP: {client_ip}")
            return await self.send_rate_limit_response(send)

        # Continue with the request
        response_body = b""
        original_send = send

        async def capture_body(message):
            nonlocal response_body
            if message["type"] == "http.response.body":
                response_body += message.get("body", b"")
            return await original_send(message)

        await self.app(scope, receive, capture_body)

    async def sanitize_request(self, request: Request):
        """Sanitize incoming request data"""
        # Note: In FastAPI, request data is typically validated by Pydantic models
        # This is an additional layer of sanitization if needed
        pass

    def get_client_ip(self, request: Request) -> str:
        """Extract client IP from request"""
        # Check for X-Forwarded-For header (common in proxy setups)
        forwarded = request.headers.get("x-forwarded-for")
        if forwarded:
            return forwarded.split(",")[0].strip()

        # Check for X-Real-IP header
        real_ip = request.headers.get("x-real-ip")
        if real_ip:
            return real_ip.strip()

        # Fallback to client host
        return request.client.host if request.client else "unknown"

    def is_allowed_request(self, client_ip: str) -> bool:
        """Check if client is allowed to make a request based on rate limiting"""
        now = datetime.now()
        minute_ago = now - timedelta(minutes=1)

        # Remove old requests from the queue
        while rate_limit_storage[client_ip] and rate_limit_storage[client_ip][0] < minute_ago:
            rate_limit_storage[client_ip].popleft()

        # Check if the client has exceeded the rate limit
        if len(rate_limit_storage[client_ip]) >= self.max_requests_per_minute:
            return False

        # Add current request timestamp
        rate_limit_storage[client_ip].append(now)
        return True

    async def send_rate_limit_response(self, send):
        """Send rate limit exceeded response"""
        response_headers = [
            (b"content-type", b"application/json"),
            (b"x-rate-limit", b"exceeded")
        ]

        response_body = b'{"error": "Rate limit exceeded", "message": "Too many requests, please try again later"}'

        await send({
            "type": "http.response.start",
            "status": 429,
            "headers": response_headers
        })
        await send({
            "type": "http.response.body",
            "body": response_body,
            "more_body": False
        })


class LoggingMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)

        request = Request(scope)
        start_time = time.time()

        # Capture request details
        method = request.method
        path = request.url.path
        query_params = str(dict(request.query_params))
        client_ip = self.get_client_ip(request)

        # Process the request
        response_body = b""

        async def capture_body(message):
            nonlocal response_body
            if message["type"] == "http.response.body":
                response_body += message.get("body", b"")
            return await send(message)

        try:
            await self.app(scope, receive, capture_body)
        except Exception as exc:
            logger.error(f"Request failed: {method} {path} from {client_ip} - {str(exc)}")
            logger.error(traceback.format_exc())
            raise exc
        finally:
            process_time = time.time() - start_time
            status_code = 500  # Default to 500 in case of error

            # Try to determine status code from response
            try:
                response_data = json.loads(response_body.decode('utf-8')) if response_body else {}
                # Status code is usually determined by the response, but we log what we can
            except:
                pass

            logger.info(f"{method} {path} from {client_ip} - {status_code} - {process_time:.4f}s")

    def get_client_ip(self, request: Request) -> str:
        """Extract client IP from request"""
        # Check for X-Forwarded-For header (common in proxy setups)
        forwarded = request.headers.get("x-forwarded-for")
        if forwarded:
            return forwarded.split(",")[0].strip()

        # Check for X-Real-IP header
        real_ip = request.headers.get("x-real-ip")
        if real_ip:
            return real_ip.strip()

        # Fallback to client host
        return request.client.host if request.client else "unknown"


def add_exception_handler(app):
    """Add global exception handler to the FastAPI app"""

    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        logger.error(f"Unhandled exception: {str(exc)}")
        logger.error(traceback.format_exc())

        return JSONResponse(
            status_code=500,
            content={
                "error": "Internal server error",
                "message": "An unexpected error occurred"
            }
        )

    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        logger.warning(f"HTTP exception: {exc.status_code} - {exc.detail}")

        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": "HTTP error",
                "message": exc.detail
            }
        )


def setup_logging_and_middleware(app):
    """Set up logging and middleware for the application"""
    # Add security middleware first (rate limiting, input sanitization)
    from starlette.middleware.base import BaseHTTPMiddleware
    app.add_middleware(BaseHTTPMiddleware, dispatch=security_dispatch)
    # Add logging middleware
    app.add_middleware(BaseHTTPMiddleware, dispatch=logging_dispatch)
    add_exception_handler(app)
    logger.info("Security, logging and middleware setup completed")


async def security_dispatch(request, call_next):
    """Dispatch function for security middleware"""
    # Input sanitization
    # (In FastAPI, this is typically handled by Pydantic models)

    # Rate limiting
    client_ip = get_client_ip_from_request(request)
    if not is_allowed_request_for_ip(client_ip):
        logger.warning(f"Rate limit exceeded for IP: {client_ip}")
        return JSONResponse(
            status_code=429,
            content={"error": "Rate limit exceeded", "message": "Too many requests, please try again later"},
            headers={"x-rate-limit": "exceeded"}
        )

    response = await call_next(request)
    return response


async def logging_dispatch(request, call_next):
    """Dispatch function for logging middleware"""
    start_time = time.time()

    # Capture request details
    method = request.method
    path = request.url.path
    query_params = str(dict(request.query_params))
    client_ip = get_client_ip_from_request(request)

    try:
        response = await call_next(request)
    except Exception as exc:
        logger.error(f"Request failed: {method} {path} from {client_ip} - {str(exc)}")
        logger.error(traceback.format_exc())
        raise exc
    finally:
        process_time = time.time() - start_time
        logger.info(f"{method} {path} from {client_ip} - {response.status_code} - {process_time:.4f}s")

    return response


def get_client_ip_from_request(request: Request) -> str:
    """Extract client IP from request"""
    # Check for X-Forwarded-For header (common in proxy setups)
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()

    # Check for X-Real-IP header
    real_ip = request.headers.get("x-real-ip")
    if real_ip:
        return real_ip.strip()

    # Fallback to client host
    return request.client.host if request.client else "unknown"


def is_allowed_request_for_ip(client_ip: str) -> bool:
    """Check if client is allowed to make a request based on rate limiting"""
    now = datetime.now()
    minute_ago = now - timedelta(minutes=1)

    # Remove old requests from the queue
    while rate_limit_storage[client_ip] and rate_limit_storage[client_ip][0] < minute_ago:
        rate_limit_storage[client_ip].popleft()

    # Check if the client has exceeded the rate limit
    if len(rate_limit_storage[client_ip]) >= 60:  # Using default max_requests_per_minute
        return False

    # Add current request timestamp
    rate_limit_storage[client_ip].append(now)
    return True