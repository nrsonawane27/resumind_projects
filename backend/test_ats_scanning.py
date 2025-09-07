#!/usr/bin/env python3
"""
Test script for ATS compliance scanning functionality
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

def test_scan_ats_compliance(tailored_resume_id):
    """Test ATS compliance scanning"""
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/ats-scan",
            headers={"Content-Type": "application/json"},
            data=json.dumps({
                "tailored_resume_id": tailored_resume_id
            })
        )
        
        if response.status_code == 200:
            data = response.json()
            ats_result = data["ats_result"]
            insights = data["insights"]
            
            print(f"✅ ATS compliance scan completed successfully!")
            print(f"   - Overall Score: {ats_result['overall_score']}%")
            print(f"   - Compliance Level: {insights['compliance_level']}")
            print(f"   - Issues Found: {insights['issues_found']}")
            print(f"   - Recommendations: {insights['recommendations_count']}")
            
            # Print detailed scores
            print(f"   - Formatting Score: {ats_result['formatting_score']}%")
            print(f"   - Readability Score: {ats_result['readability_score']}%")
            print(f"   - ATS Friendly Score: {ats_result['ats_friendly_score']}%")
            
            # Print compliance issues
            if ats_result['compliance_issues']:
                print(f"   - Compliance Issues:")
                for issue in ats_result['compliance_issues'][:3]:  # Show first 3 issues
                    print(f"     * {issue['message']} (Severity: {issue['severity']})")
            
            return ats_result["id"]
        else:
            print(f"❌ ATS compliance scan failed: {response.status_code} - {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ ATS compliance scan test failed: {e}")
        return None

def test_get_ats_scans():
    """Test getting ATS scans"""
    try:
        response = requests.get(f"{API_BASE_URL}/api/ats-scans")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Retrieved ATS scans: Found {len(data)} scans")
            for scan in data:
                print(f"   - {scan['id']}: {scan['overall_score']}% overall score")
            return True
        else:
            print(f"❌ Get ATS scans failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Get ATS scans test failed: {e}")
        return False

def test_get_ats_scan(ats_scan_id):
    """Test getting a specific ATS scan"""
    try:
        response = requests.get(f"{API_BASE_URL}/api/ats-scans/{ats_scan_id}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Retrieved ATS scan successfully!")
            print(f"   - Overall Score: {data['overall_score']}%")
            print(f"   - Issues: {len(data['compliance_issues'])}")
            print(f"   - Recommendations: {len(data['recommendations'])}")
            return True
        else:
            print(f"❌ Get ATS scan failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Get ATS scan test failed: {e}")
        return False

def test_ats_scanning_comprehensive(tailored_resume_id):
    """Test comprehensive ATS scanning with different resume types"""
    print("\n🔄 Testing comprehensive ATS scanning...")
    
    # Test multiple scans
    scan_ids = []
    for i in range(3):
        print(f"\n--- ATS Scan {i+1} ---")
        scan_id = test_scan_ats_compliance(tailored_resume_id)
        if scan_id:
            scan_ids.append(scan_id)
    
    print(f"\n✅ Completed {len(scan_ids)} ATS scans")
    return scan_ids

def main():
    print("🧪 Testing ATS Compliance Scanning API...")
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
    
    # Test 5: Scan ATS compliance
    ats_scan_id = test_scan_ats_compliance(tailored_resume_id)
    if not ats_scan_id:
        print("❌ ATS compliance scan failed. Check your ATS scanner service.")
        return
    
    # Test 6: Comprehensive ATS scanning
    scan_ids = test_ats_scanning_comprehensive(tailored_resume_id)
    
    # Test 7: Get ATS scans
    test_get_ats_scans()
    
    # Test 8: Get specific ATS scan
    if ats_scan_id:
        test_get_ats_scan(ats_scan_id)
    
    print("=" * 50)
    print("✅ All ATS scanning tests completed!")

if __name__ == "__main__":
    main()
