"""Knowledge base model for storing learned responses."""
from datetime import datetime
from typing import Dict, Any, List

from sqlalchemy import Column, Integer, String, DateTime, Text, JSON, Float
from sqlalchemy.orm import relationship

from ..db.database import Base

class KnowledgeBase(Base):
    """Model for storing learned responses and information."""
    __tablename__ = "knowledge_base"
    
    id = Column(Integer, primary_key=True, index=True)
    question = Column(Text, nullable=False)
    answer = Column(Text, nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Analytics
    usage_count = Column(Integer, default=0)
    confidence_score = Column(Float, default=1.0)
    
    # Metadata
    category = Column(String(50), nullable=True)
    tags = Column(JSON, default=lambda: [])
    metadata = Column(JSON, default=lambda: {})
    
    # Relationships
    help_requests = relationship("HelpRequest", back_populates="knowledge_entry")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert the knowledge base entry to a dictionary."""
        return {
            'id': self.id,
            'question': self.question,
            'answer': self.answer,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'usage_count': self.usage_count,
            'confidence_score': self.confidence_score,
            'category': self.category,
            'tags': self.tags,
            'metadata': self.metadata
        }
    
    def increment_usage(self) -> None:
        """Increment the usage count of this knowledge base entry."""
        self.usage_count += 1
    
    def update_confidence(self, new_score: float) -> None:
        """Update the confidence score of this knowledge base entry."""
        if not 0 <= new_score <= 1:
            raise ValueError("Confidence score must be between 0 and 1")
        self.confidence_score = new_score