from fastapi import FastAPI, Request, Depends, HTTPException, BackgroundTasks
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import uvicorn
import logging
from typing import List, Optional
import asyncio
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder

from models.database import engine, HelpRequest, KnowledgeBase, RequestStatus
from services.ai_agent import AIAgent
from sqlalchemy.orm import sessionmaker

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Salon AI Assistant",
    description="An intelligent human-in-the-loop AI reception system",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Setup templates and static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

# Configure database
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Background task for request timeout handling
async def check_request_timeouts(background_tasks: BackgroundTasks):
    """Monitor and handle request timeouts"""
    try:
        db = SessionLocal()
        timeout_threshold = datetime.utcnow() - timedelta(hours=1)
        
        # Find timed-out requests
        pending_requests = db.query(HelpRequest).filter(
            HelpRequest.status == RequestStatus.PENDING.value,
            HelpRequest.created_at < timeout_threshold
        ).all()
        
        for request in pending_requests:
            request.status = RequestStatus.UNRESOLVED.value
            logger.info(f"Request {request.id} marked as unresolved due to timeout")
            
        db.commit()
    except Exception as e:
        logger.error(f"Error in timeout checking: {str(e)}")
    finally:
        db.close()
        
    # Schedule next check
    background_tasks.add_task(check_request_timeouts, background_tasks)

# Startup event to initialize background tasks
@app.on_event("startup")
async def startup_event():
    """Initialize application services"""
    try:
        logger.info("Starting Salon AI Assistant...")
        
        # Initialize database
        Base.metadata.create_all(bind=engine)
        logger.info("Database initialized successfully")
        
        # Start background tasks
        background_tasks = BackgroundTasks()
        background_tasks.add_task(check_request_timeouts, background_tasks)
        logger.info("Background tasks initialized")
        
    except Exception as e:
        logger.error(f"Startup error: {str(e)}")
        raise

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/api/call")
async def receive_call(customer_phone: str, question: str, db: Session = Depends(get_db)):
    agent = AIAgent(db)
    response = agent.handle_call(customer_phone, question)
    return response

@app.get("/api/requests")
async def get_requests(db: Session = Depends(get_db)):
    requests = db.query(HelpRequest).all()
    return requests

@app.post("/api/resolve")
async def resolve_request(request_id: int, answer: str, db: Session = Depends(get_db)):
    agent = AIAgent(db)
    success = agent.resolve_help_request(request_id, answer)
    if success:
        return {"status": "success"}
    raise HTTPException(status_code=404, detail="Request not found")

@app.get("/api/knowledge")
async def get_knowledge(db: Session = Depends(get_db)):
    knowledge = db.query(KnowledgeBase).all()
    return knowledge

# Background task to mark old requests as unresolved
@app.on_event("startup")
@app.on_event("shutdown")
async def check_timeouts(db: Session = Depends(get_db)):
    timeout = datetime.utcnow() - timedelta(hours=24)
    old_requests = db.query(HelpRequest).filter(
        HelpRequest.status == RequestStatus.PENDING.value,
        HelpRequest.created_at < timeout
    ).all()
    
    for request in old_requests:
        request.status = RequestStatus.UNRESOLVED.value
    
    db.commit()

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)