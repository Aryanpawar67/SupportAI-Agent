from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import List, Optional


class TicketStatus(str, Enum):
    """Ticket status values."""
    OPEN = "open"
    PENDING = "pending"
    RESOLVED = "resolved"
    CLOSED = "closed"


class TicketPriority(str, Enum):
    """Ticket priority values."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


@dataclass
class Ticket:
    """Support ticket schema for MCP integration."""
    ticket_id: str
    subject: str
    description: str
    status: TicketStatus
    priority: TicketPriority
    category: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    customer_email: Optional[str] = None
    agent_id: Optional[str] = None
    resolution: Optional[str] = None
    tags: Optional[List[str]] = field(default_factory=list)
    internal_notes: Optional[str] = None

