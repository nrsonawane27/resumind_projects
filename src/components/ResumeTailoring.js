import React, { useState, useEffect } from 'react';
import { 
  Scissors, 
  Target, 
  TrendingUp, 
  CheckCircle, 
  AlertCircle, 
  Loader,
  FileText,
  Briefcase,
  X,
  Eye,
  Shield
} from 'lucide-react';
import { tailorResume, getTailoredResumes, getResumes, getJobDescriptions } from '../services/api';
import ResumeGeneration from './ResumeGeneration';
import ATSComplianceScanner from './ATSComplianceScanner';

const ResumeTailoring = ({ onClose, preselectedJobId }) => {
  const [resumes, setResumes] = useState([]);
  const [jobDescriptions, setJobDescriptions] = useState([]);
  const [selectedResume, setSelectedResume] = useState('');
  const [selectedJob, setSelectedJob] = useState('');
  const [tailoring, setTailoring] = useState(false);
  const [tailoredResumes, setTailoredResumes] = useState([]);
  const [error, setError] = useState('');
  const [showGeneration, setShowGeneration] = useState(false);
  const [showATSScanner, setShowATSScanner] = useState(false);
  const [selectedTailoredResumeId, setSelectedTailoredResumeId] = useState(null);

  useEffect(() => {
    fetchTailoredResumes();
    fetchResumesAndJobs();
    // Set preselected job if provided
    if (preselectedJobId) {
      setSelectedJob(preselectedJobId);
    }
  }, [preselectedJobId]);

  const fetchResumesAndJobs = async () => {
    try {
      console.log('Fetching resumes and job descriptions...');
      const [resumesData, jobsData] = await Promise.all([
        getResumes(),
        getJobDescriptions()
      ]);
      console.log('Resumes data:', resumesData);
      console.log('Jobs data:', jobsData);
      setResumes(resumesData);
      setJobDescriptions(jobsData);
    } catch (err) {
      console.error('Error fetching data:', err);
    }
  };

  const fetchTailoredResumes = async () => {
    try {
      const data = await getTailoredResumes();
      setTailoredResumes(data);
    } catch (err) {
      console.error('Error fetching tailored resumes:', err);
    }
  };

  const handleTailorResume = async () => {
    if (!selectedResume || !selectedJob) {
      setError('Please select both a resume and a job description');
      return;
    }

    try {
      setTailoring(true);
      setError('');
      
      const result = await tailorResume(selectedResume, selectedJob);
      
      // Add to tailored resumes list
      setTailoredResumes(prev => [result.tailored_resume, ...prev]);
      
      // Show success message
      alert('Resume tailored successfully!');
      
    } catch (err) {
      setError(err.message || 'Failed to tailor resume. Please try again.');
    } finally {
      setTailoring(false);
    }
  };

  const getMatchScoreColor = (score) => {
    if (score >= 80) return 'text-green-600 bg-green-100';
    if (score >= 60) return 'text-yellow-600 bg-yellow-100';
    return 'text-red-600 bg-red-100';
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric'
    });
  };

  return (
    <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
      <div className="relative top-10 mx-auto p-5 border w-full max-w-6xl shadow-lg rounded-md bg-white">
        <div className="mt-3">
          {/* Header */}
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center">
              <Scissors className="h-8 w-8 text-primary-600 mr-3" />
              <div>
                <h3 className="text-2xl font-bold text-gray-900">Resume Tailoring</h3>
                <p className="text-sm text-gray-500">Automatically tailor your resume to match job requirements</p>
              </div>
            </div>
            <button
              onClick={onClose}
              className="text-gray-400 hover:text-gray-600"
            >
              <X className="h-6 w-6" />
            </button>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            {/* Tailoring Form */}
            <div className="space-y-6">
              <h4 className="text-lg font-semibold text-gray-900">Create Tailored Resume</h4>
              
              {/* Resume Selection */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Select Resume
                </label>
                <select
                  value={selectedResume}
                  onChange={(e) => setSelectedResume(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500"
                >
                  <option value="">Choose a resume...</option>
                  {resumes.map((resume) => (
                    <option key={resume.id} value={resume.id}>
                      {resume.filename}
                    </option>
                  ))}
                </select>
              </div>

              {/* Job Description Selection */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Select Job Description
                </label>
                <select
                  value={selectedJob}
                  onChange={(e) => setSelectedJob(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500"
                >
                  <option value="">Choose a job description...</option>
                  {jobDescriptions.map((job) => (
                    <option key={job.id} value={job.id}>
                      {job.title} - {job.company || 'Unknown Company'}
                    </option>
                  ))}
                </select>
              </div>

              {/* Error Message */}
              {error && (
                <div className="p-3 bg-red-50 border border-red-200 rounded-md">
                  <div className="flex">
                    <AlertCircle className="h-5 w-5 text-red-400 mr-2" />
                    <p className="text-sm text-red-800">{error}</p>
                  </div>
                </div>
              )}

              {/* Tailor Button */}
              <button
                onClick={handleTailorResume}
                disabled={tailoring || !selectedResume || !selectedJob}
                className="w-full inline-flex items-center justify-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {tailoring ? (
                  <>
                    <Loader className="h-4 w-4 mr-2 animate-spin" />
                    Tailoring Resume...
                  </>
                ) : (
                  <>
                    <Scissors className="h-4 w-4 mr-2" />
                    Tailor Resume
                  </>
                )}
              </button>
            </div>

            {/* Tailored Resumes List */}
            <div className="space-y-6">
              <h4 className="text-lg font-semibold text-gray-900">Tailored Resumes</h4>
              
              {tailoredResumes.length === 0 ? (
                <div className="text-center py-8">
                  <FileText className="mx-auto h-12 w-12 text-gray-400" />
                  <h3 className="mt-2 text-sm font-medium text-gray-900">No tailored resumes</h3>
                  <p className="mt-1 text-sm text-gray-500">Create your first tailored resume above.</p>
                </div>
              ) : (
                <div className="space-y-4">
                  {tailoredResumes.map((tailoredResume) => (
                    <div key={tailoredResume.id} className="bg-gray-50 p-4 rounded-lg border">
                      <div className="flex items-start justify-between">
                        <div className="flex-1">
                          <div className="flex items-center mb-2">
                            <FileText className="h-5 w-5 text-primary-600 mr-2" />
                            <h5 className="font-medium text-gray-900">
                              Tailored Resume
                            </h5>
                            <span className={`ml-2 px-2 py-1 rounded-full text-xs font-medium ${getMatchScoreColor(tailoredResume.match_score)}`}>
                              {tailoredResume.match_score}% Match
                            </span>
                          </div>
                          
                          <div className="text-sm text-gray-600 space-y-1">
                            <div className="flex items-center">
                              <Briefcase className="h-4 w-4 mr-1" />
                              <span>Created {formatDate(tailoredResume.created_at)}</span>
                            </div>
                            
                            <div className="flex items-center space-x-4 text-xs">
                              <span className="flex items-center">
                                <CheckCircle className="h-3 w-3 mr-1 text-green-500" />
                                {tailoredResume.skills_highlighted.length} skills added
                              </span>
                              <span className="flex items-center">
                                <Target className="h-3 w-3 mr-1 text-blue-500" />
                                {tailoredResume.keywords_added.length} keywords added
                              </span>
                              <span className="flex items-center">
                                <TrendingUp className="h-3 w-3 mr-1 text-purple-500" />
                                {tailoredResume.sections_modified.length} sections modified
                              </span>
                            </div>
                          </div>
                        </div>
                        
                        <div className="flex space-x-2 ml-4">
                          <button 
                            onClick={() => {
                              setSelectedTailoredResumeId(tailoredResume.id);
                              setShowGeneration(true);
                            }}
                            className="p-2 text-gray-400 hover:text-gray-600"
                            title="Generate Resume"
                          >
                            <FileText className="h-4 w-4" />
                          </button>
                          <button 
                            onClick={() => {
                              setSelectedTailoredResumeId(tailoredResume.id);
                              setShowATSScanner(true);
                            }}
                            className="p-2 text-gray-400 hover:text-gray-600"
                            title="Scan ATS Compliance"
                          >
                            <Shield className="h-4 w-4" />
                          </button>
                          <button className="p-2 text-gray-400 hover:text-gray-600" title="View Details">
                            <Eye className="h-4 w-4" />
                          </button>
                        </div>
                      </div>
                      
                      {/* Skills Added */}
                      {tailoredResume.skills_highlighted.length > 0 && (
                        <div className="mt-3">
                          <p className="text-xs font-medium text-gray-700 mb-1">Skills Added:</p>
                          <div className="flex flex-wrap gap-1">
                            {tailoredResume.skills_highlighted.slice(0, 5).map((skill, index) => (
                              <span
                                key={index}
                                className="px-2 py-1 bg-green-100 text-green-800 text-xs rounded-full"
                              >
                                {skill}
                              </span>
                            ))}
                            {tailoredResume.skills_highlighted.length > 5 && (
                              <span className="px-2 py-1 bg-gray-100 text-gray-600 text-xs rounded-full">
                                +{tailoredResume.skills_highlighted.length - 5} more
                              </span>
                            )}
                          </div>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>

          {/* Action Buttons */}
          <div className="mt-8 flex justify-end space-x-3">
            <button
              onClick={onClose}
              className="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
            >
              Close
            </button>
          </div>
        </div>
      </div>

      {/* Resume Generation Modal */}
      {showGeneration && selectedTailoredResumeId && (
        <ResumeGeneration
          tailoredResumeId={selectedTailoredResumeId}
          onClose={() => {
            setShowGeneration(false);
            setSelectedTailoredResumeId(null);
          }}
        />
      )}

      {/* ATS Compliance Scanner Modal */}
      {showATSScanner && selectedTailoredResumeId && (
        <ATSComplianceScanner
          tailoredResumeId={selectedTailoredResumeId}
          onClose={() => {
            setShowATSScanner(false);
            setSelectedTailoredResumeId(null);
          }}
        />
      )}
    </div>
  );
};

export default ResumeTailoring;
