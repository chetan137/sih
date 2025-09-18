#!/usr/bin/env python3
"""
Enhanced NetCDF RAG Chatbot Project Generator with Debug Prints
Creates complete project structure with improved debugging and error handling
Run: python create_enhanced_netcdf_rag_project.py
"""

import os
from pathlib import Path

def create_project_structure():
    """Create the complete project directory structure"""
    project_name = "netcdf-rag-chatbot-enhanced"
    project_path = Path(project_name)
    project_path.mkdir(exist_ok=True)

    directories = [
        "config", "src", "src/data_processing", "src/vector_db",
        "src/rag", "src/ui", "data", "data/netcdf_files",
        "data/processed", "vector_db", "tests", "notebooks", "docs", "logs"
    ]

    for directory in directories:
        (project_path / directory).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created directory: {directory}")

    return project_path

def get_enhanced_main_py():
    """Enhanced main.py with better debugging"""
    return """#!/usr/bin/env python3
\"\"\"
Enhanced Main application entry point for NetCDF RAG Chatbot with Gemini
\"\"\"
import os
import sys
import logging
from pathlib import Path
from dotenv import load_dotenv
from datetime import datetime

from src.data_processing.netcdf_processor import NetCDFProcessor
from src.vector_db.vector_store import VectorStoreManager
from src.rag.rag_chain import RAGChain
from src.ui.gradio_interface import ChatbotInterface
from config.settings import Settings

def setup_logging():
    \"\"\"Setup logging configuration\"\"\"
    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(f'logs/chatbot_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

def main():
    \"\"\"Enhanced main application function with debugging\"\"\"
    logger = setup_logging()

    print("="*60)
    print("🚀 STARTING ENHANCED NETCDF RAG CHATBOT WITH GEMINI")
    print("="*60)

    # Load environment variables
    load_dotenv()
    logger.info("Environment variables loaded")

    # Initialize settings
    settings = Settings()
    print(f"📁 NetCDF data path: {settings.NETCDF_DATA_PATH}")
    print(f"📁 Vector DB path: {settings.VECTOR_DB_PATH}")

    # Check for Gemini API key
    if not settings.GEMINI_API_KEY:
        print("❌ ERROR: GEMINI_API_KEY not found!")
        print("Please add your Gemini API key to the .env file:")
        print("GEMINI_API_KEY=your_api_key_here")
        logger.error("Gemini API key not found")
        return

    print(f"✅ Gemini API key found: {settings.GEMINI_API_KEY[:10]}...")
    logger.info("Gemini API key validated")

    # Step 1: Process NetCDF files
    print("\\n" + "="*50)
    print("📊 STEP 1: PROCESSING NETCDF FILES")
    print("="*50)

    processor = NetCDFProcessor(settings.NETCDF_DATA_PATH)

    # Check if NetCDF files exist
    nc_files = list(settings.NETCDF_DATA_PATH.glob("*.nc"))
    print(f"🔍 Found {len(nc_files)} NetCDF files:")
    for file in nc_files:
        print(f"   - {file.name} ({file.stat().st_size / (1024*1024):.2f} MB)")

    if not nc_files:
        print("❌ No NetCDF files found!")
        print(f"Please add .nc files to: {settings.NETCDF_DATA_PATH}")
        logger.error("No NetCDF files found")
        return

    all_chunks = processor.process_all_files()

    print(f"\\n📝 Processing Results:")
    print(f"   - Total chunks generated: {len(all_chunks)}")
    if all_chunks:
        print(f"   - Sample chunk preview: {all_chunks[0]['content'][:200]}...")
        print(f"   - Chunk types: {set(chunk['metadata'].get('type', 'unknown') for chunk in all_chunks)}")

    if not all_chunks:
        print("❌ No data chunks generated!")
        logger.error("No data chunks generated from NetCDF files")
        return

    logger.info(f"Generated {len(all_chunks)} text chunks from {len(nc_files)} files")

    # Step 2: Build vector database
    print("\\n" + "="*50)
    print("🗄️ STEP 2: BUILDING VECTOR DATABASE")
    print("="*50)

    try:
        vector_manager = VectorStoreManager(settings.VECTOR_DB_PATH, settings.GEMINI_API_KEY)
        print("✅ Vector store manager initialized")

        vectorstore = vector_manager.create_vectorstore(all_chunks)
        print("✅ Vector store created successfully")

        # Test vector store
        test_query = "temperature"
        test_results = vectorstore.similarity_search(test_query, k=2)
        print(f"\\n🔍 Vector store test with query '{test_query}':")
        print(f"   - Found {len(test_results)} similar documents")
        if test_results:
            print(f"   - Top result: {test_results[0].page_content[:150]}...")

        logger.info("Vector store created and tested successfully")

    except Exception as e:
        print(f"❌ Error creating vector store: {e}")
        logger.error(f"Vector store creation failed: {e}")
        return

    # Step 3: Create RAG chain
    print("\\n" + "="*50)
    print("🔗 STEP 3: CREATING RAG CHAIN")
    print("="*50)

    try:
        rag_chain = RAGChain(vectorstore, settings.GEMINI_API_KEY)
        print("✅ RAG chain instance created")

        qa_chain = rag_chain.create_chain()
        print("✅ QA chain created successfully")

        # Test RAG chain
        print("\\n🧪 Testing RAG chain...")
        test_question = "What variables are available?"
        try:
            test_result = qa_chain({"question": test_question})
            print(f"✅ RAG chain test successful")
            print(f"   - Question: {test_question}")
            print(f"   - Answer preview: {test_result['answer'][:200]}...")
            logger.info("RAG chain tested successfully")
        except Exception as e:
            print(f"⚠️ RAG chain test failed: {e}")
            logger.warning(f"RAG chain test failed: {e}")

    except Exception as e:
        print(f"❌ Error creating RAG chain: {e}")
        logger.error(f"RAG chain creation failed: {e}")
        return

    # Step 4: Launch interface
    print("\\n" + "="*50)
    print("🚀 STEP 4: LAUNCHING CHATBOT INTERFACE")
    print("="*50)

    try:
        interface = ChatbotInterface(qa_chain, logger)
        print("✅ Chatbot interface created")

        print("\\n🎉 ALL SYSTEMS READY!")
        print("🌐 Starting web interface...")
        print("💡 You can now ask questions about your NetCDF data!")

        logger.info("Launching Gradio interface")
        interface.launch(share=settings.GRADIO_SHARE, debug=settings.GRADIO_DEBUG)

    except Exception as e:
        print(f"❌ Error launching interface: {e}")
        logger.error(f"Interface launch failed: {e}")
        return

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\\n👋 Chatbot stopped by user")
    except Exception as e:
        print(f"\\n💥 Unexpected error: {e}")
        logging.error(f"Unexpected error: {e}")
"""

