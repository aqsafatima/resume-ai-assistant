import motor.motor_asyncio
from pymongo import MongoClient
from typing import List, Dict, Any, Optional
import os
from datetime import datetime
import uuid

class MongoDBService:
    def __init__(self):
        # Get MongoDB connection string from environment or use default
        self.mongo_uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
        self.database_name = os.getenv("MONGODB_DB", "resume_ai_assistant")
        
        # Initialize async client
        self.client = motor.motor_asyncio.AsyncIOMotorClient(self.mongo_uri)
        self.db = self.client[self.database_name]
        
        # Initialize collections
        self.resumes = self.db.resumes
        self.jobs = self.db.jobs
        self.conversations = self.db.conversations
        self.users = self.db.users
        
        # Create indexes for better performance
        self._create_indexes()
    
    def _create_indexes(self):
        """Create database indexes for better query performance"""
        try:
            # Resume indexes
            self.resumes.create_index("user_id")
            self.resumes.create_index("filename")
            self.resumes.create_index("created_at")
            
            # Job indexes
            self.jobs.create_index("company")
            self.jobs.create_index("title")
            self.jobs.create_index("created_at")
            
            # Conversation indexes
            self.conversations.create_index("user_id")
            self.conversations.create_index("resume_id")
            self.conversations.create_index("created_at")
            
            # User indexes
            self.users.create_index("email", unique=True)
            
        except Exception as e:
            print(f"Warning: Could not create indexes: {e}")
    
    async def add_resume(self, resume_data: Dict[str, Any]) -> str:
        """Add a new resume to the database"""
        resume_data["_id"] = str(uuid.uuid4())
        resume_data["created_at"] = datetime.now()
        resume_data["updated_at"] = datetime.now()
        
        await self.resumes.insert_one(resume_data)
        return resume_data["_id"]
    
    async def get_resume(self, resume_id: str) -> Optional[Dict[str, Any]]:
        """Get a resume by ID"""
        resume = await self.resumes.find_one({"_id": resume_id})
        if resume:
            resume["id"] = resume.pop("_id")  # Convert MongoDB _id to id
        return resume
    
    async def get_user_resumes(self, user_id: str) -> List[Dict[str, Any]]:
        """Get all resumes for a specific user"""
        cursor = self.resumes.find({"user_id": user_id}).sort("created_at", -1)
        resumes = await cursor.to_list(length=None)
        
        # Convert MongoDB _id to id
        for resume in resumes:
            resume["id"] = resume.pop("_id")
        
        return resumes
    
    async def update_resume(self, resume_id: str, update_data: Dict[str, Any]) -> bool:
        """Update a resume"""
        update_data["updated_at"] = datetime.now()
        result = await self.resumes.update_one(
            {"_id": resume_id},
            {"$set": update_data}
        )
        return result.modified_count > 0
    
    async def delete_resume(self, resume_id: str) -> bool:
        """Delete a resume"""
        result = await self.resumes.delete_one({"_id": resume_id})
        return result.deleted_count > 0
    
    async def add_job(self, job_data: Dict[str, Any]) -> str:
        """Add a new job to the database"""
        job_data["_id"] = str(uuid.uuid4())
        job_data["created_at"] = datetime.now()
        
        await self.jobs.insert_one(job_data)
        return job_data["_id"]
    
    async def get_job(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Get a job by ID"""
        job = await self.jobs.find_one({"_id": job_id})
        if job:
            job["id"] = job.pop("_id")
        return job
    
    async def get_all_jobs(self) -> List[Dict[str, Any]]:
        """Get all jobs"""
        cursor = self.jobs.find().sort("created_at", -1)
        jobs = await cursor.to_list(length=None)
        
        # Convert MongoDB _id to id
        for job in jobs:
            job["id"] = job.pop("_id")
        
        return jobs
    
    async def update_job(self, job_id: str, update_data: Dict[str, Any]) -> bool:
        """Update a job"""
        result = await self.jobs.update_one(
            {"_id": job_id},
            {"$set": update_data}
        )
        return result.modified_count > 0
    
    async def delete_job(self, job_id: str) -> bool:
        """Delete a job"""
        result = await self.jobs.delete_one({"_id": job_id})
        return result.deleted_count > 0
    
    async def add_conversation(self, conversation_data: Dict[str, Any]) -> str:
        """Add a new conversation to the database"""
        conversation_data["_id"] = str(uuid.uuid4())
        conversation_data["created_at"] = datetime.now()
        conversation_data["updated_at"] = datetime.now()
        
        await self.conversations.insert_one(conversation_data)
        return conversation_data["_id"]
    
    async def get_conversation(self, conversation_id: str) -> Optional[Dict[str, Any]]:
        """Get a conversation by ID"""
        conversation = await self.conversations.find_one({"_id": conversation_id})
        if conversation:
            conversation["id"] = conversation.pop("_id")
        return conversation
    
    async def get_user_conversations(self, user_id: str) -> List[Dict[str, Any]]:
        """Get all conversations for a specific user"""
        cursor = self.conversations.find({"user_id": user_id}).sort("updated_at", -1)
        conversations = await cursor.to_list(length=None)
        
        # Convert MongoDB _id to id
        for conv in conversations:
            conv["id"] = conv.pop("_id")
        
        return conversations
    
    async def update_conversation(self, conversation_id: str, update_data: Dict[str, Any]) -> bool:
        """Update a conversation"""
        update_data["updated_at"] = datetime.now()
        result = await self.conversations.update_one(
            {"_id": conversation_id},
            {"$set": update_data}
        )
        return result.modified_count > 0
    
    async def add_message_to_conversation(self, conversation_id: str, message: Dict[str, Any]) -> bool:
        """Add a message to an existing conversation"""
        message["timestamp"] = datetime.now()
        result = await self.conversations.update_one(
            {"_id": conversation_id},
            {
                "$push": {"messages": message},
                "$set": {"updated_at": datetime.now()}
            }
        )
        return result.modified_count > 0
    
    async def add_user(self, user_data: Dict[str, Any]) -> str:
        """Add a new user to the database"""
        user_data["_id"] = str(uuid.uuid4())
        user_data["created_at"] = datetime.now()
        user_data["is_active"] = True
        
        await self.users.insert_one(user_data)
        return user_data["_id"]
    
    async def get_user(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get a user by ID"""
        user = await self.users.find_one({"_id": user_id})
        if user:
            user["id"] = user.pop("_id")
        return user
    
    async def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Get a user by email"""
        user = await self.users.find_one({"email": email})
        if user:
            user["id"] = user.pop("_id")
        return user
    
    async def get_analytics(self) -> Dict[str, Any]:
        """Get system analytics"""
        total_resumes = await self.resumes.count_documents({})
        total_conversations = await self.conversations.count_documents({})
        total_jobs = await self.jobs.count_documents({})
        total_users = await self.users.count_documents({})
        
        # Calculate average skills per resume
        pipeline = [
            {"$match": {"skills": {"$exists": True, "$ne": []}}},
            {"$group": {"_id": None, "avg_skills": {"$avg": {"$size": "$skills"}}}}
        ]
        
        avg_skills_result = await self.resumes.aggregate(pipeline).to_list(length=1)
        avg_skills = avg_skills_result[0]["avg_skills"] if avg_skills_result else 0
        
        return {
            "total_resumes": total_resumes,
            "total_conversations": total_conversations,
            "total_jobs": total_jobs,
            "total_users": total_users,
            "average_skills_per_resume": round(avg_skills, 2),
            "system_status": "healthy"
        }
    
    async def search_resumes(self, query: str, user_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Search resumes by text content"""
        search_filter = {}
        if user_id:
            search_filter["user_id"] = user_id
        
        # Text search in MongoDB
        cursor = self.resumes.find(
            {"$text": {"$search": query}, **search_filter},
            {"score": {"$meta": "textScore"}}
        ).sort([("score", {"$meta": "textScore"})])
        
        resumes = await cursor.to_list(length=10)
        
        # Convert MongoDB _id to id
        for resume in resumes:
            resume["id"] = resume.pop("_id")
        
        return resumes
    
    async def close(self):
        """Close database connection"""
        self.client.close()

# Global database instance
db = MongoDBService() 