from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

class FileType(str, Enum):
    PDF = "pdf"
    DOCX = "docx"
    TXT = "txt"

class ResumeData(BaseModel):
    id: str
    user_id: str
    filename: str
    file_type: FileType
    content: str
    skills: List[str] = []
    experience: List[Dict[str, Any]] = []
    education: List[Dict[str, Any]] = []
    summary: Optional[str] = None
    created_at: datetime
    updated_at: datetime

class ChatMessage(BaseModel):
    role: str
    content: str
    timestamp: datetime = Field(default_factory=datetime.now)

class Conversation(BaseModel):
    id: str
    user_id: str
    resume_id: str
    messages: List[ChatMessage] = []
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

class JobDescription(BaseModel):
    id: Optional[str] = None
    title: str
    company: str
    description: str
    requirements: List[str] = []
    skills: List[str] = []
    created_at: datetime = Field(default_factory=datetime.now)

class ResumeMatch(BaseModel):
    resume_id: str
    job_id: str
    match_score: float
    matching_skills: List[str] = []
    missing_skills: List[str] = []
    analysis: str

class User(BaseModel):
    id: str
    email: str
    name: str
    created_at: datetime = Field(default_factory=datetime.now)
    is_active: bool = True

class AskRequest(BaseModel):
    question: str
    resume_id: Optional[str] = None
    conversation_id: Optional[str] = None
    include_context: bool = True

class AskResponse(BaseModel):
    answer: str
    conversation_id: str
    relevant_context: Optional[str] = None
    confidence_score: float

class MatchRequest(BaseModel):
    resume_id: str
    job_id: str 