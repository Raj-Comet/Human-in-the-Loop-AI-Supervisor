from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from datetime import datetime, timedelta
from ..models.database import HelpRequest, KnowledgeBase, RequestStatus
from ..services.ai_agent import AIAgent
from ..db.database import get_db
from pydantic import BaseModel, Field
import logging

router = APIRouter(prefix="/api/v1")
logger = logging.getLogger(__name__)

class HelpRequestCreate(BaseModel):
    """Schema for creating a help request"""
    customer_phone: str = Field(..., example="555-0123")
    question: str = Field(..., example="What are your opening hours?")
    priority: Optional[int] = Field(default=2, ge=1, le=5)
    
    class Config:
        schema_extra = {
            "example": {
                "customer_phone": "555-0123",
                "question": "What are your opening hours?",
                "priority": 2
            }
        }

class HelpRequestResponse(BaseModel):
    """Schema for help request responses"""
    id: int
    customer_phone: str
    question: str
    status: str
    priority: int
    created_at: datetime
    resolved_at: Optional[datetime]
    response_time: Optional[float]
    
    class Config:
        orm_mode = True

@router.post("/requests/", response_model=HelpRequestResponse, status_code=201,
            summary="Create a new help request",
            description="Create a new help request when AI needs supervisor assistance")
async def create_request(request: HelpRequestCreate, db: Session = Depends(get_db)):
    """
    Create a new help request with the following fields:
    
    - **customer_phone**: Customer's contact number
    - **question**: The question that needs supervisor attention
    - **priority**: Request priority (1-5, default: 2)
    """
    try:
        help_request = HelpRequest(
            customer_phone=request.customer_phone,
            question=request.question,
            priority=request.priority,
            created_at=datetime.utcnow()
        )
        db.add(help_request)
        await db.flush()
        return help_request
    except Exception as e:
        logger.error(f"Error creating help request: {str(e)}")
        raise HTTPException(status_code=500, detail="Could not create help request")

@router.get("/requests/", response_model=List[HelpRequestResponse],
           summary="List all help requests",
           description="Get a list of all help requests with optional filtering")
async def list_requests(
    status: Optional[str] = Query(None, description="Filter by status"),
    priority: Optional[int] = Query(None, ge=1, le=5, description="Filter by priority"),
    limit: int = Query(10, le=100, description="Maximum number of requests to return"),
    offset: int = Query(0, description="Number of requests to skip"),
    db: Session = Depends(get_db)
):
    """
    Retrieve a list of help requests with optional filters:
    
    - **status**: Filter by request status
    - **priority**: Filter by priority level (1-5)
    - **limit**: Maximum number of requests to return
    - **offset**: Number of requests to skip for pagination
    """
    query = db.query(HelpRequest)
    
    if status:
        query = query.filter(HelpRequest.status == status)
    if priority:
        query = query.filter(HelpRequest.priority == priority)
        
    total = query.count()
    requests = query.offset(offset).limit(limit).all()
    
    return {
        "total": total,
        "requests": requests,
        "limit": limit,
        "offset": offset
    }

@router.get("/analytics/", 
           summary="Get system analytics",
           description="Retrieve system performance metrics and statistics")
async def get_analytics(db: Session = Depends(get_db)):
    """
    Get system analytics including:
    
    - Request volume
    - Response times
    - Resolution rates
    - Knowledge base statistics
    """
    try:
        # Calculate analytics
        total_requests = db.query(HelpRequest).count()
        resolved_requests = db.query(HelpRequest).filter(
            HelpRequest.status == RequestStatus.RESOLVED.value
        ).count()
        
        # Average response time
        avg_response_time = db.query(func.avg(HelpRequest.response_time))\
            .filter(HelpRequest.response_time.isnot(None))\
            .scalar()
        
        # Knowledge base size
        kb_entries = db.query(KnowledgeBase).count()
        
        return {
            "total_requests": total_requests,
            "resolved_requests": resolved_requests,
            "resolution_rate": (resolved_requests / total_requests * 100) if total_requests > 0 else 0,
            "avg_response_time": avg_response_time or 0,
            "kb_entries": kb_entries,
            "timestamp": datetime.utcnow()
        }
    except Exception as e:
        logger.error(f"Error generating analytics: {str(e)}")
        raise HTTPException(status_code=500, detail="Could not generate analytics")