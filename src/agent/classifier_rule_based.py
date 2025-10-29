from __future__ import annotations

import re
from typing import List

from src.agent.schemas import TicketClassification


class RuleBasedClassifier:
    """Free, rule-based ticket classifier using keyword matching. No API calls needed."""
    
    # Category keywords
    CATEGORY_KEYWORDS = {
        "Technical Issue": [
            "error", "bug", "crash", "broken", "not working", "doesn't work",
            "connection", "timeout", "disconnect", "failed", "failure",
            "technical", "problem", "issue", "error code", "exception",
            "database", "server", "api", "endpoint", "504", "500", "404",
        ],
        "Billing": [
            "charge", "payment", "billing", "invoice", "refund", "money",
            "credit", "debit", "subscription", "plan", "price", "cost",
            "fee", "charged", "transaction", "credit card", "paypal",
        ],
        "Feature Request": [
            "feature", "add", "implement", "suggest", "request", "new",
            "would like", "could you", "please add", "enhancement",
            "improvement", "idea", "proposal",
        ],
        "How-To": [
            "how to", "how do", "help me", "guide", "tutorial", "steps",
            "instructions", "documentation", "show me", "explain",
            "walkthrough", "example",
        ],
        "Bug Report": [
            "bug", "defect", "glitch", "malfunction", "unexpected behavior",
            "wrong", "incorrect", "unexpected", "broken", "not functioning",
        ],
    }
    
    # Urgency keywords
    URGENCY_KEYWORDS = {
        "Critical": [
            "urgent", "critical", "asap", "immediately", "emergency",
            "down", "outage", "production", "live", "affected users",
        ],
        "High": [
            "important", "priority", "blocking", "cannot", "unable",
            "preventing", "stopping", "deadline", "soon",
        ],
        "Medium": [
            "when possible", "soon", "moderate",
        ],
        "Low": [
            "when you have time", "not urgent", "low priority",
            "whenever", "no rush",
        ],
    }
    
    # Sentiment keywords
    SENTIMENT_KEYWORDS = {
        "Angry": [
            "frustrated", "angry", "mad", "terrible", "awful", "horrible",
            "worst", "unacceptable", "ridiculous", "disappointed",
            "unhappy", "complaint",
        ],
        "Negative": [
            "problem", "issue", "difficulty", "trouble", "concern",
            "worried", "confused", "stuck",
        ],
        "Positive": [
            "thank", "appreciate", "love", "great", "excellent",
            "amazing", "happy", "pleased",
        ],
    }
    
    def classify(self, ticket_text: str) -> TicketClassification:
        """
        Classify a support ticket using keyword matching.
        
        Args:
            ticket_text: The support request text to classify
            
        Returns:
            TicketClassification with category, urgency, entities, and sentiment
        """
        text_lower = ticket_text.lower()
        
        # Classify category
        category_scores = {}
        for cat, keywords in self.CATEGORY_KEYWORDS.items():
            score = sum(1 for keyword in keywords if keyword in text_lower)
            if score > 0:
                category_scores[cat] = score
        
        category = max(category_scores.items(), key=lambda x: x[1])[0] if category_scores else "Other"
        
        # Classify urgency
        urgency_scores = {}
        for urg, keywords in self.URGENCY_KEYWORDS.items():
            score = sum(1 for keyword in keywords if keyword in text_lower)
            if score > 0:
                urgency_scores[urg] = score
        
        urgency = (
            max(urgency_scores.items(), key=lambda x: x[1])[0]
            if urgency_scores
            else "Medium"
        )
        
        # Classify sentiment
        sentiment_scores = {}
        for sent, keywords in self.SENTIMENT_KEYWORDS.items():
            score = sum(1 for keyword in keywords if keyword in text_lower)
            if score > 0:
                sentiment_scores[sent] = score
        
        sentiment = (
            max(sentiment_scores.items(), key=lambda x: x[1])[0]
            if sentiment_scores
            else "Neutral"
        )
        
        # Extract key entities (simple pattern matching)
        entities: List[str] = []
        
        # Error codes (e.g., "ERROR_123", "404", "CONN_TIMEOUT")
        error_pattern = r'\b([A-Z_]+(?:\d+)?|[A-Z]+\d+)\b'
        error_codes = re.findall(error_pattern, ticket_text)
        entities.extend(error_codes)
        
        # URLs
        url_pattern = r'https?://[^\s]+'
        urls = re.findall(url_pattern, ticket_text)
        entities.extend(urls)
        
        # Email addresses
        email_pattern = r'\b[\w\.-]+@[\w\.-]+\.\w+\b'
        emails = re.findall(email_pattern, ticket_text)
        entities.extend(emails)
        
        # Remove duplicates and limit
        entities = list(dict.fromkeys(entities))[:10]
        
        return TicketClassification(
            category=category,
            urgency=urgency,
            key_entities=entities,
            sentiment=sentiment,
        )

