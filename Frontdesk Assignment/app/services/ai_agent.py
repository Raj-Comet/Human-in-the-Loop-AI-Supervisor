import os
from livekit import api
import openai
from typing import Dict, List, Optional, Tuple
from .database import KnowledgeBase, HelpRequest, RequestStatus
from sqlalchemy.orm import Session
from datetime import datetime
import logging
import json
from fastapi import HTTPException
import asyncio
from concurrent.futures import ThreadPoolExecutor

class AIAgent:
    def __init__(self, db: Session):
        """
        Initialize the AI Agent with enhanced capabilities.
        
        Args:
            db (Session): Database session for persistence
        """
        self.db = db
        # Enhanced business information with rich details
        self.salon_info = {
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
            "address": {
                "street": "123 Beauty Lane",
                "city": "Fashion City",
                "state": "FC",
                "zip": "12345"
            },
            "contact": {
                "phone": "555-0123",
                "email": "info@elegantbeauty.com",
                "instagram": "@elegantbeauty"
            },
            "special_features": [
                "Free WiFi",
                "Complimentary Beverages",
                "Private Parking"
            ]
        }
        
        # Initialize LiveKit client with enhanced error handling
        self.setup_livekit()
        
        # Initialize knowledge base cache
        self.knowledge_cache = {}
        self.cache_last_updated = None
        self.cache_ttl = 300  # 5 minutes
        
        # Setup logging
        self.setup_logging()
        self.livekit_api_secret = os.getenv("LIVEKIT_API_SECRET", "default_api_secret")
        self.room_client = api.RoomServiceClient(
            self.livekit_api_key,
            self.livekit_api_secret,
            "http://localhost:7880"
        )

    def check_knowledge_base(self, question: str) -> tuple[bool, str]:
        # Check if we have an answer in the knowledge base
        knowledge = self.db.query(KnowledgeBase).filter(
            KnowledgeBase.question.ilike(f"%{question}%")
        ).first()
        
        if knowledge:
            return True, knowledge.answer
        return False, ""

    def create_help_request(self, customer_phone: str, question: str) -> HelpRequest:
        help_request = HelpRequest(
            customer_phone=customer_phone,
            question=question,
            status=RequestStatus.PENDING.value
        )
        self.db.add(help_request)
        self.db.commit()
        self.db.refresh(help_request)
        return help_request

    def handle_call(self, customer_phone: str, question: str) -> dict:
        # First check if we know the answer
        knows_answer, answer = self.check_knowledge_base(question)
        
        if knows_answer:
            return {
                "status": "success",
                "response": answer,
                "escalated": False
            }
        
        # If we don't know, create a help request
        help_request = self.create_help_request(customer_phone, question)
        
        # Simulate notifying supervisor (in real app, would send SMS/email)
        print(f"[SUPERVISOR NOTIFICATION] New help request #{help_request.id}")
        print(f"Question from {customer_phone}: {question}")
        
        return {
            "status": "escalated",
            "response": "Let me check with my supervisor and get back to you.",
            "request_id": help_request.id,
            "escalated": True
        }

    def update_knowledge_base(self, question: str, answer: str):
        # Add new knowledge to the database
        knowledge = KnowledgeBase(
            question=question,
            answer=answer
        )
        self.db.add(knowledge)
        self.db.commit()
        self.db.refresh(knowledge)
        return knowledge

    def resolve_help_request(self, request_id: int, answer: str):
        help_request = self.db.query(HelpRequest).filter(HelpRequest.id == request_id).first()
        if help_request:
            help_request.status = RequestStatus.RESOLVED.value
            help_request.supervisor_response = answer
            help_request.resolved_at = datetime.utcnow()
            
            # Update knowledge base
            self.update_knowledge_base(help_request.question, answer)
            
            # Simulate calling back the customer
            print(f"[CUSTOMER CALLBACK] To: {help_request.customer_phone}")
            print(f"Answer: {answer}")
            
            self.db.commit()
            return True
        return False