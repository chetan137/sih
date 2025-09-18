"""
Enhanced Chatbot Interface with both Gradio UI and FastAPI support
"""
import gradio as gr
from typing import Optional, Dict, Any
import json
from concurrent.futures import ThreadPoolExecutor

class ChatbotInterface:
    """
    Unified interface class that handles both Gradio UI and FastAPI backend
    """
    def __init__(self, qa_chain):
        """
        Initialize the interface

        Args:
            qa_chain: The RAG chain for question answering
        """
        self.qa_chain = qa_chain
        self._initialize_gradio()

    def _initialize_gradio(self):
        """Set up Gradio interface"""
        self.interface = gr.Interface(
            fn=self.process_question,
            inputs=gr.Textbox(
                lines=2,
                placeholder="Enter your question about the NetCDF data..."
            ),
            outputs=[
                gr.Textbox(label="Answer"),
                gr.JSON(label="Additional Information")
            ],
            title="NetCDF Data Explorer",
            description="Ask questions about your NetCDF data files",
            examples=[
                ["What variables are available in the dataset?"],
                ["Describe the temperature variable and its attributes"],
                ["What are the dimensions and their sizes?"],
                ["Show me the global attributes"],
                ["Which variables have a time dimension?"]
            ],
            allow_flagging="never"
        )

    def process_question(self, question: str) -> tuple[str, Dict[str, Any]]:
        """
        Process a question and return the answer with metadata

        Args:
            question: The user's question

        Returns:
            tuple: (answer text, additional information as JSON)
        """
        try:
            # Get response from QA chain
            result = self.qa_chain({"question": question})

            # Extract answer and source documents
            answer = result.get("answer", "")
            source_docs = result.get("source_documents", [])

            # Prepare additional information
            additional_info = {
                "sources": [
                    {
                        "source": doc.metadata.get("source", "unknown"),
                        "type": doc.metadata.get("type", "unknown")
                    }
                    for doc in source_docs
                ],
                "context_snippets": [
                    doc.page_content[:200] + "..."
                    for doc in source_docs
                ]
            }

            return answer, additional_info

        except Exception as e:
            error_response = {
                "error": str(e),
                "error_type": type(e).__name__
            }
            return f"Error processing question: {str(e)}", error_response

    def launch(self, **kwargs):
        """Launch the Gradio interface"""
        return self.interface.launch(**kwargs)

    async def process_api_question(self, question: str) -> Dict[str, Any]:
        """
        Process a question through the API endpoint

        Args:
            question: The user's question

        Returns:
            dict: Response containing answer and metadata
        """
        try:
            # Use ThreadPoolExecutor for blocking QA chain call
            with ThreadPoolExecutor() as executor:
                # Run QA chain in thread pool
                future = executor.submit(self.qa_chain, {"question": question})
                result = future.result()

            # Extract answer and source documents
            answer = result.get("answer", "")
            source_docs = result.get("source_documents", [])

            # Construct API response
            response = {
                "status": "success",
                "data": {
                    "answer": answer,
                    "sources": [
                        {
                            "source": doc.metadata.get("source", "unknown"),
                            "type": doc.metadata.get("type", "unknown")
                        }
                        for doc in source_docs
                    ],
                    "context_snippets": [
                        doc.page_content[:200] + "..."
                        for doc in source_docs
                    ]
                }
            }

            return response

        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "error_type": type(e).__name__
            }
