#!/usr/bin/env python3
"""
Enhanced Main application entry point for NetCDF RAG Chatbot with Gemini
Complete debugging and data flow tracking
"""
import os
import sys
import logging
import traceback
from pathlib import Path
from dotenv import load_dotenv
from datetime import datetime
import time

# Ensure project root is on sys.path so `src` and `config` can be imported
PROJECT_ROOT = Path(__file__).parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data_processing.netcdf_processor import NetCDFProcessor
from src.vector_db.vector_store import VectorStoreManager
from src.rag.rag_chain import RAGChain
from config.settings import Settings

def setup_enhanced_logging():
    """Setup comprehensive logging system"""
    print("🔧 Setting up logging system...")

    # Create logs directory
    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)
    print(f"   📁 Logs directory: {logs_dir}")

    # Create log filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = logs_dir / f"netcdf_rag_{timestamp}.log"

    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )

    logger = logging.getLogger(__name__)
    print(f"   📝 Log file: {log_file}")
    print("   ✅ Logging system initialized")

    return logger

def validate_environment():
    """Validate environment and display system info"""
    print("\n" + "="*70)
    print("🔍 ENVIRONMENT VALIDATION")
    print("="*70)

    # Python version
    python_version = sys.version_info
    print(f"🐍 Python version: {python_version.major}.{python_version.minor}.{python_version.micro}")

    # Current directory
    current_dir = Path.cwd()
    print(f"📁 Current directory: {current_dir}")

    # Check if .env exists
    env_file = Path(".env")
    print(f"🔧 .env file exists: {env_file.exists()}")
    if env_file.exists():
        print(f"   📄 .env file size: {env_file.stat().st_size} bytes")

    # Load and validate environment variables
    print("🔄 Loading environment variables...")
    load_dotenv()

    # Check critical environment variables
    gemini_key = os.getenv("GEMINI_API_KEY")
    verbose = os.getenv("LANGCHAIN_VERBOSE", "false").lower()

    print(f"🔑 GEMINI_API_KEY: {'✅ Found' if gemini_key else '❌ Missing'}")
    if gemini_key:
        print(f"   🔍 Key preview: {gemini_key[:15]}...{gemini_key[-5:]}")

    print(f"📋 LANGCHAIN_VERBOSE: {verbose}")

    return gemini_key is not None

def initialize_settings():
    """Initialize and validate settings"""
    print("\n" + "="*70)
    print("⚙️ SETTINGS INITIALIZATION")
    print("="*70)

    try:
        settings = Settings()
        print("✅ Settings object created successfully")

        # Display key settings
        print(f"📊 Configuration:")
        print(f"   🏠 Base directory: {settings.BASE_DIR}")
        print(f"   📁 NetCDF data path: {settings.NETCDF_DATA_PATH}")
        print(f"   🗄️ Vector DB path: {settings.VECTOR_DB_PATH}")
        print(f"   🤖 LLM model: {settings.LLM_MODEL}")
        print(f"   🔢 Temperature: {settings.LLM_TEMPERATURE}")
        print(f"   📏 Chunk size: {settings.CHUNK_SIZE}")
        print(f"   🔍 Retrieval K: {settings.RETRIEVAL_K}")

        # Check if paths exist
        paths_status = {
            "NetCDF data": settings.NETCDF_DATA_PATH,
            "Vector DB": settings.VECTOR_DB_PATH,
            "Processed data": settings.PROCESSED_DATA_PATH
        }

        print(f"\n📂 Directory status:")
        for name, path in paths_status.items():
            exists = path.exists()
            print(f"   {name}: {'✅ Exists' if exists else '❌ Missing'} - {path}")

        return settings

    except Exception as e:
        print(f"❌ Error initializing settings: {e}")
        print(f"🔍 Traceback: {traceback.format_exc()}")
        raise

