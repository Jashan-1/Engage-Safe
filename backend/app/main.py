from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import time
from datetime import datetime
import logging

from .api.endpoints import router
from .api.middleware import api_key_middleware, custom_rate_limit_handler
from .utils.usage_tracker import get_usage_tracker


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Application metadata
APP_VERSION = "1.0.0"
APP_TITLE = "TCPA Compliance API"
APP_DESCRIPTION = """
## TCPA Compliance API

This API provides TCPA quiet hours compliance checking for US phone numbers.

### Features:
- **Quiet Hours Checking**: Check if calling/texting is allowed based on state regulations
- **Timezone Support**: Automatic DST handling with ZIP code prioritized over area code
- **Rate Limiting**: 100 requests per minute per API key
- **Usage Tracking**: Monitor API usage and statistics
- **High Performance**: O(1) lookups for quiet hours data

### Authentication:
Include your API key in the `X-API-Key` header or as a query parameter.

### Rate Limits:
- Demo/Test keys: 50-100 requests per minute
- Production keys: 1000+ requests per minute

### Example Usage:
```bash
curl -X POST "http://localhost:8000/check-compliance" \\
  -H "X-API-Key: demo_key_123" \\
  -H "Content-Type: application/json" \\
  -d '{
    "phone_number": "2125551234",
    "zip_code": "10001",
    "area_code": "212"
  }'
```
"""

# Create FastAPI application
app = FastAPI(
    title=APP_TITLE,
    description=APP_DESCRIPTION,
    version=APP_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add custom API key middleware
app.middleware("http")(api_key_middleware)

# Include API routes
app.include_router(router, prefix="/api/v1", tags=["compliance"])

# Root endpoint
@app.get("/", tags=["root"])
async def root():
    """Root endpoint with API information"""
    return {
        "name": APP_TITLE,
        "version": APP_VERSION,
        "description": "TCPA Compliance API for checking quiet hours regulations",
        "docs": "/docs",
        "health": "/api/v1/health",
        "timestamp": datetime.now().isoformat()
    }


# Custom exception handlers
@app.exception_handler(RateLimitExceeded)
async def rate_limit_exception_handler(request: Request, exc: RateLimitExceeded):
    """Handle rate limit exceeded errors"""
    return await custom_rate_limit_handler(request, exc)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": "http_error",
            "message": exc.detail,
            "status_code": exc.status_code,
            "timestamp": datetime.now().isoformat(),
            "path": str(request.url.path)
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    
    return JSONResponse(
        status_code=500,
        content={
            "error": "internal_error",
            "message": "An unexpected error occurred",
            "timestamp": datetime.now().isoformat(),
            "path": str(request.url.path)
        }
    )


# Startup and shutdown events
@app.on_event("startup")
async def startup_event():
    """Initialize application on startup"""
    logger.info(f"Starting {APP_TITLE} v{APP_VERSION}")
    
    # Initialize usage tracker
    usage_tracker = get_usage_tracker()
    
    # Schedule cleanup task (in production, use a proper scheduler)
    logger.info("Application startup complete")


@app.on_event("shutdown")
async def shutdown_event():
    """Clean up on shutdown"""
    logger.info("Shutting down application")
    
    # Clean up old data
    usage_tracker = get_usage_tracker()
    usage_tracker.cleanup_old_data()
    
    logger.info("Application shutdown complete")


# Development server startup
if __name__ == "__main__":
    import uvicorn
    
    print(f"🚀 Starting {APP_TITLE} v{APP_VERSION}")
    print(f"📚 API Documentation: http://localhost:8000/docs")
    print(f"🔍 Health Check: http://localhost:8000/api/v1/health")
    print(f"📊 Dashboard: streamlit run dashboard/streamlit_app.py")
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
