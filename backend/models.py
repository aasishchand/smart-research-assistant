from sqlalchemy import Column, Integer, String, Text, DateTime, Float, ForeignKey, JSON, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class Question(Base):
    """
    Model for storing user questions
    """
    __tablename__ = "questions"
    
    id = Column(Integer, primary_key=True, index=True)
    text = Column(Text, nullable=False)
    user_id = Column(String(255), nullable=False, default="anonymous")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    reports = relationship("Report", back_populates="question")

class Report(Base):
    """
    Model for storing generated reports
    """
    __tablename__ = "reports"
    
    id = Column(Integer, primary_key=True, index=True)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False)
    summary = Column(Text, nullable=False)
    key_takeaways = Column(JSON, nullable=True)  # List of key points
    sources = Column(JSON, nullable=True)  # List of source citations
    confidence_score = Column(Float, nullable=True, default=0.0)
    processing_time = Column(Float, nullable=True, default=0.0)  # Time in seconds
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    question = relationship("Question", back_populates="reports")

class Document(Base):
    """
    Model for storing uploaded documents
    """
    __tablename__ = "documents"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_type = Column(String(100), nullable=False)
    file_size = Column(Integer, nullable=False)  # Size in bytes
    content_preview = Column(Text, nullable=True)  # First few lines of content
    processing_status = Column(String(50), nullable=False, default="pending")  # pending, processing, completed, failed
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class Usage(Base):
    """
    Model for tracking usage statistics and billing
    """
    __tablename__ = "usage"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(255), nullable=False, default="anonymous")
    action_type = Column(String(50), nullable=False)  # question, report, upload
    resource_id = Column(Integer, nullable=True)  # ID of related resource
    credits_used = Column(Integer, nullable=False, default=1)
    extra_data = Column(JSON, nullable=True)  # Additional tracking data
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class LiveSource(Base):
    """
    Model for tracking live data sources
    """
    __tablename__ = "live_sources"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    source_type = Column(String(100), nullable=False)  # news, blog, research, market
    url = Column(String(500), nullable=False)
    last_updated = Column(DateTime(timezone=True), nullable=True)
    status = Column(String(50), nullable=False, default="active")  # active, inactive, error
    update_frequency = Column(Integer, nullable=False, default=3600)  # Seconds between updates
    config_data = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class SourceContent(Base):
    """
    Model for storing content from live sources
    """
    __tablename__ = "source_content"
    
    id = Column(Integer, primary_key=True, index=True)
    source_id = Column(Integer, ForeignKey("live_sources.id"), nullable=False)
    title = Column(String(500), nullable=False)
    content = Column(Text, nullable=False)
    url = Column(String(500), nullable=True)
    published_at = Column(DateTime(timezone=True), nullable=True)
    relevance_score = Column(Float, nullable=True, default=0.0)
    tags = Column(JSON, nullable=True)  # List of tags/categories
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    source = relationship("LiveSource")

class UserSession(Base):
    """
    Model for tracking user sessions and preferences
    """
    __tablename__ = "user_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(255), nullable=False, unique=True)
    user_id = Column(String(255), nullable=False, default="anonymous")
    preferences = Column(JSON, nullable=True)  # User preferences and settings
    last_activity = Column(DateTime(timezone=True), server_default=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())