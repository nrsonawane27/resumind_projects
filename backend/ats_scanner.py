"""
ATS Compliance Scanner Service
Automatically scans resumes for ATS compliance and optimization
"""
import re
import json
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime
import uuid

@dataclass
class ATSComplianceResult:
    id: str
    user_id: str
    tailored_resume_id: str
    overall_score: float
    compliance_issues: List[Dict]
    recommendations: List[str]
    keyword_density: Dict[str, float]
    section_completeness: Dict[str, float]
    formatting_score: float
    readability_score: float
    ats_friendly_score: float
    scan_date: str
    status: str

class ATSScanner:
    def __init__(self):
        # ATS-friendly keywords and phrases
        self.ats_keywords = {
            'contact_info': ['phone', 'email', 'address', 'linkedin', 'github', 'portfolio'],
            'sections': ['summary', 'experience', 'education', 'skills', 'certifications', 'achievements'],
            'action_verbs': ['managed', 'developed', 'implemented', 'led', 'created', 'improved', 'achieved', 'designed'],
            'technical_skills': ['python', 'javascript', 'react', 'node.js', 'sql', 'aws', 'docker', 'kubernetes'],
            'soft_skills': ['leadership', 'communication', 'teamwork', 'problem-solving', 'analytical', 'creative']
        }
        
        # ATS-unfriendly elements
        self.ats_unfriendly = {
            'fonts': ['script', 'decorative', 'handwriting'],
            'formats': ['tables', 'columns', 'text_boxes', 'images', 'charts'],
            'characters': ['special_symbols', 'emojis', 'unicode'],
            'layouts': ['complex_designs', 'overlapping_text', 'sidebars']
        }
        
        # Required sections for ATS
        self.required_sections = ['contact', 'summary', 'experience', 'education', 'skills']
        
        # ATS scoring weights
        self.scoring_weights = {
            'keyword_density': 0.25,
            'section_completeness': 0.20,
            'formatting': 0.20,
            'readability': 0.15,
            'ats_friendly': 0.20
        }

    def scan_resume(self, tailored_resume_data: Dict) -> ATSComplianceResult:
        """Main function to scan resume for ATS compliance"""
        try:
            resume_content = tailored_resume_data['tailored_content']
            
            # Parse resume into sections
            sections = self._parse_resume_sections(resume_content)
            
            # Perform various compliance checks
            keyword_density = self._analyze_keyword_density(resume_content)
            section_completeness = self._check_section_completeness(sections)
            formatting_score = self._analyze_formatting(resume_content)
            readability_score = self._analyze_readability(resume_content)
            ats_friendly_score = self._check_ats_friendliness(resume_content)
            
            # Identify compliance issues
            compliance_issues = self._identify_compliance_issues(
                sections, keyword_density, section_completeness, 
                formatting_score, readability_score, ats_friendly_score
            )
            
            # Generate recommendations
            recommendations = self._generate_recommendations(compliance_issues)
            
            # Calculate overall score
            overall_score = self._calculate_overall_score(
                keyword_density, section_completeness, formatting_score,
                readability_score, ats_friendly_score
            )
            
            # Create ATS compliance result
            ats_result = ATSComplianceResult(
                id=str(uuid.uuid4()),
                user_id=tailored_resume_data['user_id'],
                tailored_resume_id=tailored_resume_data['id'],
                overall_score=overall_score,
                compliance_issues=compliance_issues,
                recommendations=recommendations,
                keyword_density=keyword_density,
                section_completeness=section_completeness,
                formatting_score=formatting_score,
                readability_score=readability_score,
                ats_friendly_score=ats_friendly_score,
                scan_date=datetime.now().isoformat(),
                status='completed'
            )
            
            return ats_result
            
        except Exception as e:
            print(f"Error scanning resume for ATS compliance: {e}")
            return self._get_default_result(tailored_resume_data)

    def _parse_resume_sections(self, content: str) -> Dict[str, str]:
        """Parse resume content into sections"""
        sections = {}
        lines = content.split('\n')
        current_section = 'header'
        current_content = []
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Check if this line is a section header
            section_name = self._identify_section_header(line)
            if section_name:
                # Save previous section
                if current_content:
                    sections[current_section] = '\n'.join(current_content)
                current_section = section_name
                current_content = [line]
            else:
                current_content.append(line)
        
        # Save last section
        if current_content:
            sections[current_section] = '\n'.join(current_content)
            
        return sections

    def _identify_section_header(self, line: str) -> Optional[str]:
        """Identify if a line is a section header"""
        line_lower = line.lower()
        
        section_keywords = {
            'contact': ['contact', 'phone', 'email', 'address'],
            'summary': ['summary', 'profile', 'objective', 'about'],
            'experience': ['experience', 'work history', 'employment', 'career'],
            'education': ['education', 'academic', 'qualifications'],
            'skills': ['skills', 'technical skills', 'core competencies', 'expertise'],
            'projects': ['projects', 'portfolio', 'key projects'],
            'certifications': ['certifications', 'certificates', 'licenses'],
            'achievements': ['achievements', 'awards', 'honors', 'recognition']
        }
        
        for section, keywords in section_keywords.items():
            for keyword in keywords:
                if keyword in line_lower and len(line) < 50:
                    return section
        return None

    def _analyze_keyword_density(self, content: str) -> Dict[str, float]:
        """Analyze keyword density for ATS optimization"""
        content_lower = content.lower()
        total_words = len(content.split())
        
        keyword_density = {}
        
        for category, keywords in self.ats_keywords.items():
            category_count = 0
            for keyword in keywords:
                category_count += content_lower.count(keyword.lower())
            
            density = (category_count / total_words * 100) if total_words > 0 else 0
            keyword_density[category] = round(density, 2)
        
        return keyword_density

    def _check_section_completeness(self, sections: Dict[str, str]) -> Dict[str, float]:
        """Check completeness of required sections"""
        completeness = {}
        
        for section in self.required_sections:
            if section in sections and sections[section].strip():
                # Calculate completeness based on content length and quality
                content = sections[section]
                word_count = len(content.split())
                
                # Minimum word counts for each section
                min_words = {
                    'contact': 10,
                    'summary': 20,
                    'experience': 50,
                    'education': 20,
                    'skills': 10
                }
                
                completeness[section] = min(100, (word_count / min_words.get(section, 10)) * 100)
            else:
                completeness[section] = 0
        
        return completeness

    def _analyze_formatting(self, content: str) -> float:
        """Analyze formatting for ATS compatibility"""
        score = 100
        
        # Check for ATS-unfriendly elements
        if re.search(r'[^\x00-\x7F]', content):  # Non-ASCII characters
            score -= 20
        
        if re.search(r'[^\w\s\.\,\-\+\@]', content):  # Special characters
            score -= 10
        
        if re.search(r'\t', content):  # Tabs
            score -= 15
        
        if re.search(r'  +', content):  # Multiple spaces
            score -= 10
        
        # Check for proper line breaks
        if not re.search(r'\n', content):
            score -= 30
        
        # Check for proper section headers
        if not re.search(r'^[A-Z][A-Z\s]+$', content, re.MULTILINE):
            score -= 20
        
        return max(0, score)

    def _analyze_readability(self, content: str) -> float:
        """Analyze readability for ATS systems"""
        score = 100
        
        # Check sentence length
        sentences = re.split(r'[.!?]+', content)
        avg_sentence_length = sum(len(s.split()) for s in sentences) / len(sentences) if sentences else 0
        
        if avg_sentence_length > 20:
            score -= 20
        elif avg_sentence_length > 15:
            score -= 10
        
        # Check for bullet points
        if not re.search(r'^[\-\*\+]\s', content, re.MULTILINE):
            score -= 15
        
        # Check for action verbs
        action_verb_count = sum(1 for verb in self.ats_keywords['action_verbs'] 
                              if verb in content.lower())
        if action_verb_count < 3:
            score -= 25
        elif action_verb_count < 5:
            score -= 15
        
        # Check for quantifiable achievements
        if not re.search(r'\d+%|\d+\+|\$\d+', content):
            score -= 20
        
        return max(0, score)

    def _check_ats_friendliness(self, content: str) -> float:
        """Check overall ATS friendliness"""
        score = 100
        
        # Check for required elements
        if not re.search(r'@', content):  # Email address
            score -= 20
        
        if not re.search(r'\d{3}[-.\s]?\d{3}[-.\s]?\d{4}', content):  # Phone number
            score -= 15
        
        # Check for professional language
        unprofessional_words = ['awesome', 'cool', 'amazing', 'fantastic', 'incredible']
        for word in unprofessional_words:
            if word in content.lower():
                score -= 10
        
        # Check for consistent formatting
        if re.search(r'[A-Z]{3,}', content):  # All caps
            score -= 10
        
        # Check for proper spacing
        if re.search(r'\n\s*\n\s*\n', content):  # Multiple empty lines
            score -= 5
        
        return max(0, score)

    def _identify_compliance_issues(self, sections: Dict, keyword_density: Dict, 
                                  section_completeness: Dict, formatting_score: float,
                                  readability_score: float, ats_friendly_score: float) -> List[Dict]:
        """Identify specific compliance issues"""
        issues = []
        
        # Section completeness issues
        for section, completeness in section_completeness.items():
            if completeness < 50:
                issues.append({
                    'type': 'section_incomplete',
                    'section': section,
                    'severity': 'high' if completeness < 25 else 'medium',
                    'message': f'{section.title()} section is incomplete or missing',
                    'score': completeness
                })
        
        # Keyword density issues
        for category, density in keyword_density.items():
            if density < 1.0:
                issues.append({
                    'type': 'low_keyword_density',
                    'category': category,
                    'severity': 'medium',
                    'message': f'Low {category} keyword density',
                    'score': density
                })
        
        # Formatting issues
        if formatting_score < 70:
            issues.append({
                'type': 'formatting_issues',
                'severity': 'high' if formatting_score < 50 else 'medium',
                'message': 'Resume has formatting issues that may affect ATS parsing',
                'score': formatting_score
            })
        
        # Readability issues
        if readability_score < 70:
            issues.append({
                'type': 'readability_issues',
                'severity': 'medium',
                'message': 'Resume readability could be improved for ATS systems',
                'score': readability_score
            })
        
        # ATS friendliness issues
        if ats_friendly_score < 80:
            issues.append({
                'type': 'ats_unfriendly',
                'severity': 'high' if ats_friendly_score < 60 else 'medium',
                'message': 'Resume may not be ATS-friendly',
                'score': ats_friendly_score
            })
        
        return issues

    def _generate_recommendations(self, compliance_issues: List[Dict]) -> List[str]:
        """Generate recommendations based on compliance issues"""
        recommendations = []
        
        for issue in compliance_issues:
            if issue['type'] == 'section_incomplete':
                recommendations.append(f"Complete the {issue['section']} section with relevant information")
            elif issue['type'] == 'low_keyword_density':
                recommendations.append(f"Increase {issue['category']} keywords throughout your resume")
            elif issue['type'] == 'formatting_issues':
                recommendations.append("Use simple, clean formatting without special characters or complex layouts")
            elif issue['type'] == 'readability_issues':
                recommendations.append("Use bullet points, action verbs, and quantifiable achievements")
            elif issue['type'] == 'ats_unfriendly':
                recommendations.append("Ensure your resume includes contact information and uses professional language")
        
        # General recommendations
        recommendations.extend([
            "Use standard section headers (Summary, Experience, Education, Skills)",
            "Include quantifiable achievements with numbers and percentages",
            "Use action verbs to start bullet points",
            "Keep formatting simple and consistent",
            "Avoid graphics, tables, and complex layouts"
        ])
        
        return list(set(recommendations))  # Remove duplicates

    def _calculate_overall_score(self, keyword_density: Dict, section_completeness: Dict,
                               formatting_score: float, readability_score: float,
                               ats_friendly_score: float) -> float:
        """Calculate overall ATS compliance score"""
        # Calculate weighted scores
        keyword_score = sum(keyword_density.values()) / len(keyword_density) if keyword_density else 0
        section_score = sum(section_completeness.values()) / len(section_completeness) if section_completeness else 0
        
        # Apply weights
        overall_score = (
            keyword_score * self.scoring_weights['keyword_density'] +
            section_score * self.scoring_weights['section_completeness'] +
            formatting_score * self.scoring_weights['formatting'] +
            readability_score * self.scoring_weights['readability'] +
            ats_friendly_score * self.scoring_weights['ats_friendly']
        )
        
        return round(overall_score, 1)

    def _get_default_result(self, tailored_resume_data: Dict) -> ATSComplianceResult:
        """Return default result in case of errors"""
        return ATSComplianceResult(
            id=str(uuid.uuid4()),
            user_id=tailored_resume_data.get('user_id', ''),
            tailored_resume_id=tailored_resume_data.get('id', ''),
            overall_score=0.0,
            compliance_issues=[],
            recommendations=[],
            keyword_density={},
            section_completeness={},
            formatting_score=0.0,
            readability_score=0.0,
            ats_friendly_score=0.0,
            scan_date=datetime.now().isoformat(),
            status='error'
        )