def process_netcdf_files(settings, logger):
    """Process NetCDF files with detailed tracking"""
    print("\n" + "="*70)
    print("📊 NETCDF FILE PROCESSING")
    print("="*70)

    start_time = time.time()

    # Initialize processor
    print("🔧 Initializing NetCDF processor...")
    try:
        processor = NetCDFProcessor(settings.NETCDF_DATA_PATH)
        print("✅ NetCDF processor created")
    except Exception as e:
        print(f"❌ Failed to create processor: {e}")
        raise

    # Check for NetCDF files
    print(f"🔍 Scanning for NetCDF files in: {settings.NETCDF_DATA_PATH}")
    try:
        nc_files = list(settings.NETCDF_DATA_PATH.glob("*.nc"))
        print(f"📁 Found {len(nc_files)} NetCDF files:")

        total_size = 0
        for i, file_path in enumerate(nc_files, 1):
            file_size = file_path.stat().st_size
            total_size += file_size
            size_mb = file_size / (1024 * 1024)
            print(f"   {i}. {file_path.name} ({size_mb:.2f} MB)")

        if total_size > 0:
            print(f"📊 Total data size: {total_size / (1024 * 1024):.2f} MB")

        if not nc_files:
            print("❌ No NetCDF files found!")
            print(f"💡 Please add .nc files to: {settings.NETCDF_DATA_PATH}")
            return None

    except Exception as e:
        print(f"❌ Error scanning for files: {e}")
        return None

    # Process files
    print("\n🔄 Starting file processing...")
    try:
        all_chunks = processor.process_all_files()
        processing_time = time.time() - start_time

        print(f"\n📈 Processing Results:")
        print(f"   ⏱️ Processing time: {processing_time:.2f} seconds")
        print(f"   📝 Total chunks created: {len(all_chunks)}")

        if all_chunks:
            # Analyze chunks
            chunk_types = {}
            total_content_length = 0

            for chunk in all_chunks:
                chunk_type = chunk.get('metadata', {}).get('type', 'unknown')
                chunk_types[chunk_type] = chunk_types.get(chunk_type, 0) + 1
                total_content_length += len(chunk.get('content', ''))

            print(f"   📋 Chunk breakdown:")
            for chunk_type, count in chunk_types.items():
                print(f"      - {chunk_type}: {count}")

            print(f"   📄 Average chunk size: {total_content_length / len(all_chunks):.0f} characters")

            # Show sample chunk
            sample_chunk = all_chunks[0]
            print(f"   🔍 Sample chunk preview:")
            print(f"      - Type: {sample_chunk.get('metadata', {}).get('type', 'unknown')}")
            print(f"      - Source: {sample_chunk.get('metadata', {}).get('source', 'unknown')}")
            print(f"      - Content (first 200 chars): {sample_chunk.get('content', '')[:200]}...")

        logger.info(f"Processed {len(nc_files)} NetCDF files, created {len(all_chunks)} chunks")
        return all_chunks

    except Exception as e:
        print(f"❌ Error during file processing: {e}")
        print(f"🔍 Traceback: {traceback.format_exc()}")
        logger.error(f"NetCDF processing failed: {e}")
        return None

