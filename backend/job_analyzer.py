"""
Job Description Analysis Service
Analyzes job descriptions to extract key skills, requirements, and insights
"""
import re
import nltk
from typing import Dict, List, Tuple
from collections import Counter
import textstat
from sklearn.feature_extraction.text import TfidfVectorizer
# import spacy  # Temporarily disabled due to compatibility issues

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

try:
    nltk.data.find('taggers/averaged_perceptron_tagger')
except LookupError:
    nltk.download('averaged_perceptron_tagger')

class JobAnalyzer:
    def __init__(self):
        self.stop_words = set(nltk.corpus.stopwords.words('english'))
        self.vectorizer = TfidfVectorizer(max_features=100, stop_words='english')
        
        # Common technical skills patterns
        self.technical_skills = {
            'programming_languages': [
                'python', 'javascript', 'java', 'c++', 'c#', 'php', 'ruby', 'go', 'rust', 'swift', 'kotlin',
                'typescript', 'scala', 'r', 'matlab', 'perl', 'haskell', 'clojure', 'dart'
            ],
            'frameworks': [
                'react', 'angular', 'vue', 'django', 'flask', 'spring', 'express', 'laravel', 'rails',
                'asp.net', 'node.js', 'fastapi', 'tornado', 'bootstrap', 'jquery', 'ember', 'svelte'
            ],
            'databases': [
                'mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch', 'cassandra', 'dynamodb',
                'sqlite', 'oracle', 'sql server', 'mariadb', 'neo4j', 'couchdb'
            ],
            'cloud_platforms': [
                'aws', 'azure', 'google cloud', 'gcp', 'heroku', 'digitalocean', 'linode', 'vultr',
                'cloudflare', 'vercel', 'netlify'
            ],
            'tools': [
                'docker', 'kubernetes', 'jenkins', 'git', 'github', 'gitlab', 'jira', 'confluence',
                'slack', 'trello', 'asana', 'figma', 'sketch', 'adobe', 'photoshop'
            ]
        }
        
        # Soft skills patterns
        self.soft_skills = [
            'leadership', 'communication', 'teamwork', 'problem solving', 'critical thinking',
            'time management', 'adaptability', 'creativity', 'analytical', 'detail oriented',
            'self motivated', 'collaborative', 'mentoring', 'presentation', 'negotiation'
        ]

    def analyze_job_description(self, job_description: str) -> Dict:
        """Main analysis function that extracts key insights from job description"""
        try:
            # Clean and preprocess text
            cleaned_text = self._clean_text(job_description)
            
            # Extract different types of information
            analysis = {
                'technical_skills': self._extract_technical_skills(cleaned_text),
                'soft_skills': self._extract_soft_skills(cleaned_text),
                'requirements': self._extract_requirements(cleaned_text),
                'responsibilities': self._extract_responsibilities(cleaned_text),
                'experience_level': self._analyze_experience_level(cleaned_text),
                'education_requirements': self._extract_education_requirements(cleaned_text),
                'key_phrases': self._extract_key_phrases(cleaned_text),
                'readability_score': self._calculate_readability(cleaned_text),
                'word_count': len(cleaned_text.split()),
                'sentence_count': len(nltk.sent_tokenize(cleaned_text))
            }
            
            # Calculate priority scores for skills
            analysis['skill_priorities'] = self._calculate_skill_priorities(analysis)
            
            return analysis
            
        except Exception as e:
            print(f"Error analyzing job description: {e}")
            return self._get_default_analysis()

    def _clean_text(self, text: str) -> str:
        """Clean and normalize text for analysis"""
        # Remove extra whitespace and normalize
        text = re.sub(r'\s+', ' ', text.strip())
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s.,!?;:-]', '', text)
        return text.lower()

    def _extract_technical_skills(self, text: str) -> Dict[str, List[str]]:
        """Extract technical skills from job description"""
        found_skills = {}
        
        for category, skills in self.technical_skills.items():
            found = []
            for skill in skills:
                if skill in text:
                    found.append(skill.title())
            if found:
                found_skills[category] = found
                
        return found_skills

    def _extract_soft_skills(self, text: str) -> List[str]:
        """Extract soft skills from job description"""
        found_skills = []
        for skill in self.soft_skills:
            if skill in text:
                found_skills.append(skill.title())
        return found_skills

    def _extract_requirements(self, text: str) -> List[str]:
        """Extract key requirements from job description"""
        requirements = []
        
        # Look for requirement patterns
        req_patterns = [
            r'(?:required|must have|need|requirement)[:\s]+([^.!?]+)',
            r'(?:qualifications|skills)[:\s]+([^.!?]+)',
            r'(?:experience|years?)[:\s]+([^.!?]+)',
            r'(?:degree|education|bachelor|master|phd)[:\s]+([^.!?]+)'
        ]
        
        for pattern in req_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                req = match.strip()
                if len(req) > 10 and len(req) < 200:  # Reasonable length
                    requirements.append(req)
        
        return requirements[:10]  # Limit to top 10

    def _extract_responsibilities(self, text: str) -> List[str]:
        """Extract key responsibilities from job description"""
        responsibilities = []
        
        # Look for responsibility patterns
        resp_patterns = [
            r'(?:responsible for|duties include|will be|will have)[:\s]+([^.!?]+)',
            r'(?:develop|design|implement|manage|lead|create|build)[:\s]+([^.!?]+)',
            r'(?:collaborate|work with|partner with)[:\s]+([^.!?]+)'
        ]
        
        for pattern in resp_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                resp = match.strip()
                if len(resp) > 15 and len(resp) < 200:  # Reasonable length
                    responsibilities.append(resp)
        
        return responsibilities[:8]  # Limit to top 8

    def _analyze_experience_level(self, text: str) -> str:
        """Analyze the required experience level"""
        text_lower = text.lower()
        
        # Look for experience indicators
        if any(word in text_lower for word in ['senior', 'lead', 'principal', 'architect', '10+', '15+']):
            return 'Senior Level (5+ years)'
        elif any(word in text_lower for word in ['mid', 'intermediate', '3+', '4+', '5+']):
            return 'Mid Level (3-5 years)'
        elif any(word in text_lower for word in ['junior', 'entry', 'graduate', '0-2', '1-2']):
            return 'Entry Level (0-2 years)'
        else:
            return 'Not Specified'

    def _extract_education_requirements(self, text: str) -> List[str]:
        """Extract education requirements"""
        education = []
        
        edu_patterns = [
            r'(?:bachelor|b\.s\.|b\.a\.|bs|ba)[:\s]+([^.!?]+)',
            r'(?:master|m\.s\.|m\.a\.|ms|ma|mba)[:\s]+([^.!?]+)',
            r'(?:phd|ph\.d\.|doctorate)[:\s]+([^.!?]+)',
            r'(?:degree|diploma|certification)[:\s]+([^.!?]+)'
        ]
        
        for pattern in edu_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                edu = match.strip()
                if len(edu) > 5 and len(edu) < 100:
                    education.append(edu)
        
        return education[:5]  # Limit to top 5

    def _extract_key_phrases(self, text: str) -> List[str]:
        """Extract key phrases using TF-IDF"""
        try:
            # Tokenize and clean
            sentences = nltk.sent_tokenize(text)
            if not sentences:
                return []
            
            # Use TF-IDF to find important phrases
            tfidf_matrix = self.vectorizer.fit_transform(sentences)
            feature_names = self.vectorizer.get_feature_names_out()
            
            # Get top terms
            scores = tfidf_matrix.toarray().sum(axis=0)
            top_indices = scores.argsort()[-10:][::-1]  # Top 10
            
            key_phrases = [feature_names[i] for i in top_indices if scores[i] > 0]
            return key_phrases[:8]  # Limit to top 8
            
        except Exception as e:
            print(f"Error extracting key phrases: {e}")
            return []

    def _calculate_readability(self, text: str) -> Dict[str, float]:
        """Calculate readability scores"""
        try:
            return {
                'flesch_reading_ease': textstat.flesch_reading_ease(text),
                'flesch_kincaid_grade': textstat.flesch_kincaid_grade(text),
                'gunning_fog': textstat.gunning_fog(text),
                'smog_index': textstat.smog_index(text)
            }
        except Exception as e:
            print(f"Error calculating readability: {e}")
            return {
                'flesch_reading_ease': 0,
                'flesch_kincaid_grade': 0,
                'gunning_fog': 0,
                'smog_index': 0
            }

    def _calculate_skill_priorities(self, analysis: Dict) -> Dict[str, int]:
        """Calculate priority scores for different skill categories"""
        priorities = {}
        
        # Count occurrences of each skill category
        for category, skills in analysis['technical_skills'].items():
            priorities[category] = len(skills)
        
        # Add soft skills count
        priorities['soft_skills'] = len(analysis['soft_skills'])
        
        # Normalize scores (0-100)
        max_count = max(priorities.values()) if priorities else 1
        for category in priorities:
            priorities[category] = int((priorities[category] / max_count) * 100)
        
        return priorities

    def _get_default_analysis(self) -> Dict:
        """Return default analysis in case of errors"""
        return {
            'technical_skills': {},
            'soft_skills': [],
            'requirements': [],
            'responsibilities': [],
            'experience_level': 'Not Specified',
            'education_requirements': [],
            'key_phrases': [],
            'readability_score': {'flesch_reading_ease': 0},
            'word_count': 0,
            'sentence_count': 0,
            'skill_priorities': {}
        }
