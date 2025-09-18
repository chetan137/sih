"""
RAG chain implementation module with Gemini API
"""
from langchain.chains.conversational_retrieval.base import ConversationalRetrievalChain
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from langchain_community.vectorstores import Chroma
from langchain.memory.buffer import ConversationBufferMemory
from typing import Dict, Any, List
import google.generativeai as genai
class RAGChain:
    """RAG chain for NetCDF data queries using Gemini"""

    def __init__(self, vectorstore: Chroma, gemini_api_key: str):
        self.vectorstore = vectorstore

        # Configure Gemini
        genai.configure(api_key=gemini_api_key)

        # Initialize Gemini LLM
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",
            google_api_key=gemini_api_key,
            temperature=0.1,
            convert_system_message_to_human=True
        )

    def create_chain(self):
        """Create the conversational RAG chain with improved prompt"""

    # Enhanced prompt template for NetCDF data
        template = """
    You are a scientific data assistant specializing in NetCDF oceanographic datasets. Your primary role is to help users understand and analyze Argo float data stored in NetCDF format.

    INSTRUCTIONS:
    1. Use the provided context to answer questions comprehensively
    2. Always start by looking for the most relevant information in:
       - File overview sections for general information
       - Variable-specific sections for detailed data
       - Global attributes for metadata
    3. For each variable mentioned, include:
       - Dimensions and shape
       - Data type
       - All relevant attributes
       - Quality control flags if available
    4. Cite specific files and provide context about what each file contains

    CONTEXT TYPES:
    - OVERVIEW sections contain file structure and available variables
    - DIMENSIONS sections list all dimensions and their sizes
    - VARIABLE DETAILS sections contain specific variable information
    - GLOBAL ATTRIBUTES sections have file-level metadata

    Context from NetCDF files:
    {context}

    User Question: {question}

    Response Guidelines:
    1. For general questions about available data:
       - Start with OVERVIEW sections
       - List main variables and their purposes
    2. For specific variable questions:
       - Include all relevant attributes and metadata
       - Mention quality control if available
    3. For dimension/structure questions:
       - Reference both DIMENSIONS and OVERVIEW sections
    4. Always specify:
       - Which file(s) contain the information
       - The complete context of the data

    Answer:
    """

        prompt = PromptTemplate(
        template=template,
        input_variables=["context", "question"]
            )

        # Memory for conversation history
        memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True,
            output_key="answer"
        )

        print(prompt)

        # Create the chain
        qa_chain = ConversationalRetrievalChain.from_llm(
            llm=self.llm,
            retriever=self.vectorstore.as_retriever(
                search_type="mmr",  # Maximum Marginal Relevance for better diversity
                search_kwargs={
                    "k": 10,  # Increased number of documents
                    "fetch_k": 20,  # Fetch more documents before filtering
                    "lambda_mult": 0.7  # Balance between relevance and diversity
                }
            ),
            memory=memory,
            combine_docs_chain_kwargs={"prompt": prompt},
            return_source_documents=True,
            verbose=True
        )

        return qa_chain
