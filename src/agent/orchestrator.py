from __future__ import annotations

from typing import Dict, Any

from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder

from src.config import settings
from src.rag.retriever import Retriever
from src.agent.tools import ClassificationTool, RetrievalTool, ResponseGenerationTool
from src.agent.schemas import AgentResponse, TicketClassification


AGENT_SYSTEM_PROMPT = """You are a helpful AI assistant for customer support. Your role is to:
1. Classify incoming support requests
2. Retrieve relevant context from the knowledge base
3. Generate professional, helpful responses with citations
4. Identify when issues need human escalation

Use the available tools to complete your tasks. Always provide accurate, helpful information based on the retrieved context."""


class SupportAgent:
    """Main orchestrator agent that coordinates classification, retrieval, and response generation."""
    
    def __init__(
        self,
        retriever: Retriever | None = None,
        backend: str | None = None,
        model_name: str | None = None,
    ) -> None:
        self.retriever = retriever or Retriever()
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
        
        # Initialize tools
        self.classification_tool = ClassificationTool()
        self.retrieval_tool = RetrievalTool(retriever=self.retriever)
        # For rule_based mode, use template-based response generation
        response_backend = self.backend if self.backend in ["openai", "ollama"] else "template_based"
        self.response_tool = ResponseGenerationTool(backend=response_backend, model_name=model_name)
        
        # Initialize LLM for agent executor (optional - only used for agent mode)
        self.llm = None
        self.executor = None
        
        # Only create agent executor if using LLM backend (not template_based)
        if self.backend in ["openai", "ollama"]:
            # Create LangChain tools
            tools = [
                self.classification_tool.to_langchain_tool(),
                self.retrieval_tool.to_langchain_tool(),
                self.response_tool.to_langchain_tool(),
            ]
            
            # Initialize LLM based on backend
            if self.backend == "openai":
                if not settings.openai_api_key:
                    raise ValueError("OPENAI_API_KEY not set. Use LLM_BACKEND=ollama or LLM_BACKEND=template_based.")
                # Lazy import for OpenAI client
                from langchain_openai import ChatOpenAI
                self.llm = ChatOpenAI(
                    model=model_name or settings.openai_model,
                    temperature=0.7,
                    api_key=settings.openai_api_key,
                )
            elif self.backend == "ollama":
                # Lazy import to avoid requiring langchain_ollama unless used
                try:
                    from langchain_ollama import ChatOllama
                    self.llm = ChatOllama(
                        model=model_name or settings.ollama_model,
                        base_url=settings.ollama_base_url,
                        temperature=0.7,
                    )
                except ImportError:
                    self.llm = None
            
            # Create agent prompt
            prompt = ChatPromptTemplate.from_messages([
                ("system", AGENT_SYSTEM_PROMPT),
                ("human", "{input}"),
                MessagesPlaceholder(variable_name="agent_scratchpad"),
            ])
            
            # Create agent only if LLM is available
            if self.llm is not None:
                from langchain.agents import AgentExecutor, create_openai_tools_agent
                agent = create_openai_tools_agent(self.llm, tools, prompt)
                self.executor = AgentExecutor(agent=agent, tools=tools, verbose=True)
    
    def process_query(self, query: str, ticket_id: str | None = None, regenerate: bool = False) -> AgentResponse:
        """
        Process a support query end-to-end.
        
        Args:
            query: The customer support query
            ticket_id: Optional ticket ID for tracking
            regenerate: If True, varies retrieval and generation for different results
            
        Returns:
            AgentResponse with classification, retrieved context, and generated response
        """
        # Step 1: Classify the ticket
        classification_result = self.classification_tool.run(query)
        classification = TicketClassification(
            category=classification_result["category"],
            urgency=classification_result["urgency"],
            key_entities=classification_result["key_entities"],
            sentiment=classification_result["sentiment"],
        )
        
        # Step 2: Retrieve relevant context (vary k slightly on regeneration)
        k = 7 if regenerate else 5  # Get more context chunks on regeneration for variety
        retrieval_result = self.retrieval_tool.run(query, k=k)
        context = retrieval_result["formatted_context"]
        sources = retrieval_result["sources"]
        
        # Step 3: Generate response (pass regenerate flag for variety)
        generation_result = self.response_tool.run(query, context, regenerate=regenerate)
        response_text = generation_result["response"]
        
        # Calculate confidence based on retrieval scores
        avg_score = (
            sum(chunk["similarity_score"] for chunk in retrieval_result["chunks"])
            / len(retrieval_result["chunks"]) if retrieval_result["chunks"] else 0.0
        )
        confidence = float(avg_score)
        
        return AgentResponse(
            response=response_text,
            confidence=confidence,
            sources=sources,
            classification=classification,
            should_escalate=classification.urgency in ["High", "Critical"] and confidence < 0.7,
        )
    
    def process_with_agent(self, query: str) -> Dict[str, Any]:
        """
        Process a query using the LangChain agent (alternative approach).
        
        Args:
            query: The customer support query
            
        Returns:
            Dictionary with agent's response and intermediate steps
        """
        result = self.executor.invoke({
            "input": f"Process this support query: {query}. Classify it, retrieve relevant context, and generate a response."
        })
        return result

