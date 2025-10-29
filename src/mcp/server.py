from __future__ import annotations

from typing import Any, Dict, List, Optional

from src.mcp.ticket_client import TicketClient
from src.mcp.schemas import Ticket, TicketStatus, TicketPriority


class MCPServer:
    """
    MCP (Model Context Protocol) Server for ticket system integration.
    
    This server provides a standardized interface for AI agents to interact with
    ticket systems through the MCP protocol. It wraps the TicketClient and provides
    MCP-compatible endpoints.
    """
    
    def __init__(self, ticket_client: TicketClient | None = None) -> None:
        self.client = ticket_client or TicketClient(backend="mock")
    
    def handle_request(self, method: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle an MCP request.
        
        Args:
            method: MCP method name (e.g., "tickets.get", "tickets.create")
            params: Method parameters
            
        Returns:
            Response dictionary
        """
        try:
            if method == "tickets.create":
                return self._create_ticket(params)
            elif method == "tickets.get":
                return self._get_ticket(params)
            elif method == "tickets.update":
                return self._update_ticket(params)
            elif method == "tickets.list":
                return self._list_tickets(params)
            else:
                return {
                    "error": {
                        "code": -32601,
                        "message": f"Method not found: {method}",
                    }
                }
        except Exception as e:
            return {
                "error": {
                    "code": -32603,
                    "message": f"Internal error: {str(e)}",
                }
            }
    
    def _create_ticket(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new ticket."""
        subject = params.get("subject", "")
        description = params.get("description", "")
        priority_str = params.get("priority", "medium")
        customer_email = params.get("customer_email")
        
        try:
            priority = TicketPriority(priority_str.lower())
        except ValueError:
            priority = TicketPriority.MEDIUM
        
        ticket = self.client.create_ticket(
            subject=subject,
            description=description,
            priority=priority,
            customer_email=customer_email,
        )
        
        return {
            "result": {
                "ticket_id": ticket.ticket_id,
                "subject": ticket.subject,
                "status": ticket.status.value,
                "priority": ticket.priority.value,
            }
        }
    
    def _get_ticket(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get a ticket by ID."""
        ticket_id = params.get("ticket_id")
        if not ticket_id:
            return {
                "error": {
                    "code": -32602,
                    "message": "ticket_id parameter required",
                }
            }
        
        ticket = self.client.get_ticket(ticket_id)
        if not ticket:
            return {
                "error": {
                    "code": -32602,
                    "message": f"Ticket not found: {ticket_id}",
                }
            }
        
        return {
            "result": {
                "ticket_id": ticket.ticket_id,
                "subject": ticket.subject,
                "description": ticket.description,
                "status": ticket.status.value,
                "priority": ticket.priority.value,
                "category": ticket.category,
                "customer_email": ticket.customer_email,
                "created_at": ticket.created_at.isoformat() if ticket.created_at else None,
                "resolution": ticket.resolution,
            }
        }
    
    def _update_ticket(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Update a ticket."""
        ticket_id = params.get("ticket_id")
        if not ticket_id:
            return {
                "error": {
                    "code": -32602,
                    "message": "ticket_id parameter required",
                }
            }
        
        status = None
        if "status" in params:
            try:
                status = TicketStatus(params["status"].lower())
            except ValueError:
                pass
        
        priority = None
        if "priority" in params:
            try:
                priority = TicketPriority(params["priority"].lower())
            except ValueError:
                pass
        
        resolution = params.get("resolution")
        internal_notes = params.get("internal_notes")
        
        ticket = self.client.update_ticket(
            ticket_id=ticket_id,
            status=status,
            priority=priority,
            resolution=resolution,
            internal_notes=internal_notes,
        )
        
        if not ticket:
            return {
                "error": {
                    "code": -32602,
                    "message": f"Ticket not found: {ticket_id}",
                }
            }
        
        return {
            "result": {
                "ticket_id": ticket.ticket_id,
                "status": ticket.status.value,
                "priority": ticket.priority.value,
                "updated": True,
            }
        }
    
    def _list_tickets(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """List tickets."""
        status = None
        if "status" in params:
            try:
                status = TicketStatus(params["status"].lower())
            except ValueError:
                pass
        
        limit = params.get("limit", 50)
        
        tickets = self.client.list_tickets(status=status, limit=limit)
        
        return {
            "result": {
                "tickets": [
                    {
                        "ticket_id": t.ticket_id,
                        "subject": t.subject,
                        "status": t.status.value,
                        "priority": t.priority.value,
                        "created_at": t.created_at.isoformat() if t.created_at else None,
                    }
                    for t in tickets
                ],
                "count": len(tickets),
            }
        }
    
    def get_capabilities(self) -> Dict[str, Any]:
        """Get MCP server capabilities."""
        return {
            "methods": [
                "tickets.create",
                "tickets.get",
                "tickets.update",
                "tickets.list",
            ],
            "version": "1.0.0",
        }

