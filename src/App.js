import React, { useState, useEffect } from 'react';
import { Upload, FileText, Plus, User, Settings, Briefcase, Scissors, Search } from 'lucide-react';
import ResumeUpload from './components/ResumeUpload';
import ResumeCard from './components/ResumeCard';
import JobDescriptionInput from './components/JobDescriptionInput';
import JobDescriptionCard from './components/JobDescriptionCard';
import JobAnalysisResults from './components/JobAnalysisResults';
import ResumeTailoring from './components/ResumeTailoring';
import JobSearch from './components/JobSearch';
import { getResumes, getJobDescriptions } from './services/api';

function App() {
  const [resumes, setResumes] = useState([]);
  const [jobDescriptions, setJobDescriptions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showUpload, setShowUpload] = useState(false);
  const [showJobInput, setShowJobInput] = useState(false);
  const [showAnalysis, setShowAnalysis] = useState(false);
  const [showTailoring, setShowTailoring] = useState(false);
  const [selectedJobId, setSelectedJobId] = useState(null);
  const [selectedJobForTailoring, setSelectedJobForTailoring] = useState(null);
  const [activeTab, setActiveTab] = useState('resumes');

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      setLoading(true);
      const [resumesData, jobsData] = await Promise.all([
        getResumes(),
        getJobDescriptions()
      ]);
      setResumes(resumesData);
      setJobDescriptions(jobsData);
    } catch (error) {
      console.error('Error fetching data:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleResumeUploaded = (newResume) => {
    setResumes(prev => [newResume, ...prev]);
    setShowUpload(false);
  };

  const handleJobDescriptionCreated = (newJob) => {
    setJobDescriptions(prev => [newJob, ...prev]);
    setShowJobInput(false);
  };

  const handleJobDescriptionDeleted = (jobId) => {
    setJobDescriptions(prev => prev.filter(job => job.id !== jobId));
  };

  const handleAnalysisComplete = (analysisResult) => {
    setSelectedJobId(analysisResult.analysis.job_description_id);
    setShowAnalysis(true);
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b border-gray-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-20 md:h-24">
            <div className="flex items-center py-2">
              <img src={`${process.env.PUBLIC_URL}/resumind-logo.png`} alt="" className="h-12 md:h-14 w-auto block object-contain" />
            </div>
            <div className="flex items-center space-x-4">
              <button className="p-2 text-gray-400 hover:text-gray-600">
                <User className="h-5 w-5" />
              </button>
              <button className="p-2 text-gray-400 hover:text-gray-600">
                <Settings className="h-5 w-5" />
              </button>
            </div>
          </div>
        </div>
      </header>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Navigation Tabs */}
        <div className="border-b border-gray-200 mb-8">
          <nav className="-mb-px flex space-x-8">
            <button
              onClick={() => setActiveTab('resumes')}
              className={`border-b-2 py-2 px-1 text-sm font-medium ${
                activeTab === 'resumes'
                  ? 'border-primary-500 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              My Resumes
            </button>
            <button
              onClick={() => setActiveTab('jobs')}
              className={`border-b-2 py-2 px-1 text-sm font-medium ${
                activeTab === 'jobs'
                  ? 'border-primary-500 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              Job Descriptions
            </button>
            <button
              onClick={() => setActiveTab('tailoring')}
              className={`border-b-2 py-2 px-1 text-sm font-medium ${
                activeTab === 'tailoring'
                  ? 'border-primary-500 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              Resume Tailoring
            </button>
            <button
              onClick={() => setActiveTab('jobsearch')}
              className={`border-b-2 py-2 px-1 text-sm font-medium ${
                activeTab === 'jobsearch'
                  ? 'border-primary-500 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              Job Search
            </button>
            <button
              onClick={() => setActiveTab('stories')}
              className={`border-b-2 py-2 px-1 text-sm font-medium ${
                activeTab === 'stories'
                  ? 'border-primary-500 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              User Stories
            </button>
          </nav>
        </div>

        {/* Main Content */}
        <div className="space-y-6">
          {/* Resumes Tab */}
          {activeTab === 'resumes' && (
            <>
              <div className="flex justify-between items-center">
                <h2 className="text-2xl font-semibold text-gray-900">My Resumes</h2>
                <button
                  onClick={() => setShowUpload(true)}
                  className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
                >
                  <Plus className="h-4 w-4 mr-2" />
                  Upload Resume
                </button>
              </div>

              {/* Resume Cards Grid */}
              {loading ? (
                <div className="flex justify-center items-center py-12">
                  <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
                </div>
              ) : resumes.length === 0 ? (
                <div className="text-center py-12">
                  <FileText className="mx-auto h-12 w-12 text-gray-400" />
                  <h3 className="mt-2 text-sm font-medium text-gray-900">No resumes uploaded</h3>
                  <p className="mt-1 text-sm text-gray-500">Get started by uploading your first resume.</p>
                  <div className="mt-6">
                    <button
                      onClick={() => setShowUpload(true)}
                      className="inline-flex items-center px-4 py-2 border border-transparent shadow-sm text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
                    >
                      <Upload className="h-4 w-4 mr-2" />
                      Upload Resume
                    </button>
                  </div>
                </div>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                  {resumes.map((resume) => (
                    <ResumeCard key={resume.id} resume={resume} onUpdate={fetchData} />
                  ))}
                </div>
              )}
            </>
          )}

          {/* Job Descriptions Tab */}
          {activeTab === 'jobs' && (
            <>
              <div className="flex justify-between items-center">
                <h2 className="text-2xl font-semibold text-gray-900">Job Descriptions</h2>
                <button
                  onClick={() => setShowJobInput(true)}
                  className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
                >
                  <Plus className="h-4 w-4 mr-2" />
                  Add Job Description
                </button>
              </div>

              {/* Job Description Cards Grid */}
              {loading ? (
                <div className="flex justify-center items-center py-12">
                  <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
                </div>
              ) : jobDescriptions.length === 0 ? (
                <div className="text-center py-12">
                  <Briefcase className="mx-auto h-12 w-12 text-gray-400" />
                  <h3 className="mt-2 text-sm font-medium text-gray-900">No job descriptions added</h3>
                  <p className="mt-1 text-sm text-gray-500">Get started by adding your first job description.</p>
                  <div className="mt-6">
                    <button
                      onClick={() => setShowJobInput(true)}
                      className="inline-flex items-center px-4 py-2 border border-transparent shadow-sm text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
                    >
                      <Briefcase className="h-4 w-4 mr-2" />
                      Add Job Description
                    </button>
                  </div>
                </div>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                  {jobDescriptions.map((job) => (
                    <JobDescriptionCard 
                      key={job.id} 
                      jobDescription={job} 
                      onUpdate={fetchData}
                      onDelete={handleJobDescriptionDeleted}
                      onAnalysisComplete={handleAnalysisComplete}
                    />
                  ))}
                </div>
              )}
            </>
          )}

          {/* Resume Tailoring Tab */}
          {activeTab === 'tailoring' && (
            <>
              <div className="flex justify-between items-center">
                <h2 className="text-2xl font-semibold text-gray-900">Resume Tailoring</h2>
                <button
                  onClick={() => setShowTailoring(true)}
                  className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
                >
                  <Plus className="h-4 w-4 mr-2" />
                  Tailor Resume
                </button>
              </div>

              <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
                <div className="text-center py-12">
                  <Scissors className="mx-auto h-12 w-12 text-gray-400" />
                  <h3 className="mt-2 text-sm font-medium text-gray-900">AI-Powered Resume Tailoring</h3>
                  <p className="mt-1 text-sm text-gray-500">
                    Automatically tailor your resume to match specific job requirements and improve your chances of getting noticed.
                  </p>
                  <div className="mt-6">
                    <button
                      onClick={() => setShowTailoring(true)}
                      className="inline-flex items-center px-4 py-2 border border-transparent shadow-sm text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
                    >
                      <Scissors className="h-4 w-4 mr-2" />
                      Start Tailoring
                    </button>
                  </div>
                </div>
              </div>
            </>
          )}

          {/* Job Search Tab */}
          {activeTab === 'jobsearch' && (
            <>
              <div className="flex justify-between items-center">
                <h2 className="text-2xl font-semibold text-gray-900">Job Search</h2>
              </div>

              <JobSearch />
            </>
          )}

          {/* User Stories Tab */}
          {activeTab === 'stories' && (
            <>
              <div className="flex justify-between items-center">
                <h2 className="text-2xl font-semibold text-gray-900">User Stories Progress</h2>
              </div>

              <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
                <div className="space-y-4">
                  <div className="flex items-center justify-between p-4 bg-green-50 border border-green-200 rounded-lg">
                    <div className="flex items-center">
                      <div className="w-6 h-6 bg-green-500 rounded-full flex items-center justify-center mr-3">
                        <span className="text-white text-sm font-bold">✓</span>
                      </div>
                      <div>
                        <h3 className="font-medium text-green-900">Upload my existing resume to Resumind</h3>
                        <p className="text-sm text-green-700">Start the process of tailoring my resume for job applications without manual re-entry.</p>
                      </div>
                    </div>
                    <span className="px-2 py-1 bg-green-100 text-green-800 text-xs font-medium rounded-full">Completed</span>
                  </div>

                  <div className="flex items-center justify-between p-4 bg-green-50 border border-green-200 rounded-lg">
                    <div className="flex items-center">
                      <div className="w-6 h-6 bg-green-500 rounded-full flex items-center justify-center mr-3">
                        <span className="text-white text-sm font-bold">✓</span>
                      </div>
                      <div>
                        <h3 className="font-medium text-green-900">Paste a job description into Resumind</h3>
                        <p className="text-sm text-green-700">Enable the platform to analyze the required qualifications and skills for my target job.</p>
                      </div>
                    </div>
                    <span className="px-2 py-1 bg-green-100 text-green-800 text-xs font-medium rounded-full">Completed</span>
                  </div>

                  <div className="flex items-center justify-between p-4 bg-yellow-50 border border-yellow-200 rounded-lg">
                    <div className="flex items-center">
                      <div className="w-6 h-6 bg-yellow-500 rounded-full flex items-center justify-center mr-3">
                        <span className="text-white text-sm font-bold">3</span>
                      </div>
                      <div>
                        <h3 className="font-medium text-yellow-900">Have Resumind automatically analyze and highlight key points from job description</h3>
                        <p className="text-sm text-yellow-700">Easily identify which skills and experiences are most valued by the employer.</p>
                      </div>
                    </div>
                    <span className="px-2 py-1 bg-yellow-100 text-yellow-800 text-xs font-medium rounded-full">Next</span>
                  </div>

                  <div className="flex items-center justify-between p-4 bg-gray-50 border border-gray-200 rounded-lg">
                    <div className="flex items-center">
                      <div className="w-6 h-6 bg-gray-300 rounded-full flex items-center justify-center mr-3">
                        <span className="text-gray-600 text-sm font-bold">4</span>
                      </div>
                      <div>
                        <h3 className="font-medium text-gray-700">Have my resume automatically tailored by Resumind to match job description requirements</h3>
                        <p className="text-sm text-gray-500">Make my application more relevant and improve my chances of standing out.</p>
                      </div>
                    </div>
                    <span className="px-2 py-1 bg-gray-100 text-gray-600 text-xs font-medium rounded-full">Pending</span>
                  </div>

                  <div className="flex items-center justify-between p-4 bg-gray-50 border border-gray-200 rounded-lg">
                    <div className="flex items-center">
                      <div className="w-6 h-6 bg-gray-300 rounded-full flex items-center justify-center mr-3">
                        <span className="text-gray-600 text-sm font-bold">5</span>
                      </div>
                      <div>
                        <h3 className="font-medium text-gray-700">Generate a new, tailored version of my resume</h3>
                        <p className="text-sm text-gray-500">Save time and ensure my resume is optimized for each application.</p>
                      </div>
                    </div>
                    <span className="px-2 py-1 bg-gray-100 text-gray-600 text-xs font-medium rounded-full">Pending</span>
                  </div>

                  <div className="flex items-center justify-between p-4 bg-gray-50 border border-gray-200 rounded-lg">
                    <div className="flex items-center">
                      <div className="w-6 h-6 bg-gray-300 rounded-full flex items-center justify-center mr-3">
                        <span className="text-gray-600 text-sm font-bold">6</span>
                      </div>
                      <div>
                        <h3 className="font-medium text-gray-700">Have my tailored resume automatically scanned for ATS compliance</h3>
                        <p className="text-sm text-gray-500">Ensure my resume will pass automated screening systems.</p>
                      </div>
                    </div>
                    <span className="px-2 py-1 bg-gray-100 text-gray-600 text-xs font-medium rounded-full">Pending</span>
                  </div>

                  <div className="flex items-center justify-between p-4 bg-gray-50 border border-gray-200 rounded-lg">
                    <div className="flex items-center">
                      <div className="w-6 h-6 bg-gray-300 rounded-full flex items-center justify-center mr-3">
                        <span className="text-gray-600 text-sm font-bold">7</span>
                      </div>
                      <div>
                        <h3 className="font-medium text-gray-700">Review and make final customizations to my new resume in preview mode</h3>
                        <p className="text-sm text-gray-500">Confirm it represents me accurately and professionally before submission.</p>
                      </div>
                    </div>
                    <span className="px-2 py-1 bg-gray-100 text-gray-600 text-xs font-medium rounded-full">Pending</span>
                  </div>

                  <div className="flex items-center justify-between p-4 bg-gray-50 border border-gray-200 rounded-lg">
                    <div className="flex items-center">
                      <div className="w-6 h-6 bg-gray-300 rounded-full flex items-center justify-center mr-3">
                        <span className="text-gray-600 text-sm font-bold">8</span>
                      </div>
                      <div>
                        <h3 className="font-medium text-gray-700">Download or export my finalized resume in multiple formats</h3>
                        <p className="text-sm text-gray-500">Submit my application easily to any employer or job portal.</p>
                      </div>
                    </div>
                    <span className="px-2 py-1 bg-gray-100 text-gray-600 text-xs font-medium rounded-full">Pending</span>
                  </div>
                </div>
              </div>
            </>
          )}
        </div>
      </div>

      {/* Upload Modal */}
      {showUpload && (
        <ResumeUpload
          onClose={() => setShowUpload(false)}
          onSuccess={handleResumeUploaded}
        />
      )}

      {/* Job Description Modal */}
      {showJobInput && (
        <JobDescriptionInput
          onClose={() => setShowJobInput(false)}
          onSuccess={handleJobDescriptionCreated}
        />
      )}

      {/* Job Analysis Results Modal */}
      {showAnalysis && selectedJobId && (
        <JobAnalysisResults
          jobId={selectedJobId}
          onClose={() => {
            setShowAnalysis(false);
            setSelectedJobId(null);
          }}
          onUseForTailoring={(jobId) => {
            setShowAnalysis(false);
            setSelectedJobId(null);
            setShowTailoring(true);
            // Store the selected job ID for tailoring
            setSelectedJobForTailoring(jobId);
          }}
        />
      )}

      {/* Resume Tailoring Modal */}
      {showTailoring && (
        <ResumeTailoring
          onClose={() => {
            setShowTailoring(false);
            setSelectedJobForTailoring(null);
          }}
          preselectedJobId={selectedJobForTailoring}
        />
      )}
    </div>
  );
}

export default App;
