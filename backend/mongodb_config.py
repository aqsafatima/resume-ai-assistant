"""
MongoDB Configuration for Resume AI Assistant
"""

import os

# MongoDB Configuration
MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
MONGODB_DB = os.getenv("MONGODB_DB", "resume_ai_assistant")

# MongoDB Connection Options
MONGODB_OPTIONS = {
    "maxPoolSize": 10,
    "minPoolSize": 1,
    "maxIdleTimeMS": 30000,
    "serverSelectionTimeoutMS": 5000,
    "connectTimeoutMS": 10000,
    "socketTimeoutMS": 10000,
}

# MongoDB Collections
COLLECTIONS = {
    "resumes": "resumes",
    "jobs": "jobs", 
    "conversations": "conversations",
    "users": "users"
}

# MongoDB Indexes for better performance
INDEXES = {
    "resumes": [
        ("user_id", 1),
        ("filename", 1),
        ("created_at", -1),
        ("skills", "text"),
        ("content", "text")
    ],
    "jobs": [
        ("company", 1),
        ("title", 1),
        ("created_at", -1),
        ("skills", "text"),
        ("description", "text")
    ],
    "conversations": [
        ("user_id", 1),
        ("resume_id", 1),
        ("created_at", -1),
        ("updated_at", -1)
    ],
    "users": [
        ("email", 1),
        ("created_at", -1)
    ]
} 