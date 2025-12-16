import sys
import os
# Add the project root directory to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI
from src.config import settings
from src.api import indexing, query
from src.middleware import setup_logging_and_middleware
from src.auth import require_api_key, is_public_endpoint
from contextlib import asynccontextmanager


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("Starting RAG Chatbot API...")
    yield
    # Shutdown
    print("Shutting down RAG Chatbot API...")


app = FastAPI(
    title="RAG Chatbot API",
    description="API for the Retrieval-Augmented Generation Chatbot embedded in books",
    version="1.0.0",
    lifespan=lifespan
)


# Setup middleware
setup_logging_and_middleware(app)


# Include API routes
app.include_router(indexing.router, prefix="/api/v1", tags=["indexing"])
app.include_router(query.router, prefix="/api/v1", tags=["query"])


# Add authentication dependency for non-public endpoints
@app.middleware("http")
async def auth_middleware(request, call_next):
    # Check if the endpoint should be public (no auth required)
    if is_public_endpoint(request):
        response = await call_next(request)
        return response

    # For protected endpoints, require API key authentication
    await require_api_key(request)
    response = await call_next(request)
    return response


@app.get("/")
def read_root():
    return {"message": "RAG Chatbot API is running!"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    )