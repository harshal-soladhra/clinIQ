import os
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, Optional
from datetime import datetime
from motor.motor_asyncio import AsyncIOMotorClient #FastAPI to interact with MongoDB without blocking the server
from dotenv import load_dotenv

# from graph.langgraph_pipeline import run_pipeline
from backend.graph.langgraph_pipeline import run_pipeline
# from agents.chat_agent import chat as chat_logic
from backend.agents.chat_agent import chat as chat_logic

# Load environment variables
load_dotenv(dotenv_path=os.path.abspath(os.path.join(os.path.dirname(__file__), ".env")))

app = FastAPI(title="ClinIQ — AI Clinical Decision Support")

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this to the frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# MongoDB Setup
MONGO_URI = os.getenv("MONGO_URI")
client = AsyncIOMotorClient(MONGO_URI)
db = client.get_database("cliniq_db")
sessions_collection = db.get_collection("patient_sessions")

class PatientInput(BaseModel):
    age: int
    gender: str
    symptoms: str
    vitals: Dict[str, Any]
    current_medications: Optional[str] = ""
    lab_values: Optional[str] = ""
    patient_history: Optional[str] = ""
    family_history: Optional[str] = ""

class ChatRequest(BaseModel):
    message: str
    conversation_history: list = []

@app.get("/health")
def health_check():
    return {"status": "ClinIQ is running"}

@app.post("/analyze")
async def analyze_patient(data: PatientInput):
    try:
        # 1. Run the LangGraph Pipeline
        result = run_pipeline(data.dict())
        
        # 2. Store session in MongoDB
        session_data = {
            "timestamp": datetime.utcnow(),
            "input": data.dict(),
            "analysis": {
                "diagnoses": result.get("diagnoses", []),
                "risks": result.get("risks", {}),
                "recommendations": result.get("recommendations", {}),
                "error": result.get("error", "")
            }
        }
        await sessions_collection.insert_one(session_data)
        
        return session_data["analysis"]
        
    except Exception as e:
        print(f"Server Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat")
async def chat_endpoint(data: ChatRequest):
    try:
        result = chat_logic(data.message, data.conversation_history)
        return result
    except Exception as e:
        print(f"Chat Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
