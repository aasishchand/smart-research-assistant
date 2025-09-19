from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

class QuestionCreate(BaseModel):
    """Schema for creating a new question"""
    question: str = Field(..., min_length=10, max_length=1000, description="The research question")
    user_id: Optional[str] = Field(None, description="User identifier")

class QuestionResponse(BaseModel):
    """Schema for question response"""
    id: int
    text: str
    user_id: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class ReportResponse(BaseModel):
    """Schema for report response"""
    id: int
    question: str
    summary: str
    keyTakeaways: List[str]
    sources: List[Dict[str, Any]]
    timestamp: datetime
    confidence: float
    processingTime: float
    
    class Config:
        from_attributes = True

class DocumentResponse(BaseModel):
    """Schema for document response"""
    id: int
    filename: str
    fileType: str
    fileSize: int
    status: str
    uploadedAt: datetime
    
    class Config:
        from_attributes = True

class UsageResponse(BaseModel):
    """Schema for usage statistics"""
    totalQuestions: int
    totalReports: int
    totalDocuments: int
    creditsUsed: int
    creditsRemaining: int
    billingPeriod: str

class LiveSourceResponse(BaseModel):
    """Schema for live source information"""
    id: int
    name: str
    sourceType: str
    url: str
    lastUpdated: Optional[datetime]
    status: str
    updateFrequency: int
    
    class Config:
        from_attributes = True

class SourceContentResponse(BaseModel):
    """Schema for source content"""
    id: int
    sourceId: int
    title: str
    content: str
    url: Optional[str]
    publishedAt: Optional[datetime]
    relevanceScore: float
    tags: Optional[List[str]]
    
    class Config:
        from_attributes = True

class DashboardStats(BaseModel):
    """Schema for dashboard statistics"""
    totalQuestions: int
    totalReports: int
    totalDocuments: int
    creditsUsed: int
    creditsRemaining: int
    recentReports: List[ReportResponse]
    liveSources: List[LiveSourceResponse]
    usageChart: List[Dict[str, Any]]

class ErrorResponse(BaseModel):
    """Schema for error responses"""
    error: str
    message: str
    details: Optional[Dict[str, Any]] = None

class SuccessResponse(BaseModel):
    """Schema for success responses"""
    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None

# Request schemas
class RefreshSourcesRequest(BaseModel):
    """Schema for refreshing live sources"""
    sourceIds: Optional[List[int]] = None
    forceRefresh: bool = False

class UpdatePreferencesRequest(BaseModel):
    """Schema for updating user preferences"""
    preferences: Dict[str, Any]
    sessionId: Optional[str] = None

class SearchRequest(BaseModel):
    """Schema for search requests"""
    query: str = Field(..., min_length=3, max_length=500)
    filters: Optional[Dict[str, Any]] = None
    limit: int = Field(10, ge=1, le=100)
    offset: int = Field(0, ge=0)