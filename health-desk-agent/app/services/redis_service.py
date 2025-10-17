"""Redis service for caching and session management."""

import json
from typing import Optional, Any, Dict
import redis.asyncio as redis

from app.config import settings

# Global Redis client
_redis_client: Optional[redis.Redis] = None


async def init_redis() -> None:
    """Initialize Redis client."""
    global _redis_client
    _redis_client = redis.from_url(
        settings.redis_url,
        encoding="utf-8",
        decode_responses=True,
        socket_connect_timeout=5,
        socket_timeout=5,
        retry_on_timeout=True,
    )
    
    # Test connection
    await _redis_client.ping()


async def close_redis() -> None:
    """Close Redis client."""
    global _redis_client
    if _redis_client:
        await _redis_client.close()
        _redis_client = None


async def get_redis_client() -> redis.Redis:
    """Get Redis client instance."""
    global _redis_client
    if _redis_client is None:
        await init_redis()
    return _redis_client


class CacheService:
    """Redis cache service."""
    
    def __init__(self):
        self.default_ttl = settings.redis_ttl
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        client = await get_redis_client()
        try:
            value = await client.get(key)
            if value is None:
                return None
            return json.loads(value)
        except (json.JSONDecodeError, redis.RedisError):
            return None
    
    async def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Set value in cache."""
        client = await get_redis_client()
        try:
            ttl = ttl or self.default_ttl
            serialized_value = json.dumps(value, default=str)
            await client.set(key, serialized_value, ex=ttl)
            return True
        except (json.JSONEncodeError, redis.RedisError):
            return False
    
    async def delete(self, key: str) -> bool:
        """Delete value from cache."""
        client = await get_redis_client()
        try:
            result = await client.delete(key)
            return result > 0
        except redis.RedisError:
            return False
    
    async def exists(self, key: str) -> bool:
        """Check if key exists in cache."""
        client = await get_redis_client()
        try:
            result = await client.exists(key)
            return result > 0
        except redis.RedisError:
            return False
    
    async def increment(self, key: str, amount: int = 1) -> Optional[int]:
        """Increment a counter in cache."""
        client = await get_redis_client()
        try:
            return await client.incrby(key, amount)
        except redis.RedisError:
            return None
    
    async def expire(self, key: str, ttl: int) -> bool:
        """Set expiration time for a key."""
        client = await get_redis_client()
        try:
            return await client.expire(key, ttl)
        except redis.RedisError:
            return False
    
    # Location-based caching
    async def cache_location_services(self, location_key: str, services: Dict[str, Any], ttl: int = 3600) -> bool:
        """Cache nearby services for a location."""
        cache_key = f"location_services:{location_key}"
        return await self.set(cache_key, services, ttl)
    
    async def get_location_services(self, location_key: str) -> Optional[Dict[str, Any]]:
        """Get cached services for a location."""
        cache_key = f"location_services:{location_key}"
        return await self.get(cache_key)
    
    # Triage session caching
    async def cache_triage_session(self, session_id: str, session_data: Dict[str, Any], ttl: int = 7200) -> bool:
        """Cache triage session data."""
        cache_key = f"triage_session:{session_id}"
        return await self.set(cache_key, session_data, ttl)
    
    async def get_triage_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get cached triage session data."""
        cache_key = f"triage_session:{session_id}"
        return await self.get(cache_key)
    
    async def delete_triage_session(self, session_id: str) -> bool:
        """Delete cached triage session data."""
        cache_key = f"triage_session:{session_id}"
        return await self.delete(cache_key)
    
    # AI analysis caching
    async def cache_ai_analysis(self, analysis_hash: str, result: Dict[str, Any], ttl: int = 86400) -> bool:
        """Cache AI analysis results."""
        cache_key = f"ai_analysis:{analysis_hash}"
        return await self.set(cache_key, result, ttl)
    
    async def get_ai_analysis(self, analysis_hash: str) -> Optional[Dict[str, Any]]:
        """Get cached AI analysis results."""
        cache_key = f"ai_analysis:{analysis_hash}"
        return await self.get(cache_key)
    
    # Rate limiting
    async def check_rate_limit(self, identifier: str, limit: int, window: int) -> bool:
        """Check if identifier is within rate limit."""
        cache_key = f"rate_limit:{identifier}"
        current_count = await self.get(cache_key) or 0
        
        if current_count >= limit:
            return False
        
        # Increment counter
        if current_count == 0:
            await self.set(cache_key, 1, window)
        else:
            await self.increment(cache_key)
        
        return True
    
    # User session management
    async def store_user_session(self, user_id: int, session_data: Dict[str, Any], ttl: int = 86400) -> bool:
        """Store user session data."""
        cache_key = f"user_session:{user_id}"
        return await self.set(cache_key, session_data, ttl)
    
    async def get_user_session(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Get user session data."""
        cache_key = f"user_session:{user_id}"
        return await self.get(cache_key)
    
    async def delete_user_session(self, user_id: int) -> bool:
        """Delete user session data."""
        cache_key = f"user_session:{user_id}"
        return await self.delete(cache_key)


# Global cache service instance
cache_service = CacheService()