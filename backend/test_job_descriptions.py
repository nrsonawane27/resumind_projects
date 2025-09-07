#!/usr/bin/env python3
"""
Test script for job description functionality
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
    """Test job description creation"""
    test_job_data = {
        "title": "Senior Software Engineer",
        "company": "Tech Corp",
        "description": """
We are looking for a Senior Software Engineer to join our team. You will be responsible for designing and implementing scalable web applications using modern technologies.

Key Responsibilities:
- Design and develop web applications using React and Node.js
- Collaborate with cross-functional teams to define and implement new features
- Write clean, maintainable, and efficient code
- Participate in code reviews and technical discussions
- Mentor junior developers

Requirements:
- 5+ years of experience in software development
- Strong proficiency in JavaScript, React, and Node.js
- Experience with databases (PostgreSQL, MongoDB)
- Knowledge of cloud platforms (AWS, Azure)
- Excellent problem-solving and communication skills
        """.strip(),
        "requirements": """
- 5+ years of experience in software development
- Strong proficiency in JavaScript, React, and Node.js
- Experience with databases (PostgreSQL, MongoDB)
- Knowledge of cloud platforms (AWS, Azure)
- Excellent problem-solving and communication skills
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

def test_get_job_descriptions():
    """Test getting all job descriptions"""
    try:
        response = requests.get(f"{API_BASE_URL}/api/job-descriptions")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Get job descriptions successful: Found {len(data)} job descriptions")
            for job in data:
                print(f"  - {job['title']} at {job['company'] or 'Unknown Company'}")
            return True
        else:
            print(f"❌ Get job descriptions failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Get job descriptions test failed: {e}")
        return False

def test_get_specific_job_description(job_id):
    """Test getting a specific job description"""
    try:
        response = requests.get(f"{API_BASE_URL}/api/job-descriptions/{job_id}")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Get specific job description successful: {data['title']}")
            return True
        else:
            print(f"❌ Get specific job description failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Get specific job description test failed: {e}")
        return False

def test_delete_job_description(job_id):
    """Test deleting a job description"""
    try:
        response = requests.delete(f"{API_BASE_URL}/api/job-descriptions/{job_id}")
        if response.status_code == 200:
            print(f"✅ Job description deleted successfully")
            return True
        else:
            print(f"❌ Delete job description failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Delete job description test failed: {e}")
        return False

def main():
    print("🧪 Testing Job Description API...")
    print("=" * 50)
    
    # Test 1: Health check
    if not test_health_check():
        print("❌ API is not running. Please start the backend server first.")
        return
    
    # Test 2: Create job description
    job_id = test_create_job_description()
    if not job_id:
        print("❌ Job description creation test failed. Check your Supabase configuration.")
        return
    
    # Test 3: Get all job descriptions
    test_get_job_descriptions()
    
    # Test 4: Get specific job description
    test_get_specific_job_description(job_id)
    
    # Test 5: Delete job description
    test_delete_job_description(job_id)
    
    print("=" * 50)
    print("✅ All job description tests completed!")

if __name__ == "__main__":
    main()
