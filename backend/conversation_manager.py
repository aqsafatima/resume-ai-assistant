import uuid
from typing import List, Dict, Any, Optional
from datetime import datetime
from models import ChatMessage, Conversation, AskRequest
from vector_store import VectorStore
import json

class ConversationManager:
    def __init__(self):
        self.vector_store = VectorStore()
        self.conversations: Dict[str, Conversation] = {}
        
    def create_conversation(self, user_id: str, resume_id: str) -> str:
        """Create a new conversation"""
        conversation_id = str(uuid.uuid4())
        
        conversation = Conversation(
            id=conversation_id,
            user_id=user_id,
            resume_id=resume_id,
            messages=[],
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        self.conversations[conversation_id] = conversation
        return conversation_id
    
    def add_message(self, conversation_id: str, role: str, content: str) -> bool:
        """Add a message to a conversation"""
        if conversation_id not in self.conversations:
            return False
        
        message = ChatMessage(
            role=role,
            content=content,
            timestamp=datetime.now()
        )
        
        self.conversations[conversation_id].messages.append(message)
        self.conversations[conversation_id].updated_at = datetime.now()
        
        # Add to vector store for semantic search
        self.vector_store.add_conversation(
            conversation_id, 
            [msg.content for msg in self.conversations[conversation_id].messages]
        )
        
        return True
    
    def get_conversation(self, conversation_id: str) -> Optional[Conversation]:
        """Get a conversation by ID"""
        return self.conversations.get(conversation_id)
    
    def get_conversation_history(self, conversation_id: str, limit: int = 10) -> List[ChatMessage]:
        """Get recent conversation history"""
        if conversation_id not in self.conversations:
            return []
        
        messages = self.conversations[conversation_id].messages
        return messages[-limit:] if len(messages) > limit else messages
    
    def search_conversation_context(self, query: str, conversation_id: str, n_results: int = 3) -> List[Dict[str, Any]]:
        """Search conversation history for relevant context"""
        if conversation_id not in self.conversations:
            return []
        
        # Search in vector store
        results = self.vector_store.search_conversations(query, n_results)
        
        # Filter results for this conversation
        relevant_results = [
            result for result in results 
            if result.get("conversation_id") == conversation_id
        ]
        
        return relevant_results
    
    def get_context_for_question(self, request: AskRequest, resume_content: str) -> str:
        """Get relevant context for answering a question"""
        context_parts = []
        
        # Add resume content as primary context
        context_parts.append(f"Resume Content: {resume_content}")
        
        # Add conversation history if available
        if request.conversation_id:
            conversation = self.get_conversation(request.conversation_id)
            if conversation and conversation.messages:
                recent_messages = self.get_conversation_history(request.conversation_id, 5)
                context_parts.append("Recent Conversation History:")
                for msg in recent_messages:
                    context_parts.append(f"{msg.role}: {msg.content}")
        
        # Search for relevant conversation context
        if request.conversation_id and request.include_context:
            relevant_context = self.search_conversation_context(
                request.question, 
                request.conversation_id
            )
            if relevant_context:
                context_parts.append("Relevant Previous Context:")
                for ctx in relevant_context:
                    context_parts.append(f"Similarity: {ctx.get('similarity_score', 0):.2f}")
        
        return "\n\n".join(context_parts)
    
    def format_messages_for_ai(self, request: AskRequest, resume_content: str) -> List[Dict[str, str]]:
        """Format messages for OpenAI API with proper context"""
        messages = []
        
        # System message
        system_message = """You are an AI job advisor and resume analyst. You help users understand their resume content, answer questions about their experience, and provide career guidance. Always be helpful, professional, and accurate based on the information provided."""
        messages.append({"role": "system", "content": system_message})
        
        # Add context
        context = self.get_context_for_question(request, resume_content)
        messages.append({"role": "user", "content": f"Context: {context}"})
        
        # Add the current question
        messages.append({"role": "user", "content": f"Question: {request.question}"})
        
        return messages
    
    def update_conversation_after_response(self, conversation_id: str, ai_response: str) -> bool:
        """Update conversation with AI response"""
        return self.add_message(conversation_id, "assistant", ai_response)
    
    def get_conversation_summary(self, conversation_id: str) -> Dict[str, Any]:
        """Get a summary of a conversation"""
        if conversation_id not in self.conversations:
            return {}
        
        conversation = self.conversations[conversation_id]
        
        return {
            "conversation_id": conversation_id,
            "user_id": conversation.user_id,
            "resume_id": conversation.resume_id,
            "message_count": len(conversation.messages),
            "created_at": conversation.created_at.isoformat(),
            "updated_at": conversation.updated_at.isoformat(),
            "topics_discussed": self._extract_topics(conversation.messages)
        }
    
    def _extract_topics(self, messages: List[ChatMessage]) -> List[str]:
        """Extract main topics from conversation messages"""
        topics = set()
        
        # Simple topic extraction based on keywords
        topic_keywords = {
            "skills": ["skill", "technology", "programming", "language", "tool"],
            "experience": ["experience", "work", "job", "position", "role"],
            "education": ["education", "degree", "university", "college", "school"],
            "career": ["career", "job search", "interview", "application"],
            "projects": ["project", "portfolio", "achievement", "accomplishment"]
        }
        
        for message in messages:
            content_lower = message.content.lower()
            for topic, keywords in topic_keywords.items():
                if any(keyword in content_lower for keyword in keywords):
                    topics.add(topic)
        
        return list(topics)
    
    def delete_conversation(self, conversation_id: str) -> bool:
        """Delete a conversation"""
        if conversation_id in self.conversations:
            del self.conversations[conversation_id]
            return True
        return False
    
    def get_user_conversations(self, user_id: str) -> List[Dict[str, Any]]:
        """Get all conversations for a user"""
        user_conversations = []
        
        for conv_id, conversation in self.conversations.items():
            if conversation.user_id == user_id:
                user_conversations.append(self.get_conversation_summary(conv_id))
        
        return user_conversations 