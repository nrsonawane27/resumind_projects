from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from supabase import create_client, Client
import os
from dotenv import load_dotenv
from pydantic import BaseModel
from typing import Optional, Dict, List, Any
import uuid
from datetime import datetime
from job_analyzer import JobAnalyzer
from resume_tailor_enhanced import EnhancedResumeTailor
from resume_generator import ResumeGenerator
from ats_scanner import ATSScanner
from resume_parser import ResumeParser
import requests
from datetime import timedelta
import json as _json
from pathlib import Path

load_dotenv()

app = FastAPI(title="Resumind API", version="1.0.0")

# CORS middleware
allowed_origins_env = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000")
ALLOWED_ORIGINS = [o.strip() for o in allowed_origins_env.split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Supabase configuration
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_ANON_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise ValueError("SUPABASE_URL and SUPABASE_ANON_KEY must be set in environment variables")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Pydantic models
class ResumeUploadResponse(BaseModel):
    id: str
    filename: str
    file_url: str
    upload_date: str
    status: str

class Resume(BaseModel):
    id: str
    user_id: str
    filename: str
    file_url: str
    upload_date: str
    status: str
    file_type: str
    file_size: int
    parsed_content: Optional[str] = None
    personal_info: Optional[Dict] = None
    skills: Optional[Dict] = None
    experience: Optional[List] = None
    education: Optional[List] = None

class JobDescriptionCreate(BaseModel):
    title: str
    company: Optional[str] = None
    description: str
    requirements: Optional[str] = None

class JobDescriptionResponse(BaseModel):
    id: str
    user_id: str
    title: str
    company: Optional[str]
    description: str
    requirements: Optional[str]
    created_at: str

class JobDescription(BaseModel):
    id: str
    user_id: str
    title: str
    company: Optional[str]
    description: str
    requirements: Optional[str]
    created_at: str
    updated_at: str

class JobAnalysis(BaseModel):
    id: str
    job_description_id: str
    technical_skills: Dict[str, List[str]]
    soft_skills: List[str]
    requirements: List[str]
    responsibilities: List[str]
    experience_level: str
    education_requirements: List[str]
    key_phrases: List[str]
    readability_score: Dict[str, float]
    word_count: int
    sentence_count: int
    skill_priorities: Dict[str, int]
    analysis_date: str
    status: str

class JobAnalysisResponse(BaseModel):
    analysis: JobAnalysis
    insights: Dict[str, Any]

class TailoredResume(BaseModel):
    id: str
    user_id: str
    original_resume_id: str
    job_description_id: str
    tailored_content: str
    match_score: float
    skills_highlighted: List[str]
    keywords_added: List[str]
    sections_modified: List[str]
    changes_made: List[Dict]
    created_at: str
    status: str
    
    @classmethod
    def from_db_row(cls, row: dict):
        """Create TailoredResume from database row with data cleaning"""
        # Normalize list-like fields that may come back as null/str
        def ensure_list(value):
            if value is None:
                return []
            if isinstance(value, list):
                return value
            # Attempt to parse JSON string lists
            if isinstance(value, str):
                try:
                    import json as _json
                    parsed = _json.loads(value)
                    return parsed if isinstance(parsed, list) else [value]
                except Exception:
                    return [value]
            return [value]

        # Clean up changes_made field if it contains strings instead of dicts
        changes_made = row.get('changes_made')
        changes_made = ensure_list(changes_made)
        cleaned_changes = []
        for change in changes_made:
            if isinstance(change, str):
                cleaned_changes.append({
                    'type': 'legacy_change',
                    'description': change,
                    'details': []
                })
            elif isinstance(change, dict):
                cleaned_changes.append(change)
        row['changes_made'] = cleaned_changes

        # Ensure these fields are lists
        row['skills_highlighted'] = ensure_list(row.get('skills_highlighted'))
        row['keywords_added'] = ensure_list(row.get('keywords_added'))
        row['sections_modified'] = ensure_list(row.get('sections_modified'))

        # Coerce match_score to float if present
        try:
            if row.get('match_score') is not None:
                row['match_score'] = float(row['match_score'])
        except Exception:
            row['match_score'] = 0.0

        return cls(**row)

class TailoringRequest(BaseModel):
    resume_id: str
    job_description_id: str

class TailoringResponse(BaseModel):
    tailored_resume: TailoredResume
    insights: Dict[str, Any]

class GeneratedResume(BaseModel):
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

class GenerationRequest(BaseModel):
    tailored_resume_id: str
    format_type: str = 'pdf'
    template: str = 'professional'

class GenerationResponse(BaseModel):
    generated_resume: GeneratedResume
    insights: Dict[str, Any]

class ATSComplianceResult(BaseModel):
    id: str
    user_id: str
    tailored_resume_id: str
    overall_score: float
    compliance_issues: List[Dict]
    recommendations: List[str]
    keyword_density: Dict[str, float]
    section_completeness: Dict[str, float]
    formatting_score: float
    readability_score: float
    ats_friendly_score: float
    scan_date: str
    status: str

class ATSResponse(BaseModel):
    ats_result: ATSComplianceResult
    insights: Dict[str, Any]
class ATSScanRequest(BaseModel):
    tailored_resume_id: str
class JobSearchQuery(BaseModel):
    keyword: str
    location: Optional[str] = None
    posted_within_days: Optional[int] = 7
    page: Optional[int] = 1
    per_page: Optional[int] = 50

class JobListing(BaseModel):
    id: str
    title: str
    company: Optional[str]
    location: Optional[str]
    description: Optional[str]
    url: str
    source: str
    salary: Optional[str] = None
    posted_at: Optional[str] = None

class SaveJobRequest(BaseModel):
    job: JobListing

class ApplyJobRequest(BaseModel):
    job: JobListing
    application_status: Optional[str] = 'applied'

# Local fallback storage for jobs if Supabase tables are missing
_SAVED_JOBS_FILE = Path(__file__).parent / 'saved_jobs_local.json'
_APPLIED_JOBS_FILE = Path(__file__).parent / 'applied_jobs_local.json'
_INTERVIEW_JOBS_FILE = Path(__file__).parent / 'interview_jobs_local.json'
_OFFER_JOBS_FILE = Path(__file__).parent / 'offer_jobs_local.json'

def _read_local_jobs(file_path: Path) -> list:
    if not file_path.exists():
        return []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = _json.load(f)
            return data if isinstance(data, list) else []
    except Exception:
        return []

def _write_local_jobs(file_path: Path, jobs: list) -> None:
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            _json.dump(jobs, f, ensure_ascii=False, indent=2)
    except Exception:
        pass
# Generic status update (for local fallback)
def _add_local_status(file: Path, job: dict):
    jobs = _read_local_jobs(file)
    if not any(j.get('id') == job.get('id') for j in jobs):
        jobs.insert(0, job)
        _write_local_jobs(file, jobs)



# Health check endpoint
@app.get("/")
async def root():
    return {"message": "Resumind API is running"}

# User Story 1: Upload resume endpoint
@app.post("/api/resumes/upload", response_model=ResumeUploadResponse)
async def upload_resume(file: UploadFile = File(...)):
    try:
        # Validate file type
        allowed_types = ["application/pdf", "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "text/plain"]
        if file.content_type not in allowed_types:
            raise HTTPException(status_code=400, detail="File type not supported. Please upload PDF, DOCX, or TXT files.")
        
        # Generate unique filename
        file_id = str(uuid.uuid4())
        file_extension = file.filename.split('.')[-1] if '.' in file.filename else 'txt'
        filename = f"{file_id}.{file_extension}"
        
        # Read file content
        file_content = await file.read()
        file_size = len(file_content)
        
        # Parse resume content
        parser = ResumeParser()
        parsed_data = parser.parse_resume(file_content, file.content_type, file.filename)
        
        # Format parsed content for storage
        formatted_content = parser.format_resume_content(parsed_data)
        
        # For debugging: Skip Supabase Storage for now and use a placeholder URL
        # This will help us test the database connection first
        file_url = f"local://{filename}"
        
        # TODO: Re-enable Supabase Storage once database is working
        # storage_path = f"resumes/{filename}"
        # upload_result = supabase.storage.from_("resume-files").upload(storage_path, file_content)
        # if upload_result.get("error"):
        #     raise HTTPException(status_code=500, detail="Failed to upload file to storage")
        # file_url = supabase.storage.from_("resume-files").get_public_url(storage_path)
        
        # Store metadata in database
        resume_data = {
            "id": file_id,
            "user_id": "default_user",  # For now, using default user
            "filename": file.filename,
            "file_url": file_url,
            "upload_date": datetime.now().isoformat(),
            "status": "uploaded",
            "file_type": file.content_type,
            "file_size": file_size,
            "parsed_content": formatted_content,
            "personal_info": parsed_data.get('personal_info', {}),
            "skills": parsed_data.get('skills', {}),
            "experience": parsed_data.get('experience', []),
            "education": parsed_data.get('education', [])
        }
        
        print(f"Attempting to insert resume data: {resume_data}")
        db_result = supabase.table("resumes").insert(resume_data).execute()
        print(f"Database result: {db_result}")
        
        if db_result.data:
            return ResumeUploadResponse(
                id=file_id,
                filename=file.filename,
                file_url=file_url,
                upload_date=resume_data["upload_date"],
                status="uploaded"
            )
        else:
            error_msg = f"Failed to save resume metadata. Result: {db_result}"
            print(f"Database error: {error_msg}")
            raise HTTPException(status_code=500, detail=error_msg)
            
    except Exception as e:
        print(f"Upload error: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

# Get all resumes for a user
@app.get("/api/resumes", response_model=list[Resume])
async def get_resumes():
    try:
        print("Fetching resumes for default_user...")
        result = supabase.table("resumes").select("*").eq("user_id", "default_user").execute()
        print(f"Found {len(result.data)} resumes: {result.data}")
        return result.data
    except Exception as e:
        print(f"Error fetching resumes: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Get specific resume
@app.get("/api/resumes/{resume_id}", response_model=Resume)
async def get_resume(resume_id: str):
    try:
        result = supabase.table("resumes").select("*").eq("id", resume_id).eq("user_id", "default_user").execute()
        if not result.data:
            raise HTTPException(status_code=404, detail="Resume not found")
        return result.data[0]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/resumes/{resume_id}")
async def delete_resume(resume_id: str):
    try:
        result = supabase.table("resumes").delete().eq("id", resume_id).eq("user_id", "default_user").execute()
        if not result.data:
            raise HTTPException(status_code=404, detail="Resume not found")
        return {"message": "Resume deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/jobs/save")
async def save_job(req: SaveJobRequest):
    try:
        job = req.job.dict()
        record = {
            "user_id": "default_user",
            "job_id": job.get('id'),
            "title": job.get('title'),
            "company": job.get('company'),
            "location": job.get('location'),
            "url": job.get('url'),
            "source": job.get('source'),
            "salary": job.get('salary'),
            "posted_at": job.get('posted_at'),
            "description": job.get('description')
        }
        try:
            # Upsert-like behavior: avoid duplicates
            existing = supabase.table("saved_jobs").select("*").eq("user_id", "default_user").eq("job_id", job.get('id')).execute()
            if existing.data:
                return {"status": "already_saved"}
            res = supabase.table("saved_jobs").insert(record).execute()
            if res.data:
                return {"status": "saved"}
        except Exception as db_err:
            # fall through to local storage
            print(f"save_job db error: {db_err}")
        # Local fallback
        saved = _read_local_jobs(_SAVED_JOBS_FILE)
        if not any(j.get('id') == job.get('id') for j in saved):
            saved.insert(0, job)
            _write_local_jobs(_SAVED_JOBS_FILE, saved)
        return {"status": "saved_local"}
    except Exception as e:
        # Fallback to local storage when Supabase table is missing
        if "saved_jobs" in str(e):
            job = req.job.dict()
            saved = _read_local_jobs(_SAVED_JOBS_FILE)
            if not any(j.get('id') == job.get('id') for j in saved):
                saved.insert(0, job)
                _write_local_jobs(_SAVED_JOBS_FILE, saved)
            return {"status": "saved_local"}
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/jobs/saved", response_model=List[JobListing])
async def get_saved_jobs():
    try:
        jobs: List[JobListing] = []
        try:
            rows = supabase.table("saved_jobs").select("*").eq("user_id", "default_user").order("saved_at", desc=True).execute()
            for r in rows.data or []:
                jobs.append(JobListing(
                    id=r.get('job_id'),
                    title=r.get('title',''),
                    company=r.get('company'),
                    location=r.get('location'),
                    description=r.get('description'),
                    url=r.get('url',''),
                    source=r.get('source') or 'saved',
                    salary=r.get('salary'),
                    posted_at=r.get('posted_at')
                ))
        except Exception as db_err:
            print(f"get_saved_jobs db error: {db_err}")
        # Merge local fallback
        local_saved = _read_local_jobs(_SAVED_JOBS_FILE)
        for j in local_saved:
            jobs.insert(0, JobListing(
                id=j.get('id'),
                title=j.get('title',''),
                company=j.get('company'),
                location=j.get('location'),
                description=j.get('description'),
                url=j.get('url',''),
                source=j.get('source') or 'saved',
                salary=j.get('salary'),
                posted_at=j.get('posted_at')
            ))
        return jobs
    except Exception as e:
        # Fallback to local storage
        if "saved_jobs" in str(e):
            local_saved = _read_local_jobs(_SAVED_JOBS_FILE)
            return [JobListing(
                id=j.get('id'),
                title=j.get('title',''),
                company=j.get('company'),
                location=j.get('location'),
                description=j.get('description'),
                url=j.get('url',''),
                source=j.get('source') or 'saved',
                salary=j.get('salary'),
                posted_at=j.get('posted_at')
            ) for j in local_saved]
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/jobs/apply")
async def apply_job(req: ApplyJobRequest):
    try:
        job = req.job.dict()
        record = {
            "user_id": "default_user",
            "job_id": job.get('id'),
            "title": job.get('title'),
            "company": job.get('company'),
            "location": job.get('location'),
            "url": job.get('url'),
            "source": job.get('source'),
            "salary": job.get('salary'),
            "posted_at": job.get('posted_at'),
            "description": job.get('description'),
            "application_status": req.application_status or 'applied'
        }
        try:
            res = supabase.table("applied_jobs").insert(record).execute()
            if res.data:
                return {"status": "applied"}
        except Exception as db_err:
            print(f"apply_job db error: {db_err}")
        # Local fallback
        applied = _read_local_jobs(_APPLIED_JOBS_FILE)
        if not any(j.get('id') == job.get('id') for j in applied):
            local_entry = job.copy()
            local_entry["application_status"] = record["application_status"]
            applied.insert(0, local_entry)
            _write_local_jobs(_APPLIED_JOBS_FILE, applied)
        return {"status": "applied_local"}
    except Exception as e:
        # Fallback to local storage when Supabase table is missing
        if "applied_jobs" in str(e):
            job = req.job.model_dump() if hasattr(req.job, 'model_dump') else req.job.dict()
            applied = _read_local_jobs(_APPLIED_JOBS_FILE)
            if not any(j.get('id') == job.get('id') for j in applied):
                job["application_status"] = req.application_status or 'applied'
                applied.insert(0, job)
                _write_local_jobs(_APPLIED_JOBS_FILE, applied)
            return {"status": "applied_local"}
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/jobs/applied", response_model=List[JobListing])
async def get_applied_jobs():
    try:
        jobs: List[JobListing] = []
        try:
            rows = supabase.table("applied_jobs").select("*").eq("user_id", "default_user").order("applied_at", desc=True).execute()
            for r in rows.data or []:
                jobs.append(JobListing(
                    id=r.get('job_id'),
                    title=r.get('title',''),
                    company=r.get('company'),
                    location=r.get('location'),
                    description=r.get('description'),
                    url=r.get('url',''),
                    source=r.get('source') or 'applied',
                    salary=r.get('salary'),
                    posted_at=r.get('posted_at')
                ))
        except Exception as db_err:
            print(f"get_applied_jobs db error: {db_err}")
        # Merge local fallback
        local_applied = _read_local_jobs(_APPLIED_JOBS_FILE)
        for j in local_applied:
            jobs.insert(0, JobListing(
                id=j.get('id'),
                title=j.get('title',''),
                company=j.get('company'),
                location=j.get('location'),
                description=j.get('description'),
                url=j.get('url',''),
                source=j.get('source') or 'applied',
                salary=j.get('salary'),
                posted_at=j.get('posted_at')
            ))
        return jobs
    except Exception as e:
        # Fallback to local storage
        if "applied_jobs" in str(e):
            local_applied = _read_local_jobs(_APPLIED_JOBS_FILE)
            return [JobListing(
                id=j.get('id'),
                title=j.get('title',''),
                company=j.get('company'),
                location=j.get('location'),
                description=j.get('description'),
                url=j.get('url',''),
                source=j.get('source') or 'applied',
                salary=j.get('salary'),
                posted_at=j.get('posted_at')
            ) for j in local_applied]
        raise HTTPException(status_code=500, detail=str(e))

# Mark interview
@app.post("/api/jobs/interview")
async def mark_interview(req: ApplyJobRequest):
    try:
        job = req.job.model_dump() if hasattr(req.job, 'model_dump') else req.job.dict()
        # Try Supabase update (if your schema has a status column)
        try:
            # Store as another row in applied_jobs with different status if table exists
            record = {
                "user_id": "default_user",
                "job_id": job.get('id'),
                "title": job.get('title'),
                "company": job.get('company'),
                "location": job.get('location'),
                "url": job.get('url'),
                "source": job.get('source'),
                "salary": job.get('salary'),
                "posted_at": job.get('posted_at'),
                "description": job.get('description'),
                "application_status": 'interview'
            }
            res = supabase.table("applied_jobs").insert(record).execute()
            if res.data:
                return {"status": "interview"}
        except Exception as db_err:
            print(f"interview db error: {db_err}")
        # Local fallback
        job["application_status"] = 'interview'
        _add_local_status(_INTERVIEW_JOBS_FILE, job)
        return {"status": "interview_local"}
    except Exception as e:
        if "applied_jobs" in str(e):
            job = req.job.model_dump() if hasattr(req.job, 'model_dump') else req.job.dict()
            job["application_status"] = 'interview'
            _add_local_status(_INTERVIEW_JOBS_FILE, job)
            return {"status": "interview_local"}
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/jobs/interviews", response_model=List[JobListing])
async def get_interviews():
    try:
        jobs: List[JobListing] = []
        try:
            rows = supabase.table("applied_jobs").select("*").eq("user_id", "default_user").eq("application_status", 'interview').order("applied_at", desc=True).execute()
            for r in rows.data or []:
                jobs.append(JobListing(
                    id=r.get('job_id'), title=r.get('title',''), company=r.get('company'), location=r.get('location'),
                    description=r.get('description'), url=r.get('url',''), source=r.get('source') or 'applied',
                    salary=r.get('salary'), posted_at=r.get('posted_at')
                ))
        except Exception as db_err:
            print(f"get_interviews db error: {db_err}")
        for j in _read_local_jobs(_INTERVIEW_JOBS_FILE):
            jobs.insert(0, JobListing(
                id=j.get('id'), title=j.get('title',''), company=j.get('company'), location=j.get('location'),
                description=j.get('description'), url=j.get('url',''), source=j.get('source') or 'applied',
                salary=j.get('salary'), posted_at=j.get('posted_at')
            ))
        return jobs
    except Exception as e:
        if "applied_jobs" in str(e):
            return [JobListing(
                id=j.get('id'), title=j.get('title',''), company=j.get('company'), location=j.get('location'),
                description=j.get('description'), url=j.get('url',''), source=j.get('source') or 'applied',
                salary=j.get('salary'), posted_at=j.get('posted_at')
            ) for j in _read_local_jobs(_INTERVIEW_JOBS_FILE)]
        raise HTTPException(status_code=500, detail=str(e))

# Mark offer
@app.post("/api/jobs/offer")
async def mark_offer(req: ApplyJobRequest):
    try:
        job = req.job.model_dump() if hasattr(req.job, 'model_dump') else req.job.dict()
        try:
            record = {
                "user_id": "default_user",
                "job_id": job.get('id'),
                "title": job.get('title'),
                "company": job.get('company'),
                "location": job.get('location'),
                "url": job.get('url'),
                "source": job.get('source'),
                "salary": job.get('salary'),
                "posted_at": job.get('posted_at'),
                "description": job.get('description'),
                "application_status": 'offer'
            }
            res = supabase.table("applied_jobs").insert(record).execute()
            if res.data:
                return {"status": "offer"}
        except Exception as db_err:
            print(f"offer db error: {db_err}")
        job["application_status"] = 'offer'
        _add_local_status(_OFFER_JOBS_FILE, job)
        return {"status": "offer_local"}
    except Exception as e:
        if "applied_jobs" in str(e):
            job = req.job.model_dump() if hasattr(req.job, 'model_dump') else req.job.dict()
            job["application_status"] = 'offer'
            _add_local_status(_OFFER_JOBS_FILE, job)
            return {"status": "offer_local"}
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/jobs/offers", response_model=List[JobListing])
async def get_offers():
    try:
        jobs: List[JobListing] = []
        try:
            rows = supabase.table("applied_jobs").select("*").eq("user_id", "default_user").eq("application_status", 'offer').order("applied_at", desc=True).execute()
            for r in rows.data or []:
                jobs.append(JobListing(
                    id=r.get('job_id'), title=r.get('title',''), company=r.get('company'), location=r.get('location'),
                    description=r.get('description'), url=r.get('url',''), source=r.get('source') or 'applied',
                    salary=r.get('salary'), posted_at=r.get('posted_at')
                ))
        except Exception as db_err:
            print(f"get_offers db error: {db_err}")
        for j in _read_local_jobs(_OFFER_JOBS_FILE):
            jobs.insert(0, JobListing(
                id=j.get('id'), title=j.get('title',''), company=j.get('company'), location=j.get('location'),
                description=j.get('description'), url=j.get('url',''), source=j.get('source') or 'applied',
                salary=j.get('salary'), posted_at=j.get('posted_at')
            ))
        return jobs
    except Exception as e:
        if "applied_jobs" in str(e):
            return [JobListing(
                id=j.get('id'), title=j.get('title',''), company=j.get('company'), location=j.get('location'),
                description=j.get('description'), url=j.get('url',''), source=j.get('source') or 'applied',
                salary=j.get('salary'), posted_at=j.get('posted_at')
            ) for j in _read_local_jobs(_OFFER_JOBS_FILE)]
        raise HTTPException(status_code=500, detail=str(e))

# Job Description endpoints
@app.post("/api/job-descriptions", response_model=JobDescriptionResponse)
async def create_job_description(job_data: JobDescriptionCreate):
    try:
        job_description_data = {
            "id": str(uuid.uuid4()),
            "user_id": "default_user",  # For now, using default user
            "title": job_data.title,
            "company": job_data.company,
            "description": job_data.description,
            "requirements": job_data.requirements,
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat()
        }
        
        db_result = supabase.table("job_descriptions").insert(job_description_data).execute()
        
        if db_result.data:
            return JobDescriptionResponse(
                id=job_description_data["id"],
                user_id=job_description_data["user_id"],
                title=job_description_data["title"],
                company=job_description_data["company"],
                description=job_description_data["description"],
                requirements=job_description_data["requirements"],
                created_at=job_description_data["created_at"]
            )
        else:
            raise HTTPException(status_code=500, detail="Failed to save job description")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/job-descriptions", response_model=list[JobDescription])
async def get_job_descriptions():
    try:
        print("Fetching job descriptions for default_user...")
        result = supabase.table("job_descriptions").select("*").eq("user_id", "default_user").order("created_at", desc=True).execute()
        print(f"Found {len(result.data)} job descriptions: {result.data}")
        return result.data
    except Exception as e:
        print(f"Error fetching job descriptions: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/job-descriptions/{job_id}", response_model=JobDescription)
async def get_job_description(job_id: str):
    try:
        result = supabase.table("job_descriptions").select("*").eq("id", job_id).eq("user_id", "default_user").execute()
        if not result.data:
            raise HTTPException(status_code=404, detail="Job description not found")
        return result.data[0]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/job-descriptions/{job_id}")
async def delete_job_description(job_id: str):
    try:
        result = supabase.table("job_descriptions").delete().eq("id", job_id).eq("user_id", "default_user").execute()
        if not result.data:
            raise HTTPException(status_code=404, detail="Job description not found")
        return {"message": "Job description deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Job Analysis endpoints
@app.post("/api/job-descriptions/{job_id}/analyze", response_model=JobAnalysisResponse)
async def analyze_job_description(job_id: str):
    try:
        # Get the job description
        job_result = supabase.table("job_descriptions").select("*").eq("id", job_id).eq("user_id", "default_user").execute()
        if not job_result.data:
            raise HTTPException(status_code=404, detail="Job description not found")
        
        job_description = job_result.data[0]
        
        # Initialize analyzer
        analyzer = JobAnalyzer()
        
        # Analyze the job description
        analysis_data = analyzer.analyze_job_description(job_description["description"])
        
        # Create analysis record
        analysis_id = str(uuid.uuid4())
        analysis_record = {
            "id": analysis_id,
            "job_description_id": job_id,
            "technical_skills": analysis_data["technical_skills"],
            "soft_skills": analysis_data["soft_skills"],
            "requirements": analysis_data["requirements"],
            "responsibilities": analysis_data["responsibilities"],
            "experience_level": analysis_data["experience_level"],
            "education_requirements": analysis_data["education_requirements"],
            "key_phrases": analysis_data["key_phrases"],
            "readability_score": analysis_data["readability_score"],
            "word_count": analysis_data["word_count"],
            "sentence_count": analysis_data["sentence_count"],
            "skill_priorities": analysis_data["skill_priorities"],
            "analysis_date": datetime.now().isoformat(),
            "status": "completed"
        }
        
        # Save analysis to database
        db_result = supabase.table("job_analyses").insert(analysis_record).execute()
        
        if not db_result.data:
            raise HTTPException(status_code=500, detail="Failed to save analysis")
        
        # Generate insights
        insights = {
            "summary": f"Analysis completed for {job_description['title']} at {job_description['company'] or 'Unknown Company'}",
            "total_skills_found": sum(len(skills) for skills in analysis_data["technical_skills"].values()) + len(analysis_data["soft_skills"]),
            "top_skill_category": max(analysis_data["skill_priorities"].items(), key=lambda x: x[1])[0] if analysis_data["skill_priorities"] else "None",
            "readability_level": "Easy" if analysis_data["readability_score"]["flesch_reading_ease"] > 60 else "Moderate" if analysis_data["readability_score"]["flesch_reading_ease"] > 30 else "Difficult",
            "experience_match": analysis_data["experience_level"],
            "key_requirements_count": len(analysis_data["requirements"])
        }
        
        return JobAnalysisResponse(
            analysis=JobAnalysis(**analysis_record),
            insights=insights
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/job-descriptions/{job_id}/analysis", response_model=JobAnalysis)
async def get_job_analysis(job_id: str):
    try:
        result = supabase.table("job_analyses").select("*").eq("job_description_id", job_id).eq("status", "completed").order("analysis_date", desc=True).limit(1).execute()
        if not result.data:
            raise HTTPException(status_code=404, detail="Analysis not found")
        return result.data[0]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/analyses", response_model=List[JobAnalysis])
async def get_all_analyses():
    try:
        result = supabase.table("job_analyses").select("*").eq("status", "completed").order("analysis_date", desc=True).execute()
        return result.data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Resume Tailoring endpoints
@app.post("/api/tailor-resume", response_model=TailoringResponse)
async def tailor_resume(request: TailoringRequest):
    try:
        # Get resume content
        resume_result = supabase.table("resumes").select("*").eq("id", request.resume_id).eq("user_id", "default_user").execute()
        if not resume_result.data:
            raise HTTPException(status_code=404, detail="Resume not found")
        
        resume = resume_result.data[0]
        
        # Get job description and analysis
        job_result = supabase.table("job_descriptions").select("*").eq("id", request.job_description_id).eq("user_id", "default_user").execute()
        if not job_result.data:
            raise HTTPException(status_code=404, detail="Job description not found")
        
        job_description = job_result.data[0]
        
        # Get job analysis
        analysis_result = supabase.table("job_analyses").select("*").eq("job_description_id", request.job_description_id).eq("status", "completed").order("analysis_date", desc=True).limit(1).execute()
        if not analysis_result.data:
            raise HTTPException(status_code=404, detail="Job analysis not found. Please analyze the job description first.")
        
        job_analysis = analysis_result.data[0]
        
        # Get parsed resume content with fallback for older uploads
        resume_content = resume.get('parsed_content') or ''
        if not resume_content:
            # Fallback: synthesize minimal content from stored personal_info and fields
            personal_info = resume.get('personal_info') or {}
            header_lines = []
            if personal_info.get('name'):
                header_lines.append(personal_info.get('name', ''))
            contact_bits = []
            if personal_info.get('email'):
                contact_bits.append(personal_info.get('email'))
            if personal_info.get('phone'):
                contact_bits.append(personal_info.get('phone'))
            if personal_info.get('location'):
                contact_bits.append(personal_info.get('location'))
            if contact_bits:
                header_lines.append(' | '.join(contact_bits))
            social_bits = []
            if personal_info.get('linkedin'):
                social_bits.append(f"LinkedIn: {personal_info.get('linkedin')}")
            if personal_info.get('github'):
                social_bits.append(f"GitHub: {personal_info.get('github')}")
            if social_bits:
                header_lines.append(' | '.join(social_bits))
            header = '\n'.join([h for h in header_lines if h])
            skills_text = ''
            skills = (resume.get('skills') or {}).get('technical') or []
            if skills:
                skills_text = 'SKILLS\n- ' + '\n- '.join(skills[:20])
            resume_content = '\n\n'.join([h for h in [header, skills_text] if h]) or ''
        
        # Initialize tailor
        tailor = EnhancedResumeTailor()
        
        # Tailor the resume
        tailoring_result = tailor.tailor_resume(
            resume_content, 
            job_analysis, 
            job_description["description"]
        )
        
        # Create tailored resume record
        tailored_resume_id = str(uuid.uuid4())
        tailored_resume_record = {
            "id": tailored_resume_id,
            "user_id": "default_user",
            "original_resume_id": request.resume_id,
            "job_description_id": request.job_description_id,
            "tailored_content": tailoring_result.tailored_resume,
            "match_score": tailoring_result.match_score,
            "skills_highlighted": tailoring_result.skills_highlighted,
            "keywords_added": tailoring_result.keywords_added,
            "sections_modified": tailoring_result.sections_modified,
            "changes_made": tailoring_result.changes_made,
            "created_at": datetime.now().isoformat(),
            "status": "completed"
        }
        
        # Save tailored resume to database
        db_result = supabase.table("tailored_resumes").insert(tailored_resume_record).execute()
        
        if not db_result.data:
            raise HTTPException(status_code=500, detail="Failed to save tailored resume")

        # Auto-generate a PDF for immediate download convenience
        try:
            generator = ResumeGenerator()
            generated_resume = generator.generate_resume(
                tailored_resume_record,
                format_type='pdf',
                template='professional'
            )
            # Save generated resume to database
            gen_db_result = supabase.table("generated_resumes").insert({
                "id": generated_resume.id,
                "user_id": generated_resume.user_id,
                "original_resume_id": generated_resume.original_resume_id,
                "job_description_id": generated_resume.job_description_id,
                "tailored_resume_id": generated_resume.tailored_resume_id,
                "generated_content": generated_resume.generated_content,
                "format_type": generated_resume.format_type,
                "file_name": generated_resume.file_name,
                "file_size": generated_resume.file_size,
                "generation_date": generated_resume.generation_date,
                "status": generated_resume.status
            }).execute()
            generated_resume_id = generated_resume.id if gen_db_result.data else None
        except Exception as gen_err:
            print(f"Auto-generation failed: {gen_err}")
            generated_resume_id = None
        
        # Generate insights
        insights = {
            "summary": f"Resume tailored for {job_description['title']} at {job_description['company'] or 'Unknown Company'}",
            "match_score": tailoring_result.match_score,
            "skills_added": len(tailoring_result.skills_highlighted),
            "keywords_added": len(tailoring_result.keywords_added),
            "sections_modified": len(tailoring_result.sections_modified),
            "improvement_areas": tailoring_result.sections_modified,
            "recommendations": _generate_recommendations(tailoring_result),
            "generated_resume_id": generated_resume_id,
            "download_url": f"/api/generated-resumes/{generated_resume_id}/download" if generated_resume_id else None
        }
        
        return TailoringResponse(
            tailored_resume=TailoredResume(**tailored_resume_record),
            insights=insights
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Job Search endpoint
@app.post("/api/jobs/search", response_model=List[JobListing])
async def search_jobs(query: JobSearchQuery):
    try:
        results: List[JobListing] = []
        # Provider 1: Remotive (no API key required)
        remotive_params = {
            'search': query.keyword,
            'limit': query.per_page,
            'page': query.page
        }
        if query.location:
            remotive_params['location'] = query.location
        remotive_resp = requests.get('https://remotive.com/api/remote-jobs', params=remotive_params, timeout=15)
        if remotive_resp.ok:
            data = remotive_resp.json()
            for item in data.get('jobs', [])[: query.per_page]:
                posted_at = item.get('publication_date')
                if query.posted_within_days:
                    try:
                        from datetime import datetime
                        dt = datetime.fromisoformat(posted_at.replace('Z', '+00:00')) if posted_at else None
                        if dt:
                            if (datetime.utcnow() - dt.replace(tzinfo=None)) > timedelta(days=query.posted_within_days):
                                continue
                    except Exception:
                        pass
                results.append(JobListing(
                    id=str(item.get('id') or item.get('url')),
                    title=item.get('title', ''),
                    company=item.get('company_name'),
                    location=item.get('candidate_required_location'),
                    description=item.get('description'),
                    url=item.get('url', ''),
                    source='remotive',
                    salary=item.get('salary'),
                    posted_at=posted_at
                ))

        # Provider 2 (optional): Adzuna if keys present
        adzuna_app_id = os.getenv('ADZUNA_APP_ID')
        adzuna_app_key = os.getenv('ADZUNA_APP_KEY')
        if adzuna_app_id and adzuna_app_key:
            country = os.getenv('ADZUNA_COUNTRY', 'us')
            endpoint = f"https://api.adzuna.com/v1/api/jobs/{country}/search/{query.page}"
            adzuna_params = {
                'app_id': adzuna_app_id,
                'app_key': adzuna_app_key,
                'results_per_page': query.per_page,
                'what': query.keyword,
                'where': query.location or '',
                'max_days_old': query.posted_within_days or 7,
            }
            adz_resp = requests.get(endpoint, params=adzuna_params, timeout=15)
            if adz_resp.ok:
                data = adz_resp.json()
                for it in data.get('results', []):
                    results.append(JobListing(
                        id=str(it.get('id')),
                        title=it.get('title', ''),
                        company=(it.get('company') or {}).get('display_name'),
                        location=(it.get('location') or {}).get('display_name'),
                        description=it.get('description'),
                        url=it.get('redirect_url', ''),
                        source='adzuna',
                        salary=str(it.get('salary_min')) + '-' + str(it.get('salary_max')) if it.get('salary_min') else None,
                        posted_at=it.get('created')
                    ))

        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/tailored-resumes", response_model=List[TailoredResume])
async def get_tailored_resumes():
    try:
        result = supabase.table("tailored_resumes").select("*").eq("user_id", "default_user").order("created_at", desc=True).execute()
        # Use the custom from_db_row method to handle data cleaning
        return [TailoredResume.from_db_row(row) for row in result.data]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/tailored-resumes/{tailored_resume_id}", response_model=TailoredResume)
async def get_tailored_resume(tailored_resume_id: str):
    try:
        result = supabase.table("tailored_resumes").select("*").eq("id", tailored_resume_id).eq("user_id", "default_user").execute()
        if not result.data:
            raise HTTPException(status_code=404, detail="Tailored resume not found")
        return TailoredResume.from_db_row(result.data[0])
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Resume Generation endpoints
@app.post("/api/generate-resume", response_model=GenerationResponse)
async def generate_resume(request: GenerationRequest):
    try:
        # Get tailored resume
        tailored_result = supabase.table("tailored_resumes").select("*").eq("id", request.tailored_resume_id).eq("user_id", "default_user").execute()
        if not tailored_result.data:
            raise HTTPException(status_code=404, detail="Tailored resume not found")
        
        tailored_resume = tailored_result.data[0]
        
        # Initialize generator
        generator = ResumeGenerator()
        
        # Generate resume
        generated_resume = generator.generate_resume(
            tailored_resume, 
            request.format_type, 
            request.template
        )
        
        # Save generated resume to database
        db_result = supabase.table("generated_resumes").insert({
            "id": generated_resume.id,
            "user_id": generated_resume.user_id,
            "original_resume_id": generated_resume.original_resume_id,
            "job_description_id": generated_resume.job_description_id,
            "tailored_resume_id": generated_resume.tailored_resume_id,
            "generated_content": generated_resume.generated_content,
            "format_type": generated_resume.format_type,
            "file_name": generated_resume.file_name,
            "file_size": generated_resume.file_size,
            "generation_date": generated_resume.generation_date,
            "status": generated_resume.status
        }).execute()
        
        if not db_result.data:
            raise HTTPException(status_code=500, detail="Failed to save generated resume")
        
        # Generate insights
        insights = {
            "summary": f"Resume generated in {request.format_type.upper()} format using {request.template} template",
            "format_type": request.format_type,
            "template_used": request.template,
            "file_size": generated_resume.file_size,
            "generation_time": datetime.now().isoformat(),
            "download_ready": True,
            "formats_available": generator.supported_formats
        }
        
        return GenerationResponse(
            generated_resume=GeneratedResume(**generated_resume.__dict__),
            insights=insights
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/generated-resumes", response_model=List[GeneratedResume])
async def get_generated_resumes():
    try:
        result = supabase.table("generated_resumes").select("*").eq("user_id", "default_user").order("generation_date", desc=True).execute()
        return result.data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/generated-resumes/{generated_resume_id}", response_model=GeneratedResume)
async def get_generated_resume(generated_resume_id: str):
    try:
        result = supabase.table("generated_resumes").select("*").eq("id", generated_resume_id).eq("user_id", "default_user").execute()
        if not result.data:
            raise HTTPException(status_code=404, detail="Generated resume not found")
        return result.data[0]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/generated-resumes/{generated_resume_id}/download")
async def download_generated_resume(generated_resume_id: str):
    try:
        result = supabase.table("generated_resumes").select("*").eq("id", generated_resume_id).eq("user_id", "default_user").execute()
        if not result.data:
            raise HTTPException(status_code=404, detail="Generated resume not found")
        
        generated_resume = result.data[0]
        
        # Return the generated content as a downloadable file
        from fastapi.responses import Response
        import base64
        
        # Handle different file types
        if generated_resume["format_type"] == "pdf":
            # PDF files are stored as base64, decode them
            try:
                pdf_content = base64.b64decode(generated_resume["generated_content"])
                return Response(
                    content=pdf_content,
                    media_type="application/pdf",
                    headers={
                        "Content-Disposition": f"attachment; filename={generated_resume['file_name']}"
                    }
                )
            except Exception as e:
                print(f"Error decoding PDF: {e}")
                # Fallback to text
                return Response(
                    content=generated_resume["generated_content"],
                    media_type="text/plain",
                    headers={
                        "Content-Disposition": f"attachment; filename={generated_resume['file_name']}"
                    }
                )
        elif generated_resume["format_type"] == "html":
            return Response(
                content=generated_resume["generated_content"],
                media_type="text/html",
                headers={
                    "Content-Disposition": f"attachment; filename={generated_resume['file_name']}"
                }
            )
        else:
            # TXT and DOCX
            return Response(
                content=generated_resume["generated_content"],
                media_type="application/octet-stream",
                headers={
                    "Content-Disposition": f"attachment; filename={generated_resume['file_name']}"
                }
            )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def _generate_recommendations(tailoring_result) -> List[str]:
    """Generate recommendations based on tailoring results"""
    recommendations = []
    
    if tailoring_result.match_score < 70:
        recommendations.append("Consider adding more relevant technical skills to improve match score")
    
    if len(tailoring_result.skills_highlighted) < 3:
        recommendations.append("Add more skills from the job description to your resume")
    
    if 'experience' not in tailoring_result.sections_modified:
        recommendations.append("Enhance your experience section with job-relevant keywords")
    
    if 'summary' not in tailoring_result.sections_modified:
        recommendations.append("Update your summary to include key job requirements")
    
    return recommendations

# ATS Compliance Scanning endpoints
@app.post("/api/ats-scan", response_model=ATSResponse)
async def scan_ats_compliance(request: ATSScanRequest):
    try:
        # Get tailored resume
        tailored_result = supabase.table("tailored_resumes").select("*").eq("id", request.tailored_resume_id).eq("user_id", "default_user").execute()
        if not tailored_result.data:
            raise HTTPException(status_code=404, detail="Tailored resume not found")
        
        tailored_resume = tailored_result.data[0]
        
        # Initialize ATS scanner
        scanner = ATSScanner()
        
        # Scan resume for ATS compliance
        ats_result = scanner.scan_resume(tailored_resume)
        
        # Save ATS scan result to database
        db_result = supabase.table("ats_scans").insert({
            "id": ats_result.id,
            "user_id": ats_result.user_id,
            "tailored_resume_id": ats_result.tailored_resume_id,
            "overall_score": ats_result.overall_score,
            "compliance_issues": ats_result.compliance_issues,
            "recommendations": ats_result.recommendations,
            "keyword_density": ats_result.keyword_density,
            "section_completeness": ats_result.section_completeness,
            "formatting_score": ats_result.formatting_score,
            "readability_score": ats_result.readability_score,
            "ats_friendly_score": ats_result.ats_friendly_score,
            "scan_date": ats_result.scan_date,
            "status": ats_result.status
        }).execute()
        
        if not db_result.data:
            raise HTTPException(status_code=500, detail="Failed to save ATS scan result")
        
        # Generate insights
        insights = {
            "summary": f"ATS compliance scan completed with {ats_result.overall_score}% overall score",
            "overall_score": ats_result.overall_score,
            "issues_found": len(ats_result.compliance_issues),
            "recommendations_count": len(ats_result.recommendations),
            "compliance_level": _get_compliance_level(ats_result.overall_score),
            "critical_issues": [issue for issue in ats_result.compliance_issues if issue.get('severity') == 'high'],
            "scan_time": datetime.now().isoformat()
        }
        
        return ATSResponse(
            ats_result=ATSComplianceResult(**ats_result.__dict__),
            insights=insights
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/ats-scans", response_model=List[ATSComplianceResult])
async def get_ats_scans():
    try:
        result = supabase.table("ats_scans").select("*").eq("user_id", "default_user").order("scan_date", desc=True).execute()
        return result.data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/ats-scans/{ats_scan_id}", response_model=ATSComplianceResult)
async def get_ats_scan(ats_scan_id: str):
    try:
        result = supabase.table("ats_scans").select("*").eq("id", ats_scan_id).eq("user_id", "default_user").execute()
        if not result.data:
            raise HTTPException(status_code=404, detail="ATS scan not found")
        return result.data[0]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def _get_compliance_level(score: float) -> str:
    """Get compliance level based on score"""
    if score >= 90:
        return "Excellent"
    elif score >= 80:
        return "Good"
    elif score >= 70:
        return "Fair"
    elif score >= 60:
        return "Poor"
    else:
        return "Critical"

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
