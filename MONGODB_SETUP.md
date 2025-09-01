# 🍃 MongoDB Setup Guide for Resume AI Assistant

This guide will help you set up MongoDB for your Resume AI Assistant application.

## 🚀 **Quick Start (Ubuntu/Debian)**

### **1. Install MongoDB**
```bash
# Run the setup script
cd backend
python setup_mongodb.py
```

### **2. Manual Installation (if script fails)**
```bash
# Update package list
sudo apt-get update

# Install dependencies
sudo apt-get install -y gnupg curl

# Import MongoDB public GPG key
curl -fsSL https://pgp.mongodb.com/server-7.0.asc | sudo gpg -o /usr/share/keyrings/mongodb-server-7.0.gpg --dearmor

# Add MongoDB repository
echo 'deb [ arch=amd64,arm64 ] https://repo.mongodb.org/apt/ubuntu jammy/mongodb-org/7.0 multiverse' | sudo tee /etc/apt/sources.list.d/mongodb-org-7.0.list

# Update package list
sudo apt-get update

# Install MongoDB
sudo apt-get install -y mongodb-org

# Start MongoDB service
sudo systemctl start mongod

# Enable MongoDB to start on boot
sudo systemctl enable mongod
```

### **3. Verify Installation**
```bash
# Check MongoDB status
sudo systemctl status mongod

# Check MongoDB version
mongod --version

# Connect to MongoDB
mongosh
```

## 🍎 **macOS Installation**

### **Using Homebrew**
```bash
# Install MongoDB
brew tap mongodb/brew
brew install mongodb-community

# Start MongoDB service
brew services start mongodb/brew/mongodb-community

# Verify installation
brew services list | grep mongodb
```

## 🪟 **Windows Installation**

