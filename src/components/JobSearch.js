import React, { useState, useEffect } from 'react';
import { Search } from 'lucide-react';
import { searchJobs, saveJob, applyJob, getSavedJobs, getAppliedJobs, markInterview, getInterviews, markOffer, getOffers } from '../services/api';

export default function JobSearch() {
  const [keyword, setKeyword] = useState('');
  const [location, setLocation] = useState('');
  const [postedWithin, setPostedWithin] = useState(7);
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState([]);
  const [error, setError] = useState('');
  const [showDetails, setShowDetails] = useState(null);
  const [saved, setSaved] = useState([]);
  const [applied, setApplied] = useState([]);
  const [interviews, setInterviews] = useState([]);
  const [offers, setOffers] = useState([]);

  const onSearch = async () => {
    setError('');
    setLoading(true);
    try {
      const data = await searchJobs({ keyword, location, posted_within_days: Number(postedWithin) || 7, page: 1, per_page: 50 });
      setResults(data);
    } catch (e) {
      setError(e.message || 'Failed to fetch jobs');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    (async () => {
      try {
        const [s, a, iv, of] = await Promise.all([getSavedJobs(), getAppliedJobs(), getInterviews(), getOffers()]);
        setSaved(s);
        setApplied(a);
        setInterviews(iv);
        setOffers(of);
      } catch (_) {
        // ignore if tables not created yet
      }
    })();
  }, []);

  const openDetails = async (job) => {
    setShowDetails(job);
  };

  const onSave = async (job) => {
    await saveJob(job);
    const s = await getSavedJobs();
    setSaved(s);
  };

  const onApply = async (job) => {
    await applyJob(job, 'applied');
    const a = await getAppliedJobs();
    setApplied(a);
  };

  const onMarkInterview = async (job) => {
    await markInterview(job);
    const [iv, a] = await Promise.all([getInterviews(), getAppliedJobs()]);
    setInterviews(iv);
    setApplied(a);
  };

  const onMarkOffer = async (job) => {
    await markOffer(job);
    const [of, a] = await Promise.all([getOffers(), getAppliedJobs()]);
    setOffers(of);
    setApplied(a);
  };

  return (
    <div className="space-y-6">
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700">Keyword</label>
            <input value={keyword} onChange={e => setKeyword(e.target.value)} placeholder="e.g. Full Stack Developer" className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Location</label>
            <input value={location} onChange={e => setLocation(e.target.value)} placeholder="e.g. Remote or San Francisco" className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Posted within (days)</label>
            <input type="number" min="1" max="60" value={postedWithin} onChange={e => setPostedWithin(e.target.value)} className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500" />
          </div>
          <div className="flex items-end">
            <button onClick={onSearch} className="inline-flex items-center px-4 py-2 border border-transparent text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary-500 w-full">
              <Search className="h-4 w-4 mr-2" />
              Search Jobs
            </button>
          </div>
        </div>
        {error && <p className="text-sm text-red-600 mt-3">{error}</p>}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-6">
          {loading ? (
            <div className="flex justify-center items-center py-12">
              <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
            </div>
          ) : results.length === 0 ? (
            <div className="text-center text-gray-500">No jobs yet. Run a search.</div>
          ) : (
            results.map(job => (
              <div key={job.id} className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
                <div className="flex justify-between items-start">
                  <div>
                    <h3 className="text-lg font-semibold text-gray-900">{job.title}</h3>
                    <p className="text-sm text-gray-600">{job.company || 'Unknown Company'} • {job.location || 'Remote/Anywhere'}</p>
                  </div>
                  <span className="px-2 py-1 text-xs font-medium rounded-full bg-gray-100 text-gray-700">{job.source}</span>
                </div>
                {job.salary && <p className="mt-1 text-sm text-gray-700">Salary: {job.salary}</p>}
                {job.posted_at && <p className="mt-1 text-xs text-gray-500">Posted: {new Date(job.posted_at).toLocaleDateString()}</p>}
                <p className="mt-3 text-sm text-gray-700 line-clamp-3">{job.description && job.description.replace(/<[^>]+>/g, '').slice(0, 220)}{job.description && job.description.length > 220 ? '…' : ''}</p>
                <div className="mt-4 flex space-x-3">
                  <button onClick={() => openDetails(job)} className="inline-flex items-center px-3 py-1.5 border border-transparent text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700">View</button>
                </div>
              </div>
            ))
          )}
        </div>
        <aside className="lg:col-span-1 space-y-6">
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 sticky top-6">
            <h4 className="text-lg font-semibold text-gray-900 mb-2">Saved Jobs</h4>
            {saved.length === 0 ? (
              <p className="text-sm text-gray-500">No saved jobs yet.</p>
            ) : (
              <ul className="space-y-2 text-sm text-gray-700">
                {saved.map(j => (
                  <li key={j.id}><a href={j.url} target="_blank" rel="noreferrer" className="text-primary-600 hover:underline">{j.title}</a> <span className="text-gray-500">• {j.company}</span></li>
                ))}
              </ul>
            )}
          </div>
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 sticky top-64">
            <h4 className="text-lg font-semibold text-gray-900 mb-2">Applied Jobs</h4>
            {applied.length === 0 ? (
              <p className="text-sm text-gray-500">No applications yet.</p>
            ) : (
              <ul className="space-y-2 text-sm text-gray-700">
                {applied.map(j => (
                  <li key={j.id}><a href={j.url} target="_blank" rel="noreferrer" className="text-primary-600 hover:underline">{j.title}</a> <span className="text-gray-500">• {j.company}</span></li>
                ))}
              </ul>
            )}
          </div>

          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 sticky top-[28rem]">
            <h4 className="text-lg font-semibold text-gray-900 mb-2">Interviews</h4>
            {interviews.length === 0 ? (
              <p className="text-sm text-gray-500">No interviews scheduled.</p>
            ) : (
              <ul className="space-y-2 text-sm text-gray-700">
                {interviews.map(j => (
                  <li key={j.id}><a href={j.url} target="_blank" rel="noreferrer" className="text-primary-600 hover:underline">{j.title}</a> <span className="text-gray-500">• {j.company}</span></li>
                ))}
              </ul>
            )}
          </div>

          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 sticky top-[40rem]">
            <h4 className="text-lg font-semibold text-gray-900 mb-2">Offers</h4>
            {offers.length === 0 ? (
              <p className="text-sm text-gray-500">No offers yet.</p>
            ) : (
              <ul className="space-y-2 text-sm text-gray-700">
                {offers.map(j => (
                  <li key={j.id}><a href={j.url} target="_blank" rel="noreferrer" className="text-primary-600 hover:underline">{j.title}</a> <span className="text-gray-500">• {j.company}</span></li>
                ))}
              </ul>
            )}
          </div>
        </aside>
      </div>

      {/* Details Modal */}
      {showDetails && (
        <div className="fixed inset-0 z-50 flex items-center justify-center">
          <div className="absolute inset-0 bg-black bg-opacity-30" onClick={() => setShowDetails(null)}></div>
          <div className="relative bg-white rounded-lg shadow-lg w-full max-w-3xl p-6">
            <div className="flex justify-between items-start">
              <div>
                <h3 className="text-xl font-semibold text-gray-900">{showDetails.title}</h3>
                <p className="text-sm text-gray-600">{showDetails.company || 'Unknown Company'} • {showDetails.location || 'Remote/Anywhere'}</p>
              </div>
              <button onClick={() => setShowDetails(null)} className="text-gray-400 hover:text-gray-600">✕</button>
            </div>
            {showDetails.salary && <p className="mt-2 text-sm text-gray-700">Salary: {showDetails.salary}</p>}
            {showDetails.posted_at && <p className="text-xs text-gray-500">Posted: {new Date(showDetails.posted_at).toLocaleDateString()}</p>}
            <div className="mt-4 max-h-96 overflow-auto prose prose-sm">
              <div dangerouslySetInnerHTML={{ __html: (showDetails.description || '').replace(/\n/g, '<br/>') }} />
            </div>
            <div className="mt-6 flex space-x-3">
              <a href={showDetails.url} target="_blank" rel="noreferrer" className="inline-flex items-center px-3 py-1.5 border border-transparent text-sm font-medium rounded-md text-white bg-gray-700 hover:bg-gray-800">Open Job Page</a>
              <button onClick={() => onSave(showDetails)} className="inline-flex items-center px-3 py-1.5 border border-transparent text-sm font-medium rounded-md text-white bg-primary-600 hover:bg-primary-700">Save Job</button>
              <button onClick={() => onApply(showDetails)} className="inline-flex items-center px-3 py-1.5 border border-transparent text-sm font-medium rounded-md text-white bg-green-600 hover:bg-green-700">I Applied</button>
              <button onClick={() => onMarkInterview(showDetails)} className="inline-flex items-center px-3 py-1.5 border border-transparent text-sm font-medium rounded-md text-white bg-indigo-600 hover:bg-indigo-700">Interview</button>
              <button onClick={() => onMarkOffer(showDetails)} className="inline-flex items-center px-3 py-1.5 border border-transparent text-sm font-medium rounded-md text-white bg-amber-600 hover:bg-amber-700">Offer</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}


