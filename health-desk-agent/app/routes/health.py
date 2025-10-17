"""Health check API routes."""

from datetime import datetime
from typing import Dict, Any

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.config import settings
from app.services.redis_service import get_redis_client

router = APIRouter()


@router.get("/health")
async def health_check(db: AsyncSession = Depends(get_db)) -> Dict[str, Any]:
    """
    Health check endpoint.
    
    Returns the service status and basic system information.
    """
    try:
        # Test database connection
        await db.execute("SELECT 1")
        db_status = "healthy"
    except Exception as e:
        db_status = f"unhealthy: {str(e)}"
    
    try:
        # Test Redis connection
        redis_client = await get_redis_client()
        await redis_client.ping()
        redis_status = "healthy"
    except Exception as e:
        redis_status = f"unhealthy: {str(e)}"
    
    return {
        "service": settings.app_name,
        "version": settings.app_version,
        "status": "healthy" if db_status == "healthy" and redis_status == "healthy" else "degraded",
        "timestamp": datetime.utcnow().isoformat(),
        "environment": settings.environment,
        "components": {
            "database": db_status,
            "redis": redis_status,
        },
        "uptime_check": True,
    }


@router.get("/health/db")
async def database_health(db: AsyncSession = Depends(get_db)) -> Dict[str, Any]:
    """
    Database-specific health check.
    
    Tests database connectivity and basic operations.
    """
    try:
        # Test basic query
        result = await db.execute("SELECT version(), current_database(), current_user")
        row = result.fetchone()
        
        # Test table existence
        tables_result = await db.execute("""
            SELECT table_name FROM information_schema.tables 
            WHERE table_schema = 'public' AND table_type = 'BASE TABLE'
        """)
        tables = [row[0] for row in tables_result.fetchall()]
        
        return {
            "status": "healthy",
            "database_version": row[0] if row else "unknown",
            "database_name": row[1] if row else "unknown",
            "database_user": row[2] if row else "unknown",
            "tables": tables,
            "timestamp": datetime.utcnow().isoformat(),
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat(),
        }


@router.get("/health/redis")
async def redis_health() -> Dict[str, Any]:
    """
    Redis-specific health check.
    
    Tests Redis connectivity and basic operations.
    """
    try:
        redis_client = await get_redis_client()
        
        # Test basic operations
        await redis_client.ping()
        test_key = "health_check_test"
        await redis_client.set(test_key, "test_value", ex=10)
        test_value = await redis_client.get(test_key)
        await redis_client.delete(test_key)
        
        # Get Redis info
        info = await redis_client.info()
        
        return {
            "status": "healthy",
            "test_operation": "success" if test_value == "test_value" else "failed",
            "redis_version": info.get("redis_version", "unknown"),
            "connected_clients": info.get("connected_clients", 0),
            "used_memory": info.get("used_memory", 0),
            "timestamp": datetime.utcnow().isoformat(),
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat(),
        }