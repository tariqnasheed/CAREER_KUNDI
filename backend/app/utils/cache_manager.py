"""Redis cache management with semantic and TTL-based caching."""

import hashlib
import json
import time
from typing import Any, Optional

import redis.asyncio as redis

from app.config import settings


class CacheManager:
    """High-level cache manager with semantic key generation."""

    def __init__(self) -> None:
        self._redis: Optional[redis.Redis] = None

    async def connect(self) -> None:
        """Initialize Redis connection."""
        self._redis = redis.from_url(
            str(settings.redis_url),
            decode_responses=True,
        )

    async def disconnect(self) -> None:
        """Close Redis connection."""
        if self._redis:
            await self._redis.close()

    def _generate_key(self, prefix: str, identifier: str) -> str:
        """Generate a deterministic cache key."""
        hash_id = hashlib.sha256(identifier.encode()).hexdigest()[:16]
        return f"{prefix}:{hash_id}"

    async def get(self, key: str) -> Optional[Any]:
        """Retrieve value from cache."""
        if not self._redis:
            return None
        value = await self._redis.get(key)
        if value:
            return json.loads(value)
        return None

    async def set(
        self,
        key: str,
        value: Any,
        ttl: int = 3600,
    ) -> None:
        """Store value in cache with TTL."""
        if not self._redis:
            return
        serialized = json.dumps(value, default=str)
        await self._redis.setex(key, ttl, serialized)

    async def delete(self, key: str) -> None:
        """Delete a cache key."""
        if self._redis:
            await self._redis.delete(key)

    async def delete_pattern(self, pattern: str) -> None:
        """Delete all keys matching a pattern."""
        if not self._redis:
            return
        keys = await self._redis.keys(pattern)
        if keys:
            await self._redis.delete(*keys)

    # Semantic caching for job searches
    async def get_job_search(self, query: str, location: str, filters: dict) -> Optional[Any]:
        """Cache job search results."""
        key = self._generate_key(
            "job_search",
            f"{query}:{location}:{json.dumps(filters, sort_keys=True)}",
        )
        return await self.get(key)

    async def set_job_search(
        self,
        query: str,
        location: str,
        filters: dict,
        results: Any,
        ttl: int = 21600,  # 6 hours
    ) -> None:
        """Store job search results."""
        key = self._generate_key(
            "job_search",
            f"{query}:{location}:{json.dumps(filters, sort_keys=True)}",
        )
        await self.set(key, results, ttl)

    # Roadmap caching (infinite TTL with manual invalidation)
    async def get_roadmap(self, role: str, level: str, horizon: str) -> Optional[Any]:
        """Cache generated roadmaps."""
        key = self._generate_key("roadmap", f"{role}:{level}:{horizon}")
        return await self.get(key)

    async def set_roadmap(
        self,
        role: str,
        level: str,
        horizon: str,
        data: Any,
    ) -> None:
        """Store roadmap indefinitely."""
        key = self._generate_key("roadmap", f"{role}:{level}:{horizon}")
        await self.set(key, data, ttl=0)  # No expiration

    # Study material caching
    async def get_study_material(self, skill_name: str) -> Optional[Any]:
        """Cache study materials."""
        key = self._generate_key("study_material", skill_name)
        return await self.get(key)

    async def set_study_material(
        self,
        skill_name: str,
        material: Any,
        ttl: int = 86400 * 30,  # 30 days
    ) -> None:
        """Store study material."""
        key = self._generate_key("study_material", skill_name)
        await self.set(key, material, ttl)

    # Template caching
    async def get_cv_templates(self) -> Optional[Any]:
        """Cache CV templates list."""
        return await self.get("cv_templates:all")

    async def set_cv_templates(self, templates: Any) -> None:
        """Store CV templates."""
        await self.set("cv_templates:all", templates, ttl=86400)

    # Rate limiting helpers
    async def check_rate_limit(
        self,
        key: str,
        max_requests: int,
        window: int,
    ) -> tuple[bool, int]:
        """Check if request is within rate limit."""
        if not self._redis:
            return True, 0

        now = int(time.time())
        window_start = now - window

        pipe = self._redis.pipeline()
        pipe.zremrangebyscore(key, 0, window_start)
        pipe.zcard(key)
        pipe.zadd(key, {str(now): now})
        pipe.expire(key, window)
        _, current_count, _, _ = await pipe.execute()

        if current_count >= max_requests:
            return False, current_count
        return True, current_count

    # Session caching
    async def get_session(self, session_id: str) -> Optional[dict]:
        """Get cached session data."""
        return await self.get(f"session:{session_id}")

    async def set_session(
        self,
        session_id: str,
        data: dict,
        ttl: int = 3600,
    ) -> None:
        """Cache session data."""
        await self.set(f"session:{session_id}", data, ttl)


# Global cache manager instance
cache_manager = CacheManager()
