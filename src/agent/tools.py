from __future__ import annotations

from typing import Any, Dict, List

from langchain.tools import StructuredTool
from langchain.prompts import ChatPromptTemplate

from src.config import settings
from src.rag.retriever import Retriever
from src.agent.prompts import CLASSIFICATION_PROMPT, RESPONSE_GENERATION_PROMPT
from src.agent.classifier import TicketClassifier
from src.agent.schemas import TicketClassification, AgentResponse


class ClassificationTool:
    """LangChain tool for classifying support tickets."""
    
    def __init__(self) -> None:
        self.classifier = TicketClassifier()
    
    def run(self, ticket_text: str) -> Dict[str, Any]:
        """
        Classify a support ticket.
        
        Args:
            ticket_text: The support request text
            
        Returns:
            Dictionary with classification results
        """
        classification = self.classifier.classify(ticket_text)
        return {
            "category": classification.category,
            "urgency": classification.urgency,
            "key_entities": classification.key_entities,
            "sentiment": classification.sentiment,
        }
    
    def to_langchain_tool(self) -> StructuredTool:
        """Convert to LangChain StructuredTool."""
        return StructuredTool.from_function(
            func=self.run,
            name="classify_ticket",
            description="Classify a support ticket by category, urgency, sentiment, and extract key entities. Input should be the ticket text.",
        )


class RetrievalTool:
    """LangChain tool for retrieving relevant context."""
    
    def __init__(self, retriever: Retriever | None = None) -> None:
        self.retriever = retriever or Retriever()
    
    def run(self, query: str, k: int = 5) -> Dict[str, Any]:
        """
        Retrieve relevant context for a query.
        
        Args:
            query: The search query
            k: Number of results to return
            
        Returns:
            Dictionary with retrieved context chunks and metadata
        """
        results = self.retriever.retrieve(query, k=k)
        chunks = []
        for doc, score, metadata in results:
            chunks.append({
                "content": doc,
                "similarity_score": float(1.0 / (1.0 + score)),  # Normalize distance to (0,1]
                "source": metadata.get("source", "unknown"),
                "title": metadata.get("title", "Unknown"),
            })
        
        # Format context for prompt
        context_str = "\n\n---\n\n".join(
            [f"[Source: {chunk['source']}]\n{chunk['content']}" for chunk in chunks]
        )
        
        return {
            "chunks": chunks,
            "formatted_context": context_str,
            "sources": [chunk["source"] for chunk in chunks],
        }
    
    def to_langchain_tool(self) -> StructuredTool:
        """Convert to LangChain StructuredTool."""
        return StructuredTool.from_function(
            func=self.run,
            name="retrieve_context",
            description="Retrieve relevant context from the knowledge base using semantic search. Input should be the customer query or ticket text.",
        )


