"""Compatibility adapter exposing ChatbotInterface for main.py

If `EnhancedChatbotInterface` exists, wrap it. Otherwise provide a minimal Gradio
ChatbotInterface placeholder so imports succeed.
"""
try:
    from .EnhancedChatbotInterface import EnhancedChatbotInterface
except Exception:
    EnhancedChatbotInterface = None

class ChatbotInterface:
    def __init__(self, qa_chain, netcdf_processor=None):
        if EnhancedChatbotInterface:
            self.impl = EnhancedChatbotInterface(qa_chain, netcdf_processor)
        else:
            self.impl = None

    def launch(self, share: bool = False, debug: bool = True, server_port: int = 7860):
        if self.impl:
            return self.impl.launch(share=share, debug=debug, server_port=server_port)
        else:
            # Minimal fallback: print a message and do nothing
            print("🚀 (Fallback) ChatbotInterface launched — UI not available in this environment")
            print("Provide EnhancedChatbotInterface for full Gradio UI.")