def build_vector_database(all_chunks, settings, logger):
    """Build vector database with detailed tracking"""
    print("\n" + "="*70)
    print("🗄️ VECTOR DATABASE CREATION")
    print("="*70)

    start_time = time.time()

    # Initialize vector store manager
    print("🔧 Initializing vector store manager...")
    try:
        vector_manager = VectorStoreManager(settings.VECTOR_DB_PATH, settings.GEMINI_API_KEY)
        print("✅ Vector store manager created")
    except Exception as e:
        print(f"❌ Failed to create vector manager: {e}")
        print(f"🔍 This usually indicates API key issues")
        raise

    # Create vector store
    print(f"🚀 Creating vector store from {len(all_chunks)} chunks...")
    try:
        vectorstore = vector_manager.create_vectorstore(all_chunks)
        creation_time = time.time() - start_time

        print(f"✅ Vector store created successfully!")
        print(f"   ⏱️ Creation time: {creation_time:.2f} seconds")
        print(f"   💾 Storage path: {settings.VECTOR_DB_PATH}")

        # Test vector store
        print("\n🧪 Testing vector store functionality...")
        test_queries = ["temperature", "variables", "dimensions"]

        for i, query in enumerate(test_queries, 1):
            try:
                results = vectorstore.similarity_search(query, k=3)
                print(f"   Test {i} - '{query}': Found {len(results)} similar documents")

                if results:
                    sample_result = results[0]
                    source = sample_result.metadata.get('source', 'unknown')
                    doc_type = sample_result.metadata.get('type', 'unknown')
                    print(f"      Top result: {source} ({doc_type})")
                    print(f"      Preview: {sample_result.page_content[:100]}...")

            except Exception as e:
                print(f"   ❌ Test {i} failed: {e}")

        logger.info(f"Vector store created with {len(all_chunks)} chunks")
        return vectorstore

    except Exception as e:
        print(f"❌ Error creating vector store: {e}")
        print(f"🔍 Traceback: {traceback.format_exc()}")
        logger.error(f"Vector store creation failed: {e}")
        raise

def create_rag_chain(vectorstore, settings, logger):
    """Create RAG chain with detailed tracking"""
    print("\n" + "="*70)
    print("🔗 RAG CHAIN CREATION")
    print("="*70)

    start_time = time.time()

    # Initialize RAG chain
    print("🔧 Initializing RAG chain...")
    try:
        rag_chain = RAGChain(vectorstore, settings.GEMINI_API_KEY)
        print("✅ RAG chain instance created")
    except Exception as e:
        print(f"❌ Failed to create RAG chain: {e}")
        raise

    # Create QA chain
    print("⚙️ Creating conversational QA chain...")
    try:
        qa_chain = rag_chain.create_chain()
        chain_time = time.time() - start_time

        print(f"✅ QA chain created successfully!")
        print(f"   ⏱️ Creation time: {chain_time:.2f} seconds")

        # Test RAG chain
        print("\n🧪 Testing RAG chain with sample questions...")
        test_questions = [
            "What variables are available?",
            "Describe the data structure",
            "What are the dimensions?"
        ]

        for i, question in enumerate(test_questions, 1):
            print(f"\n   Test {i}: '{question}'")
            try:
                test_start = time.time()
                result = qa_chain({"question": question})
                test_time = time.time() - test_start

                answer = result.get("answer", "No answer provided")
                source_docs = result.get("source_documents", [])

                print(f"      ✅ Response time: {test_time:.2f} seconds")
                print(f"      📄 Source documents: {len(source_docs)}")
                print(f"      💬 Answer preview: {answer[:150]}...")

                if source_docs:
                    sources = [doc.metadata.get('source', 'unknown') for doc in source_docs[:3]]
                    print(f"      📁 Sources: {', '.join(set(sources))}")

            except Exception as e:
                print(f"      ❌ Test failed: {e}")
                print(f"      🔍 Error details: {str(e)[:100]}...")

        logger.info("RAG chain created and tested successfully")
        return qa_chain

    except Exception as e:
        print(f"❌ Error creating QA chain: {e}")
        print(f"🔍 Traceback: {traceback.format_exc()}")
        logger.error(f"RAG chain creation failed: {e}")
        raise