def get_enhanced_netcdf_processor():
    """Enhanced NetCDF processor with debugging"""
    return """\"\"\"
Enhanced NetCDF file processing module with debugging
\"\"\"
import xarray as xr
import pandas as pd
from pathlib import Path
from typing import List, Dict, Any
import json
import logging
import traceback

class NetCDFProcessor:
    \"\"\"Enhanced NetCDF processor with detailed logging\"\"\"

    def __init__(self, data_path: Path):
        self.data_path = Path(data_path)
        self.logger = logging.getLogger(__name__)

        print(f"🔧 NetCDFProcessor initialized")
        print(f"   - Data path: {self.data_path}")
        print(f"   - Path exists: {self.data_path.exists()}")

    def extract_metadata(self, file_path: Path) -> Dict[str, Any]:
        \"\"\"Extract metadata from a single NetCDF file with debugging\"\"\"
        print(f"\\n📋 Extracting metadata from: {file_path.name}")

        try:
            with xr.open_dataset(file_path) as ds:
                print(f"   ✅ Successfully opened NetCDF file")

                # Basic info
                variables = list(ds.variables.keys())
                dimensions = dict(ds.dims)
                global_attrs = dict(ds.attrs)

                print(f"   📊 Found {len(variables)} variables: {variables[:5]}{'...' if len(variables) > 5 else ''}")
                print(f"   📏 Found {len(dimensions)} dimensions: {dimensions}")
                print(f"   🏷️ Found {len(global_attrs)} global attributes")

                metadata = {
                    'filename': file_path.name,
                    'file_path': str(file_path),
                    'variables': variables,
                    'dimensions': dimensions,
                    'global_attributes': global_attrs,
                    'variable_descriptions': {},
                    'coordinate_variables': [],
                    'data_variables': []
                }

                # Extract variable metadata
                print("   🔍 Processing variables...")
                for i, var in enumerate(variables):
                    try:
                        var_attrs = dict(ds[var].attrs) if hasattr(ds[var], 'attrs') else {}
                        var_dims = list(ds[var].dims)
                        var_shape = ds[var].shape
                        var_dtype = str(ds[var].dtype)

                        metadata['variable_descriptions'][var] = {
                            'attributes': var_attrs,
                            'dimensions': var_dims,
                            'shape': var_shape,
                            'dtype': var_dtype
                        }

                        # Categorize variables
                        if var in ds.coords:
                            metadata['coordinate_variables'].append(var)
                        else:
                            metadata['data_variables'].append(var)

                        if i < 3:  # Show details for first 3 variables
                            print(f"     - {var}: {var_dims} {var_shape} ({var_dtype})")

                    except Exception as ve:
                        print(f"     ⚠️ Error processing variable {var}: {ve}")
                        continue

                print(f"   ✅ Metadata extraction complete")
                print(f"   📈 Data variables: {len(metadata['data_variables'])}")
                print(f"   📍 Coordinate variables: {len(metadata['coordinate_variables'])}")

                self.logger.info(f"Successfully processed {file_path.name}")
                return metadata

        except Exception as e:
            print(f"   ❌ Error processing {file_path.name}: {e}")
            print(f"   🔍 Error details: {traceback.format_exc()}")
            self.logger.error(f"Error processing {file_path}: {e}")
            return None

    def create_text_chunks(self, metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        \"\"\"Convert NetCDF metadata to searchable text chunks with debugging\"\"\"
        print(f"\\n📝 Creating text chunks for: {metadata.get('filename', 'unknown')}")

        chunks = []
        if not metadata:
            print("   ❌ No metadata provided")
            return chunks

        try:
            # File overview chunk
            print("   📋 Creating overview chunk...")
            overview = self._create_overview_chunk(metadata)
            chunks.append(overview)
            print(f"      ✅ Overview chunk created ({len(overview['content'])} chars)")

            # Variable-specific chunks
            print(f"   🔍 Creating variable chunks for {len(metadata['variable_descriptions'])} variables...")
            for var_name, var_info in metadata['variable_descriptions'].items():
                try:
                    var_chunk = self._create_variable_chunk(metadata['filename'], var_name, var_info)
                    chunks.append(var_chunk)
                except Exception as ve:
                    print(f"      ⚠️ Error creating chunk for variable {var_name}: {ve}")
                    continue

            print(f"   ✅ Created {len(chunks)} total chunks")

            # Sample chunk info
            if chunks:
                sample_chunk = chunks[0]
                print(f"   📄 Sample chunk preview: {sample_chunk['content'][:150]}...")

            return chunks

        except Exception as e:
            print(f"   ❌ Error creating text chunks: {e}")
            self.logger.error(f"Error creating text chunks: {e}")
            return []

    def _create_overview_chunk(self, metadata: Dict[str, Any]) -> Dict[str, Any]:
        \"\"\"Create file overview chunk with enhanced formatting\"\"\"
        content = f"NetCDF File: {metadata['filename']}\\n"
        content += f"="*50 + "\\n\\n"

        content += f"📊 DATA VARIABLES ({len(metadata['data_variables'])}):\\n"
        content += f"{', '.join(metadata['data_variables'])}\\n\\n"

        content += f"📍 COORDINATE VARIABLES ({len(metadata['coordinate_variables'])}):\\n"
        content += f"{', '.join(metadata['coordinate_variables'])}\\n\\n"

        content += f"📏 DIMENSIONS:\\n"
        for dim, size in metadata['dimensions'].items():
            content += f"  {dim}: {size}\\n"
        content += "\\n"

        # Add global attributes
        if metadata['global_attributes']:
            content += f"🏷️ GLOBAL ATTRIBUTES ({len(metadata['global_attributes'])}):\\n"
            for attr, value in metadata['global_attributes'].items():
                # Truncate very long attribute values
                str_value = str(value)
                if len(str_value) > 100:
                    str_value = str_value[:100] + "..."
                content += f"  {attr}: {str_value}\\n"

        return {
            'content': content,
            'metadata': {
                'source': metadata['filename'],
                'file_path': metadata['file_path'],
                'type': 'overview',
                'variables': metadata['variables'],
                'num_variables': len(metadata['variables']),
                'num_dimensions': len(metadata['dimensions'])
            }
        }

    def _create_variable_chunk(self, filename: str, var_name: str, var_info: Dict) -> Dict[str, Any]:
        \"\"\"Create enhanced variable-specific chunk\"\"\"
        content = f"VARIABLE: {var_name}\\n"
        content += f"="*30 + "\\n"
        content += f"📁 File: {filename}\\n"
        content += f"📏 Dimensions: {var_info['dimensions']} \\n"
        content += f"📊 Shape: {var_info['shape']}\\n"
        content += f"🔢 Data Type: {var_info['dtype']}\\n\\n"

        # Add variable attributes
        if var_info['attributes']:
            content += f"🏷️ ATTRIBUTES ({len(var_info['attributes'])}):\\n"
            for attr, value in var_info['attributes'].items():
                # Handle different attribute types
                str_value = str(value)
                if len(str_value) > 150:
                    str_value = str_value[:150] + "..."
                content += f"  {attr}: {str_value}\\n"
        else:
            content += "🏷️ No attributes available\\n"

        return {
            'content': content,
            'metadata': {
                'source': filename,
                'type': 'variable',
                'variable_name': var_name,
                'dimensions': var_info['dimensions'],
                'shape': var_info['shape'],
                'dtype': var_info['dtype'],
                'num_attributes': len(var_info['attributes'])
            }
        }

    def process_all_files(self) -> List[Dict[str, Any]]:
        \"\"\"Process all NetCDF files with comprehensive debugging\"\"\"
        print(f"\\n🚀 Starting to process all NetCDF files in: {self.data_path}")

        all_chunks = []
        nc_files = list(self.data_path.glob("*.nc"))

        print(f"🔍 Scanning for NetCDF files...")
        print(f"   - Search path: {self.data_path}")
        print(f"   - Found {len(nc_files)} .nc files")

        if not nc_files:
            print("❌ No .nc files found!")
            print("💡 Make sure your NetCDF files have .nc extension")
            return all_chunks

        # Process each file
        for i, file_path in enumerate(nc_files, 1):
            print(f"\\n📂 Processing file {i}/{len(nc_files)}: {file_path.name}")
            print(f"   📈 File size: {file_path.stat().st_size / (1024*1024):.2f} MB")

            try:
                metadata = self.extract_metadata(file_path)
                if metadata:
                    chunks = self.create_text_chunks(metadata)
                    all_chunks.extend(chunks)
                    print(f"   ✅ Generated {len(chunks)} chunks from {file_path.name}")
                else:
                    print(f"   ❌ Failed to extract metadata from {file_path.name}")

            except Exception as e:
                print(f"   💥 Unexpected error processing {file_path.name}: {e}")
                self.logger.error(f"Unexpected error processing {file_path}: {e}")
                continue

        print(f"\\n🎉 PROCESSING COMPLETE!")
        print(f"   📊 Files processed: {len([f for f in nc_files])}")
        print(f"   📝 Total chunks generated: {len(all_chunks)}")

        if all_chunks:
            chunk_types = {}
            for chunk in all_chunks:
                chunk_type = chunk['metadata'].get('type', 'unknown')
                chunk_types[chunk_type] = chunk_types.get(chunk_type, 0) + 1

            print(f"   📋 Chunk breakdown:")
            for chunk_type, count in chunk_types.items():
                print(f"      - {chunk_type}: {count}")

        self.logger.info(f"Processed {len(nc_files)} files, generated {len(all_chunks)} chunks")
        return all_chunks
"""

