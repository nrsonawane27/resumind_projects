import React, { useState } from 'react';
import { X, Briefcase, Building, FileText, AlertCircle } from 'lucide-react';
import { createJobDescription } from '../services/api';

const JobDescriptionInput = ({ onClose, onSuccess }) => {
  const [formData, setFormData] = useState({
    title: '',
    company: '',
    description: '',
    requirements: ''
  });
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!formData.title.trim() || !formData.description.trim()) {
      setError('Job title and description are required.');
      return;
    }

    try {
      setSubmitting(true);
      setError('');
      
      const result = await createJobDescription(formData);
      onSuccess(result);
    } catch (err) {
      setError(err.message || 'Failed to save job description. Please try again.');
    } finally {
      setSubmitting(false);
    }
  };

  const handlePaste = (e) => {
    const pastedText = e.clipboardData.getData('text');
    
    // Try to auto-parse the pasted content
    if (pastedText && !formData.title && !formData.description) {
      const lines = pastedText.split('\n').filter(line => line.trim());
      
      // Look for common job title patterns
      const titlePatterns = [
        /^(job title|position|role):\s*(.+)/i,
        /^(.+?)\s*-\s*(software|engineer|developer|manager|analyst|specialist)/i,
        /^(.+?)\s*at\s*.+/i
      ];
      
      let foundTitle = false;
      for (const line of lines) {
        for (const pattern of titlePatterns) {
          const match = line.match(pattern);
          if (match) {
            setFormData(prev => ({
              ...prev,
              title: match[2] || match[1]
            }));
            foundTitle = true;
            break;
          }
        }
        if (foundTitle) break;
      }
      
      // Look for company patterns
      const companyPatterns = [
        /^(company|employer|organization):\s*(.+)/i,
        /at\s+(.+?)(?:\s|$)/i,
        /^(.+?)\s*is\s+looking/i
      ];
      
      for (const line of lines) {
        for (const pattern of companyPatterns) {
          const match = line.match(pattern);
          if (match) {
            setFormData(prev => ({
              ...prev,
              company: match[2] || match[1]
            }));
            break;
          }
        }
      }
      
      // Set the full text as description if no specific parsing worked
      if (!foundTitle) {
        setFormData(prev => ({
          ...prev,
          description: pastedText
        }));
      } else {
        setFormData(prev => ({
          ...prev,
          description: pastedText
        }));
      }
    }
  };

  return (
    <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
      <div className="relative top-10 mx-auto p-5 border w-full max-w-2xl shadow-lg rounded-md bg-white">
        <div className="mt-3">
          {/* Header */}
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center">
              <Briefcase className="h-6 w-6 text-primary-600 mr-3" />
              <h3 className="text-xl font-semibold text-gray-900">Add Job Description</h3>
            </div>
            <button
              onClick={onClose}
              className="text-gray-400 hover:text-gray-600"
            >
              <X className="h-6 w-6" />
            </button>
          </div>

          {/* Form */}
          <form onSubmit={handleSubmit} className="space-y-6">
            {/* Job Title */}
            <div>
              <label htmlFor="title" className="block text-sm font-medium text-gray-700 mb-2">
                Job Title *
              </label>
              <div className="relative">
                <input
                  type="text"
                  id="title"
                  name="title"
                  value={formData.title}
                  onChange={handleInputChange}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500"
                  placeholder="e.g., Senior Software Engineer"
                  required
                />
                <Briefcase className="absolute right-3 top-2.5 h-4 w-4 text-gray-400" />
              </div>
            </div>

            {/* Company */}
            <div>
              <label htmlFor="company" className="block text-sm font-medium text-gray-700 mb-2">
                Company
              </label>
              <div className="relative">
                <input
                  type="text"
                  id="company"
                  name="company"
                  value={formData.company}
                  onChange={handleInputChange}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500"
                  placeholder="e.g., Google, Microsoft, Startup Inc."
                />
                <Building className="absolute right-3 top-2.5 h-4 w-4 text-gray-400" />
              </div>
            </div>

            {/* Job Description */}
            <div>
              <label htmlFor="description" className="block text-sm font-medium text-gray-700 mb-2">
                Job Description *
              </label>
              <div className="relative">
                <textarea
                  id="description"
                  name="description"
                  value={formData.description}
                  onChange={handleInputChange}
                  onPaste={handlePaste}
                  rows={8}
                  className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500"
                  placeholder="Paste the complete job description here..."
                  required
                />
                <FileText className="absolute right-3 top-3 h-4 w-4 text-gray-400" />
              </div>
              <p className="mt-1 text-sm text-gray-500">
                💡 Tip: You can paste the entire job posting and we'll try to auto-parse the title and company!
              </p>
            </div>

            {/* Requirements */}
            <div>
              <label htmlFor="requirements" className="block text-sm font-medium text-gray-700 mb-2">
                Key Requirements (Optional)
              </label>
              <textarea
                id="requirements"
                name="requirements"
                value={formData.requirements}
                onChange={handleInputChange}
                rows={4}
                className="w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-primary-500 focus:border-primary-500"
                placeholder="List key requirements, skills, or qualifications..."
              />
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

            {/* Action Buttons */}
            <div className="flex justify-end space-x-3">
              <button
                type="button"
                onClick={onClose}
                className="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500"
              >
                Cancel
              </button>
              <button
                type="submit"
                disabled={submitting || !formData.title.trim() || !formData.description.trim()}
                className="px-4 py-2 text-sm font-medium text-white bg-primary-600 border border-transparent rounded-md hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {submitting ? 'Saving...' : 'Save Job Description'}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
};

export default JobDescriptionInput;
