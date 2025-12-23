"""
Redis Caching Layer for API Responses
Provides fast response for repeated queries (60-100x speedup)
"""

import redis
import json
import hashlib
from functools import wraps
from config import (
    REDIS_ENABLED, REDIS_HOST, REDIS_PORT, REDIS_DB,
    CACHE_TTL, CACHE_KEY_PREFIX, LOG_CACHE_HITS
)

class CacheManager:
    def __init__(self):
        self.enabled = REDIS_ENABLED
        self.redis_client = None
        self.hits = 0
        self.misses = 0
        
        if self.enabled:
            try:
                self.redis_client = redis.Redis(
                    host=REDIS_HOST,
                    port=REDIS_PORT,
                    db=REDIS_DB,
                    decode_responses=True,
                    socket_connect_timeout=5,
                    socket_keepalive=True
                )
                # Test connection
                self.redis_client.ping()
                print("✅ Redis cache connected successfully")
            except Exception as e:
                print(f"⚠️ Redis connection failed: {e}")
                print("   Continuing without caching...")
                self.enabled = False
    
    def _generate_key(self, text: str, mode: str, tone: str = "neutral", academic: bool = False) -> str:
        """Generate a cache key from text, mode, tone, and academic flag"""
        # Hash the text to keep keys reasonable length
        text_hash = hashlib.md5(text.encode()).hexdigest()
        academic_suffix = ":academic" if academic else ""
        key = f"{CACHE_KEY_PREFIX}{mode}:{tone}:{text_hash}{academic_suffix}"
        return key
    
    def get(self, text: str, mode: str, tone: str = "neutral", academic: bool = False) -> dict | None:
        """Try to get a cached result"""
        if not self.enabled or not self.redis_client:
            return None
        
        try:
            key = self._generate_key(text, mode, tone, academic)
            cached = self.redis_client.get(key)
            
            if cached:
                self.hits += 1
                if LOG_CACHE_HITS:
                    mode_str = f"{mode}/{tone}" + (" (thesis)" if academic else "")
                    print(f"🔄 Cache HIT for {mode_str} mode (hits: {self.hits})")
                return json.loads(cached)
            else:
                self.misses += 1
                return None
        except Exception as e:
            print(f"⚠️ Cache read error: {e}")
            return None
    
    def set(self, text: str, mode: str, tone: str = "neutral", academic: bool = False, result: str = "") -> bool:
        """Cache a result"""
        if not self.enabled or not self.redis_client:
            return False
        
        try:
            key = self._generate_key(text, mode, tone, academic)
            data = {
                "humanized_text": result,
                "mode": mode,
                "tone": tone,
                "academic": academic,
                "cached": True
            }
            self.redis_client.setex(
                key,
                CACHE_TTL,
                json.dumps(data)
            )
            if LOG_CACHE_HITS:
                mode_str = f"{mode}/{tone}" + (" (thesis)" if academic else "")
                print(f"💾 Cached result for {mode_str} mode (TTL: {CACHE_TTL}s)")
            return True
        except Exception as e:
            print(f"⚠️ Cache write error: {e}")
            return False
    
    def clear(self, pattern: str = "*") -> int:
        """Clear cache by pattern (default: all)"""
        if not self.enabled or not self.redis_client:
            return 0
        
        try:
            full_pattern = f"{CACHE_KEY_PREFIX}{pattern}"
            keys = self.redis_client.keys(full_pattern)
            if keys:
                deleted = self.redis_client.delete(*keys)
                print(f"🧹 Cleared {deleted} cache entries")
                return deleted
            return 0
        except Exception as e:
            print(f"⚠️ Cache clear error: {e}")
            return 0
    
    def stats(self) -> dict:
        """Get cache statistics"""
        total = self.hits + self.misses
        hit_rate = (self.hits / total * 100) if total > 0 else 0
        return {
            "enabled": self.enabled,
            "hits": self.hits,
            "misses": self.misses,
            "total": total,
            "hit_rate": f"{hit_rate:.1f}%"
        }
    
    def health(self) -> bool:
        """Check if cache is healthy"""
        if not self.enabled:
            return True  # Caching disabled is "healthy"
        
        try:
            self.redis_client.ping()
            return True
        except:
            return False

# Global cache instance
cache_manager = CacheManager()

def cached_response(func):
    """Decorator to cache API responses"""
    @wraps(func)
    async def wrapper(self, text: str, mode: str = "Basic", tone: str = "neutral", academic: bool = False):
        # Try cache first
        cached_result = cache_manager.get(text, mode, tone, academic)
        if cached_result:
            return cached_result["humanized_text"]
        
        # Cache miss - call function
        result = await func(self, text, mode, tone=tone, academic=academic)
        
        # Store in cache for next time
        cache_manager.set(text, mode, tone, academic, result)
        
        return result
    return wrapper
