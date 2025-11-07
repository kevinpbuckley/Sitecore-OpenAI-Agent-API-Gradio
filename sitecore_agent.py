"""
Sitecore Agent API Test Gradio using LangChain

This module provides a LangChain-based AI agent that uses LangChain's built-in
OpenAPI toolkit to automatically generate tools from the Sitecore Agent API spec.
"""

import logging
from typing import Dict, Any, Optional
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from spec_based_tools import create_sitecore_tools, SitecoreAuth

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SitecoreAgent:
    """AI Agent using LangChain that provides natural language interface to Sitecore"""
    
    def __init__(self, openai_api_key: str, client_id: str, client_secret: str, auto_update_spec: bool = False, model: str = "gpt-5-mini"):
        """Initialize the LangChain-based agent
        
        Args:
            openai_api_key: OpenAI API key
            client_id: Sitecore client ID
            client_secret: Sitecore client secret
            auto_update_spec: If True, download latest OpenAPI spec from Sitecore (default: False)
            model: OpenAI model to use (default: gpt-5-mini)
        """
        
        # Initialize OpenAI LLM
        self.llm = ChatOpenAI(
            api_key=openai_api_key,
            model=model,
            temperature=0.7
        )
        
        # Create authentication configuration for Sitecore
        auth = SitecoreAuth(
            client_id=client_id,
            client_secret=client_secret
        )
        
        # Generate tools from OpenAPI spec using LangChain's built-in toolkit
        self.tools = create_sitecore_tools(auth=auth, auto_update=auto_update_spec)
        
        # Initialize agent components
        self.agent_executor = self._create_agent_executor()
        
        # Conversation history
        self.conversation_history = []
        self.current_job_id = None
        
        logger.info("Sitecore LangChain Agent initialized successfully")
    
    def _create_agent_executor(self):
        """Create the LangChain agent using LanggraphReact agent"""
        
        # Create agent using create_react_agent from langgraph
        agent_executor = create_react_agent(self.llm, self.tools)
        return agent_executor
    
    def chat(self, message: str) -> str:
        """
        Process a user message and return AI response with automatic tool calling
        
        Args:
            message: User's message
            
        Returns:
            AI assistant's response
        """
        try:
            logger.info(f"Processing message: {message[:50]}...")
            
            # Execute agent with the message
            response = self.agent_executor.invoke({
                "messages": [{"role": "user", "content": message}]
            })
            
            # Extract output from response
            # The LanggraphReact agent returns messages
            if isinstance(response, dict) and "messages" in response:
                messages = response["messages"]
                # Get the last message content
                for msg in reversed(messages):
                    if hasattr(msg, "content") and msg.content:
                        output = msg.content
                        break
                else:
                    output = "No response generated"
            else:
                output = str(response)
            
            # Add to conversation history
            self.conversation_history.append({
                "role": "user",
                "content": message
            })
            self.conversation_history.append({
                "role": "assistant",
                "content": output
            })
            
            logger.info(f"Response generated successfully")
            return output
        
        except Exception as e:
            error_msg = f"Error processing message: {str(e)}"
            logger.error(error_msg)
            return error_msg
    
    def reset_conversation(self):
        """Reset the conversation history"""
        self.conversation_history = []
        self.current_job_id = None
        logger.info("Conversation reset")
    
    def get_conversation_summary(self) -> Dict[str, Any]:
        """Get summary of current conversation"""
        return {
            "message_count": len(self.conversation_history),
            "last_user_message": self.conversation_history[-2]["content"] 
                if len(self.conversation_history) >= 2 else None,
            "last_assistant_message": self.conversation_history[-1]["content"]
                if len(self.conversation_history) >= 1 else None,
        }
    
    def get_current_job_id(self) -> Optional[str]:
        """Get the current job ID"""
        return self.current_job_id