#!/usr/bin/env python3
"""
Test script for job analysis functionality
"""
import requests
import json

API_BASE_URL = "http://localhost:8000"

def test_health_check():
    """Test if the API is running"""
    try:
        response = requests.get(f"{API_BASE_URL}/")
        print(f"✅ Health check: {response.status_code} - {response.json()}")
        return True
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False

def test_create_job_description():
    """Create a test job description for analysis"""
    test_job_data = {
        "title": "Senior Full Stack Developer",
        "company": "Tech Innovations Inc",
        "description": """
We are seeking a Senior Full Stack Developer to join our dynamic team. You will be responsible for developing and maintaining web applications using modern technologies.

Key Responsibilities:
- Design and develop scalable web applications using React, Node.js, and Python
- Build RESTful APIs and microservices architecture
- Work with databases including PostgreSQL and MongoDB
- Implement cloud solutions using AWS services
- Collaborate with cross-functional teams including designers and product managers
- Mentor junior developers and conduct code reviews
- Participate in agile development processes

Required Skills:
- 5+ years of experience in full-stack development
- Strong proficiency in JavaScript, Python, and SQL
- Experience with React, Node.js, Express.js, and Django
- Knowledge of cloud platforms (AWS, Azure, or GCP)
- Experience with Docker and Kubernetes
- Strong problem-solving and communication skills
- Bachelor's degree in Computer Science or related field

Preferred Qualifications:
- Experience with machine learning and AI technologies
- Knowledge of DevOps practices and CI/CD pipelines
- Experience with mobile app development
- Leadership experience in technical teams
        """.strip(),
        "requirements": """
- 5+ years of experience in full-stack development
- Strong proficiency in JavaScript, Python, and SQL
- Experience with React, Node.js, Express.js, and Django
- Knowledge of cloud platforms (AWS, Azure, or GCP)
- Experience with Docker and Kubernetes
- Strong problem-solving and communication skills
- Bachelor's degree in Computer Science or related field
        """.strip()
    }
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/job-descriptions",
            headers={"Content-Type": "application/json"},
            data=json.dumps(test_job_data)
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Job description created: {data['title']} at {data['company']}")
            return data["id"]
        else:
            print(f"❌ Job description creation failed: {response.status_code} - {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Job description creation test failed: {e}")
        return None

def test_analyze_job_description(job_id):
    """Test job description analysis"""
    try:
        response = requests.post(f"{API_BASE_URL}/api/job-descriptions/{job_id}/analyze")
        
        if response.status_code == 200:
            data = response.json()
            analysis = data["analysis"]
            insights = data["insights"]
            
            print(f"✅ Analysis completed successfully!")
            print(f"   - Technical skills found: {insights['total_skills_found']}")
            print(f"   - Top skill category: {insights['top_skill_category']}")
            print(f"   - Experience level: {insights['experience_match']}")
            print(f"   - Readability: {insights['readability_level']}")
            print(f"   - Key requirements: {insights['key_requirements_count']}")
            
            # Print some technical skills
            if analysis["technical_skills"]:
                print(f"   - Technical skills by category:")
                for category, skills in analysis["technical_skills"].items():
                    print(f"     * {category}: {', '.join(skills[:3])}{'...' if len(skills) > 3 else ''}")
            
            return True
        else:
            print(f"❌ Analysis failed: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Analysis test failed: {e}")
        return False

def test_get_analysis(job_id):
    """Test getting analysis results"""
    try:
        response = requests.get(f"{API_BASE_URL}/api/job-descriptions/{job_id}/analysis")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Retrieved analysis successfully!")
            print(f"   - Analysis ID: {data['id']}")
            print(f"   - Status: {data['status']}")
            print(f"   - Word count: {data['word_count']}")
            print(f"   - Sentence count: {data['sentence_count']}")
            return True
        else:
            print(f"❌ Get analysis failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Get analysis test failed: {e}")
        return False

def test_get_all_analyses():
    """Test getting all analyses"""
    try:
        response = requests.get(f"{API_BASE_URL}/api/analyses")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Retrieved all analyses: Found {len(data)} analyses")
            return True
        else:
            print(f"❌ Get all analyses failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Get all analyses test failed: {e}")
        return False

def main():
    print("🧪 Testing Job Analysis API...")
    print("=" * 50)
    
    # Test 1: Health check
    if not test_health_check():
        print("❌ API is not running. Please start the backend server first.")
        return
    
    # Test 2: Create job description
    job_id = test_create_job_description()
    if not job_id:
        print("❌ Job description creation failed. Check your Supabase configuration.")
        return
    
    # Test 3: Analyze job description
    if not test_analyze_job_description(job_id):
        print("❌ Analysis failed. Check your analysis dependencies.")
        return
    
    # Test 4: Get analysis
    test_get_analysis(job_id)
    
    # Test 5: Get all analyses
    test_get_all_analyses()
    
    print("=" * 50)
    print("✅ All analysis tests completed!")

if __name__ == "__main__":
    main()
