#!/usr/bin/env python3
"""
Test script for resume tailoring functionality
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
    """Create a test job description for tailoring"""
    test_job_data = {
        "title": "Senior Python Developer",
        "company": "AI Innovations Inc",
        "description": """
We are seeking a Senior Python Developer to join our AI team. You will be responsible for developing machine learning applications and data processing pipelines.

Key Responsibilities:
- Develop and maintain Python applications using Django and FastAPI
- Build machine learning models using scikit-learn and TensorFlow
- Work with databases including PostgreSQL and Redis
- Implement cloud solutions using AWS services
- Collaborate with data scientists and ML engineers
- Write clean, maintainable, and efficient code
- Participate in code reviews and technical discussions

Required Skills:
- 5+ years of experience in Python development
- Strong proficiency in Django, FastAPI, and Flask
- Experience with machine learning libraries (scikit-learn, TensorFlow, PyTorch)
- Knowledge of databases (PostgreSQL, MongoDB, Redis)
- Experience with cloud platforms (AWS, Azure, or GCP)
- Strong problem-solving and communication skills
- Bachelor's degree in Computer Science or related field

Preferred Qualifications:
- Experience with Docker and Kubernetes
- Knowledge of DevOps practices and CI/CD pipelines
- Experience with data visualization tools
- Leadership experience in technical teams
        """.strip(),
        "requirements": """
- 5+ years of experience in Python development
- Strong proficiency in Django, FastAPI, and Flask
- Experience with machine learning libraries (scikit-learn, TensorFlow, PyTorch)
- Knowledge of databases (PostgreSQL, MongoDB, Redis)
- Experience with cloud platforms (AWS, Azure, or GCP)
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

def test_analyze_job(job_id):
    """Analyze the job description"""
    try:
        response = requests.post(f"{API_BASE_URL}/api/job-descriptions/{job_id}/analyze")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Job analysis completed successfully!")
            return True
        else:
            print(f"❌ Job analysis failed: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Job analysis test failed: {e}")
        return False

def test_tailor_resume(job_id):
    """Test resume tailoring"""
    # First, we need a resume ID - for testing, we'll use a placeholder
    resume_id = "test-resume-1"
    
    tailoring_data = {
        "resume_id": resume_id,
        "job_description_id": job_id
    }
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/tailor-resume",
            headers={"Content-Type": "application/json"},
            data=json.dumps(tailoring_data)
        )
        
        if response.status_code == 200:
            data = response.json()
            tailored_resume = data["tailored_resume"]
            insights = data["insights"]
            
            print(f"✅ Resume tailoring completed successfully!")
            print(f"   - Match Score: {tailored_resume['match_score']}%")
            print(f"   - Skills Added: {insights['skills_added']}")
            print(f"   - Keywords Added: {insights['keywords_added']}")
            print(f"   - Sections Modified: {insights['sections_modified']}")
            print(f"   - Improvement Areas: {', '.join(insights['improvement_areas'])}")
            
            return tailored_resume["id"]
        else:
            print(f"❌ Resume tailoring failed: {response.status_code} - {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Resume tailoring test failed: {e}")
        return None

def test_get_tailored_resumes():
    """Test getting tailored resumes"""
    try:
        response = requests.get(f"{API_BASE_URL}/api/tailored-resumes")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Retrieved tailored resumes: Found {len(data)} tailored resumes")
            for resume in data:
                print(f"   - {resume['id']}: {resume['match_score']}% match")
            return True
        else:
            print(f"❌ Get tailored resumes failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Get tailored resumes test failed: {e}")
        return False

def test_get_tailored_resume(tailored_resume_id):
    """Test getting a specific tailored resume"""
    try:
        response = requests.get(f"{API_BASE_URL}/api/tailored-resumes/{tailored_resume_id}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Retrieved tailored resume successfully!")
            print(f"   - Match Score: {data['match_score']}%")
            print(f"   - Skills Highlighted: {len(data['skills_highlighted'])}")
            print(f"   - Keywords Added: {len(data['keywords_added'])}")
            print(f"   - Sections Modified: {len(data['sections_modified'])}")
            return True
        else:
            print(f"❌ Get tailored resume failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Get tailored resume test failed: {e}")
        return False

def main():
    print("🧪 Testing Resume Tailoring API...")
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
    if not test_analyze_job(job_id):
        print("❌ Job analysis failed. Check your analysis dependencies.")
        return
    
    # Test 4: Tailor resume
    tailored_resume_id = test_tailor_resume(job_id)
    if not tailored_resume_id:
        print("❌ Resume tailoring failed. Check your tailoring service.")
        return
    
    # Test 5: Get tailored resumes
    test_get_tailored_resumes()
    
    # Test 6: Get specific tailored resume
    test_get_tailored_resume(tailored_resume_id)
    
    print("=" * 50)
    print("✅ All tailoring tests completed!")

if __name__ == "__main__":
    main()
