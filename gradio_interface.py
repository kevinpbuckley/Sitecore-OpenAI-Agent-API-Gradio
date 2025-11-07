"""
Gradio Web Interface for Sitecore Agent API Test Gradio

This module provides a web-based user interface using Gradio
to interact with the Sitecore Agent API Test Gradio through a natural language interface.
"""

import gradio as gr
import os
from dotenv import load_dotenv
from sitecore_agent import SitecoreAgent
import logging
from typing import List, Tuple

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SitecoreGradioInterface:
    """Gradio interface for the Sitecore Agent API Test Gradio"""
    
    def __init__(self):
        self.agent = None
        self.conversation_history: List[Tuple[str, str]] = []
        
        # Load default values from environment
        self.default_openai_key = os.getenv('OPENAI_API_KEY', '')
        self.default_client_id = os.getenv('SITECORE_CLIENT_ID', '')
        self.default_client_secret = os.getenv('SITECORE_CLIENT_SECRET', '')
        
        # Auto-initialize flag
        self.auto_init_ready = bool(self.default_openai_key and self.default_client_id and self.default_client_secret)
        
        # Log loaded values (safely)
        logger.info(f"Environment variables loaded - OpenAI: {bool(self.default_openai_key)}, Client ID: {bool(self.default_client_id)}, Client Secret: {bool(self.default_client_secret)}")
        logger.info(f"Auto-initialization ready: {self.auto_init_ready}")
        logger.info("Gradio interface initialized")
    
    def get_env_defaults(self):
        """Get current environment variable values"""
        # Reload environment variables to ensure fresh values
        load_dotenv(override=True)
        return {
            'openai_key': os.getenv('OPENAI_API_KEY', ''),
            'client_id': os.getenv('SITECORE_CLIENT_ID', ''), 
            'client_secret': os.getenv('SITECORE_CLIENT_SECRET', '')
        }
    
    def auto_initialize_agent(self):
        """Auto-initialize the agent if environment variables are available"""
        if self.auto_init_ready and not self.agent:
            env_defaults = self.get_env_defaults()
            result = self.initialize_agent(
                env_defaults['openai_key'], 
                env_defaults['client_id'], 
                env_defaults['client_secret']
            )
            logger.info(f"Auto-initialization result: {result}")
            return result, self.get_agent_status_with_indicator()
        elif self.agent:
            return "✅ Agent already initialized", self.get_agent_status_with_indicator()
        else:
            return "❌ Missing environment variables for auto-initialization", "🔴 Agent not ready"
    
    def get_agent_status_with_indicator(self) -> str:
        """Get agent status with visual indicator"""
        if not self.agent:
            return "🔴 Agent not initialized"
        
        try:
            summary = self.agent.get_conversation_summary()
            job_id = self.agent.get_current_job_id()
            
            status = f"""
🟢 Agent Status: Active and Ready
📝 Messages in conversation: {summary['message_count']}
🔗 Current Job ID: {job_id or 'None'}
"""
            
            if summary['last_user_message']:
                status += f"\n💬 Last message: {summary['last_user_message'][:100]}..."
                
            return status
        except Exception as e:
            return f"🟡 Agent initialized but connection issue: {str(e)}"
    
    def initialize_agent(self, openai_key: str, client_id: str, client_secret: str) -> str:
        """Initialize the Sitecore agent with provided credentials"""
        try:
            if not openai_key or not client_id or not client_secret:
                return "❌ Error: All fields are required (OpenAI API Key, Client ID, Client Secret)"
            
            # Get optional settings from environment
            import os
            auto_update = os.getenv('SITECORE_AUTO_UPDATE_SPEC', 'false').lower() == 'true'
            model = os.getenv('OPENAI_MODEL', 'gpt-5-mini')
            
            # Initialize the agent with credentials
            self.agent = SitecoreAgent(
                openai_api_key=openai_key,
                client_id=client_id,
                client_secret=client_secret,
                auto_update_spec=auto_update,
                model=model
            )
            
            logger.info("Agent initialized successfully")
            return "✅ Agent initialized successfully! You can now start chatting."
            
        except Exception as e:
            error_msg = f"❌ Failed to initialize agent: {str(e)}"
            logger.error(error_msg)
            return error_msg
    
    def chat_with_agent(self, message: str, history) -> Tuple[str, list]:
        """Process a chat message with the agent"""
        if not self.agent:
            error_response = "❌ Please initialize the agent first by providing your credentials and clicking 'Initialize Agent'."
            history.append({"role": "user", "content": message})
            history.append({"role": "assistant", "content": error_response})
            return "", history
        
        if not message.strip():
            error_response = "Please enter a message."
            history.append({"role": "user", "content": message})
            history.append({"role": "assistant", "content": error_response})
            return "", history
        
        try:
            # Add user message
            history.append({"role": "user", "content": message})
            
            # Get response from agent
            response = self.agent.chat(message)
            
            # Add assistant response
            history.append({"role": "assistant", "content": response})
            
            # Store in instance history (convert for compatibility)
            self.conversation_history = [(msg["content"] if msg["role"] == "user" else "", msg["content"] if msg["role"] == "assistant" else "") for msg in history if msg["role"] in ["user", "assistant"]]
            
            logger.info(f"Processed message: {message[:50]}...")
            return "", history
            
        except Exception as e:
            error_response = f"❌ Error: {str(e)}"
            history.append({"role": "assistant", "content": error_response})
            logger.error(f"Chat error: {str(e)}")
            return "", history
    
    def reset_conversation(self) -> Tuple[list, str]:
        """Reset the conversation history"""
        if self.agent:
            self.agent.reset_conversation()
        
        self.conversation_history = []
        logger.info("Conversation reset")
        return [], "Conversation reset successfully."
    
    def get_initial_status(self) -> str:
        """Get the initial agent status - called right before interface is shown"""
        logger.info(f"Getting initial status. Agent exists: {self.agent is not None}")
        return self.get_agent_status_with_indicator()
    
    def create_interface(self):
        """Create the Gradio interface"""
        
        # Get fresh environment defaults
        env_defaults = self.get_env_defaults()
        
        with gr.Blocks(
            title="Sitecore Agent API Test Gradio",
            theme=gr.themes.Soft(
                primary_hue="red",
                secondary_hue="orange",
            ),
            css="""
            /* Sitecore Brand Colors - Based on their gradient footer */
            :root {
                --sitecore-red: #EB1F1F;
                --sitecore-purple: #8B5CF6;
                --sitecore-blue: #3B82F6;
                --sitecore-pink: #EC4899;
                --sitecore-dark: #1F1F1F;
                --sitecore-gray: #58595B;
                --sitecore-light-gray: #F5F5F5;
            }
            
            .main-container { max-width: 1400px; margin: auto; }
            
            .config-section { 
                background: linear-gradient(135deg, #F5F5F5 0%, #E8E8E8 100%);
                padding: 15px; 
                border-radius: 8px; 
                margin-bottom: 15px;
                border-left: 4px solid var(--sitecore-red);
            }
            
            .chat-section { 
                background: #ffffff; 
                padding: 25px; 
                border-radius: 10px; 
                min-height: 600px;
                box-shadow: 0 2px 8px rgba(0,0,0,0.05);
            }
            
            .status-section { 
                background: linear-gradient(135deg, #FFF1F2 0%, #FFE4E6 100%);
                padding: 15px; 
                border-radius: 8px;
                border: 1px solid rgba(235, 31, 31, 0.2);
            }
            
            .chat-container { height: 70vh; min-height: 500px; }
            .input-row { margin-top: 15px; }
            
            .send-button { 
                height: 56px;
                background: linear-gradient(90deg, #EC4899 0%, #8B5CF6 50%, #3B82F6 100%) !important;
                border: none !important;
                color: white !important;
                font-weight: 600 !important;
            }
            
            .send-button:hover {
                opacity: 0.9 !important;
                transform: translateY(-1px);
                box-shadow: 0 4px 12px rgba(236, 72, 153, 0.4) !important;
            }
            
            .config-row { margin-bottom: 20px; }
            
            /* Enhanced textbox visibility with Sitecore colors */
            input[type="text"], input[type="password"], textarea {
                border: 2px solid #D1D5DB !important;
                background: white !important;
                border-radius: 6px !important;
                transition: all 0.2s ease !important;
            }
            
            input[type="text"]:focus, input[type="password"]:focus, textarea:focus {
                border: 2px solid #EC4899 !important;
                box-shadow: 0 0 0 3px rgba(236, 72, 153, 0.1) !important;
                outline: none !important;
            }
            
            /* Button styling with gradient accent */
            button {
                border-radius: 6px !important;
                font-weight: 500 !important;
                transition: all 0.2s ease !important;
            }
            
            /* Primary action buttons */
            button.primary {
                background: linear-gradient(90deg, #EC4899 0%, #8B5CF6 100%) !important;
                color: white !important;
            }
            
            /* Header styling */
            h1, h2, h3 {
                color: var(--sitecore-dark) !important;
            }
            
            /* Chat bubbles */
            .message.user {
                background: linear-gradient(135deg, #FFF1F2 0%, #FFE4E6 100%) !important;
                border-left: 3px solid #EC4899 !important;
            }
            
            .message.bot {
                background: linear-gradient(135deg, #F5F3FF 0%, #EDE9FE 100%) !important;
                border-left: 3px solid #8B5CF6 !important;
            }
            """
        ) as interface:
            
            gr.Markdown(
                """
                # 🤖 Sitecore Agent API Test Gradio
                
                Welcome to the Sitecore Agent API Test Gradio! This tool provides a natural language interface to manage your Sitecore content, pages, and components.
                
                ## Quick Start:
                1. **Check the status** - If you see 🟢 below, the agent is ready!
                2. **If needed, initialize manually** using the credentials from your .env file
                3. **Start chatting** with the agent using natural language
                
                ## Example Commands:
                - "List all sites available"
                - "Show me pages on the main website"
                - "Create a new page called 'About Us'"
                - "Search for images in the media library"
                - "Add a hero component to the homepage"
                """,
                elem_classes=["main-container"]
            )
            
            with gr.Row(elem_classes=["config-section", "config-row"]):
                gr.Markdown("## 🔧 Configuration")
                
                with gr.Column(scale=2):
                    with gr.Row():
                        openai_key = gr.Textbox(
                            label="OpenAI API Key",
                            placeholder="sk-...",
                            type="password",
                            value=env_defaults['openai_key'],
                            info="Your OpenAI API key for GPT-4 access",
                            scale=1
                        )
                        
                        client_id = gr.Textbox(
                            label="Sitecore Client ID", 
                            placeholder="Enter your Sitecore client ID",
                            value=env_defaults['client_id'],
                            info="OAuth client ID from Sitecore",
                            scale=1
                        )
                        
                        client_secret = gr.Textbox(
                            label="Sitecore Client Secret",
                            placeholder="Enter your Sitecore client secret", 
                            type="password",
                            value=env_defaults['client_secret'],
                            info="OAuth client secret from Sitecore",
                            scale=1
                        )
                
                with gr.Column(scale=1):
                    with gr.Row():
                        init_button = gr.Button("🚀 Initialize Agent", variant="primary", size="sm", scale=1)
                        auto_init_button = gr.Button("⚡ Auto-Initialize", variant="secondary", size="sm", scale=1)
                    
                    agent_status = gr.Textbox(
                        label="Agent Status",
                        interactive=False,
                        elem_classes=["status-section"],
                        value=self.get_initial_status(),
                        max_lines=6,
                        lines=6
                    )
            
            # Initialization status (smaller, less prominent)
            init_status = gr.Textbox(
                label="Initialization Status",
                interactive=False,
                value="🟢 Agent auto-initialized successfully!" if self.auto_init_ready and self.agent else ("Auto-initialization available" if self.auto_init_ready else "Ready to initialize..."),
                visible=False  # Hide by default since we show status above
            )
            
            # Main Chat Interface - Traditional Layout
            gr.Markdown("## 💬 Chat with Your Sitecore AI Assistant", elem_classes=["main-container"])
            
            with gr.Row(elem_classes=["chat-section"]):
                with gr.Column(scale=1):
                    chatbot = gr.Chatbot(
                        label="",
                        height=600,
                        show_label=False,
                        placeholder="🤖 Sitecore AI Assistant is ready! Try asking:\n\n• 'List all sites available'\n• 'Show me pages on the main website'\n• 'What can you help me with?'",
                        elem_classes=["chat-container"],
                        avatar_images=("👤", "🤖"),
                        bubble_full_width=False,
                        type="messages"
                    )
                    
                    with gr.Row(elem_classes=["input-row"]):
                        msg = gr.Textbox(
                            label="",
                            placeholder="Ask me anything about your Sitecore content...",
                            lines=3,
                            scale=5,
                            show_label=False
                        )
                        
                        with gr.Column(scale=1, min_width=100):
                            send_button = gr.Button("📤 Send", variant="primary", elem_classes=["send-button"], size="lg")
                            reset_button = gr.Button("🔄 Reset", variant="secondary", size="sm")
            
            # Event handlers
            init_button.click(
                fn=self.initialize_agent,
                inputs=[openai_key, client_id, client_secret],
                outputs=[init_status]
            ).then(
                fn=self.get_initial_status,
                outputs=[agent_status]
            )
            
            auto_init_button.click(
                fn=self.auto_initialize_agent,
                outputs=[init_status, agent_status]
            )
            
            send_button.click(
                fn=self.chat_with_agent,
                inputs=[msg, chatbot],
                outputs=[msg, chatbot]
            ).then(
                fn=self.get_initial_status,
                outputs=[agent_status]
            )
            
            msg.submit(
                fn=self.chat_with_agent,
                inputs=[msg, chatbot],
                outputs=[msg, chatbot]
            ).then(
                fn=self.get_initial_status,
                outputs=[agent_status]
            )
            
            reset_button.click(
                fn=self.reset_conversation,
                outputs=[chatbot, init_status]
            )
            
            # Footer
            gr.Markdown(
                """
                ---
                
                ### 🔗 Helpful Links:
                - [Sitecore Agent API Documentation](https://api-docs.sitecore.com/ai-capabilities/agent-api)
                - [OpenAI API Documentation](https://platform.openai.com/docs)
                
                ### 🆘 Need Help?
                - Try asking: "What can you help me with?"
                - Use the status checker to see current agent state
                - Reset the conversation if you encounter issues
                """,
                elem_classes=["main-container"]
            )
            
        return interface
    
    def create_interface_with_auto_init(self):
        """Create the interface and auto-initialize if possible"""
        # Auto-initialize FIRST if environment variables are available
        if self.auto_init_ready:
            logger.info("Auto-initializing agent with environment variables...")
            env_defaults = self.get_env_defaults()
            init_result = self.initialize_agent(
                env_defaults['openai_key'], 
                env_defaults['client_id'], 
                env_defaults['client_secret']
            )
            logger.info(f"Auto-initialization completed: {init_result}")
        
        # THEN create the interface with the agent already initialized
        interface = self.create_interface()
        
        return interface

def create_gradio_app():
    """Create and return the Gradio application with auto-initialization"""
    interface = SitecoreGradioInterface()
    return interface.create_interface_with_auto_init()

if __name__ == "__main__":
    app = create_gradio_app()
    app.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,
        debug=True
    )