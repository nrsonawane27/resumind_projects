import React, { useState, useEffect } from 'react';
import { 
  Shield, 
  CheckCircle, 
  AlertTriangle, 
  XCircle, 
  Loader,
  X,
  Calendar,
  TrendingUp,
  Target,
  Eye,
  AlertCircle
} from 'lucide-react';
import { scanATSCompliance, getATSScans } from '../services/api';

const ATSComplianceScanner = ({ tailoredResumeId, onClose }) => {
  const [scanning, setScanning] = useState(false);
  const [atsScans, setAtsScans] = useState([]);
  const [error, setError] = useState('');

  useEffect(() => {
    fetchATSScans();
  }, []);

  const fetchATSScans = async () => {
    try {
      const data = await getATSScans();
      setAtsScans(data);
    } catch (err) {
      console.error('Error fetching ATS scans:', err);
    }
  };

  const handleScanATS = async () => {
    if (!tailoredResumeId) {
      setError('No tailored resume selected');
      return;
    }

    try {
      setScanning(true);
      setError('');
      
      const result = await scanATSCompliance(tailoredResumeId);
      
      // Add to ATS scans list
      setAtsScans(prev => [result.ats_result, ...prev]);
      
      // Show success message
      alert('ATS compliance scan completed successfully!');
      
    } catch (err) {
      setError(err.message || 'Failed to scan ATS compliance. Please try again.');
    } finally {
      setScanning(false);
    }
  };

  const getScoreColor = (score) => {
    if (score >= 90) return 'text-green-600 bg-green-100';
    if (score >= 80) return 'text-blue-600 bg-blue-100';
    if (score >= 70) return 'text-yellow-600 bg-yellow-100';
    if (score >= 60) return 'text-orange-600 bg-orange-100';
    return 'text-red-600 bg-red-100';
  };

  const getScoreIcon = (score) => {
    if (score >= 90) return <CheckCircle className="h-5 w-5 text-green-600" />;
    if (score >= 80) return <CheckCircle className="h-5 w-5 text-blue-600" />;
    if (score >= 70) return <AlertTriangle className="h-5 w-5 text-yellow-600" />;
    if (score >= 60) return <AlertTriangle className="h-5 w-5 text-orange-600" />;
    return <XCircle className="h-5 w-5 text-red-600" />;
  };

  const getComplianceLevel = (score) => {
    if (score >= 90) return 'Excellent';
    if (score >= 80) return 'Good';
    if (score >= 70) return 'Fair';
    if (score >= 60) return 'Poor';
    return 'Critical';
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

  const getSeverityColor = (severity) => {
    switch (severity) {
      case 'high': return 'text-red-600 bg-red-100';
      case 'medium': return 'text-yellow-600 bg-yellow-100';
      case 'low': return 'text-blue-600 bg-blue-100';
      default: return 'text-gray-600 bg-gray-100';
    }
  };

  return (
    <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
      <div className="relative top-10 mx-auto p-5 border w-full max-w-6xl shadow-lg rounded-md bg-white">
        <div className="mt-3">
          {/* Header */}
          <div className="flex items-center justify-between mb-6">
            <div className="flex items-center">
              <Shield className="h-8 w-8 text-primary-600 mr-3" />
              <div>
                <h3 className="text-2xl font-bold text-gray-900">ATS Compliance Scanner</h3>
                <p className="text-sm text-gray-500">Scan your resume for ATS compatibility and optimization</p>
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
            {/* Scanner Controls */}
            <div className="space-y-6">
              <h4 className="text-lg font-semibold text-gray-900">Scan Resume</h4>
              
              <div className="bg-blue-50 p-4 rounded-lg">
                <div className="flex items-start">
                  <Shield className="h-5 w-5 text-blue-600 mr-2 mt-0.5" />
                  <div>
                    <h5 className="font-medium text-blue-900">ATS Compliance Check</h5>
                    <p className="text-sm text-blue-700 mt-1">
                      Our scanner analyzes your resume for ATS compatibility, keyword density, 
                      formatting, and readability to ensure it passes through Applicant Tracking Systems.
                    </p>
                  </div>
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

              {/* Scan Button */}
              <button
                onClick={handleScanATS}
                disabled={scanning}
                className="w-full inline-flex items-center justify-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {scanning ? (
                  <>
                    <Loader className="h-4 w-4 mr-2 animate-spin" />
                    Scanning Resume...
                  </>
                ) : (
                  <>
                    <Shield className="h-4 w-4 mr-2" />
                    Scan ATS Compliance
                  </>
                )}
              </button>

              {/* ATS Tips */}
              <div className="bg-gray-50 p-4 rounded-lg">
                <h5 className="font-medium text-gray-900 mb-2">ATS Optimization Tips</h5>
                <ul className="text-sm text-gray-600 space-y-1">
                  <li>• Use standard section headers (Summary, Experience, Education)</li>
                  <li>• Include relevant keywords from job descriptions</li>
                  <li>• Use simple, clean formatting without graphics</li>
                  <li>• Include quantifiable achievements with numbers</li>
                  <li>• Use action verbs to start bullet points</li>
                </ul>
              </div>
            </div>

            {/* Scan Results */}
            <div className="space-y-6">
              <h4 className="text-lg font-semibold text-gray-900">Scan Results</h4>
              
              {atsScans.length === 0 ? (
                <div className="text-center py-8">
                  <Shield className="mx-auto h-12 w-12 text-gray-400" />
                  <h3 className="mt-2 text-sm font-medium text-gray-900">No ATS scans</h3>
                  <p className="mt-1 text-sm text-gray-500">Scan your resume to check ATS compliance.</p>
                </div>
              ) : (
                <div className="space-y-4 max-h-96 overflow-y-auto">
                  {atsScans.map((scan) => (
                    <div key={scan.id} className="bg-gray-50 p-4 rounded-lg border">
                      <div className="flex items-start justify-between mb-3">
                        <div className="flex items-center">
                          {getScoreIcon(scan.overall_score)}
                          <div className="ml-2">
                            <h5 className="font-medium text-gray-900">
                              ATS Compliance Scan
                            </h5>
                            <p className="text-sm text-gray-500">
                              {getComplianceLevel(scan.overall_score)} - {scan.overall_score}%
                            </p>
                          </div>
                        </div>
                        <span className={`px-2 py-1 rounded-full text-xs font-medium ${getScoreColor(scan.overall_score)}`}>
                          {scan.overall_score}%
                        </span>
                      </div>
                      
                      <div className="text-sm text-gray-600 space-y-2">
                        <div className="flex items-center">
                          <Calendar className="h-4 w-4 mr-1" />
                          <span>Scanned {formatDate(scan.scan_date)}</span>
                        </div>
                        
                        <div className="grid grid-cols-2 gap-4 text-xs">
                          <div className="flex items-center">
                            <Target className="h-3 w-3 mr-1 text-blue-500" />
                            <span>Issues: {scan.compliance_issues?.length || 0}</span>
                          </div>
                          <div className="flex items-center">
                            <TrendingUp className="h-3 w-3 mr-1 text-green-500" />
                            <span>Recommendations: {scan.recommendations?.length || 0}</span>
                          </div>
                        </div>
                      </div>
                      
                      {/* Compliance Issues */}
                      {scan.compliance_issues && scan.compliance_issues.length > 0 && (
                        <div className="mt-3">
                          <p className="text-xs font-medium text-gray-700 mb-2">Issues Found:</p>
                          <div className="space-y-1">
                            {scan.compliance_issues.slice(0, 3).map((issue, index) => (
                              <div
                                key={index}
                                className={`px-2 py-1 rounded text-xs ${getSeverityColor(issue.severity)}`}
                              >
                                {issue.message}
                              </div>
                            ))}
                            {scan.compliance_issues.length > 3 && (
                              <div className="text-xs text-gray-500">
                                +{scan.compliance_issues.length - 3} more issues
                              </div>
                            )}
                          </div>
                        </div>
                      )}
                      
                      {/* Action Buttons */}
                      <div className="flex space-x-2 mt-3">
                        <button className="p-2 text-gray-400 hover:text-gray-600" title="View Details">
                          <Eye className="h-4 w-4" />
                        </button>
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

export default ATSComplianceScanner;
