import re
import PyPDF2
import io
from typing import Dict, List, Any, Optional
from models import ResumeData, FileType
import uuid
from datetime import datetime

class ResumeParser:
    def __init__(self):
        self.skill_patterns = [
            r'\b(?:Python|Java|JavaScript|React|Node\.js|SQL|MongoDB|AWS|Docker|Kubernetes|Git|Linux|Agile|Scrum)\b',
            r'\b(?:Machine Learning|AI|Data Science|Big Data|Analytics|Statistics|Deep Learning|NLP|Computer Vision)\b',
            r'\b(?:Project Management|Leadership|Communication|Team Management|Strategic Planning|Business Development)\b'
        ]
        
        self.education_patterns = [
            r'(?:Bachelor|Master|PhD|B\.?S\.?|M\.?S\.?|Ph\.?D\.?)\s+(?:of|in)?\s+(?:Science|Arts|Engineering|Technology|Computer Science|Business)',
            r'(?:University|College|Institute|School)\s+of\s+[A-Za-z\s]+',
            r'\b(?:GPA|Grade|Graduated|Graduation)\b'
        ]
        
        self.experience_patterns = [
            r'(?:Senior|Junior|Lead|Principal|Staff|Associate)\s+(?:Software Engineer|Developer|Data Scientist|Analyst|Manager)',
            r'(?:Software Engineer|Developer|Data Scientist|Analyst|Manager|Consultant|Architect)',
            r'\b(?:years?|yrs?)\s+(?:of\s+)?(?:experience|exp)\b'
        ]

    def parse_pdf(self, file_content: bytes) -> str:
        """Extract text from PDF content"""
        try:
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_content))
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            return text
        except Exception as e:
            print(f"Error parsing PDF: {e}")
            return ""

    def extract_skills(self, text: str) -> List[str]:
        """Extract skills from resume text"""
        skills = set()
        text_lower = text.lower()
        
        for pattern in self.skill_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            skills.update(matches)
        
        # Additional skill extraction logic
        skill_keywords = [
            'python', 'java', 'javascript', 'react', 'node.js', 'sql', 'mongodb',
            'aws', 'docker', 'kubernetes', 'git', 'linux', 'agile', 'scrum',
            'machine learning', 'ai', 'data science', 'big data', 'analytics'
        ]
        
        for skill in skill_keywords:
            if skill in text_lower:
                skills.add(skill.title())
        
        return list(skills)

    def extract_experience(self, text: str) -> List[Dict[str, Any]]:
        """Extract work experience from resume text"""
        experience = []
        
        # Look for job titles and companies
        job_pattern = r'(?:Senior|Junior|Lead|Principal|Staff|Associate)?\s*(?:Software Engineer|Developer|Data Scientist|Analyst|Manager|Consultant|Architect)'
        company_pattern = r'[A-Z][a-zA-Z\s&.,]+(?:Inc|Corp|LLC|Ltd|Company|Corporation)'
        
        job_matches = re.findall(job_pattern, text, re.IGNORECASE)
        company_matches = re.findall(company_pattern, text)
        
        for i, job in enumerate(job_matches):
            exp = {
                'title': job.strip(),
                'company': company_matches[i] if i < len(company_matches) else 'Unknown',
                'duration': 'Not specified',
                'description': 'Not specified'
            }
            experience.append(exp)
        
        return experience

    def extract_education(self, text: str) -> List[Dict[str, Any]]:
        """Extract education information from resume text"""
        education = []
        
        # Look for degree patterns
        degree_pattern = r'(?:Bachelor|Master|PhD|B\.?S\.?|M\.?S\.?|Ph\.?D\.?)\s+(?:of|in)?\s+(?:Science|Arts|Engineering|Technology|Computer Science|Business)'
        school_pattern = r'(?:University|College|Institute|School)\s+of\s+[A-Za-z\s]+'
        
        degree_matches = re.findall(degree_pattern, text, re.IGNORECASE)
        school_matches = re.findall(school_pattern, text)
        
        for i, degree in enumerate(degree_matches):
            edu = {
                'degree': degree.strip(),
                'institution': school_matches[i] if i < len(school_matches) else 'Unknown',
                'year': 'Not specified',
                'gpa': 'Not specified'
            }
            education.append(edu)
        
        return education

    def generate_summary(self, text: str) -> str:
        """Generate a summary of the resume"""
        # Simple summary generation - in a real app, you might use AI for this
        lines = text.split('\n')
        summary_lines = [line.strip() for line in lines if line.strip() and len(line.strip()) > 20]
        
        if summary_lines:
            return summary_lines[0][:200] + "..." if len(summary_lines[0]) > 200 else summary_lines[0]
        return "No summary available"

    def parse_resume(self, file_content: bytes, filename: str, user_id: str) -> ResumeData:
        """Main method to parse resume and return structured data"""
        # Determine file type
        file_type = FileType.PDF if filename.lower().endswith('.pdf') else FileType.TXT
        
        # Extract text content
        if file_type == FileType.PDF:
            content = self.parse_pdf(file_content)
        else:
            content = file_content.decode('utf-8', errors='ignore')
        
        # Extract structured information
        skills = self.extract_skills(content)
        experience = self.extract_experience(content)
        education = self.extract_education(content)
        summary = self.generate_summary(content)
        
        # Create ResumeData object
        resume_data = ResumeData(
            id=str(uuid.uuid4()),
            user_id=user_id,
            filename=filename,
            file_type=file_type,
            content=content,
            skills=skills,
            experience=experience,
            education=education,
            summary=summary,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        return resume_data 