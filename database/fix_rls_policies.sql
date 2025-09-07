-- Fix RLS policies to allow default_user for testing
-- Run this in your Supabase SQL Editor

-- Drop existing policies
DROP POLICY IF EXISTS "Users can view their own resumes" ON resumes;
DROP POLICY IF EXISTS "Users can insert their own resumes" ON resumes;
DROP POLICY IF EXISTS "Users can update their own resumes" ON resumes;
DROP POLICY IF EXISTS "Users can delete their own resumes" ON resumes;

-- Create new policies that allow default_user
CREATE POLICY "Allow default_user access to resumes" ON resumes
    FOR ALL USING (user_id = 'default_user' OR auth.uid()::text = user_id);

-- Also fix other tables for consistency
DROP POLICY IF EXISTS "Users can view their own job descriptions" ON job_descriptions;
DROP POLICY IF EXISTS "Users can insert their own job descriptions" ON job_descriptions;
DROP POLICY IF EXISTS "Users can update their own job descriptions" ON job_descriptions;
DROP POLICY IF EXISTS "Users can delete their own job descriptions" ON job_descriptions;

CREATE POLICY "Allow default_user access to job_descriptions" ON job_descriptions
    FOR ALL USING (user_id = 'default_user' OR auth.uid()::text = user_id);

-- Fix tailored_resumes
DROP POLICY IF EXISTS "Users can view their own tailored resumes" ON tailored_resumes;
DROP POLICY IF EXISTS "Users can insert their own tailored resumes" ON tailored_resumes;
DROP POLICY IF EXISTS "Users can update their own tailored resumes" ON tailored_resumes;
DROP POLICY IF EXISTS "Users can delete their own tailored resumes" ON tailored_resumes;

CREATE POLICY "Allow default_user access to tailored_resumes" ON tailored_resumes
    FOR ALL USING (user_id = 'default_user' OR auth.uid()::text = user_id);

-- Fix generated_resumes
DROP POLICY IF EXISTS "Users can view their own generated resumes" ON generated_resumes;
DROP POLICY IF EXISTS "Users can insert their own generated resumes" ON generated_resumes;
DROP POLICY IF EXISTS "Users can update their own generated resumes" ON generated_resumes;
DROP POLICY IF EXISTS "Users can delete their own generated resumes" ON generated_resumes;

CREATE POLICY "Allow default_user access to generated_resumes" ON generated_resumes
    FOR ALL USING (user_id = 'default_user' OR auth.uid()::text = user_id);

-- Fix ats_scans
DROP POLICY IF EXISTS "Users can view their own ATS scans" ON ats_scans;
DROP POLICY IF EXISTS "Users can insert their own ATS scans" ON ats_scans;
DROP POLICY IF EXISTS "Users can update their own ATS scans" ON ats_scans;
DROP POLICY IF EXISTS "Users can delete their own ATS scans" ON ats_scans;

CREATE POLICY "Allow default_user access to ats_scans" ON ats_scans
    FOR ALL USING (user_id = 'default_user' OR auth.uid()::text = user_id);
