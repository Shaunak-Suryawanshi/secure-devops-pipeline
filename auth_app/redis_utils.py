import redis
from django.conf import settings
from django.http import JsonResponse
import logging

logger = logging.getLogger(__name__)


class RedisClient:
    """
    Singleton Redis client for rate limiting and security features.
    """
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            try:
                cls._instance.client = redis.Redis(
                    host=settings.REDIS_HOST,
                    port=settings.REDIS_PORT,
                    db=settings.REDIS_DB,
                    decode_responses=True,
                    socket_connect_timeout=5,
                    socket_timeout=5
                )
                # Test connection
                cls._instance.client.ping()
                logger.info("Redis connection established successfully")
            except (redis.ConnectionError, Exception) as e:
                # If Redis is not available, we'll use a fallback
                cls._instance.client = None
                logger.warning(f"Redis not available: {e}. Rate limiting will be disabled.")
        return cls._instance
    
    def get_client(self):
        """Get Redis client instance."""
        return self.client
    
    def is_available(self):
        """Check if Redis is available."""
        return self.client is not None


def get_redis_key(prefix, identifier):
    """
    Generate a Redis key with prefix and identifier.
    Example: rate_limit:login:192.168.1.1
    """
    return f"{prefix}:{identifier}"


def check_rate_limit(identifier, max_attempts, period, prefix='rate_limit'):
    """
    Check if the identifier has exceeded the rate limit.
    
    Args:
        identifier: Unique identifier (IP address, username, etc.)
        max_attempts: Maximum number of attempts allowed
        period: Time period in seconds
        prefix: Key prefix for Redis
    
    Returns:
        tuple: (is_allowed, remaining_attempts, retry_after)
    """
    redis_client = RedisClient().get_client()
    
    if redis_client is None:
        # If Redis is not available, allow the request (fallback)
        return True, max_attempts, 0
    
    key = get_redis_key(prefix, identifier)
    
    try:
        # Get current count
        current_count = redis_client.get(key)
        
        if current_count is None:
            # First request
            redis_client.setex(key, period, 1)
            return True, max_attempts - 1, 0
        else:
            current_count = int(current_count)
            
            if current_count >= max_attempts:
                # Rate limit exceeded
                ttl = redis_client.ttl(key)
                return False, 0, ttl
            else:
                # Increment count
                redis_client.incr(key)
                remaining = max_attempts - (current_count + 1)
                return True, remaining, 0
    except redis.RedisError:
        # On Redis error, allow request (fail-open)
        return True, max_attempts, 0


def increment_counter(identifier, prefix='counter'):
    """
    Increment a counter without expiration.
    Used for tracking total failed attempts.
    """
    redis_client = RedisClient().get_client()
    
    if redis_client is None:
        return 0
    
    key = get_redis_key(prefix, identifier)
    
    try:
        return redis_client.incr(key)
    except redis.RedisError:
        return 0


def set_block(identifier, duration, prefix='block'):
    """
    Block an identifier for a specified duration.
    """
    redis_client = RedisClient().get_client()
    
    if redis_client is None:
        return False
    
    key = get_redis_key(prefix, identifier)
    
    try:
        redis_client.setex(key, duration, 1)
        return True
    except redis.RedisError:
        return False


def is_blocked(identifier, prefix='block'):
    """
    Check if an identifier is currently blocked.
    """
    redis_client = RedisClient().get_client()
    
    if redis_client is None:
        return False, 0
    
    key = get_redis_key(prefix, identifier)
    
    try:
        blocked = redis_client.exists(key)
        if blocked:
            ttl = redis_client.ttl(key)
            return True, ttl
        return False, 0
    except redis.RedisError:
        return False, 0


def get_failed_attempts(identifier, prefix='failed_attempts'):
    """
    Get the number of failed attempts for an identifier.
    """
    redis_client = RedisClient().get_client()
    
    if redis_client is None:
        return 0
    
    key = get_redis_key(prefix, identifier)
    
    try:
        count = redis_client.get(key)
        return int(count) if count else 0
    except redis.RedisError:
        return 0


def increment_failed_attempts(identifier, prefix='failed_attempts'):
    """
    Increment failed attempts counter with TTL.
    """
    redis_client = RedisClient().get_client()
    
    if redis_client is None:
        return 0
    
    key = get_redis_key(prefix, identifier)
    
    try:
        # Set with 1 hour TTL
        count = redis_client.incr(key)
        redis_client.expire(key, 3600)
        return count
    except redis.RedisError:
        return 0


def reset_failed_attempts(identifier, prefix='failed_attempts'):
    """
    Reset failed attempts counter.
    """
    redis_client = RedisClient().get_client()
    
    if redis_client is None:
        return False
    
    key = get_redis_key(prefix, identifier)
    
    try:
        redis_client.delete(key)
        return True
    except redis.RedisError:
        return False
