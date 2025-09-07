const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
  }
}

const handleResponse = async (response) => {
  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new ApiError(
      errorData.detail || `HTTP error! status: ${response.status}`,
      response.status
    );
  }
  return response.json();
};

// Resume API functions
export const uploadResume = async (formData) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/resumes/upload`, {
      method: 'POST',
      body: formData,
    });
    return await handleResponse(response);
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    throw new ApiError('Network error: Failed to upload resume', 0);
  }
};

export const getResumes = async () => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/resumes`);
    return await handleResponse(response);
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    throw new ApiError('Network error: Failed to fetch resumes', 0);
  }
};

export const getResume = async (resumeId) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/resumes/${resumeId}`);
    return await handleResponse(response);
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    throw new ApiError('Network error: Failed to fetch resume', 0);
  }
};

export const deleteResume = async (resumeId) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/resumes/${resumeId}`, {
      method: 'DELETE',
    });
    return await handleResponse(response);
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    throw new ApiError('Network error: Failed to delete resume', 0);
  }
};

// Job Description API functions
export const createJobDescription = async (jobData) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/job-descriptions`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(jobData),
    });
    return await handleResponse(response);
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    throw new ApiError('Network error: Failed to create job description', 0);
  }
};

export const getJobDescriptions = async () => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/job-descriptions`);
    return await handleResponse(response);
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    throw new ApiError('Network error: Failed to fetch job descriptions', 0);
  }
};

export const getJobDescription = async (jobId) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/job-descriptions/${jobId}`);
    return await handleResponse(response);
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    throw new ApiError('Network error: Failed to fetch job description', 0);
  }
};

export const deleteJobDescription = async (jobId) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/job-descriptions/${jobId}`, {
      method: 'DELETE',
    });
    return await handleResponse(response);
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    throw new ApiError('Network error: Failed to delete job description', 0);
  }
};

// Job Analysis API functions
export const analyzeJobDescription = async (jobId) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/job-descriptions/${jobId}/analyze`, {
      method: 'POST',
    });
    return await handleResponse(response);
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    throw new ApiError('Network error: Failed to analyze job description', 0);
  }
};

export const getJobAnalysis = async (jobId) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/job-descriptions/${jobId}/analysis`);
    return await handleResponse(response);
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    throw new ApiError('Network error: Failed to fetch job analysis', 0);
  }
};

export const getAllAnalyses = async () => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/analyses`);
    return await handleResponse(response);
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    throw new ApiError('Network error: Failed to fetch analyses', 0);
  }
};

// Resume Tailoring API functions
export const tailorResume = async (resumeId, jobDescriptionId) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/tailor-resume`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        resume_id: resumeId,
        job_description_id: jobDescriptionId
      }),
    });
    return await handleResponse(response);
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    throw new ApiError('Network error: Failed to tailor resume', 0);
  }
};

export const getTailoredResumes = async () => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/tailored-resumes`);
    return await handleResponse(response);
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    throw new ApiError('Network error: Failed to fetch tailored resumes', 0);
  }
};

export const getTailoredResume = async (tailoredResumeId) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/tailored-resumes/${tailoredResumeId}`);
    return await handleResponse(response);
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    throw new ApiError('Network error: Failed to fetch tailored resume', 0);
  }
};

// Resume Generation API functions
export const generateResume = async (tailoredResumeId, formatType = 'pdf', template = 'professional') => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/generate-resume`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        tailored_resume_id: tailoredResumeId,
        format_type: formatType,
        template: template
      }),
    });
    return await handleResponse(response);
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    throw new ApiError('Network error: Failed to generate resume', 0);
  }
};

export const getGeneratedResumes = async () => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/generated-resumes`);
    return await handleResponse(response);
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    throw new ApiError('Network error: Failed to fetch generated resumes', 0);
  }
};

export const getGeneratedResume = async (generatedResumeId) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/generated-resumes/${generatedResumeId}`);
    return await handleResponse(response);
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    throw new ApiError('Network error: Failed to fetch generated resume', 0);
  }
};

export const downloadGeneratedResume = async (generatedResumeId) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/generated-resumes/${generatedResumeId}/download`);
    if (!response.ok) {
      throw new ApiError(`HTTP error! status: ${response.status}`, response.status);
    }
    
    // Create blob and download
    const blob = await response.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `resume_${generatedResumeId}.pdf`;
    document.body.appendChild(a);
    a.click();
    window.URL.revokeObjectURL(url);
    document.body.removeChild(a);
    
    return { success: true };
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    throw new ApiError('Network error: Failed to download resume', 0);
  }
};

// ATS Compliance Scanning API functions
export const scanATSCompliance = async (tailoredResumeId) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/ats-scan`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        tailored_resume_id: tailoredResumeId
      }),
    });
    return await handleResponse(response);
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    throw new ApiError('Network error: Failed to scan ATS compliance', 0);
  }
};

export const getATSScans = async () => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/ats-scans`);
    return await handleResponse(response);
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    throw new ApiError('Network error: Failed to fetch ATS scans', 0);
  }
};

export const getATSScan = async (atsScanId) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/ats-scans/${atsScanId}`);
    return await handleResponse(response);
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    throw new ApiError('Network error: Failed to fetch ATS scan', 0);
  }
};

// Job Search API
export const searchJobs = async ({ keyword, location, posted_within_days = 7, page = 1, per_page = 50 }) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/jobs/search`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ keyword, location, posted_within_days, page, per_page })
    });
    return await handleResponse(response);
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    throw new ApiError('Network error: Failed to search jobs', 0);
  }
};

export const saveJob = async (job) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/jobs/save`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ job })
    });
    return await handleResponse(response);
  } catch (error) {
    if (error instanceof ApiError) throw error;
    throw new ApiError('Network error: Failed to save job', 0);
  }
};

export const getSavedJobs = async () => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/jobs/saved`);
    return await handleResponse(response);
  } catch (error) {
    if (error instanceof ApiError) throw error;
    throw new ApiError('Network error: Failed to fetch saved jobs', 0);
  }
};

export const applyJob = async (job, application_status = 'applied') => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/jobs/apply`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ job, application_status })
    });
    return await handleResponse(response);
  } catch (error) {
    if (error instanceof ApiError) throw error;
    throw new ApiError('Network error: Failed to apply job', 0);
  }
};

export const getAppliedJobs = async () => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/jobs/applied`);
    return await handleResponse(response);
  } catch (error) {
    if (error instanceof ApiError) throw error;
    throw new ApiError('Network error: Failed to fetch applied jobs', 0);
  }
};

export const markInterview = async (job) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/jobs/interview`, {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ job })
    });
    return await handleResponse(response);
  } catch (error) {
    if (error instanceof ApiError) throw error;
    throw new ApiError('Network error: Failed to mark interview', 0);
  }
};

export const getInterviews = async () => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/jobs/interviews`);
    return await handleResponse(response);
  } catch (error) {
    if (error instanceof ApiError) throw error;
    throw new ApiError('Network error: Failed to fetch interviews', 0);
  }
};

export const markOffer = async (job) => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/jobs/offer`, {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ job })
    });
    return await handleResponse(response);
  } catch (error) {
    if (error instanceof ApiError) throw error;
    throw new ApiError('Network error: Failed to mark offer', 0);
  }
};

export const getOffers = async () => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/jobs/offers`);
    return await handleResponse(response);
  } catch (error) {
    if (error instanceof ApiError) throw error;
    throw new ApiError('Network error: Failed to fetch offers', 0);
  }
};