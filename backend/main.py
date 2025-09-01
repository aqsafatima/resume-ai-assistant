from fastapi import FastAPI, UploadFile, Form, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from typing import List, Optional, Dict
import uuid
from datetime import datetime

# Import our advanced modules
from models import (
    ResumeData, AskRequest, AskResponse, JobDescription, 
    ResumeMatch, User, Conversation, MatchRequest
)
from resume_parser import ResumeParser
from vector_store import VectorStore
from conversation_manager import ConversationManager
from job_matcher import JobMatcher
from utils import ask_openai
from database import db

app = FastAPI(
    title="Advanced Resume AI Assistant",
    description="AI-powered resume analysis, job matching, and career guidance",
    version="2.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Initialize services
resume_parser = ResumeParser()
vector_store = VectorStore()
conversation_manager = ConversationManager()
job_matcher = JobMatcher()

# Create a default user for demo purposes
default_user_id = str(uuid.uuid4())
default_user = {
    "id": default_user_id,
    "email": "demo@example.com",
    "name": "Demo User"
}

@app.on_event("startup")
async def startup_event():
    """Initialize database and create default user on startup"""
    try:
        # Add default user if it doesn't exist
        existing_user = await db.get_user(default_user_id)
        if not existing_user:
            await db.add_user(default_user)
            print("✅ Default user created successfully")
        else:
            print("✅ Default user already exists")
    except Exception as e:
        print(f"⚠️ Warning: Could not initialize default user: {e}")

@app.on_event("shutdown")
async def shutdown_event():
    """Close database connections on shutdown"""
    await db.close()

@app.get("/status/")
async def get_database_status():
    """Get current database status and available data"""
    try:
        # Check database connection
        await db.db.command("ping")
        db_status = "connected"
        
        # Get counts
        total_resumes = await db.resumes.count_documents({})
        total_jobs = await db.jobs.count_documents({})
        total_conversations = await db.conversations.count_documents({})
        total_users = await db.users.count_documents({})
        
        # Get user resumes
        user_resumes = await db.get_user_resumes(default_user_id)
        
        return {
            "database": {
                "status": db_status,
                "name": db.database_name,
                "uri": db.mongo_uri
            },
            "counts": {
                "resumes": total_resumes,
                "jobs": total_jobs,
                "conversations": total_conversations,
                "users": total_users
            },
            "current_user": {
                "id": default_user_id,
                "resumes": [
                    {
                        "id": resume["id"],
                        "filename": resume["filename"],
                        "created_at": resume["created_at"].isoformat()
                    }
                    for resume in user_resumes
                ]
            },
            "next_steps": [
                "Upload a resume using POST /upload-resume/",
                "Add job descriptions using POST /jobs/",
                "Ask questions using POST /ask/"
            ] if total_resumes == 0 else [
                "Ask questions about your resume using POST /ask/",
                "Add more job descriptions using POST /jobs/",
                "View analytics using GET /analytics/"
            ]
        }
        
    except Exception as e:
        return {
            "database": {
                "status": "error",
                "error": str(e)
            },
            "counts": {
                "resumes": 0,
                "jobs": 0,
                "conversations": 0,
                "users": 0
            },
            "next_steps": [
                "Check MongoDB connection",
                "Ensure MongoDB service is running",
                "Verify database configuration"
            ]
        }

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Advanced Resume AI Assistant API",
        "version": "2.0.0",
        "database": "MongoDB",
        "endpoints": [
            "/status/",
            "/upload-resume/",
            "/ask/",
            "/resumes/",
            "/conversations/",
            "/jobs/",
            "/match/",
            "/recommendations/",
            "/analytics/"
        ]
    }

