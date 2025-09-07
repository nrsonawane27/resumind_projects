#!/usr/bin/env python3
"""
Test script for resume generation functionality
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
    """Create a test job description"""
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
            print(f"✅ Resume tailoring completed successfully!")
            print(f"   - Match Score: {tailored_resume['match_score']}%")
            return tailored_resume["id"]
        else:
            print(f"❌ Resume tailoring failed: {response.status_code} - {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Resume tailoring test failed: {e}")
        return None

def test_generate_resume(tailored_resume_id, format_type='pdf', template='professional'):
    """Test resume generation"""
    generation_data = {
        "tailored_resume_id": tailored_resume_id,
        "format_type": format_type,
        "template": template
    }
    
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/generate-resume",
            headers={"Content-Type": "application/json"},
            data=json.dumps(generation_data)
        )
        
        if response.status_code == 200:
            data = response.json()
            generated_resume = data["generated_resume"]
            insights = data["insights"]
            
            print(f"✅ Resume generation completed successfully!")
            print(f"   - Format: {generated_resume['format_type'].upper()}")
            print(f"   - Template: {insights['template_used']}")
            print(f"   - File Size: {generated_resume['file_size']} bytes")
            print(f"   - File Name: {generated_resume['file_name']}")
            
            return generated_resume["id"]
        else:
            print(f"❌ Resume generation failed: {response.status_code} - {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Resume generation test failed: {e}")
        return None

def test_generate_multiple_formats(tailored_resume_id):
    """Test generating resumes in multiple formats"""
    formats = ['pdf', 'docx', 'html', 'txt']
    templates = ['professional', 'modern', 'creative']
    
    generated_ids = []
    
    for format_type in formats:
        for template in templates:
            print(f"\n🔄 Testing {format_type.upper()} format with {template} template...")
            generated_id = test_generate_resume(tailored_resume_id, format_type, template)
            if generated_id:
                generated_ids.append(generated_id)
    
    return generated_ids

def test_get_generated_resumes():
    """Test getting generated resumes"""
    try:
        response = requests.get(f"{API_BASE_URL}/api/generated-resumes")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Retrieved generated resumes: Found {len(data)} generated resumes")
            for resume in data:
                print(f"   - {resume['file_name']}: {resume['format_type'].upper()} ({resume['file_size']} bytes)")
            return True
        else:
            print(f"❌ Get generated resumes failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Get generated resumes test failed: {e}")
        return False

def test_get_generated_resume(generated_resume_id):
    """Test getting a specific generated resume"""
    try:
        response = requests.get(f"{API_BASE_URL}/api/generated-resumes/{generated_resume_id}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Retrieved generated resume successfully!")
            print(f"   - Format: {data['format_type'].upper()}")
            print(f"   - File Size: {data['file_size']} bytes")
            print(f"   - Status: {data['status']}")
            return True
        else:
            print(f"❌ Get generated resume failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Get generated resume test failed: {e}")
        return False

def test_download_generated_resume(generated_resume_id):
    """Test downloading a generated resume"""
    try:
        response = requests.get(f"{API_BASE_URL}/api/generated-resumes/{generated_resume_id}/download")
        
        if response.status_code == 200:
            print(f"✅ Download test successful!")
            print(f"   - Content-Type: {response.headers.get('content-type', 'Unknown')}")
            print(f"   - Content-Length: {len(response.content)} bytes")
            return True
        else:
            print(f"❌ Download test failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Download test failed: {e}")
        return False

def main():
    print("🧪 Testing Resume Generation API...")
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
    
    # Test 5: Generate resume in PDF format
    generated_resume_id = test_generate_resume(tailored_resume_id, 'pdf', 'professional')
    if not generated_resume_id:
        print("❌ Resume generation failed. Check your generation service.")
        return
    
    # Test 6: Generate resumes in multiple formats
    print("\n🔄 Testing multiple formats and templates...")
    generated_ids = test_generate_multiple_formats(tailored_resume_id)
    print(f"✅ Generated {len(generated_ids)} resumes in different formats")
    
    # Test 7: Get generated resumes
    test_get_generated_resumes()
    
    # Test 8: Get specific generated resume
    if generated_resume_id:
        test_get_generated_resume(generated_resume_id)
    
    # Test 9: Download generated resume
    if generated_resume_id:
        test_download_generated_resume(generated_resume_id)
    
    print("=" * 50)
    print("✅ All generation tests completed!")

if __name__ == "__main__":
    main()
