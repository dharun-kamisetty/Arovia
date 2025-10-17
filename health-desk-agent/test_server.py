#!/usr/bin/env python3
"""Minimal test server for Supabase health records functionality."""

import structlog
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.dev.ConsoleRenderer(),
    ],
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()

# Create FastAPI application
app = FastAPI(
    title="Health Desk Agent - Test Server",
    version="1.0.0",
    description="Test server for health records with Supabase integration",
    debug=True,
    docs_url="/docs",
    redoc_url="/redoc",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:8080", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import routes after app creation to avoid circular imports
try:
    from app.routes.health_records_updated import router as health_records_router
    app.include_router(health_records_router, prefix="/api/v1/health", tags=["health-records"])
    logger.info("Health records router loaded successfully")
except Exception as e:
    logger.error("Failed to load health records router", error=str(e))

# Simple health check that doesn't require database
@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": "Health Desk Agent - Test Server",
        "version": "1.0.0",
        "status": "healthy",
        "docs_url": "/docs",
        "supabase_available": check_supabase_config()
    }

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    from app.services.supabase_service import supabase_service
    
    return {
        "status": "healthy",
        "supabase": {
            "available": supabase_service.is_available(),
            "configured": check_supabase_config()
        }
    }

def check_supabase_config():
    """Check if Supabase is properly configured."""
    try:
        from app.config import settings
        return bool(settings.supabase_url and settings.supabase_key)
    except Exception:
        return False

# Simple mock auth endpoint for testing
@app.post("/api/v1/auth/test-token")
async def create_test_token():
    """Create a test JWT token for API testing."""
    return {
        "access_token": "test_token_123",
        "token_type": "bearer",
        "user": {
            "id": "test_user_id",
            "email": "test@example.com"
        }
    }

if __name__ == "__main__":
    import uvicorn
    
    logger.info("Starting Health Desk Agent test server...")
    uvicorn.run(
        "test_server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
    )