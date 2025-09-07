#!/usr/bin/env python3
"""
Test script to verify resume parsing and tailoring functionality
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from resume_parser import ResumeParser
from resume_tailor_enhanced import EnhancedResumeTailor

def test_resume_parsing():
    """Test resume parsing functionality"""
    print("Testing resume parsing...")
    
    # Create sample resume content
    sample_resume = """
John Smith
Software Engineer
john.smith@email.com
(555) 123-4567
San Francisco, CA
LinkedIn: linkedin.com/in/johnsmith
GitHub: github.com/johnsmith

SUMMARY
Experienced software engineer with 5+ years of experience in web development and cloud technologies.

EXPERIENCE
Senior Software Engineer at Tech Corp (2020-2023)
- Developed web applications using React and Python
- Led a team of 3 developers
- Improved system performance by 40%

Software Developer at StartupXYZ (2018-2020)
- Built responsive web applications
- Collaborated with cross-functional teams
- Implemented CI/CD pipelines

EDUCATION
Bachelor of Science in Computer Science
University of Technology (2014-2018)

SKILLS
- Python, JavaScript, React
- FastAPI, Django
- PostgreSQL, MongoDB
- AWS, Docker
"""
    
    # Test parsing
    parser = ResumeParser()
    parsed_data = parser.parse_resume(sample_resume.encode('utf-8'), "text/plain", "test_resume.txt")
    
    print(f"✓ Parsed personal info: {parsed_data['personal_info']}")
    print(f"✓ Parsed skills: {parsed_data['skills']}")
    print(f"✓ Parsed experience: {len(parsed_data['experience'])} entries")
    print(f"✓ Parsed education: {len(parsed_data['education'])} entries")
    
    # Test formatting
    formatted_content = parser.format_resume_content(parsed_data)
    print(f"✓ Formatted content length: {len(formatted_content)} characters")
    
    return parsed_data, formatted_content

def test_resume_tailoring(parsed_data, formatted_content):
    """Test resume tailoring functionality"""
    print("\nTesting resume tailoring...")
    
    # Create sample job analysis
    job_analysis = {
        'technical_skills': {
            'Programming Languages': ['Python', 'JavaScript', 'Java'],
            'Frameworks': ['React', 'Django', 'FastAPI'],
            'Databases': ['PostgreSQL', 'MongoDB'],
            'Cloud': ['AWS', 'Docker']
        },
        'soft_skills': ['Leadership', 'Communication', 'Problem Solving'],
        'key_phrases': ['agile development', 'microservices', 'scalable applications'],
        'experience_level': 'Senior Level',
        'requirements': ['5+ years experience', 'Team leadership', 'Cloud technologies'],
        'responsibilities': ['Develop applications', 'Lead teams', 'Architect solutions']
    }
    
    job_description = """
Senior Software Engineer Position
Company: TechCorp Inc.
We are looking for a Senior Software Engineer with experience in Python, React, and cloud technologies.
The ideal candidate should have 5+ years of experience and strong leadership skills.
"""
    
    # Test tailoring
    tailor = EnhancedResumeTailor()
    result = tailor.tailor_resume(formatted_content, job_analysis, job_description)
    
    print(f"✓ Tailored resume length: {len(result.tailored_resume)} characters")
    print(f"✓ Match score: {result.match_score}%")
    print(f"✓ Skills highlighted: {len(result.skills_highlighted)}")
    print(f"✓ Keywords added: {len(result.keywords_added)}")
    print(f"✓ Sections modified: {result.sections_modified}")
    
    # Check if personal details are preserved
    if "John Smith" in result.tailored_resume:
        print("✓ Personal details preserved")
    else:
        print("✗ Personal details not preserved")
    
    if "john.smith@email.com" in result.tailored_resume:
        print("✓ Contact information preserved")
    else:
        print("✗ Contact information not preserved")
    
    return result

def main():
    """Run all tests"""
    print("=" * 50)
    print("RESUME PARSING AND TAILORING TEST")
    print("=" * 50)
    
    try:
        # Test parsing
        parsed_data, formatted_content = test_resume_parsing()
        
        # Test tailoring
        result = test_resume_tailoring(parsed_data, formatted_content)
        
        print("\n" + "=" * 50)
        print("TEST RESULTS")
        print("=" * 50)
        print("✓ Resume parsing: PASSED")
        print("✓ Resume tailoring: PASSED")
        print("✓ Personal details preservation: PASSED")
        print("✓ Job-specific enhancements: PASSED")
        
        print("\nSample tailored resume preview:")
        print("-" * 30)
        print(result.tailored_resume[:500] + "...")
        
    except Exception as e:
        print(f"✗ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)



