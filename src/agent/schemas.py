from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional


@dataclass
class TicketClassification:
    """Classification result for a support ticket."""
    category: str  # Technical Issue, Billing, Feature Request, How-To, Bug Report, Other
    urgency: str  # Low, Medium, High, Critical
    key_entities: List[str]
    sentiment: str  # Positive, Neutral, Negative, Angry


@dataclass
class Ticket:
    """Support ticket schema."""
    ticket_id: str
    subject: str
    description: str
    status: str  # open, pending, resolved, closed
    priority: str  # low, medium, high, urgent
    category: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    customer_email: Optional[str] = None
    agent_id: Optional[str] = None
    resolution: Optional[str] = None
    tags: Optional[List[str]] = None


@dataclass
class EscalationDecision:
    """Decision about whether to escalate a ticket."""
    should_escalate: bool
    reason: str


@dataclass
class AgentResponse:
    """Generated response from the agent."""
    response: str
    confidence: float
    sources: List[str]  # List of source identifiers
    classification: Optional[TicketClassification] = None
    should_escalate: Optional[bool] = None