1. **Download MongoDB Community Server** from [MongoDB Download Center](https://www.mongodb.com/try/download/community)
2. **Run the installer** and follow the setup wizard
3. **Install MongoDB as a service** during setup
4. **Add MongoDB bin directory** to your PATH
5. **Start MongoDB service** from Windows Services

## ⚙️ **Configuration**

### **1. Environment Variables**
Create or update your `.env` file:
```bash
# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here

# MongoDB Configuration
MONGODB_URI=mongodb://localhost:27017
MONGODB_DB=resume_ai_assistant
```

### **2. MongoDB Connection String Options**
```bash
# Local MongoDB
MONGODB_URI=mongodb://localhost:27017

# MongoDB with authentication
MONGODB_URI=mongodb://username:password@localhost:27017

# MongoDB Atlas (cloud)
MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/resume_ai_assistant

# MongoDB with options
MONGODB_URI=mongodb://localhost:27017/?maxPoolSize=10&minPoolSize=1
```

## 🔧 **Database Setup**

### **1. Create Database and Collections**
```bash
# Connect to MongoDB
mongosh

# Create database
use resume_ai_assistant

# Create collections (optional - they'll be created automatically)
db.createCollection("resumes")
db.createCollection("jobs")
db.createCollection("conversations")
db.createCollection("users")

# Create indexes for better performance
db.resumes.createIndex({"user_id": 1})
db.resumes.createIndex({"filename": 1})
db.resumes.createIndex({"created_at": -1})
db.resumes.createIndex({"skills": "text"})
db.resumes.createIndex({"content": "text"})

db.jobs.createIndex({"company": 1})
db.jobs.createIndex({"title": 1})
db.jobs.createIndex({"created_at": -1})
db.jobs.createIndex({"skills": "text"})
db.jobs.createIndex({"description": "text"})

db.conversations.createIndex({"user_id": 1})
db.conversations.createIndex({"resume_id": 1})
db.conversations.createIndex({"created_at": -1})

db.users.createIndex({"email": 1}, {unique: true})
db.users.createIndex({"created_at": -1})

# Exit MongoDB shell
exit
```

### **2. Verify Collections**
```bash
mongosh resume_ai_assistant

# List collections
show collections

# Check indexes
db.resumes.getIndexes()
db.jobs.getIndexes()
db.conversations.getIndexes()
db.users.getIndexes()
```

## 🧪 **Testing the Setup**

### **1. Test MongoDB Connection**
```bash
cd backend
python -c "
from database import db
import asyncio

async def test_connection():
    try:
        # Test basic operations
        user_id = await db.add_user({
            'email': 'test@example.com',
            'name': 'Test User'
        })
        print(f'✅ User created: {user_id}')
        
        user = await db.get_user(user_id)
        print(f'✅ User retrieved: {user}')
        
        await db.delete_user(user_id)
        print('✅ User deleted')
        
        print('🎉 MongoDB connection test successful!')
    except Exception as e:
        print(f'❌ MongoDB test failed: {e}')

asyncio.run(test_connection())
"
```

### **2. Test Application with MongoDB**
```bash
# Install dependencies
pip install -r requirements.txt

# Start the application
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## 🔍 **MongoDB Management**

### **1. Monitor MongoDB**
```bash
# Check MongoDB status
sudo systemctl status mongod

# View MongoDB logs
sudo journalctl -u mongod -f

# Check MongoDB process
ps aux | grep mongod
```

### **2. MongoDB Compass (GUI)**
- **Download** [MongoDB Compass](https://www.mongodb.com/try/download/compass)
- **Connect** to `mongodb://localhost:27017`
- **Browse** your `resume_ai_assistant` database
- **Monitor** collections, indexes, and performance

### **3. Backup and Restore**
```bash
# Backup database
mongodump --db resume_ai_assistant --out /backup/

# Restore database
mongorestore --db resume_ai_assistant /backup/resume_ai_assistant/
```

## 🚨 **Troubleshooting**

### **Common Issues**

#### **1. MongoDB Service Not Starting**
```bash
# Check MongoDB logs
sudo journalctl -u mongod -n 50

# Check permissions
sudo chown -R mongodb:mongodb /var/lib/mongodb
sudo chown -R mongodb:mongodb /var/log/mongodb

# Restart service
sudo systemctl restart mongod
```

#### **2. Connection Refused**
```bash
# Check if MongoDB is listening
netstat -tlnp | grep 27017

# Check firewall
sudo ufw status
sudo ufw allow 27017
```

#### **3. Authentication Issues**
```bash
# Connect without authentication
mongosh --host localhost --port 27017

# Create admin user
use admin
db.createUser({
  user: "admin",
  pwd: "password",
  roles: ["userAdminAnyDatabase", "dbAdminAnyDatabase", "readWriteAnyDatabase"]
})
```

#### **4. Python Connection Issues**
```bash
# Check pymongo installation
pip list | grep pymongo

# Reinstall pymongo
pip uninstall pymongo
pip install pymongo

# Test connection
python -c "import pymongo; client = pymongo.MongoClient('mongodb://localhost:27017/'); print(client.admin.command('ping'))"
```

## 📊 **Performance Optimization**

### **1. MongoDB Configuration**
Edit `/etc/mongod.conf`:
```yaml
storage:
  dbPath: /var/lib/mongodb
  journal:
    enabled: true

systemLog:
  destination: file
  logAppend: true
  path: /var/log/mongodb/mongod.log

net:
  port: 27017
  bindIp: 127.0.0.1

operationProfiling:
  slowOpThresholdMs: 100
  mode: slowOp

setParameter:
  enableLocalhostAuthBypass: false
```

### **2. Index Optimization**
```bash
# Analyze query performance
db.resumes.find({"user_id": "user123"}).explain("executionStats")

# Create compound indexes for common queries
db.resumes.createIndex({"user_id": 1, "created_at": -1})
db.jobs.createIndex({"company": 1, "title": 1})
```

## 🔒 **Security Considerations**

### **1. Network Security**
```bash
# Bind MongoDB to localhost only
# Edit /etc/mongod.conf
net:
  bindIp: 127.0.0.1
```

### **2. Authentication**
```bash
# Enable authentication
security:
  authorization: enabled

# Create application user
use resume_ai_assistant
db.createUser({
  user: "app_user",
  pwd: "secure_password",
  roles: [
    { role: "readWrite", db: "resume_ai_assistant" }
  ]
})
```

### **3. Environment Variables**
```bash
# Use secure connection strings
MONGODB_URI=mongodb://app_user:secure_password@localhost:27017/resume_ai_assistant?authSource=resume_ai_assistant
```

## 🎯 **Next Steps**

After setting up MongoDB:

1. **✅ Install Python dependencies**: `pip install -r requirements.txt`
2. **✅ Start the application**: `uvicorn main:app --reload`
3. **✅ Test the API**: Visit `http://localhost:8000/docs`
4. **✅ Upload resumes** and test all features
5. **✅ Monitor MongoDB** performance and logs

## 📚 **Additional Resources**

- [MongoDB Documentation](https://docs.mongodb.com/)
- [PyMongo Documentation](https://pymongo.readthedocs.io/)
- [Motor Documentation](https://motor.readthedocs.io/)
- [MongoDB Atlas](https://www.mongodb.com/atlas) (Cloud MongoDB)

---

**🎉 Congratulations! Your Resume AI Assistant now has persistent MongoDB storage!** 