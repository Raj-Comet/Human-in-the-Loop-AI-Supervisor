"""
Start script for the Salon AI Assistant application.
Handles database initialization and server startup.
"""
import os
import sys
import uvicorn
from pathlib import Path

def init_database():
    """Initialize the database with required tables."""
    try:
        from app.db.database import engine
        from app.models.help_request import Base
        Base.metadata.create_all(bind=engine)
        print("✅ Database initialized successfully")
    except Exception as e:
        print(f"❌ Database initialization failed: {str(e)}")
        sys.exit(1)

def check_environment():
    """Check if all required environment variables are set."""
    required_vars = [
        'LIVEKIT_API_KEY',
        'LIVEKIT_API_SECRET',
        'LIVEKIT_HOST'
    ]
    
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    
    if missing_vars:
        print("❌ Missing required environment variables:")
        for var in missing_vars:
            print(f"  - {var}")
        print("\nPlease set these variables in a .env file or environment.")
        sys.exit(1)
    
    print("✅ Environment variables validated")

def main():
    """Main entry point for starting the application."""
    print("\n🤖 Starting Salon AI Assistant...\n")
    
    # Check environment
    check_environment()
    
    # Initialize database
    init_database()
    
    print("\n🚀 Starting server...")
    
    # Start the server
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

if __name__ == "__main__":
    main()