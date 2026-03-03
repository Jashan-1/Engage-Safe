from fastapi import HTTPException, Request, status
from fastapi.security import APIKeyHeader
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from typing import Callable
import time

from ..utils.usage_tracker import get_usage_tracker


# Initialize rate limiter
def get_api_key_identifier(request: Request) -> str:
    """Get API key from request for rate limiting"""
    # Try to get API key from header first
    api_key = request.headers.get("X-API-Key")
    if not api_key:
        # Try to get from query parameter
        api_key = request.query_params.get("api_key")
    
    # If no API key, fall back to IP address
    if not api_key:
        return get_remote_address(request)
    
    return f"api_key:{api_key}"


# Create limiter instance
limiter = Limiter(key_func=get_api_key_identifier)

# API Key security
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


# Valid API keys (in production, this should come from database or secure storage)
VALID_API_KEYS = {
    "demo_key_123": {"name": "Demo Key", "rate_limit": 100},
    "test_key_456": {"name": "Test Key", "rate_limit": 50},
    "beta_key_789": {"name": "Beta Key", "rate_limit": 200},
    "prod_key_abc": {"name": "Production Key", "rate_limit": 1000},
}


async def verify_api_key(request: Request) -> str:
    """Verify API key and return the key if valid"""
    # Try to get API key from header
    api_key = request.headers.get("X-API-Key")
    
    # If not in header, try query parameter
    if not api_key:
        api_key = request.query_params.get("api_key")
    
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key required. Provide it in 'X-API-Key' header or 'api_key' query parameter.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Check if API key is valid
    if api_key not in VALID_API_KEYS:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Register API key with usage tracker if not already registered
    usage_tracker = get_usage_tracker()
    key_info = VALID_API_KEYS[api_key]
    usage_tracker.register_api_key(api_key, key_info["rate_limit"])
    
    return api_key


async def api_key_middleware(request: Request, call_next: Callable):
    """Middleware to verify API key and track usage"""
    # Skip authentication for health endpoint, root, and public docs
    if request.url.path in ["/health", "/api/v1/health", "/", "/docs", "/openapi.json", "/redoc"]:
        return await call_next(request)
    
    try:
        # Verify API key
        api_key = await verify_api_key(request)
        
        # Add API key to request state for use in endpoints
        request.state.api_key = api_key
        
        # Check rate limiting using our custom tracker
        usage_tracker = get_usage_tracker()
        if usage_tracker.is_rate_limited(api_key):
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Rate limit exceeded for API key. Maximum {VALID_API_KEYS[api_key]['rate_limit']} requests per minute.",
                headers={
                    "Retry-After": "60",
                    "X-RateLimit-Limit": str(VALID_API_KEYS[api_key]["rate_limit"]),
                    "X-RateLimit-Remaining": "0",
                    "X-RateLimit-Reset": str(int(time.time()) + 60)
                }
            )
        
        # Process the request
        response = await call_next(request)
        
        # Record successful request
        usage_tracker = get_usage_tracker()
        endpoint = f"{request.method} {request.url.path}"
        usage_tracker.record_request(api_key, "success", endpoint)
        
        # Add rate limit headers
        rate_limit_info = usage_tracker.get_rate_limit_info(api_key)
        response.headers["X-RateLimit-Limit"] = str(rate_limit_info["rate_limit"])
        response.headers["X-RateLimit-Remaining"] = str(rate_limit_info["remaining"])
        response.headers["X-RateLimit-Reset"] = rate_limit_info["reset_time"]
        
        return response
        
    except HTTPException as e:
        # Record failed request
        if hasattr(request.state, 'api_key'):
            usage_tracker = get_usage_tracker()
            endpoint = f"{request.method} {request.url.path}"
            usage_tracker.record_request(request.state.api_key, "error", endpoint)
        raise e
    except Exception as e:
        # Record error
        if hasattr(request.state, 'api_key'):
            usage_tracker = get_usage_tracker()
            endpoint = f"{request.method} {request.url.path}"
            usage_tracker.record_request(request.state.api_key, "error", endpoint)
        
        # Re-raise as HTTP exception
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Internal server error"
        )


def get_api_key_info(api_key: str) -> dict:
    """Get information about an API key"""
    return VALID_API_KEYS.get(api_key, {})


def is_valid_api_key(api_key: str) -> bool:
    """Check if API key is valid"""
    return api_key in VALID_API_KEYS


def add_api_key(api_key: str, name: str, rate_limit: int = 100) -> bool:
    """Add a new API key (for admin use)"""
    if api_key in VALID_API_KEYS:
        return False
    
    VALID_API_KEYS[api_key] = {"name": name, "rate_limit": rate_limit}
    
    # Register with usage tracker
    usage_tracker = get_usage_tracker()
    usage_tracker.register_api_key(api_key, rate_limit)
    
    return True


def remove_api_key(api_key: str) -> bool:
    """Remove an API key (for admin use)"""
    if api_key not in VALID_API_KEYS:
        return False
    
    del VALID_API_KEYS[api_key]
    return True


def update_api_key_rate_limit(api_key: str, rate_limit: int) -> bool:
    """Update rate limit for an API key"""
    if api_key not in VALID_API_KEYS:
        return False
    
    VALID_API_KEYS[api_key]["rate_limit"] = rate_limit
    
    # Update in usage tracker
    usage_tracker = get_usage_tracker()
    usage_tracker.register_api_key(api_key, rate_limit)
    
    return True


# Custom exception handler for rate limiting
async def custom_rate_limit_handler(request: Request, exc: RateLimitExceeded):
    """Custom handler for rate limit exceeded"""
    # Try to get API key from request
    api_key = None
    try:
        api_key = await verify_api_key(request)
    except:
        pass
    
    # Get rate limit info
    rate_limit_info = {}
    if api_key:
        usage_tracker = get_usage_tracker()
        rate_limit_info = usage_tracker.get_rate_limit_info(api_key)
    
    raise HTTPException(
        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
        detail={
            "error": "rate_limit_exceeded",
            "message": str(exc.detail),
            "rate_limit": rate_limit_info.get("rate_limit", 0),
            "current_usage": rate_limit_info.get("current_usage", 0),
            "reset_time": rate_limit_info.get("reset_time", "")
        }
    )
