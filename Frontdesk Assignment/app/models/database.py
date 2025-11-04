from sqlalchemy import (
    create_engine, Column, Integer, String, DateTime, 
    Enum, Text, ForeignKey, Float, JSON, Boolean
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, validates
from sqlalchemy.schema import Index
import enum
from datetime import datetime
import json
from typing import Dict, Any

Base = declarative_base()

class RequestStatus(enum.Enum):
    PENDING = "pending"
    RESOLVED = "resolved"
    UNRESOLVED = "unresolved"
    ESCALATED = "escalated"
    IN_PROGRESS = "in_progress"

class RequestPriority(enum.Enum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    URGENT = 4
    CRITICAL = 5

class HelpRequest(Base):
    """
    Model for help requests from customers that need supervisor attention.
    Includes advanced tracking and analytics capabilities.
    """
    __tablename__ = "help_requests"
    
    id = Column(Integer, primary_key=True, index=True)
    customer_phone = Column(String(20), index=True, nullable=False)
    question = Column(Text, nullable=False)
    status = Column(
        String(20),
        default=RequestStatus.PENDING.value,
        nullable=False
    )
    priority = Column(
        Integer,
        default=RequestPriority.MEDIUM.value,
        nullable=False
    )
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)
    
    # Analytics and Tracking
    attempt_count = Column(Integer, default=0)
    response_time = Column(Float, nullable=True)  # in seconds
    escalation_level = Column(Integer, default=0)
    
    # Relationships
    knowledge_entry_id = Column(Integer, ForeignKey('knowledge_base.id'), nullable=True)
    knowledge_entry = relationship("KnowledgeBase", back_populates="help_requests")
    
    # Additional Data
    metadata = Column(JSON, default=lambda: {})
    tags = Column(JSON, default=lambda: [])
    
    # Indexes for common queries
    __table_args__ = (
        Index('idx_status_created', status, created_at),
        Index('idx_priority_status', priority, status),
    )
    
    @validates('status')
    def validate_status(self, key, status):
        if status not in [e.value for e in RequestStatus]:
            raise ValueError(f"Invalid status: {status}")
        return status
    
    @validates('priority')
    def validate_priority(self, key, priority):
        if priority not in range(1, 6):
            raise ValueError(f"Priority must be between 1 and 5")
        return priority
        
    def to_dict(self) -> Dict[str, Any]:
        """Convert the request to a dictionary for API responses"""
        return {
            'id': self.id,
            'customer_phone': self.customer_phone,
            'question': self.question,
            'status': self.status,
            'priority': self.priority,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'resolved_at': self.resolved_at.isoformat() if self.resolved_at else None,
            'response_time': self.response_time,
            'metadata': self.metadata,
            'tags': self.tags
        }
    created_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime, nullable=True)
    supervisor_response = Column(Text, nullable=True)

class KnowledgeBase(Base):
    __tablename__ = "knowledge_base"
    
    id = Column(Integer, primary_key=True, index=True)
    question = Column(Text)
    answer = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

# Database initialization
SQLALCHEMY_DATABASE_URL = "sqlite:///./salon.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
Base.metadata.create_all(bind=engine)