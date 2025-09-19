from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, BackgroundTasks, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import List, Optional
import os
from dotenv import load_dotenv
import uvicorn
import json
import asyncio
from datetime import datetime

from database import get_db, engine, Base
from models import Question, Report, Document, Usage
from schemas import QuestionCreate, QuestionResponse, ReportResponse, DocumentResponse, UsageResponse
from services.ai_service import AIService
from services.document_service import DocumentService
from services.pathway_service import PathwayService
from services.flexprice_service import FlexpriceService

# Load environment variables
load_dotenv()

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="Smart Research Assistant API",
    description="AI-powered research assistant with live data integration",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:3000").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Services will be initialized in route handlers with database sessions
# ai_service = AIService()
document_service = DocumentService()
pathway_service = PathwayService()
flexprice_service = FlexpriceService()

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    await pathway_service.start()
    print("Smart Research Assistant API started successfully!")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    await pathway_service.stop()
    print("Smart Research Assistant API shutdown complete!")

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "Smart Research Assistant API is running!"}

@app.post("/api/ask", response_model=ReportResponse)
async def ask_question(
    question_data: QuestionCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Process a research question and generate a comprehensive report
    """
    try:
        # Track usage for billing
        await flexprice_service.track_question()
        
        # Save question to database
        question = Question(
            text=question_data.question,
            user_id=question_data.user_id or "anonymous"
        )
        db.add(question)
        db.commit()
        db.refresh(question)
        
        # Create AI service instance with database session
        ai_service = AIService(db)
        
        # Process question with AI service
        report_data = await ai_service.process_question(
            question=question_data.question,
            question_id=question.id,
            db=db
        )
        
        # Save report to database
        report = Report(
            question_id=question.id,
            summary=report_data["summary"],
            key_takeaways=report_data["key_takeaways"],
            sources=report_data["sources"],
            confidence_score=report_data["confidence_score"],
            processing_time=report_data["processing_time"]
        )
        db.add(report)
        db.commit()
        db.refresh(report)
        
        # Track report generation for billing
        background_tasks.add_task(flexprice_service.track_report, report.id)
        
        return ReportResponse(
            id=report.id,
            question=question.text,
            summary=report.summary,
            keyTakeaways=report.key_takeaways,
            sources=report.sources,
            timestamp=report.created_at,
            confidence=report.confidence_score,
            processingTime=report.processing_time
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing question: {str(e)}")

@app.post("/api/upload", response_model=DocumentResponse)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload and process a document for research
    """
    try:
        # Validate file type
        allowed_types = ["application/pdf", "text/plain", "application/msword", 
                        "application/vnd.openxmlformats-officedocument.wordprocessingml.document"]
        
        if file.content_type not in allowed_types:
            raise HTTPException(status_code=400, detail="Unsupported file type")
        
        # Process document
        document_data = await document_service.process_upload(file)
        
        # Save document to database
        document = Document(
            filename=document_data["filename"],
            file_path=document_data["file_path"],
            file_type=document_data["file_type"],
            file_size=document_data["file_size"],
            content_preview=document_data["content_preview"],
            processing_status="completed"
        )
        db.add(document)
        db.commit()
        db.refresh(document)
        
        # Track usage for billing
        await flexprice_service.track_upload(document.id)
        
        return DocumentResponse(
            id=document.id,
            filename=document.filename,
            fileType=document.file_type,
            fileSize=document.file_size,
            status=document.processing_status,
            uploadedAt=document.created_at
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error uploading document: {str(e)}")

@app.get("/api/documents", response_model=List[DocumentResponse])
async def get_documents(db: Session = Depends(get_db)):
    """
    Get all uploaded documents
    """
    documents = db.query(Document).all()
    return [
        DocumentResponse(
            id=doc.id,
            filename=doc.filename,
            fileType=doc.file_type,
            fileSize=doc.file_size,
            status=doc.processing_status,
            uploadedAt=doc.created_at
        )
        for doc in documents
    ]

@app.get("/api/reports", response_model=List[ReportResponse])
async def get_reports(
    limit: int = 10,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """
    Get all generated reports
    """
    reports = db.query(Report).join(Question).offset(offset).limit(limit).all()
    return [
        ReportResponse(
            id=report.id,
            question=report.question.text,
            summary=report.summary,
            keyTakeaways=report.key_takeaways,
            sources=report.sources,
            timestamp=report.created_at,
            confidence=report.confidence_score,
            processingTime=report.processing_time
        )
        for report in reports
    ]

@app.get("/api/reports/{report_id}", response_model=ReportResponse)
async def get_report(report_id: int, db: Session = Depends(get_db)):
    """
    Get a specific report by ID
    """
    report = db.query(Report).join(Question).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    
    return ReportResponse(
        id=report.id,
        question=report.question.text,
        summary=report.summary,
        keyTakeaways=report.key_takeaways,
        sources=report.sources,
        timestamp=report.created_at,
        confidence=report.confidence_score,
        processingTime=report.processing_time
    )

@app.get("/api/usage", response_model=UsageResponse)
async def get_usage_stats(db: Session = Depends(get_db)):
    """
    Get usage statistics for billing and dashboard
    """
    try:
        stats = await flexprice_service.get_usage_stats()
        
        # Get database stats
        total_questions = db.query(Question).count()
        total_reports = db.query(Report).count()
        total_documents = db.query(Document).count()
        
        return UsageResponse(
            totalQuestions=total_questions,
            totalReports=total_reports,
            totalDocuments=total_documents,
            creditsUsed=int(stats.get("credits_used", 0)),
            creditsRemaining=int(stats.get("credits_remaining", 100)),
            billingPeriod=stats.get("billing_period", "monthly")
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching usage stats: {str(e)}")

@app.get("/api/live-sources")
async def get_live_sources():
    """
    Get status of live data sources
    """
    try:
        sources = await pathway_service.get_source_status()
        return sources
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching live sources: {str(e)}")

@app.post("/api/refresh-sources")
async def refresh_live_sources():
    """
    Manually refresh live data sources
    """
    try:
        await pathway_service.refresh_sources()
        return {"message": "Live sources refreshed successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error refreshing sources: {str(e)}")

@app.post("/api/flexprice/webhook")
async def flexprice_webhook(request: dict):
    """
    Handle Flexprice webhook events
    """
    try:
        await flexprice_service.handle_webhook(request)
        return {"status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Webhook error: {str(e)}")

# WebSocket connection manager for real-time updates
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                # Remove disconnected clients
                self.active_connections.remove(connection)

manager = ConnectionManager()

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time updates
    """
    await manager.connect(websocket)
    try:
        while True:
            # Send periodic updates about live sources
            sources = await pathway_service.get_source_status()
            update_message = {
                "type": "live_sources_update",
                "data": sources,
                "timestamp": datetime.now().isoformat()
            }
            await manager.send_personal_message(json.dumps(update_message), websocket)
            await asyncio.sleep(30)  # Send updates every 30 seconds
    except Exception as e:
        print(f"WebSocket error: {e}")
    finally:
        manager.disconnect(websocket)

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True if os.getenv("DEBUG", "False").lower() == "true" else False
    )