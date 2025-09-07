#!/usr/bin/env python3
"""
Simple test for job analysis functionality
"""

from job_analyzer import JobAnalyzer

def test_analysis():
    analyzer = JobAnalyzer()
    
    # Test job description
    job_description = """
    Job Title: Senior Full Stack Developer
    Company: TechCorp Solutions

    We are seeking a highly skilled Senior Full Stack Developer to join our dynamic team. 
    The ideal candidate will be responsible for developing and maintaining web applications using modern technologies.

    Key Responsibilities:
    • Design and develop scalable web applications using React.js and Node.js
    • Build responsive user interfaces with HTML5, CSS3, and JavaScript
    • Develop RESTful APIs and microservices using Python and FastAPI
    • Work with databases including PostgreSQL, MongoDB, and Redis
    • Implement CI/CD pipelines using Docker and Kubernetes
    • Collaborate with cross-functional teams including designers, product managers, and QA engineers

    Required Qualifications:
    • Bachelor's degree in Computer Science, Engineering, or related field
    • 5+ years of experience in full-stack web development
    • Proficiency in JavaScript, TypeScript, React.js, and Node.js
    • Strong experience with Python, Django, or FastAPI
    • Database design and optimization skills (PostgreSQL, MySQL)
    • Experience with cloud platforms (AWS, Azure, or Google Cloud)
    • Knowledge of version control systems (Git)
    • Understanding of Agile/Scrum methodologies
    • Excellent problem-solving and communication skills
    """
    
    print("Testing job analysis...")
    result = analyzer.analyze_job_description(job_description)
    
    print("\n=== ANALYSIS RESULTS ===")
    print(f"Technical Skills: {result.get('technical_skills', {})}")
    print(f"Soft Skills: {result.get('soft_skills', [])}")
    print(f"Requirements: {result.get('requirements', [])}")
    print(f"Responsibilities: {result.get('responsibilities', [])}")
    print(f"Experience Level: {result.get('experience_level', 'Not Specified')}")
    print(f"Word Count: {result.get('word_count', 0)}")
    print(f"Sentence Count: {result.get('sentence_count', 0)}")
    print(f"Readability Score: {result.get('readability_score', {})}")

if __name__ == "__main__":
    test_analysis()
