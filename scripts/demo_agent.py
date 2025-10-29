from __future__ import annotations

"""
Demo script for Phase 2: Agent, Classification, and MCP Integration

This script demonstrates:
1. Ticket classification
2. Context retrieval
3. Response generation
4. MCP ticket client operations
"""

import os
import sys
from pathlib import Path

# Disable ChromaDB telemetry
os.environ["ANONYMIZED_TELEMETRY"] = "False"
os.environ["CHROMA_TELEMETRY_IMPLEMENTATION"] = "none"

# Suppress ChromaDB telemetry error messages
import warnings
warnings.filterwarnings("ignore", message=".*Failed to send telemetry.*")
warnings.filterwarnings("ignore", message=".*capture\(\) takes.*")

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.agent.orchestrator import SupportAgent
from src.agent.classifier import TicketClassifier
from src.mcp.ticket_client import TicketClient
from src.mcp.server import MCPServer
from src.mcp.schemas import TicketPriority, TicketStatus


def demo_classification() -> None:
    """Demonstrate ticket classification."""
    print("\n" + "=" * 60)
    print("DEMO 1: Ticket Classification")
    print("=" * 60)
    
    try:
        classifier = TicketClassifier()
        
        test_queries = [
            "My database keeps disconnecting every few hours. Error code: CONN_TIMEOUT",
            "I was charged twice this month. Can you refund one payment?",
            "How do I export my data to CSV?",
        ]
        
        for query in test_queries:
            print(f"\nQuery: {query}")
            classification = classifier.classify(query)
            print(f"  Category: {classification.category}")
            print(f"  Urgency: {classification.urgency}")
            print(f"  Sentiment: {classification.sentiment}")
            print(f"  Key Entities: {', '.join(classification.key_entities) if classification.key_entities else 'None'}")
    
    except ValueError as e:
        print(f"Error: {e}")
        print("Make sure OPENAI_API_KEY is set in your .env file")


def demo_full_agent() -> None:
    """Demonstrate full agent workflow."""
    print("\n" + "=" * 60)
    print("DEMO 2: Full Agent Workflow")
    print("=" * 60)
    
    try:
        agent = SupportAgent()
        
        query = "My database keeps disconnecting every few hours. Error code: CONN_TIMEOUT"
        print(f"\nProcessing query: {query}")
        
        result = agent.process_query(query)
        
        print(f"\nClassification:")
        print(f"  Category: {result.classification.category if result.classification else 'N/A'}")
        print(f"  Urgency: {result.classification.urgency if result.classification else 'N/A'}")
        
        print(f"\nGenerated Response:")
        print(f"  {result.response}")
        
        print(f"\nConfidence: {result.confidence:.2f}")
        print(f"Sources: {', '.join(result.sources[:3])}...")  # Show first 3 sources
        
        if result.should_escalate:
            print("\n⚠️  This ticket should be escalated to a human agent")
    
    except ValueError as e:
        print(f"Error: {e}")
        print("Make sure OPENAI_API_KEY is set and you have ingested some documents")


def demo_mcp_ticket_client() -> None:
    """Demonstrate MCP ticket client operations."""
    print("\n" + "=" * 60)
    print("DEMO 3: MCP Ticket Client")
    print("=" * 60)
    
    # Use mock backend for demo
    client = TicketClient(backend="mock")
    
    # Create tickets
    print("\nCreating tickets...")
    ticket1 = client.create_ticket(
        subject="Database Connection Issue",
        description="My database keeps disconnecting every few hours.",
        priority=TicketPriority.HIGH,
        customer_email="user@example.com",
    )
    print(f"Created ticket: {ticket1.ticket_id} - {ticket1.subject}")
    
    ticket2 = client.create_ticket(
        subject="How to export data?",
        description="I need help exporting my data to CSV format.",
        priority=TicketPriority.LOW,
        customer_email="user2@example.com",
    )
    print(f"Created ticket: {ticket2.ticket_id} - {ticket2.subject}")
    
    # List tickets
    print("\nListing all tickets:")
    tickets = client.list_tickets()
    for ticket in tickets:
        print(f"  {ticket.ticket_id}: {ticket.subject} ({ticket.status.value})")
    
    # Get specific ticket
    print(f"\nGetting ticket {ticket1.ticket_id}:")
    retrieved = client.get_ticket(ticket1.ticket_id)
    if retrieved:
        print(f"  Subject: {retrieved.subject}")
        print(f"  Status: {retrieved.status.value}")
        print(f"  Priority: {retrieved.priority.value}")
    
    # Update ticket
    print(f"\nUpdating ticket {ticket1.ticket_id}...")
    updated = client.update_ticket(
        ticket1.ticket_id,
        status=TicketStatus.RESOLVED,
        resolution="Fixed database connection timeout by adjusting pool settings.",
    )
    if updated:
        print(f"  Updated status to: {updated.status.value}")
        print(f"  Resolution: {updated.resolution}")


def demo_mcp_server() -> None:
    """Demonstrate MCP server."""
    print("\n" + "=" * 60)
    print("DEMO 4: MCP Server")
    print("=" * 60)
    
    server = MCPServer()
    
    # Create ticket via MCP
    print("\nCreating ticket via MCP server...")
    response = server.handle_request("tickets.create", {
        "subject": "API Rate Limiting Question",
        "description": "What are the rate limits for the API?",
        "priority": "medium",
        "customer_email": "dev@example.com",
    })
    print(f"Response: {response}")
    
    ticket_id = response.get("result", {}).get("ticket_id")
    
    if ticket_id:
        # Get ticket via MCP
        print(f"\nGetting ticket {ticket_id} via MCP server...")
        response = server.handle_request("tickets.get", {"ticket_id": ticket_id})
        print(f"Ticket details: {response.get('result', {}).get('subject')}")
        
        # List tickets
        print("\nListing tickets via MCP server...")
        response = server.handle_request("tickets.list", {"limit": 5})
        count = response.get("result", {}).get("count", 0)
        print(f"Found {count} tickets")
    
    # Get capabilities
    print("\nMCP Server Capabilities:")
    capabilities = server.get_capabilities()
    print(f"  Methods: {', '.join(capabilities['methods'])}")
    print(f"  Version: {capabilities['version']}")


def main() -> None:
    """Run all demos."""
    print("SupportAI Agent - Phase 2 Demo")
    print("Demonstrating: Classification, Response Generation, and MCP Integration")
    
    # Show backend info
    backend = os.getenv("LLM_BACKEND", "auto")
    print(f"\n📌 LLM Backend: {backend}")
    
    if backend == "auto":
        print("   (Auto-detecting: OpenAI → Ollama → Rule-based)")
    
    if not os.getenv("OPENAI_API_KEY") and backend != "openai":
        print("\n✅ Using FREE backends (no OpenAI API key needed)")
        print("   Options:")
        print("   - LLM_BACKEND=rule_based (default, no setup needed)")
        print("   - LLM_BACKEND=ollama (install Ollama: https://ollama.ai)")
    
    try:
        demo_mcp_ticket_client()
        demo_mcp_server()
        
        # Try classification and agent demos (will use free backend if no OpenAI)
        try:
            demo_classification()
            demo_full_agent()
        except ValueError as e:
            if "OPENAI_API_KEY" in str(e):
                print("\n" + "=" * 60)
                print("Note: Set LLM_BACKEND=rule_based in .env to use free classification")
                print("=" * 60)
            else:
                raise
    
    except Exception as e:
        print(f"\nError during demo: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 60)
    print("Demo complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()

