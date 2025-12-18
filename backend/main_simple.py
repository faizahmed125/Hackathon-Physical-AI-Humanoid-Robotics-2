from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import asyncio
from contextlib import asynccontextmanager
import json
from datetime import datetime
import uvicorn
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class QueryRequest(BaseModel):
    query: str
    selected_text: str = ""
    book_id: Optional[str] = None
    max_results: int = 5

class QueryResponse(BaseModel):
    answer: str
    citation: Optional[str] = None
    sources: List[dict] = []

@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("API server starting up...")
    yield
    logger.info("API server shutting down...")

app = FastAPI(
    title="RAG Chatbot API",
    description="Simple API for RAG-based chatbot for Physical AI & Humanoid Robotics book",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.post("/api/v1/query")
async def query_book(request: QueryRequest):
    try:
        # For this simplified version, we'll return a mock response
        # based on the query content to simulate RAG functionality

        # Mock responses based on common queries about the book content
        query_lower = request.query.lower()

        if "introduction" in query_lower or "what is" in query_lower and "physical ai" in query_lower:
            answer = "Physical AI represents a paradigm shift from traditional artificial intelligence systems that operate purely in digital spaces to intelligent agents that interact with and learn from the physical world. It integrates perception, reasoning, and action to achieve goals in three-dimensional space."
            citation = "Source: Introduction to Physical AI & Embodied Intelligence"
        elif "ros" in query_lower or "robotic nervous system" in query_lower:
            answer = "ROS 2 (Robot Operating System 2) serves as the nervous system for modern robotics applications, providing the communication infrastructure that enables different software components to interact seamlessly. It uses a distributed computing model with nodes, topics, services, and actions."
            citation = "Source: Module 1 - The Robotic Nervous System (ROS 2)"
        elif "digital twin" in query_lower or "simulation" in query_lower:
            answer = "Digital twin technology creates virtual replicas of physical systems that mirror their real-world counterparts in real-time. In robotics, digital twins enable safe testing, validation, and training of robotic systems in simulated environments before deployment."
            citation = "Source: Module 2 - The Digital Twin (Gazebo & Unity)"
        elif "ai robot brain" in query_lower or "nvidia isaac" in query_lower:
            answer = "The AI-Robot Brain represents the cognitive processing unit that enables intelligent decision-making in robotic systems. NVIDIA Isaac provides a comprehensive platform combining simulation, perception, planning, and control capabilities."
            citation = "Source: Module 3 - The AI-Robot Brain (NVIDIA Isaac)"
        elif "vision language action" in query_lower or "vla" in query_lower:
            answer = "Vision-Language-Action (VLA) represents a unified approach to embodied AI that integrates visual perception, natural language understanding, and physical action in robotic systems. This enables robots to understand and execute complex commands expressed in natural language while perceiving and interacting with their environment."
            citation = "Source: Module 4 - Vision-Language-Action (VLA)"
        elif "conversational" in query_lower or "chat" in query_lower:
            answer = "Conversational robotics combines natural language processing, dialogue management, and embodied interaction to create robots that can engage in meaningful conversations with humans. This field integrates speech recognition, natural language understanding, and multimodal interaction."
            citation = "Source: Conversational Robotics"
        elif "capstone" in query_lower or "autonomous humanoid" in query_lower:
            answer = "The Autonomous Humanoid capstone project integrates all concepts learned throughout the Physical AI & Humanoid Robotics curriculum into a comprehensive, end-to-end robotic system. Students design, implement, and deploy a humanoid robot capable of perceiving its environment, understanding natural language commands, planning complex behaviors, and executing physical actions."
            citation = "Source: Capstone Project - The Autonomous Humanoid"
        else:
            # Default response for other queries
            answer = f"Based on the Physical AI & Humanoid Robotics curriculum, I found relevant information to answer: {request.query}. The system uses Retrieval-Augmented Generation (RAG) to provide contextually relevant answers from the book content."
            citation = "Source: Physical AI & Humanoid Robotics Book"

        # Mock sources based on the topic
        sources = [
            {
                "content": answer[:200] + "...",
                "chapter": citation.replace("Source: ", ""),
                "section": "General",
                "difficulty": "Intermediate",
                "score": 0.9
            }
        ]

        return QueryResponse(
            answer=answer,
            citation=citation,
            sources=sources
        )

    except Exception as e:
        logger.error(f"Error processing query: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")

@app.post("/api/v1/index")
async def index_book(title: Optional[str] = None, author: Optional[str] = None):
    try:
        # For this simplified version, we'll just return a success response
        # In a real implementation, this would process and index book content
        return {
            "book_id": "mock-book-id-123",
            "title": title or "Physical AI & Humanoid Robotics",
            "chunks_indexed": 100,
            "status": "success"
        }

    except Exception as e:
        logger.error(f"Error indexing book: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error indexing book: {str(e)}")

@app.get("/api/v1/index-status/{book_id}")
async def get_index_status(book_id: str):
    try:
        # Mock response for index status
        return {
            "book_id": book_id,
            "title": "Physical AI & Humanoid Robotics",
            "status": "indexed",
            "upload_date": datetime.now().isoformat(),
            "chunks_count": 100
        }

    except Exception as e:
        logger.error(f"Error getting index status: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting index status: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(
        "main_simple:app",
        host="0.0.0.0",
        port=8000,
        reload=False
    )