def get_enhanced_gradio_interface():
    """Enhanced Gradio interface with debugging"""
    return """\"\"\"
Enhanced Gradio chat interface module with debugging
\"\"\"
import gradio as gr
import logging
from typing import List, Tuple, Any
from datetime import datetime
import traceback

class ChatbotInterface:
    \"\"\"Enhanced Gradio interface with debugging capabilities\"\"\"

    def __init__(self, qa_chain, logger=None):
        self.qa_chain = qa_chain
        self.logger = logger or logging.getLogger(__name__)
        self.conversation_count = 0

        print("🎨 Chatbot interface initialized")
        print("   ✅ QA chain connected")
        print("   ✅ Logger configured")

    def chat_response(self, message: str, history: List[List[str]]) -> Tuple[str, List[List[str]]]:
        \"\"\"Enhanced chat response with comprehensive debugging\"\"\"
        self.conversation_count += 1

        print(f"\\n💬 CHAT REQUEST #{self.conversation_count}")
        print(f"   🕐 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"   📝 User message: {message[:100]}{'...' if len(message) > 100 else ''}")
        print(f"   📊 Current history length: {len(history)}")

        if not message.strip():
            print("   ⚠️ Empty message received")
            return "", history

        try:
            # Get response from RAG chain
            print("   🔍 Querying RAG chain...")
            result = self.qa_chain({"question": message})

            print("   ✅ RAG chain response received")
            print(f"   📄 Answer length: {len(result.get('answer', ''))}")

            response = result.get("answer", "I apologize, but I couldn't generate a response.")

            # Debug source documents
            source_docs = result.get("source_documents", [])
            print(f"   📚 Source documents: {len(source_docs)}")

            if source_docs:
                sources = []
                for i, doc in enumerate(source_docs):
                    source = doc.metadata.get('source', 'Unknown')
                    doc_type = doc.metadata.get('type', 'unknown')
                    variable = doc.metadata.get('variable_name', '')

                    sources.append(source)
                    print(f"     - Doc {i+1}: {source} (type: {doc_type}, var: {variable})")

                # Add source information to response
                unique_sources = list(set([s for s in sources if s != 'Unknown']))
                if unique_sources:
                    response += f"\\n\\n📁 **Sources:** {', '.join(unique_sources)}"
                    print(f"   📌 Sources added to response: {unique_sources}")
            else:
                print("   ⚠️ No source documents found")
                response += "\\n\\n⚠️ *Note: No specific source documents were found for this query.*"

            # Log successful interaction
            self.logger.info(f"Chat #{self.conversation_count}: Question answered successfully")

            print(f"   ✅ Response generated ({len(response)} chars)")
            print(f"   📤 Response preview: {response[:150]}...")

        except Exception as e:
            error_msg = str(e)
            print(f"   ❌ Error generating response: {error_msg}")
            print(f"   🔍 Error traceback: {traceback.format_exc()}")

            response = f"❌ Sorry, I encountered an error while processing your question: {error_msg}\\n\\n"
            response += "💡 Please try rephrasing your question or contact support if the issue persists."

            self.logger.error(f"Chat #{self.conversation_count}: Error - {error_msg}")

        # Update history
        history.append([message, response])
        print(f"   📊 Updated history length: {len(history)}")

        return "", history

    def create_interface(self) -> gr.Blocks:
        \"\"\"Create enhanced Gradio interface with better styling\"\"\"
        print("🎨 Creating Gradio interface...")

        custom_css = \"\"\"
        .chatbot {
            height: 600px !important;
        }
        .message {
            padding: 10px;
            margin: 5px;
            border-radius: 10px;
        }
        \"\"\"

        with gr.Blocks(
            title="Enhanced NetCDF Data Chatbot",
            theme=gr.themes.Soft(),
            css=custom_css
        ) as interface:

            # Enhanced header
            gr.Markdown(
                \"\"\"
                # 🔬 Enhanced NetCDF Scientific Data Chatbot

                ### Ask intelligent questions about your NetCDF datasets!

                I can help you explore:
                - 📊 **Variable descriptions** and their attributes
                - 📏 **Data dimensions** and shapes
                - 📁 **File contents** and metadata
                - 🔍 **Relationships** between variables
                - 🧮 **Data statistics** and summaries

                ---
                \"\"\"
            )

            # Status indicator
            with gr.Row():
                gr.Markdown("### 🟢 **Status:** Ready to answer your NetCDF questions!")

            # Enhanced chat interface
            chatbot = gr.Chatbot(
                height=600,
                label="NetCDF Data Assistant",
                show_label=True,
                container=True,
                elem_classes="chatbot"
            )

            with gr.Row():
                msg = gr.Textbox(
                    placeholder="Ask about variables, dimensions, attributes, or data relationships...",
                    label="Your Question",
                    scale=4,
                    lines=2
                )
                with gr.Column(scale=1):
                    submit_btn = gr.Button("🚀 Send", variant="primary", size="lg")
                    clear_btn = gr.Button("🗑️ Clear", variant="secondary", size="lg")

            # Enhanced example questions
            gr.Examples(
                label="💡 Example Questions",
                examples=[
                    "What variables are available in my dataset?",
                    "Describe the temperature variable and its attributes",
                    "What are all the dimensions in the data?",
                    "Show me the global attributes and metadata",
                    "Which variables have time dimension?",
                    "What are the coordinate variables?",
                    "Explain the data structure and organization"
                ],
                inputs=msg
            )

            # Usage tips
            gr.Markdown(
                \"\"\"
                ---
                ### 💡 Tips for better results:
                - Be specific about variable names or attributes you're interested in
                - Ask about relationships between variables
                - Request summaries or overviews for broad understanding
                - Use terms like "describe", "explain", "list", or "show me"
                \"\"\"
            )

            # Event handlers
            msg.submit(self.chat_response, [msg, chatbot], [msg, chatbot])
            submit_btn.click(self.chat_response, [msg, chatbot], [msg, chatbot])
            clear_btn.click(lambda: ([], ""), outputs=[chatbot, msg])

        print("✅ Gradio interface created successfully")
        return interface

    def launch(self, share: bool = False, debug: bool = True):
        \"\"\"Launch the enhanced Gradio interface\"\"\"
        interface = self.create_interface()

        print("\\n" + "="*60)
        print("🚀 LAUNCHING ENHANCED GRADIO INTERFACE")
        print("="*60)
        print("💡 Example questions you can ask:")
        print("   ❓ 'What variables are in my dataset?'")
        print("   ❓ 'Describe the temperature data and its attributes'")
        print("   ❓ 'What are the file dimensions and their sizes?'")
        print("   ❓ 'Show me global attributes and metadata'")
        print("   ❓ 'Which variables use the time dimension?'")
        print("\\n🌐 Starting web server...")

        try:
            self.logger.info("Launching Gradio interface")
            interface.launch(
                share=share,
                debug=debug,
                server_port=7860,
                show_api=False,
                quiet=False
            )
        except Exception as e:
            print(f"❌ Error launching interface: {e}")
            self.logger.error(f"Failed to launch interface: {e}")
            raise
"""

