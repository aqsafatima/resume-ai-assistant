import chromadb
from chromadb.config import Settings
from typing import List, Dict, Any, Optional
import uuid
from models import ResumeData
import os

class VectorStore:
    def __init__(self):
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path="./chroma_db",
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Create or get collections
        self.resume_collection = self.client.get_or_create_collection(
            name="resumes",
            metadata={"hnsw:space": "cosine"}
        )
        
        self.conversation_collection = self.client.get_or_create_collection(
            name="conversations",
            metadata={"hnsw:space": "cosine"}
        )

    def add_resume(self, resume: ResumeData) -> str:
        """Add resume to vector store"""
        try:
            # Create document ID
            doc_id = str(uuid.uuid4())
            
            # Add resume content to collection
            self.resume_collection.add(
                documents=[resume.content],
                metadatas=[{
                    "resume_id": resume.id,
                    "user_id": resume.user_id,
                    "filename": resume.filename,
                    "skills": ", ".join(resume.skills),
                    "experience": str(resume.experience),
                    "education": str(resume.education),
                    "summary": resume.summary or "",
                    "file_type": resume.file_type.value
                }],
                ids=[doc_id]
            )
            
            return doc_id
        except Exception as e:
            print(f"Error adding resume to vector store: {e}")
            return None

    def search_resumes(self, query: str, n_results: int = 5) -> List[Dict[str, Any]]:
        """Search resumes by semantic similarity"""
        try:
            results = self.resume_collection.query(
                query_texts=[query],
                n_results=n_results,
                include=["metadatas", "distances"]
            )
            
            # Format results
            formatted_results = []
            if results['metadatas'] and results['metadatas'][0]:
                for i, metadata in enumerate(results['metadatas'][0]):
                    result = {
                        "resume_id": metadata.get("resume_id"),
                        "user_id": metadata.get("user_id"),
                        "filename": metadata.get("filename"),
                        "skills": metadata.get("skills", "").split(", ") if metadata.get("skills") else [],
                        "summary": metadata.get("summary", ""),
                        "similarity_score": 1 - (results['distances'][0][i] if results['distances'] and results['distances'][0] else 0)
                    }
                    formatted_results.append(result)
            
            return formatted_results
        except Exception as e:
            print(f"Error searching resumes: {e}")
            return []

    def add_conversation(self, conversation_id: str, messages: List[str]) -> str:
        """Add conversation context to vector store"""
        try:
            # Combine all messages into one document
            combined_text = " ".join(messages)
            
            # Add to conversation collection
            self.conversation_collection.add(
                documents=[combined_text],
                metadatas=[{
                    "conversation_id": conversation_id,
                    "message_count": len(messages)
                }],
                ids=[str(uuid.uuid4())]
            )
            
            return conversation_id
        except Exception as e:
            print(f"Error adding conversation to vector store: {e}")
            return None

    def search_conversations(self, query: str, n_results: int = 3) -> List[Dict[str, Any]]:
        """Search conversation history by semantic similarity"""
        try:
            results = self.conversation_collection.query(
                query_texts=[query],
                n_results=n_results,
                include=["metadatas", "distances"]
            )
            
            # Format results
            formatted_results = []
            if results['metadatas'] and results['metadatas'][0]:
                for i, metadata in enumerate(results['metadatas'][0]):
                    result = {
                        "conversation_id": metadata.get("conversation_id"),
                        "message_count": metadata.get("message_count", 0),
                        "similarity_score": 1 - (results['distances'][0][i] if results['distances'] and results['distances'][0] else 0)
                    }
                    formatted_results.append(result)
            
            return formatted_results
        except Exception as e:
            print(f"Error searching conversations: {e}")
            return []

    def delete_resume(self, resume_id: str) -> bool:
        """Delete resume from vector store"""
        try:
            # Find documents with matching resume_id
            results = self.resume_collection.get(
                where={"resume_id": resume_id}
            )
            
            if results['ids']:
                self.resume_collection.delete(ids=results['ids'])
                return True
            
            return False
        except Exception as e:
            print(f"Error deleting resume from vector store: {e}")
            return False

    def get_resume_by_id(self, resume_id: str) -> Optional[Dict[str, Any]]:
        """Get resume metadata by ID"""
        try:
            results = self.resume_collection.get(
                where={"resume_id": resume_id}
            )
            
            if results['metadatas'] and results['metadatas'][0]:
                metadata = results['metadatas'][0]
                return {
                    "resume_id": metadata.get("resume_id"),
                    "user_id": metadata.get("user_id"),
                    "filename": metadata.get("filename"),
                    "skills": metadata.get("skills", "").split(", ") if metadata.get("skills") else [],
                    "experience": metadata.get("experience", ""),
                    "education": metadata.get("education", ""),
                    "summary": metadata.get("summary", ""),
                    "file_type": metadata.get("file_type", "")
                }
            
            return None
        except Exception as e:
            print(f"Error getting resume by ID: {e}")
            return None

    def update_resume(self, resume: ResumeData) -> bool:
        """Update resume in vector store"""
        try:
            # First delete the old entry
            self.delete_resume(resume.id)
            
            # Then add the updated one
            self.add_resume(resume)
            return True
        except Exception as e:
            print(f"Error updating resume in vector store: {e}")
            return False 