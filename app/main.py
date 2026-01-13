"""
Saber BI 2.0 - Main FastAPI Application
Geospatial Sports Infrastructure Analytics Platform
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from config.settings import settings
from app.utils.logging_config import setup_logging
from app.utils.error_handler import global_exception_handler
from app.middleware.security_headers import SecurityHeadersMiddleware
from app.middleware.rate_limiter import RateLimitMiddleware
from app.middleware.audit_logger import AuditLoggerMiddleware
import logging

# Initialize logging
logger = setup_logging()

# Create FastAPI application
app = FastAPI(
    title=settings.APP_TITLE,
    version="2.0.0",
    description="Full-stack geospatial analytics platform for sports facility management",
    debug=settings.DEBUG
)

# CORS Middleware (must be first)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "Accept", "X-Request-ID"],
    max_age=3600
)

# Security Headers Middleware
app.add_middleware(SecurityHeadersMiddleware)

# Rate Limiting Middleware
app.add_middleware(RateLimitMiddleware)

# Audit Logging Middleware
app.add_middleware(AuditLoggerMiddleware)

# Global Exception Handler
app.add_exception_handler(Exception, global_exception_handler)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")


# Health Check Endpoint
@app.get("/health/", tags=["Health"])
async def health_check():
    """Health check endpoint for monitoring."""
    return {"status": "healthy", "version": "2.0.0"}


# Root Endpoint
@app.get("/", response_class=HTMLResponse, tags=["Root"])
async def root():
    """Serve the main application page."""
    try:
        with open("frontend/index.html", "r") as f:
            return HTMLResponse(content=f.read())
    except FileNotFoundError:
        return HTMLResponse(
            content="<h1>Saber BI 2.0</h1><p>Frontend not yet deployed. API is running at /docs</p>",
            status_code=200
        )


# Startup Event
@app.on_event("startup")
async def startup_event():
    """Application startup tasks."""
    logger.info(f"Starting {settings.APP_TITLE}")
    logger.info(f"Debug mode: {settings.DEBUG}")
    logger.info(f"Allowed origins: {settings.allowed_origins_list}")


# Shutdown Event
@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown tasks."""
    logger.info("Shutting down application")


# API Routes will be included here
# from app.routers import auth, facilities, catchment, data, dashboard
# app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
# app.include_router(facilities.router, prefix="/facilities", tags=["Facilities"])
# app.include_router(catchment.router, prefix="/catchment", tags=["Catchment"])
# app.include_router(data.router, prefix="/data", tags=["Data Management"])
# app.include_router(dashboard.router, prefix="/dashboards", tags=["Dashboards"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )
