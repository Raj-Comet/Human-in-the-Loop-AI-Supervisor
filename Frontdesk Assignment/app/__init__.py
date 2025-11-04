"""
Salon AI Assistant
----------------

A human-in-the-loop AI reception system for managing customer inquiries.

Features:
- LiveKit integration for real-time communication
- Intelligent request escalation
- Knowledge base learning
- Supervisor dashboard
"""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from .core.config import settings

__version__ = settings.APP_VERSION

def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title=settings.APP_NAME,
        description=__doc__,
        version=__version__,
        docs_url="/api/docs",
        redoc_url="/api/redoc"
    )
    
    # Configure static files and templates
    app.mount("/static", StaticFiles(directory="app/static"), name="static")
    templates = Jinja2Templates(directory="app/templates")
    
    # Import and include routers
    from .api.routes import router as api_router
    app.include_router(api_router, prefix="/api/v1")
    
    return app