class ResponseGenerationTool:
    """LangChain tool for generating support responses with multiple backends."""
    
    def __init__(self, backend: str | None = None, model_name: str | None = None, temperature: float = 0.7) -> None:
        self.backend = backend or settings.llm_backend
        
        # Auto-detect backend
        if self.backend == "auto":
            if settings.openai_api_key:
                self.backend = "openai"
            else:
                try:
                    import httpx
                    httpx.get(f"{settings.ollama_base_url}/api/tags", timeout=2)
                    self.backend = "ollama"
                except Exception:
                    self.backend = "template_based"
        
        if self.backend == "openai":
            if not settings.openai_api_key:
                raise ValueError("OPENAI_API_KEY not set. Use LLM_BACKEND=ollama or LLM_BACKEND=template_based for free alternatives.")
            
            # Lazy import for OpenAI client
            from langchain_openai import ChatOpenAI
            self.llm = ChatOpenAI(
                model=model_name or settings.openai_model,
                temperature=temperature,
                api_key=settings.openai_api_key,
            )
            self.use_llm = True
        
        elif self.backend == "ollama":
            # Lazy import to avoid requiring langchain_ollama unless used
            try:
                from langchain_ollama import ChatOllama
                self.llm = ChatOllama(
                    model=model_name or settings.ollama_model,
                    base_url=settings.ollama_base_url,
                    temperature=temperature,
                )
                self.use_llm = True
            except ImportError:
                # Fallback to template-based if dependency missing
                self.use_llm = False
        
        elif self.backend == "template_based":
            self.use_llm = False
        
        else:
            raise ValueError(f"Unsupported backend: {self.backend}")
        
        if self.use_llm:
            self.prompt = ChatPromptTemplate.from_template(RESPONSE_GENERATION_PROMPT)
    
    def run(self, query: str, context: str, regenerate: bool = False) -> Dict[str, Any]:
        """
        Generate a support response.
        
        Args:
            query: The customer query
            context: Retrieved context from knowledge base
            regenerate: If True, varies the generation for different results
            
        Returns:
            Dictionary with generated response
        """
        if not self.use_llm:
            # Template-based response (no LLM needed)
            return self._generate_template_response(query, context, regenerate=regenerate)
        
        # Use LLM (OpenAI or Ollama)
        try:
            # Vary temperature slightly on regeneration for different responses
            if regenerate and hasattr(self.llm, 'temperature'):
                original_temp = self.llm.temperature
                self.llm.temperature = min(original_temp + 0.2, 1.0)  # Increase temperature for variety
            
            chain = self.prompt | self.llm
            response = chain.invoke({"query": query, "context": context})
            
            # Restore original temperature
            if regenerate and hasattr(self.llm, 'temperature'):
                self.llm.temperature = original_temp
            
            return {
                "response": response.content.strip(),
                "context_used": context,
            }
        except (ConnectionError, OSError, Exception) as e:
            # If Ollama/OpenAI connection fails, fallback to template-based
            error_msg = str(e)
            if "Connection refused" in error_msg or "[Errno 61]" in error_msg:
                print(f"⚠️  Ollama connection failed. Falling back to template-based responses.")
                print(f"   Tip: Make sure Ollama is running: ollama serve")
            else:
                print(f"⚠️  LLM error: {error_msg}. Falling back to template-based responses.")
            return self._generate_template_response(query, context, regenerate=regenerate)
    
    def _generate_template_response(self, query: str, context: str, regenerate: bool = False) -> Dict[str, Any]:
        """Generate a response using templates (no LLM needed)."""
        # Extract source information from context
        sources = []
        if context:
            lines = context.split("\n")
            for line in lines:
                if line.startswith("[Source:"):
                    source = line.split("]")[0].replace("[Source:", "").strip()
                    if source not in sources:
                        sources.append(source)
        
        sources_str = ", ".join(sources[:3]) if sources else "knowledge base"
        
        # Sanitize context preview (avoid dumping CSV rows or emails)
        def sanitize_context(raw: str, max_chars: int = 500) -> str:
            if not raw:
                return ""
            sanitized_lines: list[str] = []
            for ln in raw.split("\n"):
                line = ln.strip()
                if not line:
                    continue
                # Skip source markers here; we'll show sources separately
                if line.startswith("[Source:"):
                    continue
                # Skip very CSV-like lines (many commas)
                if line.count(",") >= 3:
                    continue
                # Skip likely PII emails
                if "@" in line:
                    continue
                sanitized_lines.append(line)
                if sum(len(x) for x in sanitized_lines) > max_chars:
                    break
            return "\n".join(sanitized_lines)[:max_chars]
        
        lower_query = query.lower()
        sanitized_preview = sanitize_context(context.split('---')[0] if context else "")
        
        # Heuristic: intent detection
        is_billing_refund = any(k in lower_query for k in [
            "refund", "charged twice", "duplicate charge", "charged 2", "double charge", "billing", "invoice"
        ])
        is_how_to = ("how do i" in lower_query) or ("how to" in lower_query) or ("steps" in lower_query) or ("guide" in lower_query)
        is_feature_request = any(k in lower_query for k in [
            "feature", "please add", "request", "would like", "add support", "enhancement"
        ])
        is_bug_report = any(k in lower_query for k in [
            "bug", "crash", "doesn't work", "not working", "defect"
        ])
        is_technical_issue = any(k in lower_query for k in [
            "error", "issue", "failed", "timeout", "exception", "api", "database", "connection", "401", "403", "404", "500", "504"
        ])
        is_urgent = any(k in lower_query for k in ["urgent", "asap", "production", "outage", "down"])        
        # Extract actionable bullets from context to make responses less generic
        def extract_steps(raw: str, max_items: int = 5) -> list[str]:
            steps: list[str] = []
            if not raw:
                return steps
            for ln in raw.split("\n"):
                line = ln.strip()
                if not line:
                    continue
                if line.startswith("[Source:"):
                    continue
                # Identify bullet/step-looking lines
                if line.lower().startswith(("step ", "1.", "2.", "3.", "4.", "5.", "- ", "• ", "– ", "— ")):
                    # Basic sanitization
                    if line.count(",") >= 6 or "@" in line:
                        continue
                    steps.append(line.lstrip("-•–— "))
                if len(steps) >= max_items:
                    break
            return steps

        top_steps = extract_steps(context)
        
        # Vary responses on regeneration for template-based system
        # Use different greetings and variations
        greetings = [
            "Hi there,",
            "Hello,",
            "Hi,",
            "Thanks for reaching out,",
            "Hello there,",
        ]
        
        closings = [
            "Best regards,\nSupport Team",
            "Best,\nSupport Team",
            "Thank you,\nSupport Team",
            "Kind regards,\nSupport Team",
        ]
        
        # Select greeting/closing based on regenerate flag for variety
        import random
        greeting_idx = hash(f"{query}_{regenerate}") % len(greetings) if regenerate else 0
        closing_idx = hash(f"{query}_{regenerate}_close") % len(closings) if regenerate else 0
        greeting = greetings[greeting_idx] if regenerate else greetings[0]
        closing = closings[closing_idx] if regenerate else closings[0]
        
        # Vary step selection on regeneration
        if regenerate and top_steps:
            # Shuffle steps or take different subset
            import random
            random.seed(hash(f"{query}_steps") % 1000)
            selected_steps = top_steps[:]
            random.shuffle(selected_steps)
            top_steps = selected_steps[:len(top_steps)]

        if is_billing_refund:
            # Detect policy cues from context
            has_30_day_policy = "30-day" in context or "30 day" in context
            has_timeline = "5-7 business days" in context or "5 to 7 business days" in context
            policy_line = "We offer a 30-day money-back guarantee for new subscriptions." if has_30_day_policy else "We can review and process refund requests in line with our policy."
            timeline_line = "Refunds are typically processed within 5-7 business days." if has_timeline else "Refunds are typically processed within a few business days."
            
            # Vary the message on regeneration
            if regenerate:
                actions = [
                    "I'll help resolve this duplicate charge. Here's my action plan:",
                    "Let me take care of this for you right away. I'll:",
                    "I understand this is frustrating. Let's fix this together. Here's what I'll do:",
                ]
                action_line = actions[hash(f"{query}_billing") % len(actions)]
            else:
                action_line = "Here's what I'll do next:"
            
            response = f"""{greeting}

I'm sorry about the duplicate charge — I understand how frustrating that can be. {policy_line}

{action_line}
1. Verify the duplicate transaction on your account
2. Initiate a refund for the extra charge
3. Confirm back to you once it's processed

{timeline_line}

If you can, please reply with the last 4 digits of the card charged and the approximate charge time so I can locate it faster. I've also included relevant policy info from our knowledge base below.

{closing}

[Sources: {sources_str}]"""
        elif is_how_to:
            preview = sanitized_preview
            steps_section = "\n".join(f"- {s}" for s in top_steps) if top_steps else (preview or "1) Open the app\n2) Navigate to Settings\n3) Follow on-screen instructions")
            # Vary intro on regeneration
            intro_variations = [
                "Here are the steps to help with your request:",
                "I've outlined the steps below:",
                "Here's a step-by-step guide:",
                "Follow these steps:",
            ]
            intro = intro_variations[hash(f"{query}_howto") % len(intro_variations)] if regenerate else intro_variations[0]
            
            response = f"""{greeting}

{intro}

{steps_section}

If anything is unclear, tell me where you got stuck and I can clarify or share a screenshot guide.

{closing}

[Sources: {sources_str}]"""
        elif is_feature_request:
            response = f"""{greeting}

Thank you for the suggestion! I've recorded your feature request so our product team can review it: "{query}".

Next steps:
1. We'll evaluate feasibility and prioritize it alongside other requests
2. If accepted, it'll appear on our roadmap
3. We'll notify you when it's available

While we evaluate, I can suggest any available workarounds if you share your use case.

{closing}

[Sources: {sources_str}]"""
        elif is_bug_report:
            steps_section = "\n".join(f"- {s}" for s in top_steps[:3]) if top_steps else "- Restart the app and retry\n- Try the action in a clean session\n- Share logs or exact steps to reproduce"
            response = f"""{greeting}

Thanks for reporting the issue — I want to get this fixed. To help us reproduce and resolve it, please share:
- Exact steps you took
- What you expected vs. what happened
- Any error messages/screenshots

In the meantime, these steps might help:
{steps_section}

I'll open an internal ticket with these details so engineering can investigate.

{closing}

[Sources: {sources_str}]"""
        elif is_technical_issue:
            steps_section = "\n".join(f"- {s}" for s in top_steps[:5]) if top_steps else (sanitized_preview or "- Check your network and retry\n- Verify credentials and permissions\n- Try again after clearing cache")
            
            # Vary technical issue intro on regeneration
            tech_intros = [
                "I understand you're facing a technical issue. Here's what typically resolves this:",
                "I see you're experiencing a technical issue. Try these troubleshooting steps:",
                "For this technical issue, here are the recommended solutions:",
            ]
            tech_intro = tech_intros[hash(f"{query}_tech") % len(tech_intros)] if regenerate else tech_intros[0]
            
            response = f"""{greeting}

{tech_intro}

{steps_section}

If the problem persists, share the exact error text and time so I can dig deeper or escalate to engineering.

{closing}

[Sources: {sources_str}]"""
        else:
            # General-purpose helpful reply using sanitized preview
            preview = sanitized_preview or "Please provide more details about your issue, and we'll be happy to assist."
            # Vary intro messages on regeneration
            intro_variations = [
                "Thank you for reaching out. Based on our knowledge base, here's how we can help:",
                "I've found some information that should help:",
                "Based on our knowledge base, here's what I found:",
                "Here's what our knowledge base suggests:",
            ]
            intro = intro_variations[hash(f"{query}_general") % len(intro_variations)] if regenerate else intro_variations[0]
            
            response = f"""{greeting}

{intro}

{preview}

If this doesn't fully address your concern, please let me know and I can escalate this to our technical team for further assistance.

{closing}

[Sources: {sources_str}]"""
        
        return {
            "response": response.strip(),
            "context_used": context,
        }
    
    def to_langchain_tool(self) -> StructuredTool:
        """Convert to LangChain StructuredTool."""
        return StructuredTool.from_function(
            func=self.run,
            name="generate_response",
            description="Generate a professional support response based on customer query and retrieved context. Requires both query and context as input.",
        )

