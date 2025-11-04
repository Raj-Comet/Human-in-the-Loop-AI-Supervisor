"""Test cases for the AI agent."""
import pytest
from datetime import datetime
from app.services.ai_agent import AIAgent
from app.models.help_request import HelpRequest, RequestStatus
from app.models.knowledge_base import KnowledgeBase

def test_ai_agent_initialization(db_session):
    """Test AI agent initialization."""
    agent = AIAgent(db_session)
    assert agent.db == db_session
    assert agent.salon_info is not None
    assert "name" in agent.salon_info

@pytest.mark.asyncio
async def test_handle_known_question(db_session):
    """Test handling a question that exists in knowledge base."""
    # Setup
    agent = AIAgent(db_session)
    kb_entry = KnowledgeBase(
        question="What are your opening hours?",
        answer="We are open Monday to Saturday, 9 AM to 7 PM"
    )
    db_session.add(kb_entry)
    db_session.commit()

    # Test
    response, needs_escalation = await agent.handle_call(
        "555-1234",
        "What are your opening hours?"
    )
    
    assert not needs_escalation
    assert "9 AM to 7 PM" in response

@pytest.mark.asyncio
async def test_handle_unknown_question(db_session):
    """Test handling a question that needs escalation."""
    # Setup
    agent = AIAgent(db_session)
    
    # Test
    response, needs_escalation = await agent.handle_call(
        "555-1234",
        "Do you offer loyalty discounts?"
    )
    
    assert needs_escalation
    assert "supervisor" in response.lower()
    
    # Verify help request was created
    help_request = db_session.query(HelpRequest)\
        .filter(HelpRequest.question == "Do you offer loyalty discounts?")\
        .first()
    
    assert help_request is not None
    assert help_request.status == RequestStatus.PENDING.value