"""Configuration management for the application."""
import os
from typing import Dict, Any
from pydantic import BaseSettings

class Settings(BaseSettings):
    """Application settings with environment variable support."""
    # Application settings
    APP_NAME: str = "Salon AI Assistant"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # LiveKit settings
    LIVEKIT_API_KEY: str = "default_api_key"
    LIVEKIT_API_SECRET: str = "default_api_secret"
    LIVEKIT_HOST: str = "http://localhost:7880"
    
    # Database settings
    DATABASE_URL: str = "sqlite:///./salon.db"
    
    # Security settings
    SECRET_KEY: str = "your-secret-key-here"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Request handling
    REQUEST_TIMEOUT_MINUTES: int = 60
    MAX_RETRIES: int = 3
    
    # Knowledge base settings
    MIN_CONFIDENCE_SCORE: float = 0.8
    CACHE_TTL_SECONDS: int = 300
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# Initialize settings
settings = Settings()

# Salon business configuration
SALON_CONFIG: Dict[str, Any] = {
    "name": "Elegant Beauty Salon",
    "hours": {
        "monday": {"open": "09:00", "close": "19:00"},
        "tuesday": {"open": "09:00", "close": "19:00"},
        "wednesday": {"open": "09:00", "close": "19:00"},
        "thursday": {"open": "09:00", "close": "19:00"},
        "friday": {"open": "09:00", "close": "20:00"},
        "saturday": {"open": "10:00", "close": "18:00"},
        "sunday": "Closed"
    },
    "services": {
        "haircut": {"price": "$30-$60", "duration": "30-45 mins"},
        "color": {"price": "$80-$200", "duration": "2-3 hours"},
        "styling": {"price": "$40-$80", "duration": "45-60 mins"},
        "manicure": {"price": "$25-$45", "duration": "30-45 mins"},
        "pedicure": {"price": "$35-$55", "duration": "45-60 mins"}
    },
    "contact": {
        "phone": "555-0123",
        "email": "info@elegantbeauty.com",
        "instagram": "@elegantbeauty"
    }
}