from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import json
import re
from datetime import datetime
import uuid
import asyncio
from pathlib import Path

# Pydantic models for request/response
class ChatMessage(BaseModel):
    message: str
    user_type: str = "general"
    session_id: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    session_id: str
    visualization_data: Optional[Dict[str, Any]] = None
    suggestions: List[str] = []
    conversation_context: List[Dict[str, Any]] = []
    dataset_info: Optional[Dict[str, Any]] = None

class DatasetOverview(BaseModel):
    total_files: int
    total_size_mb: float
    file_details: List[Dict[str, Any]]
    last_updated: datetime
    variables: List[Dict[str, Any]]
    dimensions: List[Dict[str, Any]]
    quality_metrics: Dict[str, Any]

class VisualizationRequest(BaseModel):
    chart_type: str
    data_type: str
    session_id: str
    filters: Optional[Dict[str, Any]] = None

# Initialize FastAPI app
app = FastAPI(
    title="NetCDF Data Explorer API",
    description="API for NetCDF data analysis and visualization",
    version="1.0.0"
)

def init_chatbot(chatbot_instance):
    """
    Initialize the chatbot instance for the API

    Args:
        chatbot_instance: ChatbotInterface instance
    """
    global chat_processor
    chat_processor = chatbot_instance

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage for sessions (in production, use Redis or database)
sessions = {}
chat_processor = None  # Will be initialized with your ImprovedChatbotInterface

class ChatSessionManager:
    def __init__(self):
        self.sessions = {}

    def create_session(self) -> str:
        session_id = str(uuid.uuid4())
        self.sessions[session_id] = {
            'conversation_history': [],
            'user_type': 'general',
            'conversation_context': [],
            'dataset_info': None,
            'created_at': datetime.now(),
            'last_activity': datetime.now()
        }
        return session_id

    def get_session(self, session_id: str) -> Dict:
        if session_id not in self.sessions:
            raise HTTPException(status_code=404, detail="Session not found")
        self.sessions[session_id]['last_activity'] = datetime.now()
        return self.sessions[session_id]

    def update_session(self, session_id: str, data: Dict):
        if session_id not in self.sessions:
            raise HTTPException(status_code=404, detail="Session not found")
        self.sessions[session_id].update(data)
        self.sessions[session_id]['last_activity'] = datetime.now()

session_manager = ChatSessionManager()

# Mock data extraction functions (replace with your actual NetCDF processor)
def extract_dataset_overview() -> Dict[str, Any]:
    """Extract comprehensive dataset information"""
    return {
        "total_files": 5,
        "total_size_mb": 250.7,
        "file_details": [
            {
                "name": "temperature_data.nc",
                "size_mb": 120.3,
                "modified": "2024-01-15T10:30:00",
                "variables": ["TEMP", "QC_TEMP"]
            },
            {
                "name": "salinity_data.nc",
                "size_mb": 89.2,
                "modified": "2024-01-15T10:25:00",
                "variables": ["PSAL", "QC_PSAL"]
            }
        ],
        "last_updated": datetime.now().isoformat(),
        "variables": [
            {
                "name": "TEMP",
                "long_name": "Sea water temperature",
                "units": "degree_Celsius",
                "valid_range": [-2.0, 40.0],
                "dimensions": ["N_PROF", "N_LEVELS"]
            },
            {
                "name": "PSAL",
                "long_name": "Practical salinity",
                "units": "psu",
                "valid_range": [0.0, 50.0],
                "dimensions": ["N_PROF", "N_LEVELS"]
            }
        ],
        "dimensions": [
            {"name": "N_PROF", "size": 1500, "description": "Number of profiles"},
            {"name": "N_LEVELS", "size": 2000, "description": "Number of pressure levels"}
        ],
        "quality_metrics": {
            "valid_data_percentage": 95.2,
            "flagged_data_percentage": 3.1,
            "missing_data_percentage": 1.7
        }
    }

def extract_visualization_data(chart_type: str, data_type: str) -> Dict[str, Any]:
    """Extract data for specific visualization types"""

    if chart_type == "variable_analysis":
        return {
            "type": "pie",
            "data": {
                "labels": ["Temperature", "Salinity", "Pressure", "Quality Flags"],
                "values": [35, 30, 20, 15],
                "colors": ["#ff6b6b", "#4ecdc4", "#45b7d1", "#96ceb4"]
            },
            "layout": {
                "title": "Variable Distribution",
                "height": 400
            }
        }

    elif chart_type == "quality_assessment":
        return {
            "type": "donut",
            "data": {
                "labels": ["Valid Data", "Flagged Data", "Missing Data"],
                "values": [95.2, 3.1, 1.7],
                "colors": ["#2ecc71", "#f39c12", "#e74c3c"]
            },
            "layout": {
                "title": "Data Quality Assessment",
                "height": 300
            }
        }

    elif chart_type == "file_analysis":
        return {
            "type": "bar",
            "data": {
                "x": ["temp_data.nc", "sal_data.nc", "pres_data.nc"],
                "y": [120.3, 89.2, 41.2],
                "colors": ["#3498db", "#e74c3c", "#2ecc71"]
            },
            "layout": {
                "title": "File Size Distribution (MB)",
                "xaxis": {"title": "Files"},
                "yaxis": {"title": "Size (MB)"},
                "height": 300
            }
        }

    elif chart_type == "dimension_analysis":
        return {
            "type": "bar",
            "data": {
                "x": ["N_PROF", "N_LEVELS", "N_CALIB", "N_PARAM"],
                "y": [1500, 2000, 10, 8],
                "colors": ["#9b59b6", "#34495e", "#f39c12", "#e67e22"]
            },
            "layout": {
                "title": "Dimension Sizes",
                "xaxis": {"title": "Dimensions"},
                "yaxis": {"title": "Size"},
                "height": 300
            }
        }

    return {"type": "empty", "data": {}, "layout": {"title": "No data available"}}

