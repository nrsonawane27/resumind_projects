"""
Resume Parser Service
Extracts text content from uploaded resume files (PDF, DOCX, TXT)
"""
import io
import re
from typing import Dict, Optional, Tuple
import PyPDF2
from docx import Document


class ResumeParser:
    def __init__(self):
        # Common resume sections for better parsing
        self.resume_sections = {
            'summary': ['summary', 'profile', 'objective', 'about', 'overview'],
            'experience': ['experience', 'work history', 'employment', 'career', 'professional experience'],
            'education': ['education', 'academic', 'qualifications', 'academic background'],
            'skills': ['skills', 'technical skills', 'core competencies', 'expertise', 'technologies'],
            'projects': ['projects', 'portfolio', 'key projects', 'notable projects'],
            'certifications': ['certifications', 'certificates', 'licenses', 'credentials'],
            'achievements': ['achievements', 'awards', 'honors', 'recognition', 'accomplishments']
        }

    def parse_resume(self, file_content: bytes, file_type: str, filename: str) -> Dict:
        """
        Parse resume file and extract structured content
        
        Args:
            file_content: Raw file content as bytes
            file_type: MIME type of the file
            filename: Original filename
            
        Returns:
            Dictionary containing parsed resume data
        """
        try:
            # Extract text content based on file type
            if file_type == "application/pdf":
                text_content = self._extract_pdf_text(file_content)
            elif file_type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
                text_content = self._extract_docx_text(file_content)
            elif file_type == "text/plain":
                text_content = self._extract_txt_text(file_content)
            else:
                raise ValueError(f"Unsupported file type: {file_type}")
            
            # Parse the extracted text
            parsed_data = self._parse_text_content(text_content)
            
            # Add metadata
            parsed_data['filename'] = filename
            parsed_data['file_type'] = file_type
            parsed_data['raw_content'] = text_content
            
            return parsed_data
            
        except Exception as e:
            print(f"Error parsing resume: {e}")
            return self._get_default_parsed_data(filename, file_type)

    def _extract_pdf_text(self, file_content: bytes) -> str:
        """Extract text from PDF file"""
        try:
            pdf_file = io.BytesIO(file_content)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            
            text_content = ""
            for page in pdf_reader.pages:
                text_content += page.extract_text() + "\n"
            
            return text_content.strip()
        except Exception as e:
            print(f"Error extracting PDF text: {e}")
            return ""

    def _extract_docx_text(self, file_content: bytes) -> str:
        """Extract text from DOCX file"""
        try:
            doc_file = io.BytesIO(file_content)
            doc = Document(doc_file)
            
            text_content = ""
            for paragraph in doc.paragraphs:
                text_content += paragraph.text + "\n"
            
            return text_content.strip()
        except Exception as e:
            print(f"Error extracting DOCX text: {e}")
            return ""

    def _extract_txt_text(self, file_content: bytes) -> str:
        """Extract text from TXT file"""
        try:
            # Try different encodings
            encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
            
            for encoding in encodings:
                try:
                    return file_content.decode(encoding).strip()
                except UnicodeDecodeError:
                    continue
            
            # If all encodings fail, use utf-8 with error handling
            return file_content.decode('utf-8', errors='ignore').strip()
        except Exception as e:
            print(f"Error extracting TXT text: {e}")
            return ""

    def _parse_text_content(self, text_content: str) -> Dict:
        """Parse extracted text into structured resume data"""
        if not text_content:
            return self._get_default_parsed_data("", "")
        
        # Extract personal information
        personal_info = self._extract_personal_info(text_content)
        
        # Parse resume sections
        sections = self._parse_resume_sections(text_content)
        
        # Extract skills
        skills = self._extract_skills(text_content, sections)
        
        # Extract experience
        experience = self._extract_experience(text_content, sections)
        
        # Extract education
        education = self._extract_education(text_content, sections)
        
        return {
            'personal_info': personal_info,
            'sections': sections,
            'skills': skills,
            'experience': experience,
            'education': education,
            'summary': sections.get('summary', ''),
            'projects': sections.get('projects', ''),
            'certifications': sections.get('certifications', ''),
            'achievements': sections.get('achievements', '')
        }

    def _extract_personal_info(self, text_content: str) -> Dict:
        """Extract personal information from resume text"""
        info = {
            'name': '',
            'email': '',
            'phone': '',
            'location': '',
            'linkedin': '',
            'github': '',
            'website': ''
        }
        
        lines = text_content.split('\n')
        
        # Extract name (usually first line or first few lines)
        for i, line in enumerate(lines[:5]):  # Check first 5 lines
            line = line.strip()
            if line and len(line.split()) <= 3 and not any(char.isdigit() for char in line):
                # Check if it looks like a name (no special characters, reasonable length)
                if re.match(r'^[A-Za-z\s\.\-\']+$', line) and len(line) > 2:
                    info['name'] = line
                    break
        
        # Extract email
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        email_match = re.search(email_pattern, text_content)
        if email_match:
            info['email'] = email_match.group()
        
        # Extract phone
        phone_patterns = [
            r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',  # US format
            r'\+\d{1,3}[-.\s]?\d{1,4}[-.\s]?\d{1,4}[-.\s]?\d{1,9}',  # International
            r'\d{3}[-.\s]?\d{3}[-.\s]?\d{4}'  # Simple format
        ]
        
        for pattern in phone_patterns:
            phone_match = re.search(pattern, text_content)
            if phone_match:
                info['phone'] = phone_match.group()
                break
        
        # Extract LinkedIn
        linkedin_pattern = r'(?:https?://)?(?:www\.)?linkedin\.com/in/[\w\-]+/?'
        linkedin_match = re.search(linkedin_pattern, text_content, re.IGNORECASE)
        if linkedin_match:
            info['linkedin'] = linkedin_match.group()
        
        # Extract GitHub
        github_pattern = r'(?:https?://)?(?:www\.)?github\.com/[\w\-]+/?'
        github_match = re.search(github_pattern, text_content, re.IGNORECASE)
        if github_match:
            info['github'] = github_match.group()
        
        # Extract website
        website_pattern = r'(?:https?://)?(?:www\.)?[a-zA-Z0-9\-]+\.[a-zA-Z]{2,}(?:/[^\s]*)?'
        website_matches = re.findall(website_pattern, text_content)
        for match in website_matches:
            if 'linkedin.com' not in match.lower() and 'github.com' not in match.lower():
                info['website'] = match
                break
        
        # Extract location (look for city, state patterns)
        location_patterns = [
            r'[A-Za-z\s]+,\s*[A-Z]{2}',  # City, State
            r'[A-Za-z\s]+,\s*[A-Za-z\s]+,\s*[A-Z]{2}',  # City, State, Country
        ]
        
        for pattern in location_patterns:
            location_match = re.search(pattern, text_content)
            if location_match:
                info['location'] = location_match.group()
                break
        
        return info

    def _parse_resume_sections(self, text_content: str) -> Dict[str, str]:
        """Parse resume into different sections"""
        sections = {}
        lines = text_content.split('\n')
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

    def _extract_skills(self, text_content: str, sections: Dict[str, str]) -> Dict[str, list]:
        """Extract skills from resume"""
        skills = {
            'technical': [],
            'soft': [],
            'languages': [],
            'tools': []
        }
        
        # Get skills section content
        skills_content = sections.get('skills', '')
        if not skills_content:
            # Look for skills in other sections
            skills_content = text_content
        
        # Common technical skills patterns
        technical_patterns = [
            r'\b(?:Python|Java|JavaScript|C\+\+|C#|PHP|Ruby|Go|Rust|Swift|Kotlin)\b',
            r'\b(?:React|Angular|Vue|Node\.?js|Express|Django|Flask|Spring|Laravel)\b',
            r'\b(?:HTML|CSS|SASS|LESS|Bootstrap|jQuery)\b',
            r'\b(?:SQL|MySQL|PostgreSQL|MongoDB|Redis|Elasticsearch)\b',
            r'\b(?:AWS|Azure|GCP|Docker|Kubernetes|Jenkins|Git)\b',
            r'\b(?:Machine Learning|AI|Data Science|TensorFlow|PyTorch)\b'
        ]
        
        for pattern in technical_patterns:
            matches = re.findall(pattern, skills_content, re.IGNORECASE)
            skills['technical'].extend(matches)
        
        # Common soft skills
        soft_skills = [
            'leadership', 'communication', 'teamwork', 'problem solving',
            'project management', 'time management', 'adaptability',
            'creativity', 'analytical thinking', 'attention to detail'
        ]
        
        for skill in soft_skills:
            if skill.lower() in skills_content.lower():
                skills['soft'].append(skill.title())
        
        # Remove duplicates and clean up
        for category in skills:
            skills[category] = list(set(skills[category]))
        
        return skills

    def _extract_experience(self, text_content: str, sections: Dict[str, str]) -> list:
        """Extract work experience from resume"""
        experience = []
        experience_content = sections.get('experience', '')
        
        if not experience_content:
            return experience
        
        # Simple extraction - look for job titles and companies
        lines = experience_content.split('\n')
        current_job = {}
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Look for job title patterns
            if re.search(r'\b(?:Senior|Junior|Lead|Principal|Manager|Director|Engineer|Developer|Analyst|Consultant)\b', line, re.IGNORECASE):
                if current_job:
                    experience.append(current_job)
                current_job = {'title': line, 'company': '', 'duration': '', 'description': []}
            elif current_job and line.startswith(('-', '•', '*')):
                current_job['description'].append(line)
            elif current_job and not current_job.get('company'):
                current_job['company'] = line
        
        if current_job:
            experience.append(current_job)
        
        return experience

    def _extract_education(self, text_content: str, sections: Dict[str, str]) -> list:
        """Extract education information from resume"""
        education = []
        education_content = sections.get('education', '')
        
        if not education_content:
            return education
        
        lines = education_content.split('\n')
        current_edu = {}
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Look for degree patterns
            if re.search(r'\b(?:Bachelor|Master|PhD|Doctorate|Associate|Certificate|Diploma)\b', line, re.IGNORECASE):
                if current_edu:
                    education.append(current_edu)
                current_edu = {'degree': line, 'institution': '', 'year': ''}
            elif current_edu and not current_edu.get('institution'):
                current_edu['institution'] = line
        
        if current_edu:
            education.append(current_edu)
        
        return education

    def _get_default_parsed_data(self, filename: str, file_type: str) -> Dict:
        """Return default parsed data in case of errors"""
        return {
            'personal_info': {
                'name': '',
                'email': '',
                'phone': '',
                'location': '',
                'linkedin': '',
                'github': '',
                'website': ''
            },
            'sections': {},
            'skills': {'technical': [], 'soft': [], 'languages': [], 'tools': []},
            'experience': [],
            'education': [],
            'summary': '',
            'projects': '',
            'certifications': '',
            'achievements': '',
            'filename': filename,
            'file_type': file_type,
            'raw_content': ''
        }

    def format_resume_content(self, parsed_data: Dict) -> str:
        """Format parsed resume data into a structured text format"""
        content_parts = []
        
        # Personal information
        personal_info = parsed_data.get('personal_info', {})
        if personal_info.get('name'):
            content_parts.append(personal_info['name'])
        
        if personal_info.get('email'):
            content_parts.append(f"Email: {personal_info['email']}")
        
        if personal_info.get('phone'):
            content_parts.append(f"Phone: {personal_info['phone']}")
        
        if personal_info.get('location'):
            content_parts.append(f"Location: {personal_info['location']}")
        
        if personal_info.get('linkedin'):
            content_parts.append(f"LinkedIn: {personal_info['linkedin']}")
        
        if personal_info.get('github'):
            content_parts.append(f"GitHub: {personal_info['github']}")
        
        content_parts.append("")  # Empty line
        
        # Summary
        if parsed_data.get('summary'):
            content_parts.append("SUMMARY")
            content_parts.append(parsed_data['summary'])
            content_parts.append("")
        
        # Experience
        experience = parsed_data.get('experience', [])
        if experience:
            content_parts.append("EXPERIENCE")
            for exp in experience:
                if exp.get('title'):
                    content_parts.append(exp['title'])
                if exp.get('company'):
                    content_parts.append(f"Company: {exp['company']}")
                if exp.get('duration'):
                    content_parts.append(f"Duration: {exp['duration']}")
                if exp.get('description'):
                    for desc in exp['description']:
                        content_parts.append(desc)
                content_parts.append("")
        
        # Education
        education = parsed_data.get('education', [])
        if education:
            content_parts.append("EDUCATION")
            for edu in education:
                if edu.get('degree'):
                    content_parts.append(edu['degree'])
                if edu.get('institution'):
                    content_parts.append(f"Institution: {edu['institution']}")
                if edu.get('year'):
                    content_parts.append(f"Year: {edu['year']}")
                content_parts.append("")
        
        # Skills
        skills = parsed_data.get('skills', {})
        if any(skills.values()):
            content_parts.append("SKILLS")
            for category, skill_list in skills.items():
                if skill_list:
                    content_parts.append(f"{category.title()}: {', '.join(skill_list)}")
            content_parts.append("")
        
        # Projects
        if parsed_data.get('projects'):
            content_parts.append("PROJECTS")
            content_parts.append(parsed_data['projects'])
            content_parts.append("")
        
        # Certifications
        if parsed_data.get('certifications'):
            content_parts.append("CERTIFICATIONS")
            content_parts.append(parsed_data['certifications'])
            content_parts.append("")
        
        # Achievements
        if parsed_data.get('achievements'):
            content_parts.append("ACHIEVEMENTS")
            content_parts.append(parsed_data['achievements'])
        
        return '\n'.join(content_parts)