def launch_interface(qa_chain, settings, logger):
    """Launch chat interface with detailed tracking"""
    print("\n" + "="*70)
    print("🚀 CHAT INTERFACE LAUNCH")
    print("="*70)

    # Initialize interface
    print("🎨 Initializing chat interface...")
    try:
        from src.ui import ChatbotInterface
        interface = ChatbotInterface(qa_chain)
        print("✅ Chat interface created")
    except Exception as e:
        print(f"❌ Failed to create interface: {e}")
        raise

    # Display usage information
    print("\n💡 Usage Tips:")
    print("   🔍 Try these example questions:")
    print("      - 'What variables are available in my dataset?'")
    print("      - 'Describe the temperature variable and its attributes'")
    print("      - 'What are the dimensions and their sizes?'")
    print("      - 'Show me the global attributes'")
    print("      - 'Which variables have a time dimension?'")

    print(f"\n🌐 Interface Configuration:")
    print(f"   📡 Share publicly: {settings.GRADIO_SHARE}")
    print(f"   🐛 Debug mode: {settings.GRADIO_DEBUG}")
    print(f"   � FastAPI port: 8000")
    print(f"   📡 Gradio port: 7860")

    # Launch FastAPI server in a separate thread
    print("\n🚀 Starting FastAPI server...")
    try:
        from src.api import start_api_server
        import threading
        api_thread = threading.Thread(
            target=start_api_server,
            args=(interface,),
            daemon=True
        )
        api_thread.start()
        print("✅ FastAPI server started at http://127.0.0.1:8000")
    except Exception as e:
        print(f"❌ Error launching FastAPI server: {e}")
        logger.error(f"FastAPI server launch failed: {e}")
        raise

    # Launch Gradio interface
    print("\n🚀 Starting Gradio server...")
    print("🎉 Your NetCDF RAG Chatbot is ready!")
    print("📱 Gradio UI: http://127.0.0.1:7860")
    print("📡 FastAPI endpoint: http://127.0.0.1:8000/api/chat")

    try:
        logger.info("Launching Gradio interface")
        interface.launch(share=settings.GRADIO_SHARE, debug=settings.GRADIO_DEBUG)

    except Exception as e:
        print(f"❌ Error launching Gradio interface: {e}")
        logger.error(f"Gradio interface launch failed: {e}")
        raise

def main():
    """Enhanced main application function with comprehensive debugging"""
    print("="*70)
    print("🚀 NETCDF RAG CHATBOT WITH GEMINI AI")
    print("🔬 Enhanced Version with Full Debug Tracking")
    print("="*70)
    print(f"⏰ Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # Setup logging
    logger = setup_enhanced_logging()
    logger.info("Application started")

    try:
        # Step 1: Validate Environment
        if not validate_environment():
            print("\n⚠️ Environment validation detected missing values (e.g. GEMINI_API_KEY).")
            print("   Continuing startup in development mode so the API and UI are available for testing.")
            # Do not return; allow server to start for frontend development and testing

        # Step 2: Initialize Settings
        settings = initialize_settings()

        # Step 3: Process NetCDF Files
        all_chunks = process_netcdf_files(settings, logger)
        if not all_chunks:
            print("\n❌ No data chunks were created!")
            print("Application cannot proceed without processed NetCDF data")
            return

        # Step 4: Build Vector Database
        vectorstore = build_vector_database(all_chunks, settings, logger)

        # Step 5: Create RAG Chain
        qa_chain = create_rag_chain(vectorstore, settings, logger)

        # Step 6: Launch Interface
        launch_interface(qa_chain, settings, logger)

    except KeyboardInterrupt:
        print("\n\n👋 Application stopped by user (Ctrl+C)")
        logger.info("Application stopped by user")

    except Exception as e:
        print(f"\n\n💥 CRITICAL ERROR: {e}")
        print(f"🔍 Full traceback:")
        traceback.print_exc()
        logger.critical(f"Application crashed: {e}")

        print("\n🔧 Troubleshooting tips:")
        print("   1. Check your .env file contains a valid GEMINI_API_KEY")
        print("   2. Ensure NetCDF files are in data/netcdf_files/ directory")
        print("   3. Verify all dependencies are installed: pip install -r requirements.txt")
        print("   4. Check the log files in logs/ directory for more details")

    finally:
        print(f"\n⏰ Session ended at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info("Application session ended")

if __name__ == "__main__":
    main()
