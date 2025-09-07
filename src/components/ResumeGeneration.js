import React, { useState, useEffect } from 'react';
import { 
  FileText, 
  Download, 
  Eye, 
  CheckCircle, 
  AlertCircle, 
  Loader,
  X,
  File,
  Calendar,
  HardDrive
} from 'lucide-react';
import { generateResume, getGeneratedResumes, downloadGeneratedResume } from '../services/api';

const ResumeGeneration = ({ tailoredResumeId, onClose }) => {
  const [formatType, setFormatType] = useState('pdf');
  const [template, setTemplate] = useState('professional');
  const [generating, setGenerating] = useState(false);
  const [generatedResumes, setGeneratedResumes] = useState([]);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchGeneratedResumes();
  }, []);

  const fetchGeneratedResumes = async () => {
    try {
      const data = await getGeneratedResumes();
      setGeneratedResumes(data);
    } catch (err) {
      console.error('Error fetching generated resumes:', err);
    }
  };

  const handleGenerateResume = async () => {
    if (!tailoredResumeId) {
      setError('No tailored resume selected');
      return;
    }

    try {
      setGenerating(true);
      setError('');
      
      const result = await generateResume(tailoredResumeId, formatType, template);
      
      // Add to generated resumes list
      setGeneratedResumes(prev => [result.generated_resume, ...prev]);
      
      // Show success message
      alert('Resume generated successfully!');
      
    } catch (err) {
      setError(err.message || 'Failed to generate resume. Please try again.');
    } finally {
      setGenerating(false);
    }
  };

  const handleDownload = async (generatedResumeId) => {
    try {
      await downloadGeneratedResume(generatedResumeId);
    } catch (err) {
      alert('Failed to download resume. Please try again.');
    }
  };

  const getFormatIcon = (format) => {
    switch (format) {
      case 'pdf': return '📄';
      case 'docx': return '📝';
      case 'html': return '🌐';
      case 'txt': return '📄';
      default: return '📄';
    }
  };

  const getTemplateName = (template) => {
    switch (template) {
      case 'professional': return 'Professional';
      case 'modern': return 'Modern';
      case 'creative': return 'Creative';
      default: return 'Professional';
    }
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  return (
    <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
      <div className="relative top-10 mx-auto p-5 border w-full max-w-6xl shadow-lg rounded-md bg-white">
        <div className="mt-3">
          {/* Header */}
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center">
              <FileText className="h-8 w-8 text-primary-600 mr-3" />
              <div>
                <h3 className="text-2xl font-bold text-gray-900">Generate Resume</h3>
                <p className="text-sm text-gray-500">Create a new, tailored version of your resume</p>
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
            {/* Generation Form */}
            <div className="space-y-6">
              <h4 className="text-lg font-semibold text-gray-900">Generation Options</h4>
              
              {/* Format Selection */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Output Format
                </label>
                <div className="grid grid-cols-2 gap-3">
                  {['pdf', 'docx', 'html', 'txt'].map((format) => (
                    <button
                      key={format}
                      onClick={() => setFormatType(format)}
                      className={`p-3 border rounded-lg text-left ${
                        formatType === format
                          ? 'border-primary-500 bg-primary-50 text-primary-700'
                          : 'border-gray-300 hover:border-gray-400'
                      }`}
                    >
                      <div className="flex items-center">
                        <span className="text-2xl mr-2">{getFormatIcon(format)}</span>
                        <span className="font-medium">{format.toUpperCase()}</span>
                      </div>
                    </button>
                  ))}
                </div>
              </div>

              {/* Template Selection */}
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Resume Template
                </label>
                <div className="space-y-2">
                  {['professional', 'modern', 'creative'].map((temp) => (
                    <button
                      key={temp}
                      onClick={() => setTemplate(temp)}
                      className={`w-full p-3 border rounded-lg text-left ${
                        template === temp
                          ? 'border-primary-500 bg-primary-50 text-primary-700'
                          : 'border-gray-300 hover:border-gray-400'
                      }`}
                    >
                      <div className="flex items-center justify-between">
                        <span className="font-medium">{getTemplateName(temp)}</span>
                        <span className="text-sm text-gray-500">
                          {temp === 'professional' && 'Clean, traditional layout'}
                          {temp === 'modern' && 'Contemporary design with visual elements'}
                          {temp === 'creative' && 'Unique styling for creative professionals'}
                        </span>
                      </div>
                    </button>
                  ))}
                </div>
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

              {/* Generate Button */}
              <button
                onClick={handleGenerateResume}
                disabled={generating}
                className="w-full inline-flex items-center justify-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {generating ? (
                  <>
                    <Loader className="h-4 w-4 mr-2 animate-spin" />
                    Generating Resume...
                  </>
                ) : (
                  <>
                    <FileText className="h-4 w-4 mr-2" />
                    Generate Resume
                  </>
                )}
              </button>
            </div>

            {/* Generated Resumes List */}
            <div className="space-y-6">
              <h4 className="text-lg font-semibold text-gray-900">Generated Resumes</h4>
              
              {generatedResumes.length === 0 ? (
                <div className="text-center py-8">
                  <File className="mx-auto h-12 w-12 text-gray-400" />
                  <h3 className="mt-2 text-sm font-medium text-gray-900">No generated resumes</h3>
                  <p className="mt-1 text-sm text-gray-500">Generate your first resume above.</p>
                </div>
              ) : (
                <div className="space-y-4 max-h-96 overflow-y-auto">
                  {generatedResumes.map((generatedResume) => (
                    <div key={generatedResume.id} className="bg-gray-50 p-4 rounded-lg border">
                      <div className="flex items-start justify-between">
                        <div className="flex-1">
                          <div className="flex items-center mb-2">
                            <span className="text-2xl mr-2">{getFormatIcon(generatedResume.format_type)}</span>
                            <div>
                              <h5 className="font-medium text-gray-900">
                                {generatedResume.file_name}
                              </h5>
                              <p className="text-sm text-gray-500">
                                {getTemplateName(generatedResume.template || 'professional')} Template
                              </p>
                            </div>
                          </div>
                          
                          <div className="text-sm text-gray-600 space-y-1">
                            <div className="flex items-center">
                              <Calendar className="h-4 w-4 mr-1" />
                              <span>Generated {formatDate(generatedResume.generation_date)}</span>
                            </div>
                            
                            <div className="flex items-center">
                              <HardDrive className="h-4 w-4 mr-1" />
                              <span>{formatFileSize(generatedResume.file_size)}</span>
                            </div>
                            
                            <div className="flex items-center">
                              <CheckCircle className="h-4 w-4 mr-1 text-green-500" />
                              <span className="text-green-600">Ready for download</span>
                            </div>
                          </div>
                        </div>
                        
                        <div className="flex space-x-2 ml-4">
                          <button 
                            onClick={() => handleDownload(generatedResume.id)}
                            className="p-2 text-gray-400 hover:text-gray-600"
                            title="Download"
                          >
                            <Download className="h-4 w-4" />
                          </button>
                          <button className="p-2 text-gray-400 hover:text-gray-600" title="Preview">
                            <Eye className="h-4 w-4" />
                          </button>
                        </div>
                      </div>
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
    </div>
  );
};

export default ResumeGeneration;
