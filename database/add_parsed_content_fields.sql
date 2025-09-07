-- Migration to add parsed resume content fields to resumes table
-- This migration adds fields to store parsed resume content and personal information

-- Add new columns to resumes table
ALTER TABLE resumes 
ADD COLUMN IF NOT EXISTS parsed_content TEXT,
ADD COLUMN IF NOT EXISTS personal_info JSONB,
ADD COLUMN IF NOT EXISTS skills JSONB,
ADD COLUMN IF NOT EXISTS experience JSONB,
ADD COLUMN IF NOT EXISTS education JSONB;

-- Add comments for documentation
COMMENT ON COLUMN resumes.parsed_content IS 'Structured text content extracted from the resume file';
COMMENT ON COLUMN resumes.personal_info IS 'Extracted personal information (name, email, phone, etc.)';
COMMENT ON COLUMN resumes.skills IS 'Extracted skills organized by category';
COMMENT ON COLUMN resumes.experience IS 'Extracted work experience information';
COMMENT ON COLUMN resumes.education IS 'Extracted education information';

-- Create index on parsed_content for better search performance
CREATE INDEX IF NOT EXISTS idx_resumes_parsed_content ON resumes USING gin(to_tsvector('english', parsed_content));

-- Update the updated_at timestamp trigger
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Apply the trigger to resumes table
DROP TRIGGER IF EXISTS update_resumes_updated_at ON resumes;
CREATE TRIGGER update_resumes_updated_at
    BEFORE UPDATE ON resumes
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Saved and Applied Jobs tables
CREATE TABLE IF NOT EXISTS saved_jobs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id TEXT NOT NULL,
    job_id TEXT NOT NULL,
    title TEXT NOT NULL,
    company TEXT,
    location TEXT,
    url TEXT NOT NULL,
    source TEXT,
    salary TEXT,
    posted_at TIMESTAMP WITH TIME ZONE,
    description TEXT,
    saved_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS applied_jobs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id TEXT NOT NULL,
    job_id TEXT NOT NULL,
    title TEXT NOT NULL,
    company TEXT,
    location TEXT,
    url TEXT NOT NULL,
    source TEXT,
    salary TEXT,
    posted_at TIMESTAMP WITH TIME ZONE,
    description TEXT,
    application_status TEXT DEFAULT 'applied',
    applied_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- RLS Policies
ALTER TABLE saved_jobs ENABLE ROW LEVEL SECURITY;
ALTER TABLE applied_jobs ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can manage their saved jobs" ON saved_jobs
    USING (auth.uid()::text = user_id) WITH CHECK (auth.uid()::text = user_id);

CREATE POLICY "Users can manage their applied jobs" ON applied_jobs
    USING (auth.uid()::text = user_id) WITH CHECK (auth.uid()::text = user_id);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_saved_jobs_user ON saved_jobs(user_id);
CREATE INDEX IF NOT EXISTS idx_applied_jobs_user ON applied_jobs(user_id);

