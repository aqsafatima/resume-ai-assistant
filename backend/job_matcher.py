from typing import List, Dict, Any, Optional
from models import ResumeData, JobDescription, ResumeMatch
from vector_store import VectorStore
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

class JobMatcher:
    def __init__(self):
        self.vector_store = VectorStore()
        self.jobs: Dict[str, JobDescription] = {}
        
    def add_job(self, job: JobDescription) -> str:
        """Add a job description to the system"""
        self.jobs[job.id] = job
        return job.id
    
    def calculate_skill_match(self, resume_skills: List[str], job_skills: List[str]) -> Dict[str, Any]:
        """Calculate skill matching between resume and job with improved algorithm"""
        # Input validation
        if not isinstance(resume_skills, list) or not isinstance(job_skills, list):
            return {
                "matching_skills": [],
                "partial_matches": [],
                "missing_skills": job_skills if isinstance(job_skills, list) else [],
                "skill_score": 0.0
            }
        
        if not resume_skills or not job_skills:
            return {
                "matching_skills": [],
                "partial_matches": [],
                "missing_skills": job_skills if job_skills else [],
                "skill_score": 0.0
            }
        
        try:
            # Normalize skills for comparison
            resume_skills_normalized = [str(skill).lower().strip() for skill in resume_skills if skill]
            job_skills_normalized = [str(skill).lower().strip() for skill in job_skills if skill]
            
            print(f"DEBUG: Resume skills normalized: {resume_skills_normalized}")
            print(f"DEBUG: Job skills normalized: {job_skills_normalized}")
            
            # Create skill variations and synonyms
            skill_variations = self._create_skill_variations(resume_skills_normalized)
            print(f"DEBUG: Skill variations for resume: {skill_variations}")
            
            # Find matching skills with fuzzy matching
            matching_skills = []
            partial_matches = []
            
            for job_skill in job_skills_normalized:
                best_match = None
                best_score = 0.0
                
                for resume_skill in resume_skills_normalized:
                    # Exact match
                    if resume_skill == job_skill:
                        best_match = resume_skill
                        best_score = 1.0
                        break
                    
                    # Check variations and synonyms
                    for variation in skill_variations.get(resume_skill, []):
                        if variation == job_skill:
                            best_match = resume_skill
                            best_score = 0.9
                            break
                    
                    # Check if job skill is in resume skill variations
                    for variation in skill_variations.get(job_skill, []):
                        if resume_skill == variation:
                            best_match = resume_skill
                            best_score = 0.9
                            break
                    
                    # Partial match (one skill contains the other)
                    if resume_skill in job_skill or job_skill in resume_skill:
                        if len(resume_skill) > 2 and len(job_skill) > 2:  # Avoid matching very short strings
                            score = min(len(resume_skill), len(job_skill)) / max(len(resume_skill), len(job_skill))
                            if score > best_score and score > 0.6:
                                best_match = resume_skill
                                best_score = score
                    
                    # Check for common abbreviations and variations
                    if self._are_skills_related(resume_skill, job_skill):
                        if best_score < 0.85:
                            best_match = resume_skill
                            best_score = 0.85
                
                if best_match and best_score >= 0.6:
                    if best_score >= 0.8:
                        matching_skills.append(best_match)
                    else:
                        partial_matches.append(best_match)
            
            # Remove duplicates
            matching_skills = list(set(matching_skills))
            partial_matches = list(set(partial_matches))
            
            # Find missing skills
            all_matched = matching_skills + partial_matches
            missing_skills = [skill for skill in job_skills_normalized if skill not in all_matched]
            
            # Calculate skill score with bonus for partial matches
            exact_match_score = len(matching_skills) / len(job_skills_normalized) if job_skills_normalized else 0.0
            partial_match_bonus = len(partial_matches) / len(job_skills_normalized) * 0.3 if job_skills_normalized else 0.0
            skill_score = min(exact_match_score + partial_match_bonus, 1.0)
            
            return {
                "matching_skills": matching_skills,
                "partial_matches": partial_matches,
                "missing_skills": missing_skills,
                "skill_score": skill_score
            }
            
        except Exception as e:
            # Fallback to simple matching if advanced algorithm fails
            print(f"Error in skill matching: {e}")
            return self._fallback_skill_match(resume_skills, job_skills)
    
    def _fallback_skill_match(self, resume_skills: List[str], job_skills: List[str]) -> Dict[str, Any]:
        """Fallback skill matching method if the advanced algorithm fails"""
        try:
            resume_skills_normalized = [str(skill).lower().strip() for skill in resume_skills if skill]
            job_skills_normalized = [str(skill).lower().strip() for skill in job_skills if skill]
            
            matching_skills = []
            for resume_skill in resume_skills_normalized:
                for job_skill in job_skills_normalized:
                    if resume_skill == job_skill:
                        matching_skills.append(resume_skill)
                        break
            
            missing_skills = [skill for skill in job_skills_normalized if skill not in matching_skills]
            skill_score = len(matching_skills) / len(job_skills_normalized) if job_skills_normalized else 0.0
            
            return {
                "matching_skills": matching_skills,
                "partial_matches": [],
                "missing_skills": missing_skills,
                "skill_score": skill_score
            }
        except Exception as e:
            print(f"Fallback skill matching also failed: {e}")
            return {
                "matching_skills": [],
                "partial_matches": [],
                "missing_skills": job_skills if isinstance(job_skills, list) else [],
                "skill_score": 0.0
            }
    
    def _create_skill_variations(self, skills: List[str]) -> Dict[str, List[str]]:
        """Create variations and synonyms for skills"""
        variations = {}
        
        # Common skill variations and synonyms
        skill_synonyms = {
            # Programming Languages
            'python': ['python3', 'python 3', 'python programming', 'py'],
            'javascript': ['js', 'ecmascript', 'es6', 'es2015', 'es7', 'es2016'],
            'typescript': ['ts', 'typescript programming'],
            'java': ['java programming', 'j2ee', 'spring', 'jdk'],
            'c++': ['cpp', 'c plus plus', 'c++ programming'],
            'c#': ['csharp', 'c sharp', '.net', 'dotnet'],
            'php': ['php programming', 'php7', 'php8'],
            'ruby': ['ruby programming', 'ruby on rails', 'ror'],
            'go': ['golang', 'go programming'],
            'rust': ['rust programming'],
            'swift': ['swift programming', 'ios development'],
            'kotlin': ['kotlin programming', 'android development'],
            
            # Web Technologies
            'react': ['reactjs', 'react.js', 'react js', 'react native'],
            'vue': ['vue.js', 'vuejs', 'vue 3'],
            'angular': ['angularjs', 'angular.js', 'angular 2', 'angular 4+'],
            'node.js': ['nodejs', 'node', 'node.js', 'express.js'],
            'html': ['html5', 'hypertext markup language'],
            'css': ['css3', 'cascading style sheets', 'sass', 'scss', 'less'],
            'bootstrap': ['bootstrap 4', 'bootstrap 5', 'twitter bootstrap'],
            'jquery': ['jquery library'],
            
            # E-commerce & CMS
            'magento': ['magento 2', 'magento commerce', 'adobe commerce'],
            'woocommerce': ['woo commerce', 'wordpress ecommerce'],
            'shopify': ['shopify development', 'liquid templating'],
            'prestashop': ['presta shop', 'presta-shop'],
            'opencart': ['open cart', 'open-cart'],
            'wordpress': ['wp', 'wordpress development', 'wordpress cms'],
            'drupal': ['drupal cms', 'drupal development'],
            
            # Cloud & DevOps
            'aws': ['amazon web services', 'amazon aws', 'ec2', 's3', 'lambda'],
            'azure': ['microsoft azure', 'azure cloud'],
            'gcp': ['google cloud platform', 'google cloud'],
            'docker': ['docker container', 'containerization', 'dockerfile'],
            'kubernetes': ['k8s', 'kube', 'kubernetes orchestration'],
            'terraform': ['terraform iac', 'infrastructure as code'],
            'jenkins': ['jenkins ci/cd', 'continuous integration'],
            'gitlab': ['gitlab ci/cd', 'gitlab pipelines'],
            'github': ['github actions', 'github ci/cd'],
            
            # Databases
            'sql': ['mysql', 'postgresql', 'postgres', 'database', 'oracle', 'sql server'],
            'mongodb': ['mongo', 'nosql', 'document database'],
            'redis': ['redis cache', 'redis database'],
            'elasticsearch': ['elastic search', 'elk stack'],
            'dynamodb': ['dynamo db', 'amazon dynamodb'],
            
            # Version Control
            'git': ['github', 'gitlab', 'version control', 'git workflow'],
            'svn': ['subversion', 'apache subversion'],
            
            # Testing & Quality
            'jest': ['jest testing', 'javascript testing'],
            'cypress': ['cypress testing', 'e2e testing'],
            'selenium': ['selenium webdriver', 'automated testing'],
            'junit': ['j unit', 'java testing'],
            'pytest': ['py test', 'python testing'],
            
            # Machine Learning & AI
            'machine learning': ['ml', 'ai', 'artificial intelligence', 'deep learning'],
            'tensorflow': ['tensor flow', 'google tensorflow'],
            'pytorch': ['py torch', 'facebook pytorch'],
            'scikit-learn': ['sklearn', 'scikit learn', 'machine learning library'],
            'pandas': ['python pandas', 'data manipulation'],
            'numpy': ['python numpy', 'numerical computing'],
            
            # Data Science
            'data science': ['data analysis', 'data analytics', 'statistics'],
            'tableau': ['tableau bi', 'business intelligence'],
            'powerbi': ['power bi', 'microsoft power bi'],
            'jupyter': ['jupyter notebook', 'jupyter lab'],
            
            # Mobile Development
            'react native': ['react native mobile', 'cross platform mobile'],
            'flutter': ['flutter mobile', 'dart flutter'],
            'xamarin': ['xamarin mobile', 'c# mobile'],
            'ionic': ['ionic framework', 'hybrid mobile'],
            
            # Other Technologies
            'graphql': ['graph ql', 'graph-ql', 'api query language'],
            'rest api': ['rest', 'api', 'web services', 'http api'],
            'soap': ['soap api', 'simple object access protocol'],
            'microservices': ['micro services', 'service oriented architecture'],
            'serverless': ['server less', 'function as a service', 'faas'],
            'agile': ['scrum', 'kanban', 'sprint', 'agile methodology'],
            'devops': ['ci/cd', 'continuous integration', 'continuous deployment'],
            'kubernetes': ['k8s', 'kube', 'container orchestration'],
            'ansible': ['ansible automation', 'configuration management'],
            'chef': ['chef automation', 'infrastructure management'],
            'puppet': ['puppet automation', 'configuration management']
        }
        
        for skill in skills:
            skill_variations = [skill]
            
            # Add synonyms
            for base_skill, synonyms in skill_synonyms.items():
                if base_skill in skill or skill in base_skill:
                    skill_variations.extend(synonyms)
            
            # Add common variations
            if ' ' in skill:
                skill_variations.append(skill.replace(' ', ''))
                skill_variations.append(skill.replace(' ', '-'))
                skill_variations.append(skill.replace(' ', '_'))
            
            variations[skill] = list(set(skill_variations))
        
        return variations
    
    def _are_skills_related(self, skill1: str, skill2: str) -> bool:
        """Check if two skills are related (common abbreviations, variations, etc.)"""
        skill1_lower = skill1.lower()
        skill2_lower = skill2.lower()
        
        # Common abbreviations and variations
        related_pairs = [
            ('js', 'javascript'),
            ('ts', 'typescript'),
            ('py', 'python'),
            ('php', 'php programming'),
            ('sql', 'database'),
            ('db', 'database'),
            ('ml', 'machine learning'),
            ('ai', 'artificial intelligence'),
            ('ui', 'user interface'),
            ('ux', 'user experience'),
            ('api', 'rest api'),
            ('ci', 'continuous integration'),
            ('cd', 'continuous deployment'),
            ('devops', 'dev ops'),
            ('frontend', 'front end'),
            ('backend', 'back end'),
            ('fullstack', 'full stack'),
            ('web', 'web development'),
            ('mobile', 'mobile development'),
            ('ios', 'iphone development'),
            ('android', 'android development'),
            ('linux', 'unix'),
            ('windows', 'microsoft windows'),
            ('mac', 'macos'),
            ('cloud', 'cloud computing'),
            ('server', 'server administration'),
            ('network', 'networking'),
            ('security', 'cybersecurity'),
            ('testing', 'qa'),
            ('qa', 'quality assurance'),
            ('agile', 'scrum'),
            ('scrum', 'agile methodology'),
            ('git', 'version control'),
            ('docker', 'containerization'),
            ('kubernetes', 'k8s'),
            ('aws', 'amazon'),
            ('azure', 'microsoft'),
            ('gcp', 'google cloud'),
            ('magento', 'adobe commerce'),
            ('wordpress', 'wp'),
            ('shopify', 'ecommerce'),
            ('woocommerce', 'woo commerce')
        ]
        
        # Check if skills are in related pairs
        for pair in related_pairs:
            if (skill1_lower in pair and skill2_lower in pair) or \
               (skill1_lower == pair[0] and skill2_lower == pair[1]) or \
               (skill1_lower == pair[1] and skill2_lower == pair[0]):
                return True
        
        # Check for common patterns
        if skill1_lower.replace(' ', '') == skill2_lower.replace(' ', ''):
            return True
        
        if skill1_lower.replace('-', '') == skill2_lower.replace('-', ''):
            return True
        
        if skill1_lower.replace('_', '') == skill2_lower.replace('_', ''):
            return True
        
        return False
    
    def calculate_experience_match(self, resume_experience: List[Dict[str, Any]], job_title: str) -> float:
        """Calculate experience relevance score"""
        if not resume_experience:
            return 0.0
        
        # Simple keyword matching for job titles
        job_keywords = job_title.lower().split()
        experience_scores = []
        
        for exp in resume_experience:
            exp_title = exp.get('title', '').lower()
            exp_score = 0.0
            
            for keyword in job_keywords:
                if keyword in exp_title:
                    exp_score += 1.0
            
            # Normalize score
            if job_keywords:
                exp_score = exp_score / len(job_keywords)
            
            experience_scores.append(exp_score)
        
        # Return average experience score
        return np.mean(experience_scores) if experience_scores else 0.0
    
    def calculate_education_match(self, resume_education: List[Dict[str, Any]], job_requirements: List[str]) -> float:
        """Calculate education relevance score"""
        if not resume_education or not job_requirements:
            return 0.0
        
        # Look for education-related requirements
        education_keywords = ['degree', 'bachelor', 'master', 'phd', 'university', 'college']
        education_requirements = [req.lower() for req in job_requirements if any(keyword in req.lower() for keyword in education_keywords)]
        
        if not education_requirements:
            return 0.5  # Neutral score if no education requirements
        
        # Check if resume has relevant education
        resume_degrees = [edu.get('degree', '').lower() for edu in resume_education]
        
        education_score = 0.0
        for req in education_requirements:
            for degree in resume_degrees:
                if any(keyword in degree for keyword in education_keywords):
                    education_score += 1.0
                    break
        
        return education_score / len(education_requirements) if education_requirements else 0.0
    
    def calculate_overall_match(self, resume: ResumeData, job: JobDescription) -> float:
        """Calculate overall match score between resume and job with improved algorithm"""
        # Calculate individual component scores
        skill_match = self.calculate_skill_match(resume.skills, job.skills)
        experience_match = self.calculate_experience_match(resume.experience, job.title)
        education_match = self.calculate_education_match(resume.education, job.requirements)
        
        # Improved weighted combination with skill bonus
        weights = {
            'skills': 0.6,      # Increased weight for skills
            'experience': 0.25,  # Reduced weight
            'education': 0.15    # Reduced weight
        }
        
        # Base score calculation
        base_score = (
            skill_match['skill_score'] * weights['skills'] +
            experience_match * weights['experience'] +
            education_match * weights['education']
        )
        
        # Apply skill-based bonuses
        skill_bonuses = 0.0
        
        # Bonus for having many matching skills
        if skill_match['matching_skills']:
            skill_bonuses += min(len(skill_match['matching_skills']) * 0.05, 0.2)
        
        # Bonus for having partial matches
        if hasattr(skill_match, 'partial_matches') and skill_match.get('partial_matches'):
            skill_bonuses += min(len(skill_match['partial_matches']) * 0.03, 0.1)
        
        # Bonus for having more skills than required (shows breadth)
        if len(resume.skills) > len(job.skills):
            skill_bonuses += min((len(resume.skills) - len(job.skills)) * 0.02, 0.1)
        
        # Calculate final score
        final_score = min(base_score + skill_bonuses, 1.0)
        
        # Ensure minimum score for partial matches
        if skill_match['skill_score'] > 0.3:  # If at least 30% skills match
            final_score = max(final_score, 0.4)  # Minimum 40% score
        
        return final_score
    
    def match_resume_to_job(self, resume: ResumeData, job: JobDescription) -> ResumeMatch:
        """Create a complete match analysis between resume and job"""
        try:
            print(f"Starting match analysis for resume {resume.id} and job {job.id}")
            print(f"Resume skills: {resume.skills}")
            print(f"Job skills: {job.skills}")
            
            # Calculate match score
            match_score = self.calculate_overall_match(resume, job)
            print(f"Calculated match score: {match_score}")
            
            # Calculate skill matching details
            skill_match = self.calculate_skill_match(resume.skills, job.skills)
            print(f"Skill match result: {skill_match}")
            
            # Generate analysis text
            analysis = self._generate_match_analysis(resume, job, match_score, skill_match)
            
            return ResumeMatch(
                resume_id=resume.id,
                job_id=job.id,
                match_score=match_score,
                matching_skills=skill_match['matching_skills'],
                missing_skills=skill_match['missing_skills'],
                analysis=analysis
            )
        except Exception as e:
            print(f"Error in match_resume_to_job: {e}")
            # Return a basic match result if there's an error
            return ResumeMatch(
                resume_id=resume.id,
                job_id=job.id,
                match_score=0.0,
                matching_skills=[],
                missing_skills=job.skills if job.skills else [],
                analysis=f"Error during matching: {str(e)}"
            )
    
    def _generate_match_analysis(self, resume: ResumeData, job: JobDescription, match_score: float, skill_match: Dict[str, Any]) -> str:
        """Generate human-readable analysis of the match with improved insights"""
        analysis_parts = []
        
        # Overall assessment
        if match_score >= 0.8:
            analysis_parts.append("🎯 Excellent match! This resume strongly aligns with the job requirements.")
        elif match_score >= 0.6:
            analysis_parts.append("✅ Good match. This resume meets most of the job requirements.")
        elif match_score >= 0.4:
            analysis_parts.append("⚠️ Moderate match. Some requirements are met, but there are gaps.")
        else:
            analysis_parts.append("❌ Limited match. Significant gaps exist between resume and job requirements.")
        
        # Skills analysis
        if skill_match['matching_skills']:
            analysis_parts.append(f"🟢 Strong skills: {', '.join(skill_match['matching_skills'])}")
        
        # Show partial matches if they exist
        if hasattr(skill_match, 'partial_matches') and skill_match.get('partial_matches'):
            analysis_parts.append(f"🟡 Partial matches: {', '.join(skill_match['partial_matches'])}")
        
        if skill_match['missing_skills']:
            analysis_parts.append(f"🔴 Missing skills: {', '.join(skill_match['missing_skills'])}")
        
        # Skill score breakdown
        skill_percentage = skill_match['skill_score'] * 100
        analysis_parts.append(f"📊 Skills match: {skill_percentage:.1f}% ({len(skill_match['matching_skills'])}/{len(job.skills)} required skills)")
        
        # Experience analysis
        if resume.experience:
            analysis_parts.append(f"💼 Relevant experience: {len(resume.experience)} positions")
        
        # Education analysis
        if resume.education:
            analysis_parts.append(f"🎓 Education: {len(resume.education)} degrees/certifications")
        
        # Detailed recommendations
        if match_score >= 0.8:
            analysis_parts.append("💡 This is a great match! The candidate has strong alignment with the job requirements.")
        elif match_score >= 0.6:
            analysis_parts.append("💡 Good potential match. Consider interviewing this candidate.")
        elif match_score >= 0.4:
            analysis_parts.append("💡 Moderate match. Consider if the missing skills can be learned on the job.")
        else:
            analysis_parts.append("💡 Limited match. Consider if the candidate has transferable skills or if training is feasible.")
        
        # Specific improvement suggestions
        if skill_match['missing_skills']:
            analysis_parts.append(f"🔧 To improve match: Focus on gaining experience with {', '.join(skill_match['missing_skills'][:3])}")
        
        return " ".join(analysis_parts)
    
    def find_best_jobs_for_resume(self, resume: ResumeData, n_results: int = 5) -> List[ResumeMatch]:
        """Find the best matching jobs for a given resume"""
        matches = []
        
        for job in self.jobs.values():
            match = self.match_resume_to_job(resume, job)
            matches.append(match)
        
        # Sort by match score (descending)
        matches.sort(key=lambda x: x.match_score, reverse=True)
        
        return matches[:n_results]
    
    def find_best_resumes_for_job(self, job: JobDescription, resumes: List[ResumeData], n_results: int = 5) -> List[ResumeMatch]:
        """Find the best matching resumes for a given job"""
        matches = []
        
        for resume in resumes:
            match = self.match_resume_to_job(resume, job)
            matches.append(match)
        
        # Sort by match score (descending)
        matches.sort(key=lambda x: x.match_score, reverse=True)
        
        return matches[:n_results]
    
    def get_job_recommendations(self, resume: ResumeData) -> List[Dict[str, Any]]:
        """Get personalized job recommendations based on resume"""
        if not self.jobs:
            return []
        
        # Get top matches
        top_matches = self.find_best_jobs_for_resume(resume, 10)
        
        recommendations = []
        for match in top_matches:
            job = self.jobs.get(match.job_id)
            if job:
                recommendations.append({
                    "job_id": job.id,
                    "title": job.title,
                    "company": job.company,
                    "match_score": match.match_score,
                    "matching_skills": match.matching_skills,
                    "missing_skills": match.missing_skills,
                    "analysis": match.analysis
                })
        
        return recommendations 