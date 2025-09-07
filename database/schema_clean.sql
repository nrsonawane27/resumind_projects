-- Resumind Database Schema for Supabase (Clean Version)
-- Run this in your Supabase SQL Editor

-- Enable necessary extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Drop existing tables if they exist (to start fresh)
DROP TABLE IF EXISTS ats_scans CASCADE;
DROP TABLE IF EXISTS generated_resumes CASCADE;
DROP TABLE IF EXISTS tailored_resumes CASCADE;
DROP TABLE IF EXISTS job_analyses CASCADE;
DROP TABLE IF EXISTS job_descriptions CASCADE;
DROP TABLE IF EXISTS resumes CASCADE;

-- Create resumes table
CREATE TABLE resumes (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id TEXT NOT NULL,
    filename TEXT NOT NULL,
    file_url TEXT NOT NULL,
    upload_date TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    status TEXT DEFAULT 'uploaded',
    file_type TEXT NOT NULL,
    file_size INTEGER NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create job_descriptions table
CREATE TABLE job_descriptions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id TEXT NOT NULL,
    title TEXT NOT NULL,
    company TEXT,
    description TEXT NOT NULL,
    requirements TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create job_analyses table
CREATE TABLE job_analyses (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    job_description_id UUID REFERENCES job_descriptions(id),
    technical_skills JSONB,
    soft_skills JSONB,
    requirements JSONB,
    responsibilities JSONB,
    experience_level TEXT,
    education_requirements JSONB,
    key_phrases JSONB,
    readability_score JSONB,
    word_count INTEGER,
    sentence_count INTEGER,
    skill_priorities JSONB,
    analysis_date TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    status TEXT DEFAULT 'completed'
);

-- Create tailored_resumes table
CREATE TABLE tailored_resumes (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id TEXT NOT NULL,
    original_resume_id UUID REFERENCES resumes(id),
    job_description_id UUID REFERENCES job_descriptions(id),
    tailored_content TEXT NOT NULL,
    match_score FLOAT,
    skills_highlighted JSONB,
    keywords_added JSONB,
    sections_modified JSONB,
    changes_made JSONB,
    ats_score INTEGER,
    status TEXT DEFAULT 'completed',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create generated_resumes table
CREATE TABLE generated_resumes (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id TEXT NOT NULL,
    original_resume_id UUID REFERENCES resumes(id),
    job_description_id UUID REFERENCES job_descriptions(id),
    tailored_resume_id UUID REFERENCES tailored_resumes(id),
    generated_content TEXT NOT NULL,
    format_type TEXT NOT NULL,
    file_name TEXT NOT NULL,
    file_size INTEGER NOT NULL,
    generation_date TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    status TEXT DEFAULT 'completed',
    download_url TEXT
);

-- Create ats_scans table
CREATE TABLE ats_scans (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id TEXT NOT NULL,
    tailored_resume_id UUID REFERENCES tailored_resumes(id),
    overall_score FLOAT NOT NULL,
    compliance_issues JSONB,
    recommendations JSONB,
    keyword_density JSONB,
    section_completeness JSONB,
    formatting_score FLOAT,
    readability_score FLOAT,
    ats_friendly_score FLOAT,
    scan_date TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    status TEXT DEFAULT 'completed'
);

-- Create storage bucket for resume files
INSERT INTO storage.buckets (id, name, public) 
VALUES ('resume-files', 'resume-files', true)
ON CONFLICT (id) DO NOTHING;

-- Set up Row Level Security (RLS)
ALTER TABLE resumes ENABLE ROW LEVEL SECURITY;
ALTER TABLE job_descriptions ENABLE ROW LEVEL SECURITY;
ALTER TABLE job_analyses ENABLE ROW LEVEL SECURITY;
ALTER TABLE tailored_resumes ENABLE ROW LEVEL SECURITY;
ALTER TABLE generated_resumes ENABLE ROW LEVEL SECURITY;
ALTER TABLE ats_scans ENABLE ROW LEVEL SECURITY;

-- Create policies for resumes table
CREATE POLICY "Users can view their own resumes" ON resumes
    FOR SELECT USING (auth.uid()::text = user_id);

CREATE POLICY "Users can insert their own resumes" ON resumes
    FOR INSERT WITH CHECK (auth.uid()::text = user_id);

CREATE POLICY "Users can update their own resumes" ON resumes
    FOR UPDATE USING (auth.uid()::text = user_id);

CREATE POLICY "Users can delete their own resumes" ON resumes
    FOR DELETE USING (auth.uid()::text = user_id);

-- Create policies for job_descriptions table
CREATE POLICY "Users can view their own job descriptions" ON job_descriptions
    FOR SELECT USING (auth.uid()::text = user_id);

CREATE POLICY "Users can insert their own job descriptions" ON job_descriptions
    FOR INSERT WITH CHECK (auth.uid()::text = user_id);

CREATE POLICY "Users can update their own job descriptions" ON job_descriptions
    FOR UPDATE USING (auth.uid()::text = user_id);

CREATE POLICY "Users can delete their own job descriptions" ON job_descriptions
    FOR DELETE USING (auth.uid()::text = user_id);

-- Create policies for job_analyses table
CREATE POLICY "Users can view job analyses" ON job_analyses
    FOR SELECT USING (true);

CREATE POLICY "Users can insert job analyses" ON job_analyses
    FOR INSERT WITH CHECK (true);

CREATE POLICY "Users can update job analyses" ON job_analyses
    FOR UPDATE USING (true);

CREATE POLICY "Users can delete job analyses" ON job_analyses
    FOR DELETE USING (true);

-- Create policies for tailored_resumes table
CREATE POLICY "Users can view their own tailored resumes" ON tailored_resumes
    FOR SELECT USING (auth.uid()::text = user_id);

CREATE POLICY "Users can insert their own tailored resumes" ON tailored_resumes
    FOR INSERT WITH CHECK (auth.uid()::text = user_id);

CREATE POLICY "Users can update their own tailored resumes" ON tailored_resumes
    FOR UPDATE USING (auth.uid()::text = user_id);

CREATE POLICY "Users can delete their own tailored resumes" ON tailored_resumes
    FOR DELETE USING (auth.uid()::text = user_id);

-- Create policies for generated_resumes table
CREATE POLICY "Users can view their own generated resumes" ON generated_resumes
    FOR SELECT USING (auth.uid()::text = user_id);

CREATE POLICY "Users can insert their own generated resumes" ON generated_resumes
    FOR INSERT WITH CHECK (auth.uid()::text = user_id);

CREATE POLICY "Users can update their own generated resumes" ON generated_resumes
    FOR UPDATE USING (auth.uid()::text = user_id);

CREATE POLICY "Users can delete their own generated resumes" ON generated_resumes
    FOR DELETE USING (auth.uid()::text = user_id);

-- Create policies for ats_scans table
CREATE POLICY "Users can view their own ATS scans" ON ats_scans
    FOR SELECT USING (auth.uid()::text = user_id);

CREATE POLICY "Users can insert their own ATS scans" ON ats_scans
    FOR INSERT WITH CHECK (auth.uid()::text = user_id);

CREATE POLICY "Users can update their own ATS scans" ON ats_scans
    FOR UPDATE USING (auth.uid()::text = user_id);

CREATE POLICY "Users can delete their own ATS scans" ON ats_scans
    FOR DELETE USING (auth.uid()::text = user_id);

-- Create indexes for better performance
CREATE INDEX idx_resumes_user_id ON resumes(user_id);
CREATE INDEX idx_resumes_upload_date ON resumes(upload_date);
CREATE INDEX idx_job_descriptions_user_id ON job_descriptions(user_id);
CREATE INDEX idx_job_analyses_job_description_id ON job_analyses(job_description_id);
CREATE INDEX idx_job_analyses_analysis_date ON job_analyses(analysis_date);
CREATE INDEX idx_tailored_resumes_user_id ON tailored_resumes(user_id);
CREATE INDEX idx_tailored_resumes_original_resume_id ON tailored_resumes(original_resume_id);
CREATE INDEX idx_generated_resumes_user_id ON generated_resumes(user_id);
CREATE INDEX idx_generated_resumes_tailored_resume_id ON generated_resumes(tailored_resume_id);
CREATE INDEX idx_generated_resumes_generation_date ON generated_resumes(generation_date);
CREATE INDEX idx_ats_scans_user_id ON ats_scans(user_id);
CREATE INDEX idx_ats_scans_tailored_resume_id ON ats_scans(tailored_resume_id);
CREATE INDEX idx_ats_scans_scan_date ON ats_scans(scan_date);
