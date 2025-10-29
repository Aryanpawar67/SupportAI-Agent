from __future__ import annotations

import os
from datetime import datetime
from typing import List, Optional

import httpx

from src.config import settings
from src.mcp.schemas import Ticket, TicketStatus, TicketPriority


class TicketClient:
    """Client for interacting with ticket systems via MCP or direct API."""
    
    def __init__(
        self,
        base_url: str | None = None,
        api_key: str | None = None,
        backend: str = "mock",  # "mock", "zendesk", etc.
    ) -> None:
        self.backend = backend
        self.base_url = base_url or os.getenv("ZENDESK_SUBDOMAIN", "")
        self.api_key = api_key or os.getenv("ZENDESK_API_TOKEN")
        
        # For mock backend, we store tickets in memory
        self._mock_tickets: dict[str, Ticket] = {}
        self._next_id = 1
    
    def create_ticket(
        self,
        subject: str,
        description: str,
        priority: TicketPriority = TicketPriority.MEDIUM,
        customer_email: str | None = None,
    ) -> Ticket:
        """Create a new support ticket."""
        if self.backend == "mock":
            ticket_id = f"TICKET-{self._next_id}"
            self._next_id += 1
            
            ticket = Ticket(
                ticket_id=ticket_id,
                subject=subject,
                description=description,
                status=TicketStatus.OPEN,
                priority=priority,
                customer_email=customer_email,
                created_at=datetime.now(),
                updated_at=datetime.now(),
            )
            self._mock_tickets[ticket_id] = ticket
            return ticket
        
        elif self.backend == "zendesk":
            return self._create_zendesk_ticket(subject, description, priority, customer_email)
        
        else:
            raise ValueError(f"Unsupported backend: {self.backend}")
    
    def get_ticket(self, ticket_id: str) -> Ticket | None:
        """Get a ticket by ID."""
        if self.backend == "mock":
            return self._mock_tickets.get(ticket_id)
        
        elif self.backend == "zendesk":
            return self._get_zendesk_ticket(ticket_id)
        
        else:
            raise ValueError(f"Unsupported backend: {self.backend}")
    
    def update_ticket(
        self,
        ticket_id: str,
        status: TicketStatus | None = None,
        priority: TicketPriority | None = None,
        resolution: str | None = None,
        internal_notes: str | None = None,
    ) -> Ticket | None:
        """Update a ticket."""
        if self.backend == "mock":
            ticket = self._mock_tickets.get(ticket_id)
            if not ticket:
                return None
            
            if status:
                ticket.status = status
            if priority:
                ticket.priority = priority
            if resolution:
                ticket.resolution = resolution
            if internal_notes:
                ticket.internal_notes = internal_notes
            
            ticket.updated_at = datetime.now()
            return ticket
        
        elif self.backend == "zendesk":
            return self._update_zendesk_ticket(ticket_id, status, priority, resolution, internal_notes)
        
        else:
            raise ValueError(f"Unsupported backend: {self.backend}")
    
    def list_tickets(
        self,
        status: TicketStatus | None = None,
        limit: int = 50,
    ) -> List[Ticket]:
        """List tickets, optionally filtered by status."""
        if self.backend == "mock":
            tickets = list(self._mock_tickets.values())
            if status:
                tickets = [t for t in tickets if t.status == status]
            return tickets[:limit]
        
        elif self.backend == "zendesk":
            return self._list_zendesk_tickets(status, limit)
        
        else:
            raise ValueError(f"Unsupported backend: {self.backend}")
    
    def _create_zendesk_ticket(
        self,
        subject: str,
        description: str,
        priority: TicketPriority,
        customer_email: str | None,
    ) -> Ticket:
        """Create a ticket via Zendesk API."""
        if not self.base_url or not self.api_key:
            raise ValueError("Zendesk credentials not configured")
        
        email = os.getenv("ZENDESK_EMAIL")
        if not email:
            raise ValueError("ZENDESK_EMAIL not set")
        
        url = f"https://{self.base_url}.zendesk.com/api/v2/tickets.json"
        auth = (f"{email}/token", self.api_key)
        
        priority_map = {
            TicketPriority.LOW: "low",
            TicketPriority.MEDIUM: "normal",
            TicketPriority.HIGH: "high",
            TicketPriority.URGENT: "urgent",
        }
        
        data = {
            "ticket": {
                "subject": subject,
                "comment": {"body": description},
                "priority": priority_map.get(priority, "normal"),
                "requester": {"email": customer_email or email},
            }
        }
        
        with httpx.Client() as client:
            response = client.post(url, json=data, auth=auth)
            response.raise_for_status()
            result = response.json()
            zendesk_ticket = result["ticket"]
            
            return Ticket(
                ticket_id=str(zendesk_ticket["id"]),
                subject=zendesk_ticket["subject"],
                description=description,
                status=TicketStatus(zendesk_ticket["status"]),
                priority=priority,
                customer_email=customer_email,
                created_at=datetime.fromisoformat(zendesk_ticket["created_at"].replace("Z", "+00:00")),
            )
    
    def _get_zendesk_ticket(self, ticket_id: str) -> Ticket | None:
        """Get a ticket from Zendesk API."""
        if not self.base_url or not self.api_key:
            raise ValueError("Zendesk credentials not configured")
        
        email = os.getenv("ZENDESK_EMAIL")
        if not email:
            raise ValueError("ZENDESK_EMAIL not set")
        
        url = f"https://{self.base_url}.zendesk.com/api/v2/tickets/{ticket_id}.json"
        auth = (f"{email}/token", self.api_key)
        
        try:
            with httpx.Client() as client:
                response = client.get(url, auth=auth)
                response.raise_for_status()
                result = response.json()
                zendesk_ticket = result["ticket"]
                
                return Ticket(
                    ticket_id=str(zendesk_ticket["id"]),
                    subject=zendesk_ticket["subject"],
                    description=zendesk_ticket.get("description", ""),
                    status=TicketStatus(zendesk_ticket["status"]),
                    priority=TicketPriority(zendesk_ticket.get("priority", "medium")),
                    created_at=datetime.fromisoformat(zendesk_ticket["created_at"].replace("Z", "+00:00")),
                )
        except httpx.HTTPStatusError:
            return None
    
    def _update_zendesk_ticket(
        self,
        ticket_id: str,
        status: TicketStatus | None,
        priority: TicketPriority | None,
        resolution: str | None,
        internal_notes: str | None,
    ) -> Ticket | None:
        """Update a ticket via Zendesk API."""
        if not self.base_url or not self.api_key:
            raise ValueError("Zendesk credentials not configured")
        
        email = os.getenv("ZENDESK_EMAIL")
        if not email:
            raise ValueError("ZENDESK_EMAIL not set")
        
        url = f"https://{self.base_url}.zendesk.com/api/v2/tickets/{ticket_id}.json"
        auth = (f"{email}/token", self.api_key)
        
        data: dict = {}
        if status:
            data["status"] = status.value
        if priority:
            priority_map = {
                TicketPriority.LOW: "low",
                TicketPriority.MEDIUM: "normal",
                TicketPriority.HIGH: "high",
                TicketPriority.URGENT: "urgent",
            }
            data["priority"] = priority_map.get(priority, "normal")
        if resolution:
            data["comment"] = {"body": resolution, "public": False}
        
        if not data:
            return self._get_zendesk_ticket(ticket_id)
        
        data = {"ticket": data}
        
        try:
            with httpx.Client() as client:
                response = client.put(url, json=data, auth=auth)
                response.raise_for_status()
                return self._get_zendesk_ticket(ticket_id)
        except httpx.HTTPStatusError:
            return None
    
    def _list_zendesk_tickets(
        self,
        status: TicketStatus | None,
        limit: int,
    ) -> List[Ticket]:
        """List tickets from Zendesk API."""
        if not self.base_url or not self.api_key:
            raise ValueError("Zendesk credentials not configured")
        
        email = os.getenv("ZENDESK_EMAIL")
        if not email:
            raise ValueError("ZENDESK_EMAIL not set")
        
        url = f"https://{self.base_url}.zendesk.com/api/v2/tickets.json"
        auth = (f"{email}/token", self.api_key)
        params: dict = {"per_page": limit}
        if status:
            params["status"] = status.value
        
        try:
            with httpx.Client() as client:
                response = client.get(url, auth=auth, params=params)
                response.raise_for_status()
                result = response.json()
                tickets = []
                
                for zendesk_ticket in result.get("tickets", []):
                    tickets.append(Ticket(
                        ticket_id=str(zendesk_ticket["id"]),
                        subject=zendesk_ticket["subject"],
                        description=zendesk_ticket.get("description", ""),
                        status=TicketStatus(zendesk_ticket["status"]),
                        priority=TicketPriority(zendesk_ticket.get("priority", "medium")),
                        created_at=datetime.fromisoformat(zendesk_ticket["created_at"].replace("Z", "+00:00")),
                    ))
                
                return tickets
        except httpx.HTTPStatusError:
            return []

