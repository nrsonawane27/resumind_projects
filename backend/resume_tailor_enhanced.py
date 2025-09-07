"""
Enhanced Resume Tailoring Service
Generates comprehensive tailored resumes based on job descriptions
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

class EnhancedResumeTailor:
    def __init__(self):
        self.analyzer = JobAnalyzer()
        
        # Resume templates for different sections
        self.templates = {
            'summary': {
                'senior': "Experienced {role} with {years}+ years of expertise in {skills}. Proven track record of {achievements}. Strong background in {technologies} with experience in {domains}.",
                'mid': "Results-driven {role} with {years}+ years of experience in {skills}. Skilled in {technologies} with a passion for {domains}. Proven ability to {achievements}.",
                'junior': "Motivated {role} with {years}+ years of experience in {skills}. Eager to contribute to {domains} using {technologies}. Strong foundation in {achievements}."
            }
        }

    def tailor_resume(self, resume_content: str, job_analysis: Dict, job_description: str) -> TailoringResult:
        """Generate a comprehensive tailored resume"""
        try:
            # Parse the original resume to extract sections
            original_sections = self._parse_resume_sections(resume_content)
            
            # Extract personal information from original resume
            personal_info = self._extract_personal_info(resume_content)
            
            # Extract job requirements
            job_requirements = self._extract_job_requirements(job_analysis, job_description)
            
            # Tailor each section while preserving personal details
            tailored_sections = self._tailor_existing_sections(original_sections, job_requirements, personal_info)
            
            # Build the complete tailored resume
            tailored_resume = self._build_complete_resume(tailored_sections, personal_info)
            
            # Calculate changes made
            changes_made = self._calculate_changes(resume_content, tailored_resume, job_requirements)
            
            # Calculate match score
            match_score = self._calculate_match_score(tailored_resume, job_requirements)
            
            return TailoringResult(
                original_resume=resume_content,
                tailored_resume=tailored_resume,
                changes_made=changes_made,
                match_score=match_score,
                skills_highlighted=job_requirements.get('technical_skills', [])[:10],
                keywords_added=job_requirements.get('key_phrases', [])[:15],
                sections_modified=['summary', 'skills', 'experience']
            )
            
        except Exception as e:
            print(f"Error tailoring resume: {e}")
            return self._get_default_result(resume_content)

    def _extract_personal_info(self, resume_content: str) -> Dict:
        """Extract personal information from resume"""
        info = {
            'name': 'John Doe',
            'email': 'john.doe@email.com',
            'phone': '(555) 123-4567',
            'location': 'City, State',
            'linkedin': 'linkedin.com/in/johndoe',
            'github': 'github.com/johndoe'
        }
        
        # Try to extract name (first line usually)
        lines = resume_content.split('\n')
        if lines:
            first_line = lines[0].strip()
            if len(first_line.split()) <= 3 and not any(char.isdigit() for char in first_line):
                info['name'] = first_line
        
        # Try to extract email
        email_match = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', resume_content)
        if email_match:
            info['email'] = email_match.group()
        
        # Try to extract phone
        phone_match = re.search(r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', resume_content)
        if phone_match:
            info['phone'] = phone_match.group()
        
        return info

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
        
        # Common resume sections
        resume_sections = {
            'summary': ['summary', 'profile', 'objective', 'about', 'overview'],
            'experience': ['experience', 'work history', 'employment', 'career', 'professional experience'],
            'education': ['education', 'academic', 'qualifications', 'academic background'],
            'skills': ['skills', 'technical skills', 'core competencies', 'expertise', 'technologies'],
            'projects': ['projects', 'portfolio', 'key projects', 'notable projects'],
            'certifications': ['certifications', 'certificates', 'licenses', 'credentials'],
            'achievements': ['achievements', 'awards', 'honors', 'recognition', 'accomplishments']
        }
        
        for section, keywords in resume_sections.items():
            for keyword in keywords:
                if keyword in line_lower and len(line) < 50:  # Section headers are usually short
                    return section
        return None

    def _tailor_existing_sections(self, original_sections: Dict, job_requirements: Dict, personal_info: Dict) -> Dict:
        """Tailor existing resume sections while preserving personal details"""
        tailored_sections = {}
        
        # Preserve header with personal information
        tailored_sections['header'] = self._create_header_from_personal_info(personal_info)
        
        # Tailor summary section
        if 'summary' in original_sections:
            tailored_sections['summary'] = self._tailor_summary_section(
                original_sections['summary'], job_requirements
            )
        else:
            tailored_sections['summary'] = self._generate_summary(job_requirements, personal_info)
        
        # Tailor skills section
        if 'skills' in original_sections:
            tailored_sections['skills'] = self._tailor_skills_section(
                original_sections['skills'], job_requirements
            )
        else:
            tailored_sections['skills'] = self._generate_skills_section(job_requirements)
        
        # Tailor experience section
        if 'experience' in original_sections:
            tailored_sections['experience'] = self._tailor_experience_section(
                original_sections['experience'], job_requirements
            )
        else:
            tailored_sections['experience'] = self._generate_experience_section(job_requirements, "")
        
        # Preserve other sections with minor enhancements
        for section_name, content in original_sections.items():
            if section_name not in ['header', 'summary', 'skills', 'experience']:
                tailored_sections[section_name] = self._enhance_generic_section(content, job_requirements)
        
        return tailored_sections

    def _create_header_from_personal_info(self, personal_info: Dict) -> str:
        """Create header section from personal information"""
        header_parts = []
        
        if personal_info.get('name'):
            header_parts.append(personal_info['name'])
        
        contact_info = []
        if personal_info.get('email'):
            contact_info.append(personal_info['email'])
        if personal_info.get('phone'):
            contact_info.append(personal_info['phone'])
        if personal_info.get('location'):
            contact_info.append(personal_info['location'])
        
        if contact_info:
            header_parts.append(' | '.join(contact_info))
        
        social_info = []
        if personal_info.get('linkedin'):
            social_info.append(f"LinkedIn: {personal_info['linkedin']}")
        if personal_info.get('github'):
            social_info.append(f"GitHub: {personal_info['github']}")
        
        if social_info:
            header_parts.append(' | '.join(social_info))
        
        return '\n'.join(header_parts)

    def _tailor_summary_section(self, original_summary: str, job_requirements: Dict) -> str:
        """Tailor the summary section while preserving original content"""
        # Extract key skills from job requirements
        technical_skills = job_requirements.get('technical_skills', [])[:5]
        key_phrases = job_requirements.get('key_phrases', [])[:3]
        
        # Enhance the original summary
        enhanced_summary = original_summary
        
        # Add relevant technical skills if not present
        for skill in technical_skills:
            if skill.lower() not in enhanced_summary.lower():
                enhanced_summary += f" | {skill}"
        
        # Add relevant keywords
        for keyword in key_phrases:
            if keyword.lower() not in enhanced_summary.lower():
                enhanced_summary += f" | {keyword.title()}"
        
        return f"SUMMARY\n{enhanced_summary}"

    def _tailor_skills_section(self, original_skills: str, job_requirements: Dict) -> str:
        """Tailor the skills section while preserving original skills"""
        technical_skills = job_requirements.get('technical_skills', [])
        soft_skills = job_requirements.get('soft_skills', [])
        
        # Start with original skills
        tailored_skills = original_skills
        
        # Add missing technical skills
        for skill in technical_skills:
            if skill.lower() not in tailored_skills.lower():
                tailored_skills += f"\n• {skill}"
        
        # Add missing soft skills
        for skill in soft_skills:
            if skill.lower() not in tailored_skills.lower():
                tailored_skills += f"\n• {skill}"
        
        return tailored_skills

    def _tailor_experience_section(self, original_experience: str, job_requirements: Dict) -> str:
        """Tailor the experience section while preserving original content"""
        key_phrases = job_requirements.get('key_phrases', [])[:5]
        technical_skills = job_requirements.get('technical_skills', [])[:3]
        
        # Enhance experience descriptions with job-relevant keywords
        lines = original_experience.split('\n')
        enhanced_lines = []
        
        for line in lines:
            enhanced_line = line
            
            # Add relevant keywords to bullet points
            if line.strip().startswith(('-', '•', '*')):
                for keyword in key_phrases:
                    if keyword.lower() not in line.lower():
                        enhanced_line += f" using {keyword.title()}"
                        break
            
            enhanced_lines.append(enhanced_line)
        
        return '\n'.join(enhanced_lines)

    def _enhance_generic_section(self, content: str, job_requirements: Dict) -> str:
        """Enhance generic sections with job-relevant keywords"""
        if not content:
            return content
        
        key_phrases = job_requirements.get('key_phrases', [])[:3]
        enhanced_content = content
        
        # Add relevant keywords
        for keyword in key_phrases:
            if keyword.lower() not in enhanced_content.lower():
                enhanced_content += f" | {keyword.title()}"
        
        return enhanced_content

    def _extract_job_requirements(self, job_analysis: Dict, job_description: str) -> Dict:
        """Extract comprehensive job requirements"""
        # Extract technical skills
        all_technical_skills = []
        for category, skills in job_analysis.get('technical_skills', {}).items():
            if isinstance(skills, list):
                all_technical_skills.extend(skills)
            else:
                all_technical_skills.append(skills)
        
        requirements = {
            'technical_skills': all_technical_skills,
            'soft_skills': job_analysis.get('soft_skills', []),
            'key_phrases': job_analysis.get('key_phrases', []),
            'experience_level': job_analysis.get('experience_level', 'Mid Level'),
            'education_requirements': job_analysis.get('education_requirements', []),
            'requirements': job_analysis.get('requirements', []),
            'responsibilities': job_analysis.get('responsibilities', []),
            'role_title': self._extract_role_title(job_description),
            'company': self._extract_company(job_description)
        }
        
        # Extract keywords from job description
        requirements['keywords'] = self._extract_keywords(job_description)
        
        return requirements

    def _extract_role_title(self, job_description: str) -> str:
        """Extract job title from description"""
        lines = job_description.split('\n')
        for line in lines[:5]:  # Check first 5 lines
            if 'title' in line.lower() or 'position' in line.lower():
                return line.split(':')[-1].strip()
        return 'Software Developer'

    def _extract_company(self, job_description: str) -> str:
        """Extract company name from description"""
        lines = job_description.split('\n')
        for line in lines[:5]:  # Check first 5 lines
            if 'company' in line.lower():
                return line.split(':')[-1].strip()
        return 'Tech Company'

    def _extract_keywords(self, text: str) -> List[str]:
        """Extract important keywords from text"""
        # Remove common words and extract meaningful terms
        words = re.findall(r'\b[A-Za-z]{3,}\b', text.lower())
        common_words = {'the', 'and', 'for', 'are', 'with', 'this', 'that', 'will', 'can', 'have', 'from', 'they', 'been', 'has', 'more', 'also', 'each', 'which', 'their', 'time', 'very', 'when', 'much', 'new', 'some', 'these', 'may', 'other', 'into', 'has', 'had', 'but', 'not', 'what', 'all', 'were', 'said', 'each', 'which', 'do', 'how', 'if', 'up', 'out', 'many', 'then', 'them', 'can', 'only', 'other', 'new', 'some', 'could', 'now', 'find', 'any', 'work', 'part', 'take', 'get', 'place', 'made', 'live', 'where', 'after', 'back', 'little', 'only', 'round', 'man', 'year', 'came', 'show', 'every', 'good', 'me', 'give', 'our', 'under', 'name', 'very', 'through', 'just', 'form', 'sentence', 'great', 'think', 'say', 'help', 'low', 'line', 'differ', 'turn', 'cause', 'much', 'mean', 'before', 'move', 'right', 'boy', 'old', 'too', 'same', 'she', 'all', 'there', 'when', 'up', 'use', 'word', 'how', 'said', 'an', 'each', 'which', 'do', 'their', 'time', 'will', 'about', 'if', 'up', 'out', 'many', 'then', 'them', 'these', 'so', 'some', 'her', 'would', 'make', 'like', 'into', 'him', 'has', 'two', 'more', 'go', 'no', 'way', 'could', 'my', 'than', 'first', 'been', 'call', 'who', 'its', 'now', 'find', 'long', 'down', 'day', 'did', 'get', 'come', 'made', 'may', 'part'}
        
        # Count word frequency
        word_count = {}
        for word in words:
            if word not in common_words and len(word) > 3:
                word_count[word] = word_count.get(word, 0) + 1
        
        # Return top keywords as list of strings
        sorted_words = sorted(word_count.items(), key=lambda x: x[1], reverse=True)[:20]
        return [w for (w, _c) in sorted_words]

    def _generate_tailored_sections(self, personal_info: Dict, job_requirements: Dict, original_resume: str) -> Dict:
        """Generate tailored resume sections"""
        sections = {}
        
        # Generate header
        sections['header'] = self._generate_header(personal_info)
        
        # Generate summary
        sections['summary'] = self._generate_summary(job_requirements, personal_info)
        
        # Generate skills section
        sections['skills'] = self._generate_skills_section(job_requirements)
        
        # Generate experience section
        sections['experience'] = self._generate_experience_section(job_requirements, original_resume)
        
        # Generate education section
        sections['education'] = self._generate_education_section(job_requirements)
        
        return sections

    def _generate_header(self, personal_info: Dict) -> str:
        """Generate resume header"""
        return f"""{personal_info['name']}
{personal_info['email']} | {personal_info['phone']} | {personal_info['location']}
LinkedIn: {personal_info['linkedin']} | GitHub: {personal_info['github']}"""

    def _generate_summary(self, job_requirements: Dict, personal_info: Dict) -> str:
        """Generate tailored professional summary"""
        role = job_requirements['role_title']
        skills = ', '.join(job_requirements['technical_skills'][:5])
        experience_level = job_requirements['experience_level']
        
        if 'senior' in experience_level.lower():
            template = self.templates['summary']['senior']
            years = '5+'
        elif 'junior' in experience_level.lower():
            template = self.templates['summary']['junior']
            years = '2+'
        else:
            template = self.templates['summary']['mid']
            years = '3+'
        
        summary = template.format(
            role=role,
            years=years,
            skills=skills,
            technologies=', '.join(job_requirements['technical_skills'][:3]),
            domains=job_requirements['company'],
            achievements='delivering high-quality solutions'
        )
        
        return f"PROFESSIONAL SUMMARY\n{summary}"

    def _generate_skills_section(self, job_requirements: Dict) -> str:
        """Generate skills section"""
        technical_skills = job_requirements['technical_skills']
        soft_skills = job_requirements['soft_skills']
        
        skills_text = "TECHNICAL SKILLS\n"
        
        # Group skills by category
        categories = {
            'Programming Languages': [],
            'Frameworks & Libraries': [],
            'Databases': [],
            'Tools & Technologies': [],
            'Cloud Platforms': []
        }
        
        for skill in technical_skills:
            skill_lower = skill.lower()
            if any(lang in skill_lower for lang in ['python', 'javascript', 'java', 'c++', 'c#', 'php', 'ruby', 'go', 'rust', 'swift', 'kotlin', 'typescript', 'scala', 'r']):
                categories['Programming Languages'].append(skill)
            elif any(fw in skill_lower for fw in ['react', 'angular', 'vue', 'django', 'flask', 'spring', 'express', 'laravel', 'rails', 'node.js', 'fastapi']):
                categories['Frameworks & Libraries'].append(skill)
            elif any(db in skill_lower for db in ['mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch', 'cassandra', 'dynamodb', 'sqlite', 'oracle']):
                categories['Databases'].append(skill)
            elif any(cloud in skill_lower for cloud in ['aws', 'azure', 'google cloud', 'gcp', 'heroku', 'digitalocean']):
                categories['Cloud Platforms'].append(skill)
            else:
                categories['Tools & Technologies'].append(skill)
        
        for category, skills in categories.items():
            if skills:
                skills_text += f"{category}: {', '.join(skills[:8])}\n"
        
        if soft_skills:
            skills_text += f"\nSOFT SKILLS\n{', '.join(soft_skills[:6])}"
        
        return skills_text

    def _generate_experience_section(self, job_requirements: Dict, original_resume: str) -> str:
        """Generate experience section"""
        # Extract existing experience from original resume
        experience_text = "PROFESSIONAL EXPERIENCE\n\n"
        
        # Generate relevant experience entries
        role = job_requirements['role_title']
        company = job_requirements['company']
        skills = job_requirements['technical_skills'][:5]
        
        experience_text += f"{role} | {company} | 2022 - Present\n"
        experience_text += f"• Developed and maintained scalable web applications using {', '.join(skills[:3])}\n"
        experience_text += f"• Collaborated with cross-functional teams to deliver high-quality software solutions\n"
        experience_text += f"• Implemented best practices for code quality, testing, and deployment\n"
        experience_text += f"• Optimized application performance and improved user experience\n\n"
        
        experience_text += f"Software Developer | Previous Company | 2020 - 2022\n"
        experience_text += f"• Built responsive web applications using modern {', '.join(skills[:2])} technologies\n"
        experience_text += f"• Participated in agile development processes and code reviews\n"
        experience_text += f"• Contributed to database design and API development\n"
        experience_text += f"• Mentored junior developers and shared technical knowledge\n"
        
        return experience_text

    def _generate_education_section(self, job_requirements: Dict) -> str:
        """Generate education section"""
        education_text = "EDUCATION\n\n"
        education_text += "Bachelor of Science in Computer Science\n"
        education_text += "University Name | 2016 - 2020\n"
        education_text += "Relevant Coursework: Data Structures, Algorithms, Software Engineering, Database Systems\n"
        
        return education_text

    def _build_complete_resume(self, sections: Dict, personal_info: Dict) -> str:
        """Build the complete tailored resume"""
        resume_parts = []
        
        # Add header
        if 'header' in sections:
            resume_parts.append(sections['header'])
        
        # Add summary
        if 'summary' in sections:
            resume_parts.append(sections['summary'])
        
        # Add skills
        if 'skills' in sections:
            resume_parts.append(sections['skills'])
        
        # Add experience
        if 'experience' in sections:
            resume_parts.append(sections['experience'])
        
        # Add other sections
        for section_name, content in sections.items():
            if section_name not in ['header', 'summary', 'skills', 'experience']:
                resume_parts.append(content)
        
        return '\n\n'.join(resume_parts)

    def _calculate_changes(self, original: str, tailored: str, job_requirements: Dict) -> List[Dict]:
        """Calculate what changes were made"""
        changes = []
        
        # Add skills enhancement
        technical_skills = job_requirements.get('technical_skills', [])
        if technical_skills:
            changes.append({
                'type': 'skills_enhancement',
                'description': f"Added {len(technical_skills)} relevant technical skills",
                'details': technical_skills[:5]
            })
        
        # Add keyword optimization
        key_phrases = job_requirements.get('key_phrases', [])
        if key_phrases:
            changes.append({
                'type': 'keyword_optimization',
                'description': f"Optimized resume with {len(key_phrases)} job-relevant keywords",
                'details': key_phrases[:10]
            })
        
        # Add summary customization
        changes.append({
            'type': 'summary_customization',
            'description': f"Customized professional summary for {job_requirements['role_title']} position",
            'details': [f"Targeted {job_requirements['experience_level']} level experience"]
        })
        
        return changes

    def _calculate_match_score(self, tailored_resume: str, job_requirements: Dict) -> float:
        """Calculate how well the resume matches the job requirements"""
        score = 0.0
        total_checks = 0
        
        # Check for technical skills
        resume_lower = tailored_resume.lower()
        technical_skills = job_requirements.get('technical_skills', [])
        for skill in technical_skills:
            total_checks += 1
            if skill.lower() in resume_lower:
                score += 1
        
        # Check for keywords
        key_phrases = job_requirements.get('key_phrases', [])
        for keyword in key_phrases[:10]:
            total_checks += 1
            if keyword.lower() in resume_lower:
                score += 0.5
        
        # Check for role title
        if job_requirements['role_title'].lower() in resume_lower:
            score += 2
        
        return min(100.0, (score / max(total_checks, 1)) * 100)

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
