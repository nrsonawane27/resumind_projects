#!/usr/bin/env python3
"""
Test script for resume upload functionality
"""
import requests
import os
from pathlib import Path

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

def test_upload_resume():
    """Test resume upload functionality"""
    # Create a test resume file
    test_content = """
John Doe
Software Engineer
john.doe@email.com
(555) 123-4567

EXPERIENCE
Software Engineer at Tech Corp (2020-2023)
- Developed web applications using React and Python
- Led a team of 3 developers
- Improved system performance by 40%

EDUCATION
Bachelor of Science in Computer Science
University of Technology (2016-2020)

SKILLS
- Python, JavaScript, React
- FastAPI, Django
- PostgreSQL, MongoDB
- AWS, Docker
"""
    
    # Create test file
    test_file_path = "test_resume.txt"
    with open(test_file_path, "w") as f:
        f.write(test_content)
    
    try:
        # Test upload
        with open(test_file_path, "rb") as f:
            files = {"file": (test_file_path, f, "text/plain")}
            response = requests.post(f"{API_BASE_URL}/api/resumes/upload", files=files)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Upload successful: {data}")
            return data["id"]
        else:
            print(f"❌ Upload failed: {response.status_code} - {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Upload test failed: {e}")
        return None
    finally:
        # Clean up test file
        if os.path.exists(test_file_path):
            os.remove(test_file_path)

def test_get_resumes():
    """Test getting all resumes"""
    try:
        response = requests.get(f"{API_BASE_URL}/api/resumes")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Get resumes successful: Found {len(data)} resumes")
            for resume in data:
                print(f"  - {resume['filename']} ({resume['status']})")
            return True
        else:
            print(f"❌ Get resumes failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Get resumes test failed: {e}")
        return False

def main():
    print("🧪 Testing Resumind API...")
    print("=" * 50)
    
    # Test 1: Health check
    if not test_health_check():
        print("❌ API is not running. Please start the backend server first.")
        return
    
    # Test 2: Upload resume
    resume_id = test_upload_resume()
    if not resume_id:
        print("❌ Upload test failed. Check your Supabase configuration.")
        return
    
    # Test 3: Get resumes
    test_get_resumes()
    
    print("=" * 50)
    print("✅ All tests completed!")

if __name__ == "__main__":
    main()
