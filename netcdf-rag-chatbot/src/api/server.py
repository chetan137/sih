"""
Initialize FastAPI server alongside Gradio interface
"""
import uvicorn
from .api import app, init_chatbot

def start_api_server(chatbot, host="127.0.0.1", port=8000):
    """
    Start the FastAPI server for React frontend

    Args:
        chatbot: ChatbotInterface instance
        host: Server host
        port: Server port
    """
    # Initialize chatbot instance in API
    init_chatbot(chatbot)

    # Start FastAPI server
    uvicorn.run(
        app,
        host=host,
        port=port,
        log_level="info"
    )
