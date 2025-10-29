from __future__ import annotations

# Classification Prompt
CLASSIFICATION_PROMPT = """You are a support ticket classifier. Analyze the following support request and classify it.

Ticket: {ticket_text}

Provide your analysis in JSON format with the following fields:
1. category: One of [Technical Issue, Billing, Feature Request, How-To, Bug Report, Other]
2. urgency: One of [Low, Medium, High, Critical]
3. key_entities: List of product names, error codes, or specific features mentioned (as an array)
4. sentiment: One of [Positive, Neutral, Negative, Angry]

Return only valid JSON, no additional text."""

# Response Generation Prompt
RESPONSE_GENERATION_PROMPT = """You are an expert customer support agent. Generate a helpful, professional response to the customer.

Customer Query: {query}

Relevant Context:
{context}

Instructions:
1. Address the customer's concern directly
2. Use information from the context provided
3. Maintain a friendly, professional tone
4. If the context doesn't fully answer the query, acknowledge this and offer to escalate
5. Include [Source: X] citations for claims where X is the source identifier
6. Keep response concise (under 200 words)

Generate the response:"""

# Escalation Detection Prompt
ESCALATION_PROMPT = """Analyze if this ticket requires human escalation.

Ticket: {ticket_text}
AI Confidence: {confidence_score}
Available Context: {context_summary}

Escalate if:
- High urgency + low confidence
- Customer is angry/frustrated
- Request involves refunds, account deletion, or legal matters
- Technical issue is not in knowledge base

Respond with JSON:
{{
  "should_escalate": true/false,
  "reason": "brief explanation"
}}"""