def parse_response_for_visualization(response: str, question: str) -> Dict[str, Any]:
    """Parse chat response and determine appropriate visualization"""

    # Analyze response content to suggest visualization
    response_lower = response.lower()
    question_lower = question.lower()

    if any(word in response_lower for word in ["variable", "measurement", "parameter"]):
        return extract_visualization_data("variable_analysis", "variables")

    elif any(word in response_lower for word in ["quality", "flag", "valid", "missing"]):
        return extract_visualization_data("quality_assessment", "quality")

    elif any(word in response_lower for word in ["file", "size", "storage"]):
        return extract_visualization_data("file_analysis", "files")

    elif any(word in response_lower for word in ["dimension", "shape", "structure"]):
        return extract_visualization_data("dimension_analysis", "dimensions")

    return None

def generate_suggestions(question: str, response: str, user_type: str) -> List[str]:
    """Generate contextual follow-up suggestions"""

    base_suggestions = {
        "scientist": [
            "What is the measurement uncertainty for these variables?",
            "How was the data validated against reference standards?",
            "What calibration procedures were used?",
            "Are there any systematic biases documented?"
        ],
        "student": [
            "Can you explain this in simpler terms?",
            "What would be a good first analysis to try?",
            "How do I interpret these values?",
            "What are the most important things to understand?"
        ],
        "analyst": [
            "What are the data completeness statistics?",
            "How should I handle missing values?",
            "What preprocessing steps do you recommend?",
            "Are there any outliers I should be aware of?"
        ],
        "general": [
            "What else can you tell me about this dataset?",
            "How can I explore this data further?",
            "What are the most interesting aspects?",
            "What should I look at next?"
        ]
    }

    suggestions = base_suggestions.get(user_type, base_suggestions["general"])

    # Add contextual suggestions based on content
    if "temperature" in response.lower():
        suggestions.append("Show me temperature trends over time")
    if "quality" in response.lower():
        suggestions.append("What quality control measures are in place?")

    return suggestions[:4]

# API Endpoints

@app.get("/")
async def root():
    return {"message": "NetCDF Data Explorer API", "version": "1.0.0"}

@app.post("/api/chat", response_model=ChatResponse)
async def chat_endpoint(chat_message: ChatMessage):
    """Main chat endpoint that processes messages and returns structured data"""

    # Create or get session
    if not chat_message.session_id:
        session_id = session_manager.create_session()
    else:
        session_id = chat_message.session_id

    session = session_manager.get_session(session_id)

    # Update user type if provided
    if chat_message.user_type:
        session['user_type'] = chat_message.user_type

    # Use initialized chatbot for response generation
    try:
        if chat_processor is None:
            raise HTTPException(status_code=500, detail="Chatbot not initialized")
            
        # Get response from chatbot
        response_text = await chat_processor.process_message(
            chat_message.message,
            session_id=session_id,
            user_type=chat_message.user_type
        )

        # Generate visualization data
        viz_data = parse_response_for_visualization(response_text, chat_message.message)

        # Generate suggestions
        suggestions = generate_suggestions(chat_message.message, response_text, chat_message.user_type)

        # Update conversation history
        session['conversation_history'].append({
            'question': chat_message.message,
            'response': response_text,
            'timestamp': datetime.now().isoformat(),
            'user_type': chat_message.user_type
        })

        # Update session
        session_manager.update_session(session_id, session)

        return ChatResponse(
            response=response_text,
            session_id=session_id,
            visualization_data=viz_data,
            suggestions=suggestions,
            conversation_context=session['conversation_history'][-5:],  # Last 5 exchanges
            dataset_info=extract_dataset_overview()
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing chat: {str(e)}")

@app.get("/api/dataset-overview")
async def get_dataset_overview():
    """Get comprehensive dataset overview"""
    try:
        overview = extract_dataset_overview()
        return JSONResponse(content=overview)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting dataset overview: {str(e)}")

@app.post("/api/visualization")
async def get_visualization_data(viz_request: VisualizationRequest):
    """Get specific visualization data"""
    try:
        viz_data = extract_visualization_data(viz_request.chart_type, viz_request.data_type)
        return JSONResponse(content=viz_data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating visualization: {str(e)}")

@app.get("/api/session/{session_id}")
async def get_session_info(session_id: str):
    """Get session information and conversation history"""
    try:
        session = session_manager.get_session(session_id)
        return JSONResponse(content=session)
    except Exception as e:
        raise HTTPException(status_code=404, detail="Session not found")

@app.delete("/api/session/{session_id}")
async def clear_session(session_id: str):
    """Clear session conversation history"""
    try:
        session = session_manager.get_session(session_id)
        session['conversation_history'] = []
        session['conversation_context'] = []
        session_manager.update_session(session_id, session)
        return {"message": "Session cleared successfully"}
    except Exception as e:
        raise HTTPException(status_code=404, detail="Session not found")

@app.get("/api/variables")
async def get_variables():
    """Get all available variables with metadata"""
    overview = extract_dataset_overview()
    return {"variables": overview["variables"]}

@app.get("/api/dimensions")
async def get_dimensions():
    """Get all dimensions with sizes"""
    overview = extract_dataset_overview()
    return {"dimensions": overview["dimensions"]}

@app.get("/api/quality-metrics")
async def get_quality_metrics():
    """Get data quality metrics"""
    overview = extract_dataset_overview()
    return {"quality_metrics": overview["quality_metrics"]}

@app.get("/api/health")
async def health_check():
    """API health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "active_sessions": len(session_manager.sessions)
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, debug=True)
