# 🚀 Advanced Resume AI Assistant

A sophisticated AI-powered resume analysis, job matching, and career guidance system built with FastAPI, OpenAI, and modern AI technologies.

## ✨ Features

### 🔍 **Advanced Resume Parsing**
- **Multi-format Support**: PDF, TXT, DOCX files
- **Intelligent Extraction**: Automatically extracts skills, experience, education, and generates summaries
- **Structured Data**: Converts unstructured resume text into organized, searchable data

### 🧠 **AI-Powered Analysis**
- **Contextual Understanding**: AI analyzes resume content with deep understanding
- **Career Guidance**: Get personalized advice based on your experience and goals
- **Skill Assessment**: Identify strengths and areas for improvement

### 💬 **Conversation Memory**
- **Chat History**: Maintains conversation context across sessions
- **Semantic Search**: Find relevant information from previous conversations
- **Context-Aware Responses**: AI remembers your previous questions and provides contextual answers

### 🎯 **Job Matching & Recommendations**
- **Smart Matching**: Advanced algorithms match resumes to job descriptions
- **Skill Analysis**: Compare your skills against job requirements
- **Personalized Recommendations**: Get job suggestions based on your profile
- **Match Scoring**: Detailed analysis with confidence scores

### 🔍 **Vector Database Integration**
- **Semantic Search**: Find similar resumes and conversations
- **ChromaDB**: Fast, scalable vector storage for AI applications
- **Embedding-based Retrieval**: Advanced search capabilities

### 📊 **Analytics & Insights**
- **System Metrics**: Track usage and performance
- **Resume Analytics**: Analyze skills distribution and experience patterns
- **Conversation Insights**: Understand discussion topics and engagement

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend UI   │    │   FastAPI API   │    │   AI Services   │
│   (HTML/JS)     │◄──►│   (Backend)     │◄──►│   (OpenAI)      │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │  Vector Store   │
                       │   (ChromaDB)    │
                       └─────────────────┘
```

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- OpenAI API key
- Virtual environment (recommended)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd openAi
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   # Create .env file in the root directory
   echo "OPENAI_API_KEY=your_api_key_here" > .env
   ```

5. **Run the application**
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

6. **Access the application**
   - API Documentation: http://localhost:8000/docs
   - Frontend UI: http://localhost:8000/static/index.html
   - API Root: http://localhost:8000/

## 📚 API Endpoints

### Resume Management
- `POST /upload-resume/` - Upload and parse resume
- `GET /resumes/` - List all resumes
- `GET /resumes/{resume_id}` - Get specific resume details

### AI Interaction
- `POST /ask/` - Ask questions about resume with context
- `GET /conversations/` - List conversation history
- `GET /conversations/{conversation_id}` - Get specific conversation

### Job Management
- `POST /jobs/` - Add new job description
- `GET /jobs/` - List all jobs
- `POST /match/` - Match resume to specific job
- `GET /recommendations/{resume_id}` - Get job recommendations

### Analytics
- `GET /analytics/` - System metrics and insights

## 🎯 Usage Examples

### 1. Upload Resume
```bash
curl -X POST "http://localhost:8000/upload-resume/" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@your_resume.pdf"
```

### 2. Ask Questions
```bash
curl -X POST "http://localhost:8000/ask/" \
  -H "accept: application/json" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What are my strongest technical skills?",
    "include_context": true
  }'
```

### 3. Add Job Description
```bash
curl -X POST "http://localhost:8000/jobs/" \
  -H "accept: application/json" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Senior Software Engineer",
    "company": "Tech Corp",
    "description": "We are looking for...",
    "skills": ["Python", "React", "AWS"]
  }'
```

### 4. Get Job Recommendations
```bash
curl -X GET "http://localhost:8000/recommendations/{resume_id}?limit=5"
```

## 🔧 Configuration

### Environment Variables
```bash
OPENAI_API_KEY=your_openai_api_key_here
```

### Model Configuration
- **OpenAI Model**: GPT-4o-mini (configurable in `utils.py`)
- **Vector Database**: ChromaDB with cosine similarity
- **File Support**: PDF, TXT, DOCX

## 🏗️ Project Structure

```
openAi/
├── backend/
│   ├── main.py              # FastAPI application
│   ├── models.py            # Pydantic data models
│   ├── resume_parser.py     # Resume parsing logic
│   ├── vector_store.py      # Vector database operations
│   ├── conversation_manager.py # Chat and context management
│   ├── job_matcher.py       # Job matching algorithms
│   ├── utils.py             # OpenAI integration
│   └── requirements.txt     # Python dependencies
├── static/
│   └── index.html          # Frontend interface
├── .env                     # Environment variables
└── README.md               # This file
```

## 🧪 Testing

### Manual Testing
1. Upload a resume using the frontend
2. Ask questions about your experience
3. Add job descriptions
4. Test job matching functionality
5. Explore conversation history

### API Testing
- Use Swagger UI at `/docs`
- Test endpoints with curl or Postman
- Monitor logs for debugging

## 🚀 Advanced Features

### Resume Parsing
- **Pattern Recognition**: Identifies skills, experience, and education
- **Content Extraction**: Handles various resume formats
- **Data Validation**: Ensures extracted information quality

### AI Integration
- **Context Management**: Maintains conversation state
- **Semantic Understanding**: Advanced text comprehension
- **Personalized Responses**: Tailored career advice

### Vector Search
- **Similarity Matching**: Find related content
- **Fast Retrieval**: Efficient search algorithms
- **Scalable Storage**: Handle large amounts of data

## 🔒 Security & Best Practices

- **Input Validation**: All inputs are validated and sanitized
- **Error Handling**: Comprehensive error handling and logging
- **Rate Limiting**: Built-in protection against abuse
- **CORS Support**: Configurable cross-origin resource sharing

## 🚧 Future Enhancements

- [ ] **Database Integration**: PostgreSQL/MySQL for persistent storage
- [ ] **User Authentication**: JWT-based user management
- [ ] **Multi-language Support**: International resume formats
- [ ] **Advanced Analytics**: Machine learning insights
- [ ] **API Rate Limiting**: Production-ready throttling
- [ ] **Docker Support**: Containerized deployment
- [ ] **CI/CD Pipeline**: Automated testing and deployment

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

- **Issues**: Create an issue on GitHub
- **Documentation**: Check the API docs at `/docs`
- **Community**: Join our discussions

## 🙏 Acknowledgments

- OpenAI for providing the AI capabilities
- FastAPI for the excellent web framework
- ChromaDB for vector database functionality
- The open-source community for various libraries

---

**Made with ❤️ for better career development and AI-powered resume analysis** 