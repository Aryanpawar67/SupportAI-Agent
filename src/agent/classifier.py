from __future__ import annotations

import json
from typing import Any

from langchain.prompts import ChatPromptTemplate

from src.config import settings
from src.agent.prompts import CLASSIFICATION_PROMPT
from src.agent.schemas import TicketClassification
from src.agent.classifier_rule_based import RuleBasedClassifier


class TicketClassifier:
    """Classifies support tickets using multiple backends (OpenAI, Ollama, or rule-based)."""
    
    def __init__(self, backend: str | None = None, model_name: str | None = None, temperature: float = 0.0) -> None:
        self.backend = backend or settings.llm_backend
        
        # Auto-detect backend if set to "auto"
        if self.backend == "auto":
            if settings.openai_api_key:
                self.backend = "openai"
            else:
                # Try Ollama first, fallback to rule_based
                try:
                    import httpx
                    httpx.get(f"{settings.ollama_base_url}/api/tags", timeout=2)
                    self.backend = "ollama"
                except Exception:
                    self.backend = "rule_based"
        
        if self.backend == "openai":
            if not settings.openai_api_key:
                raise ValueError("OPENAI_API_KEY not set. Use LLM_BACKEND=ollama or LLM_BACKEND=rule_based for free alternatives.")
            
            # Lazy import for OpenAI client
            from langchain_openai import ChatOpenAI
            self.llm = ChatOpenAI(
                model=model_name or settings.openai_model,
                temperature=temperature,
                api_key=settings.openai_api_key,
            )
            self.prompt = ChatPromptTemplate.from_template(CLASSIFICATION_PROMPT)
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
                self.prompt = ChatPromptTemplate.from_template(CLASSIFICATION_PROMPT)
                self.use_llm = True
            except ImportError:
                # Fallback to rule-based classification
                self.rule_classifier = RuleBasedClassifier()
                self.use_llm = False
        
        elif self.backend == "rule_based":
            self.rule_classifier = RuleBasedClassifier()
            self.use_llm = False
        
        else:
            raise ValueError(f"Unsupported backend: {self.backend}. Use 'openai', 'ollama', or 'rule_based'.")
    
    def classify(self, ticket_text: str) -> TicketClassification:
        """
        Classify a support ticket.
        
        Args:
            ticket_text: The support request text to classify
            
        Returns:
            TicketClassification with category, urgency, entities, and sentiment
        """
        # Use rule-based classifier (no API needed)
        if not self.use_llm:
            return self.rule_classifier.classify(ticket_text)
        
        # Use LLM (OpenAI or Ollama)
        try:
            chain = self.prompt | self.llm
            response = chain.invoke({"ticket_text": ticket_text})
        except (ConnectionError, OSError, Exception) as e:
            # If Ollama/OpenAI connection fails, fallback to rule-based
            error_msg = str(e)
            if "Connection refused" in error_msg or "[Errno 61]" in error_msg:
                print(f"⚠️  Ollama connection failed. Falling back to rule-based classification.")
                print(f"   Tip: Make sure Ollama is running: ollama serve")
            else:
                print(f"⚠️  LLM error: {error_msg}. Falling back to rule-based classification.")
            fallback = RuleBasedClassifier()
            return fallback.classify(ticket_text)
        
        # Parse JSON response
        content = response.content.strip()
        # Remove markdown code blocks if present
        if content.startswith("```"):
            content = content.split("```")[1]
            if content.startswith("json"):
                content = content[4:]
            content = content.strip()
        
        try:
            data = json.loads(content)
        except json.JSONDecodeError:
            # Fallback to rule-based if JSON parsing fails
            print(f"Warning: LLM response parsing failed, falling back to rule-based classifier")
            fallback = RuleBasedClassifier()
            return fallback.classify(ticket_text)
        
        return TicketClassification(
            category=data.get("category", "Other"),
            urgency=data.get("urgency", "Medium"),
            key_entities=data.get("key_entities", []),
            sentiment=data.get("sentiment", "Neutral"),
        )