def create_all_enhanced_files():
    """Create all enhanced project files"""
    print("🚀 Creating Enhanced NetCDF RAG Chatbot Project...")

    # Create project structure
    project_path = create_project_structure()

    # Enhanced files
    enhanced_files = {
        "main.py": get_enhanced_main_py(),
        "src/data_processing/netcdf_processor.py": get_enhanced_netcdf_processor(),
        "src/ui/gradio_interface.py": get_enhanced_gradio_interface(),

        # Enhanced requirements
        "requirements.txt": """langchain-google-genai==2.1.10
google-generativeai==0.8.0
chromadb==0.4.15
gradio==4.0.0
xarray==2023.8.0
pandas==2.0.3
numpy==1.24.3
python-dotenv==1.0.0
sentence-transformers==2.2.2
faiss-cpu==1.7.4""",

        # Enhanced .env with examples
        ".env": """# Gemini API Key (Get from https://makersuite.google.com/app/apikey)
GEMINI_API_KEY=your_gemini_api_key_here

# Debug settings
LANGCHAIN_VERBOSE=true
LANGCHAIN_TRACING_V2=false

# Optional: Gradio settings
GRADIO_SHARE=false
GRADIO_DEBUG=true""",

        # Enhanced settings
        "config/settings.py": """\"\"\"
Enhanced configuration settings with debugging
\"\"\"
import os
from pathlib import Path

class Settings:
    \"\"\"Enhanced application settings with validation\"\"\"

    def __init__(self):
        self.BASE_DIR = Path(__file__).parent.parent
        print(f"🏠 Base directory: {self.BASE_DIR}")

        # Data paths
        self.NETCDF_DATA_PATH = self.BASE_DIR / "data" / "netcdf_files"
        self.PROCESSED_DATA_PATH = self.BASE_DIR / "data" / "processed"
        self.VECTOR_DB_PATH = self.BASE_DIR / "vector_db"

        # API configuration
        self.GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

        # Model settings
        self.EMBEDDING_MODEL = "models/text-embedding-004"
        self.LLM_MODEL = "gemini-2.0-flash"
        self.LLM_TEMPERATURE = 0.1

        # Vector database settings
        self.CHUNK_SIZE = 1000
        self.CHUNK_OVERLAP = 200
        self.RETRIEVAL_K = 5

        # Gradio settings
        self.GRADIO_SHARE = os.getenv("GRADIO_SHARE", "false").lower() == "true"
        self.GRADIO_DEBUG = os.getenv("GRADIO_DEBUG", "true").lower() == "true"

        # Validation and directory creation
        self._validate_settings()
        self._create_directories()

    def _validate_settings(self):
        \"\"\"Validate configuration settings\"\"\"
        print("🔧 Validating settings...")

        if not self.GEMINI_API_KEY:
            print("⚠️ Warning: GEMINI_API_KEY not set")
        else:
            print(f"✅ Gemini API key configured: {self.GEMINI_API_KEY[:10]}...")

        print(f"📊 Model settings:")
        print(f"   - LLM: {self.LLM_MODEL}")
        print(f"   - Embedding: {self.EMBEDDING_MODEL}")
        print(f"   - Temperature: {self.LLM_TEMPERATURE}")

    def _create_directories(self):
        \"\"\"Create necessary directories with logging\"\"\"
        print("📁 Creating directories...")

        for name, path in [
            ("Processed data", self.PROCESSED_DATA_PATH),
            ("Vector DB", self.VECTOR_DB_PATH),
            ("NetCDF data", self.NETCDF_DATA_PATH)
        ]:
            path.mkdir(parents=True, exist_ok=True)
            print(f"   ✅ {name}: {path}")""",

        # Enhanced vector store
        "src/vector_db/vector_store.py": """\"\"\"
Enhanced vector database management with debugging
\"\"\"
from typing import List, Dict, Any
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain.vectorstores import Chroma
from langchain.docstore.document import Document
from pathlib import Path
import logging
import traceback

class VectorStoreManager:
    \"\"\"Enhanced vector store manager with comprehensive debugging\"\"\"

    def __init__(self, db_path: Path, api_key: str):
        self.db_path = Path(db_path)
        self.logger = logging.getLogger(__name__)

        print(f"🗄️ VectorStoreManager initializing...")
        print(f"   📁 Database path: {self.db_path}")
        print(f"   🔑 API key provided: {bool(api_key)}")

        try:
            self.embeddings = GoogleGenerativeAIEmbeddings(
                model="models/text-embedding-004",
                google_api_key=api_key
            )
            print("   ✅ Gemini embeddings initialized")
        except Exception as e:
            print(f"   ❌ Failed to initialize embeddings: {e}")
            raise

    def create_vectorstore(self, chunks: List[Dict[str, Any]]) -> Chroma:
        \"\"\"Create vector store with comprehensive debugging\"\"\"
        print(f"\\n🔧 Creating vector store...")
        print(f"   📊 Input chunks: {len(chunks)}")

        if not chunks:
            raise ValueError("No chunks provided for vector store creation")

        try:
            # Convert chunks to documents
            print("   🔄 Converting chunks to documents...")
            documents = self._chunks_to_documents(chunks)
            print(f"   ✅ Created {len(documents)} documents")

            # Sample document info
            if documents:
                sample_doc = documents[0]
                print(f"   📄 Sample document:")
                print(f"      - Content length: {len(sample_doc.page_content)}")
                print(f"      - Metadata keys: {list(sample_doc.metadata.keys())}")
                print(f"      - Preview: {sample_doc.page_content[:100]}...")

            # Create vector store
            print("   🚀 Creating Chroma vector store...")
            print(f"   💾 Persist directory: {self.db_path}")

            vectorstore = Chroma.from_documents(
                documents=documents,
                embedding=self.embeddings,
                persist_directory=str(self.db_path)
            )

            print("   ✅ Vector store created successfully!")

            # Test the vector store
            print("   🧪 Testing vector store...")
            test_results = vectorstore.similarity_search("temperature", k=2)
            print(f"      - Test query returned {len(test_results)} results")

            if test_results:
                print(f"      - Sample result: {test_results[0].page_content[:100]}...")

            self.logger.info(f"Vector store created with {len(documents)} documents")
            return vectorstore

        except Exception as e:
            error_msg = f"Failed to create vector store: {e}"
            print(f"   ❌ {error_msg}")
            print(f"   🔍 Traceback: {traceback.format_exc()}")
            self.logger.error(error_msg)
            raise

    def _chunks_to_documents(self, chunks: List[Dict[str, Any]]) -> List[Document]:
        \"\"\"Convert text chunks to LangChain documents with validation\"\"\"
        print(f"   🔄 Converting {len(chunks)} chunks to documents...")

        documents = []
        chunk_types = {}

        for i, chunk in enumerate(chunks):
            try:
                # Validate chunk structure
                if 'content' not in chunk:
                    print(f"      ⚠️ Chunk {i}: Missing 'content' field")
                    continue

                if 'metadata' not in chunk:
                    print(f"      ⚠️ Chunk {i}: Missing 'metadata' field")
                    chunk['metadata'] = {}

                # Track chunk types
                chunk_type = chunk['metadata'].get('type', 'unknown')
                chunk_types[chunk_type] = chunk_types.get(chunk_type, 0) + 1

                # Create document
                doc = Document(
                    page_content=chunk['content'],
                    metadata=chunk['metadata']
                )
                documents.append(doc)

            except Exception as e:
                print(f"      ❌ Error processing chunk {i}: {e}")
                continue

        print(f"   📊 Document creation summary:")
        print(f"      - Successfully created: {len(documents)}")
        print(f"      - Failed: {len(chunks) - len(documents)}")
        print(f"   📋 Chunk type breakdown:")
        for chunk_type, count in chunk_types.items():
            print(f"      - {chunk_type}: {count}")

        return documents""",

        # Enhanced RAG chain
        "src/rag/rag_chain.py": """\"\"\"
Enhanced RAG chain implementation with debugging
\"\"\"
from langchain.chains import ConversationalRetrievalChain
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import PromptTemplate
from langchain.vectorstores import Chroma
from langchain.memory import ConversationBufferMemory
from typing import Dict, Any, List
import google.generativeai as genai
import logging
import traceback

class RAGChain:
    \"\"\"Enhanced RAG chain with comprehensive debugging\"\"\"

    def __init__(self, vectorstore: Chroma, gemini_api_key: str):
        self.vectorstore = vectorstore
        self.logger = logging.getLogger(__name__)

        print(f"🔗 RAGChain initializing...")
        print(f"   🗄️ Vector store provided: {bool(vectorstore)}")
        print(f"   🔑 API key provided: {bool(gemini_api_key)}")

        try:
            # Configure Gemini
            genai.configure(api_key=gemini_api_key)
            print("   ✅ Gemini API configured")

            # Initialize Gemini LLM
            self.llm = ChatGoogleGenerativeAI(
                model="gemini-2.0-flash",
                google_api_key=gemini_api_key,
                temperature=0.1,
                convert_system_message_to_human=True
            )
            print("   ✅ Gemini LLM initialized")

        except Exception as e:
            print(f"   ❌ Failed to initialize Gemini: {e}")
            raise

    def create_chain(self):
        \"\"\"Create enhanced conversational RAG chain\"\"\"
        print(f"\\n🔧 Creating RAG chain...")

        try:
            # Enhanced prompt template
            template = \"\"\"
You are an expert scientific data assistant specializing in NetCDF (Network Common Data Form) datasets.
Your expertise includes atmospheric science, oceanography, climate data, and scientific data analysis.

INSTRUCTIONS:
- Use the provided NetCDF context to answer questions accurately and comprehensively
- Always specify which file(s) and variable(s) your information comes from
- Explain technical concepts clearly for both experts and non-experts
- If data is missing from context, clearly state what information is not available
- Provide specific details about dimensions, attributes, data types, and relationships
- Use scientific terminology appropriately but explain complex concepts

CONTEXT FROM NETCDF FILES:
{context}

PREVIOUS CONVERSATION:
{chat_history}

USER QUESTION: {question}

SCIENTIFIC ANALYSIS AND ANSWER:
\"\"\"

            prompt = PromptTemplate(
                template=template,
                input_variables=["context", "chat_history", "question"]
            )
            print("   ✅ Enhanced prompt template created")

            # Enhanced memory with more capacity
            memory = ConversationBufferMemory(
                memory_key="chat_history",
                return_messages=True,
                output_key="answer",
                max_token_limit=2000
            )
            print("   ✅ Conversation memory initialized")

            # Enhanced retriever with better search
            retriever = self.vectorstore.as_retriever(
                search_type="mmr",  # Maximum Marginal Relevance for diversity
                search_kwargs={
                    "k": 6,  # Retrieve more documents
                    "fetch_k": 12,  # Fetch more for MMR selection
                    "lambda_mult": 0.7  # Balance relevance vs diversity
                }
            )
            print("   ✅ Enhanced retriever configured")

            # Test retriever
            print("   🧪 Testing retriever...")
            test_docs = retriever.get_relevant_documents("variables")
            print(f"      - Retrieved {len(test_docs)} documents for test query")

            # Create the enhanced chain
            qa_chain = ConversationalRetrievalChain.from_llm(
                llm=self.llm,
                retriever=retriever,
                memory=memory,
                combine_docs_chain_kwargs={"prompt": prompt},
                return_source_documents=True,
                verbose=True,
                max_tokens_limit=4000
            )

            print("   ✅ RAG chain created successfully!")
            self.logger.info("RAG chain initialized successfully")

            return qa_chain

        except Exception as e:
            error_msg = f"Failed to create RAG chain: {e}"
            print(f"   ❌ {error_msg}")
            print(f"   🔍 Traceback: {traceback.format_exc()}")
            self.logger.error(error_msg)
            raise""",

        # Enhanced README
        "README.md": """# Enhanced NetCDF RAG Chatbot with Gemini AI

An advanced Retrieval-Augmented Generation (RAG) chatbot for exploring NetCDF scientific datasets using Google Gemini API with comprehensive debugging and enhanced features.

## 🚀 Features

- 📊 **Advanced NetCDF Processing** - Extract comprehensive metadata from scientific datasets
- 🔍 **Intelligent Vector Search** - MMR-based similarity search for better results
- 🤖 **Gemini-Powered AI** - State-of-the-art conversational AI with scientific knowledge
- 💬 **Enhanced UI** - Beautiful Gradio interface with examples and tips
- 📝 **Comprehensive Logging** - Detailed debugging and performance monitoring
- 📁 **Source Attribution** - Always know which files and variables inform each answer
- 🔧 **Robust Error Handling** - Graceful handling of edge cases and errors

## 📋 Requirements

- Python 3.8+
- Google Gemini API key ([Get one here](https://makersuite.google.com/app/apikey))
- NetCDF files (.nc format)

## 🛠️ Installation

1. **Clone or download the project**
```bash
git clone <repository-url>
cd netcdf-rag-chatbot-enhanced
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Configure environment**
   - Edit `.env` file and add your Gemini API key:
```bash
GEMINI_API_KEY=your_actual_api_key_here
```

4. **Add your NetCDF files**
   - Place your `.nc` files in `data/netcdf_files/`
   - The system will automatically process them on startup

5. **Run the application**
```bash
python main.py
```

## 💡 Usage Examples

Ask intelligent questions about your NetCDF data:

### Basic Queries
- "What variables are available in my dataset?"
- "Describe the temperature variable"
- "What are the dimensions and their sizes?"

### Advanced Queries
- "Which variables have a time dimension?"
- "Compare the attributes of temperature and humidity variables"
- "Explain the coordinate system used in this dataset"
- "What is the temporal and spatial coverage of the data?"

### Metadata Exploration
- "Show me all global attributes"
- "What units are used for each variable?"
- "Describe the data structure and organization"

## 🏗️ Project Structure

```
netcdf-rag-chatbot-enhanced/
├── main.py                 # Enhanced main application with debugging
├── requirements.txt        # Python dependencies
├── .env                   # Environment configuration
├── config/
│   └── settings.py        # Enhanced configuration settings
├── src/
│   ├── data_processing/
│   │   └── netcdf_processor.py    # Enhanced NetCDF processing
│   ├── vector_db/
│   │   └── vector_store.py        # Enhanced vector database
│   ├── rag/
│   │   └── rag_chain.py          # Enhanced RAG implementation
│   └── ui/
│       └── gradio_interface.py    # Enhanced chat interface
├── data/
│   ├── netcdf_files/      # Place your .nc files here
│   └── processed/         # Processed data cache
├── vector_db/             # Vector database storage
├── logs/                  # Application logs
└── tests/                 # Unit tests
```

## 🔧 Configuration

The application uses several configuration options in `config/settings.py`:

- **Model Settings**: Gemini model selection and parameters
- **Vector Database**: Chunk size, overlap, and retrieval settings
- **Interface**: Gradio sharing and debug options
- **Paths**: Data directories and database locations

## 📊 Debug Output

The enhanced version provides comprehensive debugging:

- **File Processing**: Detailed progress for each NetCDF file
- **Vector Store**: Document creation and indexing status
- **RAG Chain**: Query processing and response generation
- **Chat Interface**: User interactions and response quality
- **Logging**: Persistent logs in `logs/` directory

## 🐛 Troubleshooting

### Common Issues

1. **No NetCDF files found**
   - Ensure files have `.nc` extension
   - Check the `data/netcdf_files/` directory path
   - Verify file permissions

2. **Gemini API errors**
   - Verify your API key is correct
   - Check internet connectivity
   - Ensure you have API quota available

3. **Memory issues with large files**
   - Reduce `CHUNK_SIZE` in settings
   - Process files individually
   - Increase system RAM if possible

4. **Vector store creation fails**
   - Clear the `vector_db/` directory
   - Check disk space availability
   - Restart the application

## 📈 Performance Tips

- **File Size**: Works best with files under 100MB
- **Variables**: Optimal with 10-50 variables per file
- **Attributes**: Rich metadata improves response quality
- **Questions**: Specific queries get better answers than broad ones

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add comprehensive debugging to new features
4. Test with various NetCDF file types
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Google Gemini AI team for the excellent language model
- Gradio team for the intuitive interface framework
- xarray and NetCDF community for scientific data tools
- LangChain team for RAG implementation tools
""",

        # Enhanced gitignore
        ".gitignore": """# Environment variables
.env

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Data and databases
data/netcdf_files/*.nc
vector_db/
*.db
*.sqlite3

# Logs and debugging
logs/
*.log
debug_output/

# Jupyter Notebooks
.ipynb_checkpoints
notebooks/*.ipynb

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Temporary files
*.tmp
*.temp
.cache/""",
    }

    # Create all enhanced files
    for file_path, content in enhanced_files.items():
        full_path = project_path / file_path
        full_path.parent.mkdir(parents=True, exist_ok=True)

        with open(full_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"✅ Created: {file_path}")

    # Create __init__.py files
    init_files = [
        "src/__init__.py", "src/data_processing/__init__.py",
        "src/vector_db/__init__.py", "src/rag/__init__.py",
        "src/ui/__init__.py", "tests/__init__.py", "config/__init__.py"
    ]

    for init_file in init_files:
        with open(project_path / init_file, 'w') as f:
            f.write('"""Enhanced package initialization"""\n')
        print(f"✅ Created: {init_file}")

    print(f"\n🎉 ENHANCED PROJECT '{project_path}' CREATED SUCCESSFULLY!")
    print("\n📋 Next steps:")
    print(f"1. cd {project_path}")
    print("2. pip install -r requirements.txt")
    print("3. Get Gemini API key: https://makersuite.google.com/app/apikey")
    print("4. Edit .env file with your API key")
    print("5. Add your NetCDF files to data/netcdf_files/")
    print("6. python main.py")
    print("\n💡 Features in this enhanced version:")
    print("   🔍 Comprehensive debugging and logging")
    print("   📊 Better NetCDF metadata extraction")
    print("   🤖 Enhanced RAG chain with MMR search")
    print("   💬 Improved chat interface with examples")
    print("   ⚡ Robust error handling and validation")
    print("   📈 Performance monitoring and optimization")

if __name__ == "__main__":
    create_all_enhanced_files()
