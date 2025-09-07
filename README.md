# Resumind - Resume Tailoring Platform

A modern, AI-powered resume tailoring platform built with React.js, FastAPI, and Supabase.

## Features

- **User Story 1**: Upload existing resume to Resumind ✅
- **User Story 2**: Paste job description into Resumind ✅
- **User Story 3**: Automatic job description analysis ✅
- **User Story 4**: Automatic resume tailoring ✅
- **User Story 5**: Generate tailored resume versions ✅
- **User Story 6**: ATS compliance scanning ✅
- **User Story 7**: Preview and customization mode (Coming Soon)
- **User Story 8**: Multi-format export (Coming Soon)

## Tech Stack

- **Frontend**: React.js with Tailwind CSS
- **Backend**: Python FastAPI
- **Database**: Supabase (PostgreSQL)
- **Authentication**: Supabase Auth
- **File Storage**: Supabase Storage

## Setup Instructions

### Prerequisites

- Node.js (v16 or higher)
- Python (v3.8 or higher)
- Supabase account

### 1. Supabase Setup

1. Create a new project at [supabase.com](https://supabase.com)
2. Go to Settings > API to get your project URL and anon key
3. Run the SQL schema from `database/schema.sql` in your Supabase SQL editor
4. Create a storage bucket named `resume-files` and make it public

### 2. Backend Setup

```bash
cd backend
pip install -r requirements.txt
cp env.example .env
```

Edit `.env` file with your Supabase credentials:
```
SUPABASE_URL=your_supabase_url_here
SUPABASE_ANON_KEY=your_supabase_anon_key_here
```

Start the backend server:
```bash
python main.py
```

The API will be available at `http://localhost:8000`

### 3. Frontend Setup

```bash
npm install
```

Create `.env` file in the root directory:
```
REACT_APP_API_URL=http://localhost:8000
```

Start the development server:
```bash
npm start
```

The app will be available at `http://localhost:3000`

## API Endpoints

### Resumes

- `POST /api/resumes/upload` - Upload a resume file
- `GET /api/resumes` - Get all resumes for user
- `GET /api/resumes/{id}` - Get specific resume
- `DELETE /api/resumes/{id}` - Delete resume (Coming Soon)

### Job Descriptions

- `POST /api/job-descriptions` - Create a new job description
- `GET /api/job-descriptions` - Get all job descriptions for user
- `GET /api/job-descriptions/{id}` - Get specific job description
- `DELETE /api/job-descriptions/{id}` - Delete job description

### Job Analysis

- `POST /api/job-descriptions/{id}/analyze` - Analyze a job description
- `GET /api/job-descriptions/{id}/analysis` - Get analysis results for a job
- `GET /api/analyses` - Get all analyses

### Resume Tailoring

- `POST /api/tailor-resume` - Tailor a resume to match job requirements
- `GET /api/tailored-resumes` - Get all tailored resumes
- `GET /api/tailored-resumes/{id}` - Get specific tailored resume

### Resume Generation

- `POST /api/generate-resume` - Generate a new resume version from tailored content
- `GET /api/generated-resumes` - Get all generated resumes
- `GET /api/generated-resumes/{id}` - Get specific generated resume
- `GET /api/generated-resumes/{id}/download` - Download generated resume file

### ATS Compliance Scanning

- `POST /api/ats-scan` - Scan resume for ATS compliance
- `GET /api/ats-scans` - Get all ATS scan results
- `GET /api/ats-scans/{id}` - Get specific ATS scan result

## Database Schema

The database includes tables for:
- `resumes` - Store resume metadata and file references
- `job_descriptions` - Store job posting data
- `job_analyses` - Store AI analysis results
- `tailored_resumes` - Store AI-generated tailored resume versions
- `generated_resumes` - Store generated resume files in multiple formats
- `ats_scans` - Store ATS compliance scan results and recommendations

## User Story 1 Implementation

✅ **Upload my existing resume to Resumind**

**Goal**: Start the process of tailoring my resume for job applications without manual re-entry.

**Features Implemented**:
- File upload with drag & drop interface
- Support for PDF, DOCX, and TXT files
- File validation (type and size)
- Supabase storage integration
- Resume metadata storage
- Clean, professional UI matching the design requirements
- Resume cards display with file information
- Upload progress and error handling

**Backend**: FastAPI endpoint with file validation and Supabase integration
**Frontend**: React components with Tailwind CSS styling
**Database**: PostgreSQL schema with proper indexing and RLS policies

## User Story 2 Implementation

✅ **Paste a job description into Resumind**

**Goal**: Enable the platform to analyze the required qualifications and skills for my target job.

**Features Implemented**:
- Job description input form with auto-parsing
- Support for title, company, description, and requirements
- Smart paste functionality that auto-extracts job title and company
- Professional job description cards with preview
- Full CRUD operations (Create, Read, Update, Delete)
- Tabbed navigation between Resumes and Job Descriptions
- User Stories progress tracking dashboard
- Clean, professional UI matching the design requirements

**Backend**: FastAPI endpoints for job description management
**Frontend**: React components with intelligent form parsing
**Database**: PostgreSQL schema with job_descriptions table

## User Story 3 Implementation

✅ **Have Resumind automatically analyze and highlight key points from job description**

**Goal**: Easily identify which skills and experiences are most valued by the employer.

**Features Implemented**:
- AI-powered job description analysis using NLP and machine learning
- Technical skills extraction (programming languages, frameworks, databases, cloud platforms, tools)
- Soft skills identification and categorization
- Key requirements and responsibilities extraction
- Experience level analysis (Entry, Mid, Senior)
- Education requirements parsing
- Readability scoring and text analysis
- Key phrases and keywords extraction using TF-IDF
- Skill priority scoring and ranking
- Comprehensive analysis results display
- Real-time analysis progress indicators
- Professional analysis results modal with detailed insights

**Backend**: Advanced NLP analysis service with scikit-learn, NLTK, and text processing
**Frontend**: Interactive analysis results display with skill categorization and insights
**Database**: Job analyses table with JSONB storage for flexible data structure

## User Story 4 Implementation

✅ **Have my resume automatically tailored by Resumind to match job description requirements**

**Goal**: Make my application more relevant and improve my chances of standing out.

**Features Implemented**:
- AI-powered resume tailoring using advanced NLP and pattern matching
- Automatic skills extraction and addition from job requirements
- Keyword optimization and integration throughout resume sections
- Section-specific tailoring (summary, skills, experience, education)
- Match score calculation and improvement recommendations
- Skills highlighting and keyword addition tracking
- Professional tailoring interface with resume and job selection
- Tailored resume management and viewing system
- Real-time tailoring progress indicators
- Comprehensive tailoring insights and recommendations

**Backend**: Advanced resume tailoring service with intelligent content modification
**Frontend**: Interactive tailoring interface with selection and results display
**Database**: Tailored resumes table with detailed change tracking

## User Story 5 Implementation

✅ **Generate a new, tailored version of my resume**

**Goal**: Save time and ensure my resume is optimized for each application.

**Features Implemented**:
- Multi-format resume generation (PDF, DOCX, HTML, TXT)
- Professional, Modern, and Creative resume templates
- Intelligent content formatting and structure optimization
- File size optimization and download management
- Template-based styling with consistent formatting
- Generation progress tracking and status management
- Download-ready file generation with proper headers
- Comprehensive generation insights and metadata
- Integration with tailored resume data
- Professional file naming and organization

**Backend**: Advanced resume generator with template engine and format conversion
**Frontend**: Interactive generation interface with format and template selection
**Database**: Generated resumes table with file metadata and download tracking

## User Story 6 Implementation

✅ **Have my tailored resume automatically scanned for ATS compliance**

**Goal**: Ensure my resume passes through Applicant Tracking Systems and reaches human recruiters.

**Features Implemented**:
- Comprehensive ATS compliance scanning with multi-dimensional analysis
- Keyword density analysis and optimization recommendations
- Section completeness checking for required resume sections
- Formatting compatibility analysis for ATS systems
- Readability scoring and improvement suggestions
- ATS-friendly element detection and validation
- Compliance issue identification with severity levels
- Detailed recommendations for ATS optimization
- Overall compliance scoring with weighted algorithms
- Professional ATS scanning interface with results visualization
- Scan history tracking and comparison capabilities
- Real-time compliance feedback and improvement guidance

**Backend**: Advanced ATS scanner with comprehensive compliance analysis algorithms
**Frontend**: Interactive scanning interface with detailed results and recommendations
**Database**: ATS scans table with detailed compliance metrics and issue tracking

## Next Steps

The next user story to implement is:
**User Story 7**: Review and make final customizations to my new resume in preview mode

## Development Status

- [x] Project setup and configuration
- [x] User Story 1: Resume upload functionality
- [x] User Story 2: Job description input
- [x] User Story 3: Job description analysis
- [x] User Story 4: Resume tailoring
- [x] User Story 5: Resume generation
- [x] User Story 6: ATS compliance
- [ ] User Story 7: Preview mode
- [ ] User Story 8: Export functionality
