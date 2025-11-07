"""
Main entry point for the Sitecore Agent API Test Gradio

This module provides CLI options to run the agent in different modes:
- Gradio web interface
- Command-line interface  
- Test mode
"""

import argparse
import os
import sys
from dotenv import load_dotenv
from sitecore_agent import SitecoreAgent
from gradio_interface import create_gradio_app
import logging

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(levelname)s:%(name)s:%(message)s'
)
logger = logging.getLogger(__name__)

def run_gradio_interface(host: str = "0.0.0.0", port: int = 7860, share: bool = False):
    """Run the Gradio web interface"""
    print(f"🚀 Starting Sitecore Agent API Test Gradio Web Interface...")
    print(f"📡 Server: http://{host}:{port}")
    print(f"🌐 Share: {share}")
    
    app = create_gradio_app()
    app.launch(
        server_name=host,
        server_port=port,
        share=share,
        debug=False,
        show_api=False,
        quiet=False
    )

def run_cli_interface():
    """Run the command-line interface"""
    load_dotenv()
    
    # Get credentials from environment
    openai_key = os.getenv('OPENAI_API_KEY')
    client_id = os.getenv('SITECORE_CLIENT_ID')
    client_secret = os.getenv('SITECORE_CLIENT_SECRET')
    
    if not all([openai_key, client_id, client_secret]):
        print("❌ Missing required environment variables:")
        print("   - OPENAI_API_KEY")
        print("   - SITECORE_CLIENT_ID") 
        print("   - SITECORE_CLIENT_SECRET")
        print("\nPlease check your .env file.")
        return
    
    # Get optional auto-update setting
    auto_update = os.getenv('SITECORE_AUTO_UPDATE_SPEC', 'false').lower() == 'true'
    model = os.getenv('OPENAI_MODEL', 'gpt-5-mini')
    
    # Initialize agent
    try:
        agent = SitecoreAgent(
            openai_api_key=openai_key,
            client_id=client_id,
            client_secret=client_secret,
            auto_update_spec=auto_update,
            model=model
        )
        
        print("✅ Sitecore Agent API Test Gradio initialized successfully!")
        print("💬 Type your messages below (type 'quit' to exit, 'reset' to clear conversation)")
        print("-" * 60)
        
        while True:
            try:
                user_input = input("\n👤 You: ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("👋 Goodbye!")
                    break
                    
                if user_input.lower() == 'reset':
                    agent.reset_conversation()
                    print("🔄 Conversation reset.")
                    continue
                
                if not user_input:
                    continue
                
                print("\n🤖 Agent: ", end="", flush=True)
                response = agent.chat(user_input)
                print(response)
                
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"\n❌ Error: {e}")
                
    except Exception as e:
        print(f"❌ Failed to initialize agent: {e}")

def run_test_mode():
    """Run basic tests to verify the agent is working"""
    print("🧪 Running Sitecore Agent API Test Gradio Tests...")
    
    load_dotenv()
    
    # Get credentials from environment
    openai_key = os.getenv('OPENAI_API_KEY')
    client_id = os.getenv('SITECORE_CLIENT_ID')
    client_secret = os.getenv('SITECORE_CLIENT_SECRET')
    auto_update = os.getenv('SITECORE_AUTO_UPDATE_SPEC', 'false').lower() == 'true'
    model = os.getenv('OPENAI_MODEL', 'gpt-5-mini')
    
    if not all([openai_key, client_id, client_secret]):
        print("❌ Missing environment variables - check .env file")
        return False
    
    try:
        # Test 1: Agent initialization
        print("\n1. Testing agent initialization...")
        agent = SitecoreAgent(
            openai_api_key=openai_key,
            client_id=client_id,
            client_secret=client_secret,
            auto_update_spec=auto_update,
            model=model
        )
        print("✅ Agent initialized successfully")
        
        # Test 2: Basic chat without function calls
        print("\n2. Testing basic chat...")
        response = agent.chat("Hello! What can you help me with?")
        print(f"✅ Chat response received: {response[:100]}...")
        
        # Test 3: Function calling test
        print("\n3. Testing Sitecore function calling...")
        response = agent.chat("Can you list the available sites?")
        print(f"✅ Function call response: {response[:100]}...")
        
        # Test 4: Job ID generation
        print("\n4. Testing job ID generation...")
        response = agent.chat("Generate a new job ID for tracking operations")
        print(f"✅ Job ID generation: {response[:100]}...")
        
        print("\n🎉 All tests passed! The agent is working correctly.")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

def main():
    """Main entry point with CLI argument parsing"""
    parser = argparse.ArgumentParser(description="Sitecore Agent API Test Gradio")
    
    subparsers = parser.add_subparsers(dest='mode', help='Run mode')
    
    # Gradio interface
    gradio_parser = subparsers.add_parser('gradio', help='Run Gradio web interface')
    gradio_parser.add_argument('--host', default='0.0.0.0', help='Host address')
    gradio_parser.add_argument('--port', type=int, default=7860, help='Port number')
    gradio_parser.add_argument('--share', action='store_true', help='Create public share link')
    
    # CLI interface
    subparsers.add_parser('cli', help='Run command-line interface')
    
    # Test mode
    subparsers.add_parser('test', help='Run tests')
    
    args = parser.parse_args()
    
    if args.mode == 'gradio':
        run_gradio_interface(host=args.host, port=args.port, share=args.share)
    elif args.mode == 'cli':
        run_cli_interface()
    elif args.mode == 'test':
        success = run_test_mode()
        sys.exit(0 if success else 1)
    else:
        # Default to Gradio if no mode specified
        print("No mode specified, defaulting to Gradio interface...")
        run_gradio_interface()

if __name__ == "__main__":
    main()