"""
Resume Tailoring Service
Automatically tailors resumes to match job description requirements
"""
import re
import json
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from job_analyzer import JobAnalyzer

@dataclass
class TailoringResult:
    original_resume: str
    tailored_resume: str
    changes_made: List[Dict]
    match_score: float
    skills_highlighted: List[str]
    keywords_added: List[str]
    sections_modified: List[str]

class ResumeTailor:
    def __init__(self):
        self.analyzer = JobAnalyzer()
        
        # Common resume sections
        self.resume_sections = {
            'summary': ['summary', 'profile', 'objective', 'about'],
            'experience': ['experience', 'work history', 'employment', 'career'],
            'education': ['education', 'academic', 'qualifications'],
            'skills': ['skills', 'technical skills', 'core competencies', 'expertise'],
            'projects': ['projects', 'portfolio', 'key projects'],
            'certifications': ['certifications', 'certificates', 'licenses'],
            'achievements': ['achievements', 'awards', 'honors', 'recognition']
        }
        
        # Action verbs for different contexts
        self.action_verbs = {
            'technical': ['developed', 'implemented', 'designed', 'architected', 'built', 'created', 'optimized', 'debugged', 'integrated', 'deployed'],
            'leadership': ['led', 'managed', 'directed', 'supervised', 'mentored', 'guided', 'coordinated', 'facilitated', 'orchestrated', 'spearheaded'],
            'analytical': ['analyzed', 'evaluated', 'assessed', 'researched', 'investigated', 'studied', 'examined', 'reviewed', 'audited', 'validated'],
            'communication': ['presented', 'communicated', 'collaborated', 'documented', 'reported', 'explained', 'trained', 'instructed', 'consulted', 'advised']
        }

    def tailor_resume(self, resume_content: str, job_analysis: Dict, job_description: str) -> TailoringResult:
        """Main function to tailor resume based on job analysis"""
        try:
            # Parse resume into sections
            resume_sections = self._parse_resume_sections(resume_content)
            
            # Extract key requirements from job analysis
            job_requirements = self._extract_job_requirements(job_analysis, job_description)
            
            # Tailor each section
            tailored_sections = {}
            changes_made = []
            skills_highlighted = []
            keywords_added = []
            sections_modified = []
            
            for section_name, section_content in resume_sections.items():
                tailored_section, section_changes = self._tailor_section(
                    section_name, section_content, job_requirements
                )
                tailored_sections[section_name] = tailored_section
                
                if section_changes and any(section_changes.values()):
                    # Add the changes as a dictionary entry
                    changes_made.append({
                        'section': section_name,
                        'changes': section_changes
                    })
                    sections_modified.append(section_name)
                    skills_highlighted.extend(section_changes.get('skills_added', []))
                    keywords_added.extend(section_changes.get('keywords_added', []))
            
            # Reconstruct tailored resume
            tailored_resume = self._reconstruct_resume(tailored_sections, resume_sections)
            
            # Calculate match score
            match_score = self._calculate_match_score(tailored_resume, job_requirements)
            
            return TailoringResult(
                original_resume=resume_content,
                tailored_resume=tailored_resume,
                changes_made=changes_made,
                match_score=match_score,
                skills_highlighted=skills_highlighted,
                keywords_added=keywords_added,
                sections_modified=sections_modified
            )
            
        except Exception as e:
            print(f"Error tailoring resume: {e}")
            return self._get_default_result(resume_content)

    def _parse_resume_sections(self, resume_content: str) -> Dict[str, str]:
        """Parse resume into different sections"""
        sections = {}
        lines = resume_content.split('\n')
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
        
        for section, keywords in self.resume_sections.items():
            for keyword in keywords:
                if keyword in line_lower and len(line) < 50:  # Section headers are usually short
                    return section
        return None

    def _extract_job_requirements(self, job_analysis: Dict, job_description: str) -> Dict:
        """Extract key requirements for tailoring"""
        requirements = {
            'technical_skills': [],
            'soft_skills': [],
            'keywords': [],
            'experience_level': job_analysis.get('experience_level', ''),
            'education_requirements': job_analysis.get('education_requirements', []),
            'key_phrases': job_analysis.get('key_phrases', []),
            'requirements': job_analysis.get('requirements', []),
            'responsibilities': job_analysis.get('responsibilities', [])
        }
        
        # Extract technical skills
        for category, skills in job_analysis.get('technical_skills', {}).items():
            requirements['technical_skills'].extend(skills)
        
        # Extract soft skills
        requirements['soft_skills'] = job_analysis.get('soft_skills', [])
        
        # Extract keywords from key phrases and requirements
        all_text = ' '.join(requirements['key_phrases'] + requirements['requirements'])
        requirements['keywords'] = self._extract_keywords(all_text)
        
        return requirements

    def _extract_keywords(self, text: str) -> List[str]:
        """Extract important keywords from text"""
        # Simple keyword extraction (can be enhanced with NLP)
        words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
        word_freq = {}
        for word in words:
            if word not in self.analyzer.stop_words:
                word_freq[word] = word_freq.get(word, 0) + 1
        
        # Return top keywords
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        return [word for word, freq in sorted_words[:20]]

    def _tailor_section(self, section_name: str, section_content: str, job_requirements: Dict) -> Tuple[str, Dict]:
        """Tailor a specific resume section"""
        changes = {
            'skills_added': [],
            'keywords_added': [],
            'content_enhanced': False
        }
        
        if section_name == 'summary':
            return self._tailor_summary(section_content, job_requirements, changes)
        elif section_name == 'skills':
            return self._tailor_skills(section_content, job_requirements, changes)
        elif section_name == 'experience':
            return self._tailor_experience(section_content, job_requirements, changes)
        elif section_name == 'education':
            return self._tailor_education(section_content, job_requirements, changes)
        else:
            return self._tailor_generic_section(section_content, job_requirements, changes)

    def _tailor_summary(self, summary: str, job_requirements: Dict, changes: Dict) -> Tuple[str, Dict]:
        """Tailor the summary/profile section"""
        if not summary:
            return summary, changes
        
        tailored_summary = summary
        
        # Add relevant technical skills if not present
        for skill in job_requirements['technical_skills'][:5]:  # Top 5 skills
            if skill.lower() not in summary.lower():
                tailored_summary += f" | {skill}"
                changes['skills_added'].append(skill)
        
        # Add relevant keywords
        for keyword in job_requirements['keywords'][:3]:  # Top 3 keywords
            if keyword not in summary.lower():
                tailored_summary += f" | {keyword.title()}"
                changes['keywords_added'].append(keyword)
        
        changes['content_enhanced'] = True
        return tailored_summary, changes

    def _tailor_skills(self, skills: str, job_requirements: Dict, changes: Dict) -> Tuple[str, Dict]:
        """Tailor the skills section"""
        if not skills:
            return skills, changes
        
        tailored_skills = skills
        
        # Add missing technical skills
        for skill in job_requirements['technical_skills']:
            if skill.lower() not in skills.lower():
                tailored_skills += f"\n• {skill}"
                changes['skills_added'].append(skill)
        
        # Add missing soft skills
        for skill in job_requirements['soft_skills']:
            if skill.lower() not in skills.lower():
                tailored_skills += f"\n• {skill}"
                changes['skills_added'].append(skill)
        
        changes['content_enhanced'] = True
        return tailored_skills, changes

    def _tailor_experience(self, experience: str, job_requirements: Dict, changes: Dict) -> Tuple[str, Dict]:
        """Tailor the experience section"""
        if not experience:
            return experience, changes
        
        tailored_experience = experience
        
        # Add relevant keywords to job descriptions
        for keyword in job_requirements['keywords'][:5]:
            if keyword not in experience.lower():
                # Find a good place to add the keyword
                tailored_experience = self._add_keyword_to_experience(tailored_experience, keyword)
                changes['keywords_added'].append(keyword)
        
        changes['content_enhanced'] = True
        return tailored_experience, changes

    def _add_keyword_to_experience(self, experience: str, keyword: str) -> str:
        """Add a keyword to experience section in a natural way"""
        # Find bullet points and add keyword context
        lines = experience.split('\n')
        for i, line in enumerate(lines):
            if line.strip().startswith('•') or line.strip().startswith('-'):
                # Add keyword context to this bullet point
                if keyword not in line.lower():
                    lines[i] = line + f" using {keyword.title()}"
                    break
        
        return '\n'.join(lines)

    def _tailor_education(self, education: str, job_requirements: Dict, changes: Dict) -> Tuple[str, Dict]:
        """Tailor the education section"""
        if not education:
            return education, changes
        
        tailored_education = education
        
        # Add relevant coursework or certifications if mentioned in requirements
        for req in job_requirements['education_requirements']:
            if any(keyword in req.lower() for keyword in ['course', 'certification', 'degree']):
                if req not in education.lower():
                    tailored_education += f"\n• {req}"
                    changes['keywords_added'].append(req)
        
        changes['content_enhanced'] = True
        return tailored_education, changes

    def _tailor_generic_section(self, content: str, job_requirements: Dict, changes: Dict) -> Tuple[str, Dict]:
        """Tailor generic sections"""
        if not content:
            return content, changes
        
        tailored_content = content
        
        # Add relevant keywords
        for keyword in job_requirements['keywords'][:3]:
            if keyword not in content.lower():
                tailored_content += f" | {keyword.title()}"
                changes['keywords_added'].append(keyword)
        
        changes['content_enhanced'] = True
        return tailored_content, changes

    def _reconstruct_resume(self, tailored_sections: Dict, original_sections: Dict) -> str:
        """Reconstruct the tailored resume"""
        # Maintain original order
        resume_parts = []
        
        for section_name, content in original_sections.items():
            if section_name in tailored_sections:
                resume_parts.append(tailored_sections[section_name])
            else:
                resume_parts.append(content)
        
        return '\n\n'.join(resume_parts)

    def _calculate_match_score(self, tailored_resume: str, job_requirements: Dict) -> float:
        """Calculate how well the tailored resume matches job requirements"""
        resume_lower = tailored_resume.lower()
        
        # Count matches for different requirement types
        technical_matches = sum(1 for skill in job_requirements['technical_skills'] 
                              if skill.lower() in resume_lower)
        soft_matches = sum(1 for skill in job_requirements['soft_skills'] 
                          if skill.lower() in resume_lower)
        keyword_matches = sum(1 for keyword in job_requirements['keywords'] 
                             if keyword in resume_lower)
        
        # Calculate scores
        total_technical = len(job_requirements['technical_skills'])
        total_soft = len(job_requirements['soft_skills'])
        total_keywords = len(job_requirements['keywords'])
        
        technical_score = (technical_matches / total_technical * 100) if total_technical > 0 else 0
        soft_score = (soft_matches / total_soft * 100) if total_soft > 0 else 0
        keyword_score = (keyword_matches / total_keywords * 100) if total_keywords > 0 else 0
        
        # Weighted average
        match_score = (technical_score * 0.5 + soft_score * 0.3 + keyword_score * 0.2)
        
        return round(match_score, 1)

    def _get_default_result(self, resume_content: str) -> TailoringResult:
        """Return default result in case of errors"""
        return TailoringResult(
            original_resume=resume_content,
            tailored_resume=resume_content,
            changes_made=[],
            match_score=0.0,
            skills_highlighted=[],
            keywords_added=[],
            sections_modified=[]
        )
