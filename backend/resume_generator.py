"""
Resume Generator Service
Generates new, tailored resume versions in multiple formats
"""
import re
import json
import io
import base64
from typing import Dict, List, Optional
from dataclasses import dataclass
from datetime import datetime
import uuid
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors

@dataclass
class GeneratedResume:
    id: str
    user_id: str
    original_resume_id: str
    job_description_id: str
    tailored_resume_id: str
    generated_content: str
    format_type: str
    file_name: str
    file_size: int
    generation_date: str
    status: str
    download_url: Optional[str] = None

class ResumeGenerator:
    def __init__(self):
        self.supported_formats = ['pdf', 'docx', 'txt', 'html']
        
        # Resume templates
        self.templates = {
            'professional': self._get_professional_template(),
            'modern': self._get_modern_template(),
            'creative': self._get_creative_template()
        }

    def generate_resume(self, tailored_resume_data: Dict, format_type: str = 'pdf', template: str = 'professional') -> GeneratedResume:
        """Generate a new resume version from tailored content"""
        try:
            # Parse tailored resume content
            tailored_content = tailored_resume_data.get('tailored_content', '')
            resume_sections = self._parse_resume_sections(tailored_content)
            
            # Apply template formatting
            formatted_content = self._apply_template(resume_sections, template)
            
            # Generate file content based on format
            generated_content = self._generate_format_content(formatted_content, format_type)
            
            # Create generated resume record
            generated_resume_id = str(uuid.uuid4())
            file_name = self._generate_file_name(tailored_resume_data, format_type)
            
            generated_resume = GeneratedResume(
                id=generated_resume_id,
                user_id=tailored_resume_data['user_id'],
                original_resume_id=tailored_resume_data['original_resume_id'],
                job_description_id=tailored_resume_data['job_description_id'],
                tailored_resume_id=tailored_resume_data['id'],
                generated_content=generated_content,
                format_type=format_type,
                file_name=file_name,
                file_size=len(generated_content.encode('utf-8')),
                generation_date=datetime.now().isoformat(),
                status='completed'
            )
            
            return generated_resume
            
        except Exception as e:
            print(f"Error generating resume: {e}")
            return self._get_default_generated_resume(tailored_resume_data)

    def _parse_resume_sections(self, content: str) -> Dict[str, str]:
        """Parse resume content into structured sections"""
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

    def _apply_template(self, sections: Dict[str, str], template: str) -> str:
        """Apply template formatting to resume sections"""
        if template not in self.templates:
            template = 'professional'
        
        template_func = self.templates[template]
        return template_func(sections)

    def _get_professional_template(self):
        """Professional resume template"""
        def template(sections):
            content = []
            
            # Header
            if 'header' in sections:
                content.append(self._format_header(sections['header']))
            
            # Summary
            if 'summary' in sections:
                content.append(self._format_section('PROFESSIONAL SUMMARY', sections['summary']))
            
            # Experience
            if 'experience' in sections:
                content.append(self._format_section('PROFESSIONAL EXPERIENCE', sections['experience']))
            
            # Education
            if 'education' in sections:
                content.append(self._format_section('EDUCATION', sections['education']))
            
            # Skills
            if 'skills' in sections:
                content.append(self._format_section('TECHNICAL SKILLS', sections['skills']))
            
            # Projects
            if 'projects' in sections:
                content.append(self._format_section('KEY PROJECTS', sections['projects']))
            
            # Certifications
            if 'certifications' in sections:
                content.append(self._format_section('CERTIFICATIONS', sections['certifications']))
            
            # Achievements
            if 'achievements' in sections:
                content.append(self._format_section('ACHIEVEMENTS', sections['achievements']))
            
            return '\n\n'.join(content)
        
        return template

    def _get_modern_template(self):
        """Modern resume template"""
        def template(sections):
            content = []
            
            # Header with modern styling
            if 'header' in sections:
                content.append(self._format_modern_header(sections['header']))
            
            # Summary
            if 'summary' in sections:
                content.append(self._format_modern_section('SUMMARY', sections['summary']))
            
            # Experience
            if 'experience' in sections:
                content.append(self._format_modern_section('EXPERIENCE', sections['experience']))
            
            # Skills and Education side by side
            skills_education = []
            if 'skills' in sections:
                skills_education.append(self._format_modern_section('SKILLS', sections['skills']))
            if 'education' in sections:
                skills_education.append(self._format_modern_section('EDUCATION', sections['education']))
            
            if skills_education:
                content.append('\n'.join(skills_education))
            
            return '\n\n'.join(content)
        
        return template

    def _get_creative_template(self):
        """Creative resume template"""
        def template(sections):
            content = []
            
            # Creative header
            if 'header' in sections:
                content.append(self._format_creative_header(sections['header']))
            
            # Summary with creative styling
            if 'summary' in sections:
                content.append(self._format_creative_section('ABOUT ME', sections['summary']))
            
            # Experience
            if 'experience' in sections:
                content.append(self._format_creative_section('WORK EXPERIENCE', sections['experience']))
            
            # Skills
            if 'skills' in sections:
                content.append(self._format_creative_section('SKILLS & EXPERTISE', sections['skills']))
            
            # Education
            if 'education' in sections:
                content.append(self._format_creative_section('EDUCATION', sections['education']))
            
            return '\n\n'.join(content)
        
        return template

    def _format_header(self, header: str) -> str:
        """Format header section"""
        lines = header.split('\n')
        if len(lines) >= 2:
            name = lines[0].strip()
            title = lines[1].strip()
            contact = '\n'.join(lines[2:]) if len(lines) > 2 else ''
            
            return f"{name.upper()}\n{title}\n{contact}"
        return header

    def _format_modern_header(self, header: str) -> str:
        """Format header with modern styling"""
        lines = header.split('\n')
        if len(lines) >= 2:
            name = lines[0].strip()
            title = lines[1].strip()
            contact = '\n'.join(lines[2:]) if len(lines) > 2 else ''
            
            return f"╔══════════════════════════════════════════════════════════════╗\n║ {name.upper():<60} ║\n║ {title:<60} ║\n╚══════════════════════════════════════════════════════════════╝\n\n{contact}"
        return header

    def _format_creative_header(self, header: str) -> str:
        """Format header with creative styling"""
        lines = header.split('\n')
        if len(lines) >= 2:
            name = lines[0].strip()
            title = lines[1].strip()
            contact = '\n'.join(lines[2:]) if len(lines) > 2 else ''
            
            return f"✦ {name.upper()} ✦\n{'=' * (len(name) + 4)}\n{title}\n{'-' * (len(title) + 2)}\n{contact}"
        return header

    def _format_section(self, title: str, content: str) -> str:
        """Format a standard section"""
        return f"{title}\n{'-' * len(title)}\n{content}"

    def _format_modern_section(self, title: str, content: str) -> str:
        """Format a modern section"""
        return f"▶ {title}\n{'─' * (len(title) + 2)}\n{content}"

    def _format_creative_section(self, title: str, content: str) -> str:
        """Format a creative section"""
        return f"◆ {title} ◆\n{'·' * (len(title) + 4)}\n{content}"

    def _generate_format_content(self, content: str, format_type: str) -> str:
        """Generate content in specific format"""
        if format_type == 'html':
            return self._generate_html(content)
        elif format_type == 'pdf':
            return self._generate_pdf_text(content)
        elif format_type == 'docx':
            return self._generate_docx_text(content)
        else:  # txt
            return content

    def _generate_html(self, content: str) -> str:
        """Generate HTML formatted resume"""
        try:
            html_template = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Resume - Generated by Resumind</title>
    <style>
        body {{ font-family: Arial, sans-serif; line-height: 1.6; margin: 40px; color: #333; }}
        .header {{ text-align: center; margin-bottom: 30px; border-bottom: 2px solid #007bff; padding-bottom: 20px; }}
        .name {{ font-size: 28px; font-weight: bold; color: #007bff; margin-bottom: 10px; }}
        .title {{ font-size: 18px; color: #666; margin-bottom: 15px; }}
        .contact {{ font-size: 14px; color: #888; }}
        .section {{ margin-bottom: 25px; }}
        .section-title {{ font-size: 18px; font-weight: bold; color: #007bff; margin-bottom: 10px; border-bottom: 1px solid #ddd; padding-bottom: 5px; }}
        .section-content {{ margin-left: 20px; }}
        ul {{ margin: 10px 0; padding-left: 20px; }}
        li {{ margin-bottom: 5px; }}
        .skills {{ display: flex; flex-wrap: wrap; gap: 10px; }}
        .skill-tag {{ background: #f0f8ff; padding: 5px 10px; border-radius: 15px; font-size: 12px; color: #007bff; }}
    </style>
</head>
<body>
    <div class="resume">
        {content}
    </div>
</body>
</html>
            """
            
            # Convert plain text to HTML - simple approach
            html_content = content.replace('\n', '<br>')
            html_content = html_content.replace('<br><br>', '</p><p>')
            html_content = f'<p>{html_content}</p>'
            
            return html_template.format(content=html_content)
            
        except Exception as e:
            print(f"Error in _generate_html: {e}")
            import traceback
            traceback.print_exc()
            # Return simple HTML as fallback
            return f"""
<!DOCTYPE html>
<html>
<head><title>Resume</title></head>
<body>
<h1>Resume</h1>
<pre>{content}</pre>
</body>
</html>
            """

    def _generate_pdf_text(self, content: str) -> str:
        """Generate actual PDF file as base64 string"""
        try:
            # Create a BytesIO buffer to hold the PDF
            buffer = io.BytesIO()
            
            # Create the PDF document
            doc = SimpleDocTemplate(buffer, pagesize=letter, 
                                  rightMargin=72, leftMargin=72, 
                                  topMargin=72, bottomMargin=18)
            
            # Get styles
            styles = getSampleStyleSheet()
            
            # Create custom styles
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                spaceAfter=30,
                alignment=1,  # Center alignment
                textColor=colors.HexColor('#007bff')
            )
            
            heading_style = ParagraphStyle(
                'CustomHeading',
                parent=styles['Heading2'],
                fontSize=14,
                spaceAfter=12,
                spaceBefore=20,
                textColor=colors.HexColor('#007bff')
            )
            
            normal_style = ParagraphStyle(
                'CustomNormal',
                parent=styles['Normal'],
                fontSize=11,
                spaceAfter=6
            )
            
            # Parse content into sections
            sections = self._parse_resume_sections(content)
            
            # Build the PDF content
            story = []
            
            # Add header
            if 'header' in sections:
                header_lines = sections['header'].split('\n')
                if header_lines:
                    story.append(Paragraph(header_lines[0], title_style))
                    if len(header_lines) > 1:
                        story.append(Paragraph(header_lines[1], normal_style))
                    if len(header_lines) > 2:
                        contact_info = '<br/>'.join(header_lines[2:])
                        story.append(Paragraph(contact_info, normal_style))
                story.append(Spacer(1, 20))
            
            # Add sections
            section_order = ['summary', 'experience', 'education', 'skills', 'projects', 'certifications', 'achievements']
            
            for section_name in section_order:
                if section_name in sections:
                    section_title = section_name.replace('_', ' ').title()
                    story.append(Paragraph(section_title.upper(), heading_style))
                    
                    # Format section content
                    section_content = sections[section_name]
                    # Convert line breaks to HTML breaks for proper formatting
                    formatted_content = section_content.replace('\n', '<br/>')
                    story.append(Paragraph(formatted_content, normal_style))
                    story.append(Spacer(1, 12))
            
            # Add footer
            story.append(Spacer(1, 30))
            footer_text = f"Generated by Resumind AI on {datetime.now().strftime('%B %d, %Y')}"
            story.append(Paragraph(footer_text, ParagraphStyle('Footer', parent=styles['Normal'], fontSize=8, alignment=1)))
            
            # Build PDF
            doc.build(story)
            
            # Get the PDF data
            pdf_data = buffer.getvalue()
            buffer.close()
            
            # Convert to base64 for storage
            pdf_base64 = base64.b64encode(pdf_data).decode('utf-8')
            
            return pdf_base64
            
        except Exception as e:
            print(f"Error generating PDF: {e}")
            import traceback
            traceback.print_exc()
            # Fallback to text format
            return f"Error generating PDF: {str(e)}\n\n{content}"

    def _generate_docx_text(self, content: str) -> str:
        """Generate DOCX-ready text format"""
        # Add DOCX-specific formatting
        docx_content = f"""
RESUME GENERATED BY RESUMIND
Document Properties:
- Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}
- Format: Microsoft Word Document
- Template: Professional

{content}

---
Document Footer:
This resume was automatically generated and tailored by Resumind AI.
The content has been optimized to match the target job requirements.
        """
        return docx_content

    def _generate_file_name(self, tailored_resume_data: Dict, format_type: str) -> str:
        """Generate appropriate file name"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        return f"tailored_resume_{timestamp}.{format_type}"

    def _get_default_generated_resume(self, tailored_resume_data: Dict) -> GeneratedResume:
        """Return default generated resume in case of errors"""
        return GeneratedResume(
            id=str(uuid.uuid4()),
            user_id=tailored_resume_data.get('user_id', ''),
            original_resume_id=tailored_resume_data.get('original_resume_id', ''),
            job_description_id=tailored_resume_data.get('job_description_id', ''),
            tailored_resume_id=tailored_resume_data.get('id', ''),
            generated_content=tailored_resume_data.get('tailored_content', ''),
            format_type='txt',
            file_name='error_resume.txt',
            file_size=0,
            generation_date=datetime.now().isoformat(),
            status='error'
        )