@app.post("/upload-resume/")
async def upload_resume(
    file: UploadFile,
    user_id: str = Form(default=default_user_id)
):
    """Upload and parse a resume"""
    try:
        # Validate file type
        if not file.filename.lower().endswith(('.pdf', '.txt', '.docx')):
            raise HTTPException(status_code=400, detail="Only PDF, TXT, and DOCX files are supported")
        
        # Read file content
        content = await file.read()
        
        # Parse resume
        resume_data = resume_parser.parse_resume(content, file.filename, user_id)
        
        # Convert to dictionary for MongoDB storage
        resume_dict = {
            "id": resume_data.id,
            "user_id": resume_data.user_id,
            "filename": resume_data.filename,
            "file_type": resume_data.file_type.value,
            "content": resume_data.content,
            "skills": resume_data.skills,
            "experience": resume_data.experience,
            "education": resume_data.education,
            "summary": resume_data.summary
        }
        
        # Store in MongoDB
        await db.add_resume(resume_dict)
        
        # Add to vector store
        vector_store.add_resume(resume_data)
        
        # Create initial conversation
        conversation_id = conversation_manager.create_conversation(user_id, resume_data.id)
        
        return {
            "message": "Resume uploaded and parsed successfully",
            "resume_id": resume_data.id,
            "conversation_id": conversation_id,
            "filename": resume_data.filename,
            "skills_extracted": resume_data.skills,
            "experience_count": len(resume_data.experience),
            "education_count": len(resume_data.education),
            "summary": resume_data.summary,
            "chars": len(resume_data.content)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing resume: {str(e)}")

@app.post("/ask/", response_model=AskResponse)
async def ask_question(request: AskRequest):
    """Ask a question about a resume with conversation context"""
    try:
        # Get resume content from MongoDB
        if request.resume_id:
            resume_data = await db.get_resume(request.resume_id)
            if not resume_data:
                raise HTTPException(
                    status_code=404, 
                    detail=f"Resume with ID '{request.resume_id}' not found. Please upload a resume first."
                )
            resume_content = resume_data["content"]
        else:
            # Use the most recent resume if none specified
            user_resumes = await db.get_user_resumes(default_user_id)
            if not user_resumes:
                raise HTTPException(
                    status_code=400, 
                    detail="No resumes found in the database. Please upload a resume first using the /upload-resume/ endpoint."
                )
            resume_data = user_resumes[0]  # Most recent
            resume_content = resume_data["content"]
            request.resume_id = resume_data["id"]
        
        # Create conversation if none exists
        if not request.conversation_id:
            request.conversation_id = conversation_manager.create_conversation(
                default_user_id, request.resume_id
            )
        
        # Add user question to conversation
        conversation_manager.add_message(
            request.conversation_id, "user", request.question
        )
        
        # Format messages for AI with context
        messages = conversation_manager.format_messages_for_ai(request, resume_content)
        
        # Get AI response
        answer = ask_openai(messages)
        
        # Add AI response to conversation
        conversation_manager.update_conversation_after_response(
            request.conversation_id, answer
        )
        
        # Get relevant context for response
        relevant_context = None
        if request.include_context:
            context = conversation_manager.get_context_for_question(request, resume_content)
            relevant_context = context[:500] + "..." if len(context) > 500 else context
        
        return AskResponse(
            answer=answer,
            conversation_id=request.conversation_id,
            relevant_context=relevant_context,
            confidence_score=0.9  # Placeholder - could be calculated based on AI response
        )
        
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing question: {str(e)}")

@app.get("/resumes/")
async def list_resumes(user_id: str = default_user_id):
    """List all resumes for a user"""
    user_resumes = await db.get_user_resumes(user_id)
    
    return {
        "resumes": [
            {
                "id": resume["id"],
                "filename": resume["filename"],
                "file_type": resume["file_type"],
                "skills": resume["skills"],
                "experience_count": len(resume["experience"]) if resume["experience"] else 0,
                "education_count": len(resume["education"]) if resume["education"] else 0,
                "summary": resume["summary"],
                "created_at": resume["created_at"].isoformat(),
                "updated_at": resume["updated_at"].isoformat()
            }
            for resume in user_resumes
        ]
    }

@app.get("/resumes/{resume_id}")
async def get_resume(resume_id: str):
    """Get detailed information about a specific resume"""
    resume = await db.get_resume(resume_id)
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    
    return {
        "id": resume["id"],
        "filename": resume["filename"],
        "file_type": resume["file_type"],
        "content": resume["content"],
        "skills": resume["skills"],
        "experience": resume["experience"],
        "education": resume["education"],
        "summary": resume["summary"],
        "created_at": resume["created_at"].isoformat(),
        "updated_at": resume["updated_at"].isoformat()
    }

@app.get("/conversations/")
async def list_conversations(user_id: str = default_user_id):
    """List all conversations for a user"""
    conversations = conversation_manager.get_user_conversations(user_id)
    return {"conversations": conversations}

@app.get("/conversations/{conversation_id}")
async def get_conversation(conversation_id: str):
    """Get a specific conversation with its messages"""
    conversation = conversation_manager.get_conversation(conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    return {
        "id": conversation.id,
        "user_id": conversation.user_id,
        "resume_id": conversation.resume_id,
        "messages": [
            {
                "role": msg.role,
                "content": msg.content,
                "timestamp": msg.timestamp.isoformat()
            }
            for msg in conversation.messages
        ],
        "created_at": conversation.created_at.isoformat(),
        "updated_at": conversation.updated_at.isoformat()
    }

@app.post("/jobs/")
async def add_job(job: JobDescription):
    """Add a new job description"""
    # Generate ID if not provided
    if not job.id:
        job.id = str(uuid.uuid4())
    
    # Convert to dictionary for MongoDB storage
    job_dict = {
        "id": job.id,
        "title": job.title,
        "company": job.company,
        "description": job.description,
        "skills": job.skills,
        "requirements": job.requirements
    }
    
    # Store in MongoDB
    await db.add_job(job_dict)
    
    # Add to job matcher
    job_matcher.add_job(job)
    
    return {
        "message": "Job added successfully",
        "job_id": job.id,
        "title": job.title,
        "company": job.company
    }

@app.get("/jobs/")
async def list_jobs():
    """List all job descriptions"""
    jobs = await db.get_all_jobs()
    
    return {
        "jobs": [
            {
                "id": job["id"],
                "title": job["title"],
                "company": job["company"],
                "skills": job["skills"],
                "requirements": job["requirements"],
                "created_at": job["created_at"].isoformat()
            }
            for job in jobs
        ]
    }

@app.post("/match/")
async def match_resume_to_job(request: MatchRequest):
    """Match a specific resume to a specific job"""
    resume_data = await db.get_resume(request.resume_id)
    if not resume_data:
        raise HTTPException(status_code=404, detail="Resume not found")
    
    job_data = await db.get_job(request.job_id)
    if not job_data:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Convert to ResumeData and JobDescription objects for matching
    resume = ResumeData(
        id=resume_data["id"],
        user_id=resume_data["user_id"],
        filename=resume_data["filename"],
        file_type=resume_data["file_type"],
        content=resume_data["content"],
        skills=resume_data["skills"],
        experience=resume_data["experience"],
        education=resume_data["education"],
        summary=resume_data["summary"],
        created_at=resume_data["created_at"],
        updated_at=resume_data["updated_at"]
    )
    
    job = JobDescription(
        id=job_data["id"],
        title=job_data["title"],
        company=job_data["company"],
        description=job_data["description"],
        skills=job_data["skills"],
        requirements=job_data["requirements"],
        created_at=job_data["created_at"]
    )
    
    match = job_matcher.match_resume_to_job(resume, job)
    
    return {
        "resume_id": match.resume_id,
        "job_id": match.job_id,
        "match_score": match.match_score,
        "matching_skills": match.matching_skills,
        "missing_skills": match.missing_skills,
        "analysis": match.analysis
    }

@app.get("/recommendations/{resume_id}")
async def get_job_recommendations(resume_id: str, limit: int = 5):
    """Get job recommendations for a specific resume"""
    resume_data = await db.get_resume(resume_id)
    if not resume_data:
        raise HTTPException(status_code=404, detail="Resume not found")
    
    # Convert to ResumeData object for matching
    resume = ResumeData(
        id=resume_data["id"],
        user_id=resume_data["user_id"],
        filename=resume_data["filename"],
        file_type=resume_data["file_type"],
        content=resume_data["content"],
        skills=resume_data["skills"],
        experience=resume_data["experience"],
        education=resume_data["education"],
        summary=resume_data["summary"],
        created_at=resume_data["created_at"],
        updated_at=resume_data["updated_at"]
    )
    
    recommendations = job_matcher.get_job_recommendations(resume)
    
    return {
        "resume_id": resume_id,
        "recommendations": recommendations[:limit]
    }

@app.get("/analytics/")
async def get_analytics():
    """Get system analytics"""
    analytics = await db.get_analytics()
    return analytics

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
