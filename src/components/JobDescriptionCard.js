import React, { useState } from 'react';
import { Briefcase, Building, Calendar, MoreVertical, Trash2, Eye, Edit, Brain, Loader } from 'lucide-react';
import { analyzeJobDescription } from '../services/api';

const JobDescriptionCard = ({ jobDescription, onUpdate, onDelete, onAnalysisComplete }) => {
  const [showMenu, setShowMenu] = useState(false);
  const [analyzing, setAnalyzing] = useState(false);
  const [hasAnalysis, setHasAnalysis] = useState(false);

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric'
    });
  };

  const truncateText = (text, maxLength = 150) => {
    if (text.length <= maxLength) return text;
    return text.substring(0, maxLength) + '...';
  };

  // const getStatusColor = (status) => {
  //   switch (status) {
  //     case 'active':
  //       return 'bg-green-100 text-green-800';
  //     case 'analyzing':
  //       return 'bg-yellow-100 text-yellow-800';
  //     case 'completed':
  //       return 'bg-blue-100 text-blue-800';
  //     default:
  //       return 'bg-gray-100 text-gray-800';
  //   }
  // };

  const handleAnalyze = async () => {
    try {
      setAnalyzing(true);
      const result = await analyzeJobDescription(jobDescription.id);
      setHasAnalysis(true);
      if (onAnalysisComplete) {
        onAnalysisComplete(result);
      }
    } catch (error) {
      console.error('Analysis failed:', error);
      alert('Failed to analyze job description. Please try again.');
    } finally {
      setAnalyzing(false);
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200 hover:shadow-md transition-shadow">
      <div className="p-6">
        {/* Header */}
        <div className="flex items-start justify-between mb-4">
          <div className="flex-1 min-w-0">
            <div className="flex items-center mb-2">
              <Briefcase className="h-5 w-5 text-primary-600 mr-2 flex-shrink-0" />
              <h3 className="text-lg font-semibold text-gray-900 truncate">
                {jobDescription.title}
              </h3>
            </div>
            {jobDescription.company && (
              <div className="flex items-center text-sm text-gray-600 mb-2">
                <Building className="h-4 w-4 mr-1 flex-shrink-0" />
                <span className="truncate">{jobDescription.company}</span>
              </div>
            )}
          </div>
          
          {/* Menu Button */}
          <div className="relative ml-4">
            <button
              onClick={() => setShowMenu(!showMenu)}
              className="p-1 text-gray-400 hover:text-gray-600 rounded-full hover:bg-gray-100"
            >
              <MoreVertical className="h-4 w-4" />
            </button>
            
            {showMenu && (
              <div className="absolute right-0 mt-2 w-48 bg-white rounded-md shadow-lg z-10 border border-gray-200">
                <div className="py-1">
                  <button className="flex items-center w-full px-4 py-2 text-sm text-gray-700 hover:bg-gray-100">
                    <Eye className="h-4 w-4 mr-2" />
                    View Details
                  </button>
                  <button className="flex items-center w-full px-4 py-2 text-sm text-gray-700 hover:bg-gray-100">
                    <Edit className="h-4 w-4 mr-2" />
                    Edit
                  </button>
                  <button 
                    onClick={() => onDelete(jobDescription.id)}
                    className="flex items-center w-full px-4 py-2 text-sm text-red-700 hover:bg-red-50"
                  >
                    <Trash2 className="h-4 w-4 mr-2" />
                    Delete
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Status */}
        <div className="mb-4">
          {hasAnalysis ? (
            <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-800">
              <Brain className="h-3 w-3 mr-1" />
              Analyzed
            </span>
          ) : (
            <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
              Ready for Analysis
            </span>
          )}
        </div>

        {/* Description Preview */}
        <div className="mb-4">
          <p className="text-sm text-gray-600 leading-relaxed">
            {truncateText(jobDescription.description)}
          </p>
        </div>

        {/* Requirements Preview */}
        {jobDescription.requirements && (
          <div className="mb-4">
            <h4 className="text-sm font-medium text-gray-700 mb-1">Key Requirements:</h4>
            <p className="text-sm text-gray-600 leading-relaxed">
              {truncateText(jobDescription.requirements, 100)}
            </p>
          </div>
        )}

        {/* Details */}
        <div className="space-y-2 text-sm text-gray-500 mb-4">
          <div className="flex items-center">
            <Calendar className="h-4 w-4 mr-2" />
            <span>Added {formatDate(jobDescription.created_at)}</span>
          </div>
          <div className="flex items-center">
            <Briefcase className="h-4 w-4 mr-2" />
            <span>{jobDescription.description.length} characters</span>
          </div>
        </div>

        {/* Action Buttons */}
        <div className="flex space-x-2">
          <button className="flex-1 inline-flex items-center justify-center px-3 py-2 border border-gray-300 shadow-sm text-sm font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500">
            <Eye className="h-4 w-4 mr-2" />
            View Details
          </button>
          <button 
            onClick={handleAnalyze}
            disabled={analyzing || hasAnalysis}
            className="flex-1 inline-flex items-center justify-center px-3 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {analyzing ? (
              <>
                <Loader className="h-4 w-4 mr-2 animate-spin" />
                Analyzing...
              </>
            ) : hasAnalysis ? (
              <>
                <Brain className="h-4 w-4 mr-2" />
                View Analysis
              </>
            ) : (
              <>
                <Brain className="h-4 w-4 mr-2" />
                Analyze Job
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  );
};

export default JobDescriptionCard;
