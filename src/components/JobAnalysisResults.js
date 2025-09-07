import React, { useState, useEffect } from 'react';
import { 
  Brain, 
  Code, 
  Users, 
  BookOpen, 
  Target, 
  TrendingUp, 
  CheckCircle, 
  Clock,
  BarChart3,
  Lightbulb,
  X
} from 'lucide-react';
import { getJobAnalysis } from '../services/api';

const JobAnalysisResults = ({ jobId, onClose, onUseForTailoring }) => {
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    if (jobId) {
      fetchAnalysis();
    }
  }, [jobId]); // eslint-disable-line react-hooks/exhaustive-deps

  const fetchAnalysis = async () => {
    try {
      setLoading(true);
      const data = await getJobAnalysis(jobId);
      setAnalysis(data);
    } catch (err) {
      setError(err.message || 'Failed to load analysis');
    } finally {
      setLoading(false);
    }
  };

  // const getSkillCategoryIcon = (category) => {
  //   const icons = {
  //     'programming_languages': Code,
  //     'frameworks': Code,
  //     'databases': Database,
  //     'cloud_platforms': Cloud,
  //     'tools': Settings,
  //     'soft_skills': Users
  //   };
  //   return icons[category] || Code;
  // };

  // const getPriorityColor = (priority) => {
  //   if (priority >= 80) return 'text-red-600 bg-red-100';
  //   if (priority >= 60) return 'text-orange-600 bg-orange-100';
  //   if (priority >= 40) return 'text-yellow-600 bg-yellow-100';
  //   return 'text-green-600 bg-green-100';
  // };

  const getReadabilityLevel = (score) => {
    if (score >= 60) return { level: 'Easy', color: 'text-green-600 bg-green-100' };
    if (score >= 30) return { level: 'Moderate', color: 'text-yellow-600 bg-yellow-100' };
    return { level: 'Difficult', color: 'text-red-600 bg-red-100' };
  };

  if (loading) {
    return (
      <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
        <div className="relative top-20 mx-auto p-5 border w-full max-w-4xl shadow-lg rounded-md bg-white">
          <div className="flex justify-center items-center py-12">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
            <span className="ml-3 text-gray-600">Analyzing job description...</span>
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
        <div className="relative top-20 mx-auto p-5 border w-full max-w-4xl shadow-lg rounded-md bg-white">
          <div className="text-center py-12">
            <X className="mx-auto h-12 w-12 text-red-400" />
            <h3 className="mt-2 text-sm font-medium text-gray-900">Analysis Error</h3>
            <p className="mt-1 text-sm text-gray-500">{error}</p>
            <div className="mt-6">
              <button
                onClick={onClose}
                className="px-4 py-2 text-sm font-medium text-white bg-primary-600 rounded-md hover:bg-primary-700"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      </div>
    );
  }

  if (!analysis) {
    return null;
  }

  const readability = getReadabilityLevel(analysis.readability_score.flesch_reading_ease);

  return (
    <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
      <div className="relative top-10 mx-auto p-5 border w-full max-w-6xl shadow-lg rounded-md bg-white">
        <div className="mt-3">
          {/* Header */}
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center">
              <Brain className="h-8 w-8 text-primary-600 mr-3" />
              <div>
                <h3 className="text-2xl font-bold text-gray-900">Job Analysis Results</h3>
                <p className="text-sm text-gray-500">AI-powered insights and key points extracted</p>
              </div>
            </div>
            <button
              onClick={onClose}
              className="text-gray-400 hover:text-gray-600"
            >
              <X className="h-6 w-6" />
            </button>
          </div>

          {/* Summary Stats */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
            <div className="bg-blue-50 p-4 rounded-lg">
              <div className="flex items-center">
                <Code className="h-8 w-8 text-blue-600" />
                <div className="ml-3">
                  <p className="text-sm font-medium text-blue-900">Technical Skills</p>
                  <p className="text-2xl font-bold text-blue-600">
                    {Object.values(analysis.technical_skills).flat().length}
                  </p>
                </div>
              </div>
            </div>

            <div className="bg-green-50 p-4 rounded-lg">
              <div className="flex items-center">
                <Users className="h-8 w-8 text-green-600" />
                <div className="ml-3">
                  <p className="text-sm font-medium text-green-900">Soft Skills</p>
                  <p className="text-2xl font-bold text-green-600">
                    {analysis.soft_skills.length}
                  </p>
                </div>
              </div>
            </div>

            <div className="bg-purple-50 p-4 rounded-lg">
              <div className="flex items-center">
                <Target className="h-8 w-8 text-purple-600" />
                <div className="ml-3">
                  <p className="text-sm font-medium text-purple-900">Requirements</p>
                  <p className="text-2xl font-bold text-purple-600">
                    {analysis.requirements.length}
                  </p>
                </div>
              </div>
            </div>

            <div className="bg-orange-50 p-4 rounded-lg">
              <div className="flex items-center">
                <BookOpen className="h-8 w-8 text-orange-600" />
                <div className="ml-3">
                  <p className="text-sm font-medium text-orange-900">Readability</p>
                  <p className="text-lg font-bold text-orange-600">
                    {readability.level}
                  </p>
                </div>
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
            {/* Technical Skills */}
            <div className="space-y-6">
              <h4 className="text-lg font-semibold text-gray-900 flex items-center">
                <Code className="h-5 w-5 mr-2 text-primary-600" />
                Technical Skills
              </h4>
              
              {Object.entries(analysis.technical_skills).map(([category, skills]) => (
                <div key={category} className="bg-gray-50 p-4 rounded-lg">
                  <h5 className="font-medium text-gray-900 capitalize mb-2">
                    {category.replace('_', ' ')}
                  </h5>
                  <div className="flex flex-wrap gap-2">
                    {skills.map((skill, index) => (
                      <span
                        key={index}
                        className="px-3 py-1 bg-primary-100 text-primary-800 text-sm rounded-full"
                      >
                        {skill}
                      </span>
                    ))}
                  </div>
                </div>
              ))}

              {/* Soft Skills */}
              {analysis.soft_skills.length > 0 && (
                <div className="bg-gray-50 p-4 rounded-lg">
                  <h5 className="font-medium text-gray-900 mb-2 flex items-center">
                    <Users className="h-4 w-4 mr-2 text-green-600" />
                    Soft Skills
                  </h5>
                  <div className="flex flex-wrap gap-2">
                    {analysis.soft_skills.map((skill, index) => (
                      <span
                        key={index}
                        className="px-3 py-1 bg-green-100 text-green-800 text-sm rounded-full"
                      >
                        {skill}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>

            {/* Requirements & Responsibilities */}
            <div className="space-y-6">
              {/* Key Requirements */}
              <div>
                <h4 className="text-lg font-semibold text-gray-900 flex items-center mb-4">
                  <Target className="h-5 w-5 mr-2 text-primary-600" />
                  Key Requirements
                </h4>
                <div className="space-y-2">
                  {analysis.requirements.slice(0, 5).map((req, index) => (
                    <div key={index} className="flex items-start">
                      <CheckCircle className="h-4 w-4 text-green-500 mr-2 mt-1 flex-shrink-0" />
                      <p className="text-sm text-gray-700">{req}</p>
                    </div>
                  ))}
                </div>
              </div>

              {/* Key Responsibilities */}
              <div>
                <h4 className="text-lg font-semibold text-gray-900 flex items-center mb-4">
                  <TrendingUp className="h-5 w-5 mr-2 text-primary-600" />
                  Key Responsibilities
                </h4>
                <div className="space-y-2">
                  {analysis.responsibilities.slice(0, 5).map((resp, index) => (
                    <div key={index} className="flex items-start">
                      <Clock className="h-4 w-4 text-blue-500 mr-2 mt-1 flex-shrink-0" />
                      <p className="text-sm text-gray-700">{resp}</p>
                    </div>
                  ))}
                </div>
              </div>

              {/* Experience Level */}
              <div className="bg-blue-50 p-4 rounded-lg">
                <h5 className="font-medium text-gray-900 mb-2 flex items-center">
                  <BarChart3 className="h-4 w-4 mr-2 text-blue-600" />
                  Experience Level
                </h5>
                <p className="text-sm text-blue-800 font-medium">{analysis.experience_level}</p>
              </div>

              {/* Education Requirements */}
              {analysis.education_requirements.length > 0 && (
                <div className="bg-purple-50 p-4 rounded-lg">
                  <h5 className="font-medium text-gray-900 mb-2 flex items-center">
                    <BookOpen className="h-4 w-4 mr-2 text-purple-600" />
                    Education Requirements
                  </h5>
                  <div className="space-y-1">
                    {analysis.education_requirements.map((edu, index) => (
                      <p key={index} className="text-sm text-purple-800">{edu}</p>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* Key Phrases */}
          {analysis.key_phrases.length > 0 && (
            <div className="mt-8">
              <h4 className="text-lg font-semibold text-gray-900 flex items-center mb-4">
                <Lightbulb className="h-5 w-5 mr-2 text-primary-600" />
                Key Phrases & Keywords
              </h4>
              <div className="flex flex-wrap gap-2">
                {analysis.key_phrases.map((phrase, index) => (
                  <span
                    key={index}
                    className="px-3 py-1 bg-yellow-100 text-yellow-800 text-sm rounded-full"
                  >
                    {phrase}
                  </span>
                ))}
              </div>
            </div>
          )}

          {/* Action Buttons */}
          <div className="mt-8 flex justify-end space-x-3">
            <button
              onClick={onClose}
              className="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
            >
              Close
            </button>
            <button 
              onClick={() => {
                onClose();
                onUseForTailoring(jobId);
              }}
              className="px-4 py-2 text-sm font-medium text-white bg-primary-600 border border-transparent rounded-md hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
            >
              Use for Resume Tailoring
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default JobAnalysisResults;
