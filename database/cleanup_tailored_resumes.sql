-- Clean up existing tailored resumes with invalid data format
-- Run this in your Supabase SQL Editor

-- Delete all existing tailored resumes to start fresh
DELETE FROM tailored_resumes WHERE user_id = 'default_user';

-- Optional: If you want to keep some data, you can update the changes_made field instead:
-- UPDATE tailored_resumes 
-- SET changes_made = '[]'::jsonb 
-- WHERE user_id = 'default_user' AND jsonb_typeof(changes_made) != 'array';
