import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { getApplication, getErrors, getWarnings, getSimilarErrors } from '../services/api';

function ApplicationDetails() {
  const { appName } = useParams();
  const navigate = useNavigate();

  const [appDetails, setAppDetails] = useState(null);
  const [errors, setErrors] = useState([]);
  const [warnings, setWarnings] = useState([]);
  const [similarErrors, setSimilarErrors] = useState(null);

  const [startTime, setStartTime] = useState('');
  const [endTime, setEndTime] = useState('');

  const [expandedError, setExpandedError] = useState(null);
  const [expandedWarning, setExpandedWarning] = useState(null);

  const [showAllErrors, setShowAllErrors] = useState(false);
  const [showWarningsDetail, setShowWarningsDetail] = useState(false);

  const [loading, setLoading] = useState(true);

  const formatForInput = (iso) => {
    if (!iso) return '';
    const dt = new Date(iso);
    // datetime-local expects local time without timezone
    const pad = (n) => String(n).padStart(2, '0');
    return `${dt.getFullYear()}-${pad(dt.getMonth() + 1)}-${pad(dt.getDate())}T${pad(dt.getHours())}:${pad(dt.getMinutes())}`;
  };

  const buildParams = () => {
    const params = {};
    if (startTime) params.start_time = new Date(startTime).toISOString();
    if (endTime) params.end_time = new Date(endTime).toISOString();
    return params;
  };

  useEffect(() => {
    fetchData();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [appName]);

  const fetchData = async () => {
    setLoading(true);
    setSimilarErrors(null);

    const params = buildParams();

    try {
      const [appRes, errorsRes, warningsRes] = await Promise.all([
        getApplication(appName),
        getErrors(appName, params),
        getWarnings(appName, params),
      ]);
      setAppDetails(appRes.data);
      setErrors(errorsRes.data);
      setWarnings(warningsRes.data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const refresh = () => {
    fetchData();
  };

  const handleFetchSimilar = async (errorId) => {
    try {
      const params = buildParams();
      const res = await getSimilarErrors(appName, errorId, params);
      setSimilarErrors(res.data);
    } catch (err) {
      console.error(err);
    }
  };

  if (loading) {
    return <div className="min-h-screen p-8">Loading...</div>;
  }

  const warnSummary = warnings[0] || { count: 0, message: 'Warnings' };
  const totalErrorCount = errors.reduce((sum, e) => sum + (e.count || 0), 0);

  return (
    <div className="bg-gray-100 min-h-screen p-8">
      <div className="max-w-4xl mx-auto">
        <div className="flex items-center justify-between mb-4">
          <button
            onClick={() => navigate('/')}
            className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600"
          >
            ← Back to Dashboard
          </button>
          <button
            onClick={refresh}
            className="px-4 py-2 bg-indigo-500 text-white rounded hover:bg-indigo-600"
          >
            Refresh
          </button>
        </div>

        <div className="bg-white border shadow-sm rounded-lg p-6 mb-6">
          <h1 className="text-3xl font-bold mb-4">{appName} - Details</h1>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
            <div>
              <h2 className="text-lg font-semibold">Date/Time Filter</h2>
              <div className="mt-2 space-y-2">
                <div>
                  <label className="block text-sm font-medium text-gray-700">Start</label>
                  <input
                    type="datetime-local"
                    value={startTime}
                    onChange={(e) => setStartTime(e.target.value)}
                    className="mt-1 block w-full rounded border-gray-300 shadow-sm"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700">End</label>
                  <input
                    type="datetime-local"
                    value={endTime}
                    onChange={(e) => setEndTime(e.target.value)}
                    className="mt-1 block w-full rounded border-gray-300 shadow-sm"
                  />
                </div>
              </div>
            </div>

            {appDetails && (
              <div>
                <h2 className="text-lg font-semibold">Monitoring Period</h2>
                <p className="text-gray-600 mt-2">
                  From: {appDetails.monitoring_from ? new Date(appDetails.monitoring_from).toLocaleString() : 'N/A'}
                  <br />
                  To: {appDetails.monitoring_to ? new Date(appDetails.monitoring_to).toLocaleString() : 'N/A'}
                </p>
                <div className="mt-4 bg-gray-50 border rounded p-3">
                  <p className="text-sm font-medium">Summary (filtered)</p>
                  <p className="text-sm text-gray-700">Total error types: {errors.length}</p>
                  <p className="text-sm text-gray-700">Total error count: {totalErrorCount}</p>
                  <p className="text-sm text-gray-700">Total warnings: {warnSummary.count}</p>
                </div>
              </div>
            )}
          </div>

          {/* Errors Section */}
          <div className="mb-8">
            <h2 className="text-xl font-semibold mb-4">Errors ({errors.length})</h2>
            <div className="space-y-4">
              {errors.slice(0, showAllErrors ? errors.length : 5).map((error, index) => (
                <div key={error.id} className="border rounded p-4">
                  <div className="flex justify-between items-start mb-2">
                    <span className="font-medium">Type {index + 1}</span>
                    <span className="text-red-600 font-semibold">({error.count} Times)</span>
                  </div>
                  <p className="text-gray-700 text-sm break-words mb-2">{error.message}</p>
                  <div className="flex flex-wrap gap-2">
                    <button
                      onClick={() => setExpandedError(expandedError === error.id ? null : error.id)}
                      className="text-blue-500 hover:text-blue-700 text-sm"
                    >
                      {expandedError === error.id ? 'Hide Context' : 'Show Context'}
                    </button>
                    <button
                      onClick={() => handleFetchSimilar(error.id)}
                      className="text-green-600 hover:text-green-800 text-sm"
                    >
                      Show All Similar Errors
                    </button>
                  </div>

                  {expandedError === error.id && (
                    <div className="mt-2 p-2 bg-gray-50 rounded text-xs font-mono">
                      {error.context_before && (
                        <div className="mb-2">
                          <strong>Before:</strong>
                          <pre className="whitespace-pre-wrap">{error.context_before}</pre>
                        </div>
                      )}
                      <div className="mb-2">
                        <strong>Error:</strong>
                        <pre className="whitespace-pre-wrap text-red-600">{error.message}</pre>
                      </div>
                      {error.context_after && (
                        <div>
                          <strong>After:</strong>
                          <pre className="whitespace-pre-wrap">{error.context_after}</pre>
                        </div>
                      )}
                    </div>
                  )}
                </div>
              ))}
            </div>

            {errors.length > 5 && (
              <button
                onClick={() => setShowAllErrors(!showAllErrors)}
                className="mt-4 px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600"
              >
                {showAllErrors ? 'Show Less' : 'See All Errors'}
              </button>
            )}
          </div>

          {/* Similar Errors Section */}
          {similarErrors && (
            <div className="mb-8">
              <h2 className="text-xl font-semibold mb-4">Similar Errors (Total: {similarErrors.total_similar_count})</h2>
              <div className="space-y-4">
                <div className="border rounded p-4 bg-yellow-50">
                  <p className="text-sm font-medium">Base error (selected):</p>
                  <p className="text-sm break-words">{similarErrors.base_error.message}</p>
                  <p className="text-xs text-gray-600">Count: {similarErrors.base_error.count}</p>
                </div>
                {similarErrors.similar_errors.map((err) => (
                  <div key={err.id} className="border rounded p-4">
                    <p className="text-sm break-words">{err.message}</p>
                    <p className="text-xs text-gray-600">Count: {err.count}</p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Warnings Section */}
          <div className="mb-8">
            <h2 className="text-xl font-semibold mb-4">Warnings</h2>
            <div className="border rounded p-4">
              <div className="flex justify-between items-center mb-2">
                <span className="font-medium">Total warnings</span>
                <span className="text-yellow-600 font-semibold">{warnSummary.count}</span>
              </div>
              <div className="flex flex-wrap gap-2">
                <button
                  onClick={() => setShowWarningsDetail(!showWarningsDetail)}
                  className="px-3 py-1 bg-yellow-500 text-white rounded hover:bg-yellow-600 text-sm"
                >
                  {showWarningsDetail ? 'Hide Warning Samples' : 'Show Warning Samples'}
                </button>
              </div>
              {showWarningsDetail && warnings.length > 0 && (
                <div className="mt-4">
                  <p className="text-sm text-gray-600 mb-2">Warning messages (sample):</p>
                  <div className="space-y-2">
                    {warnings.slice(0, 10).map((warning) => (
                      <div key={warning.id} className="p-2 bg-white border rounded">
                        <p className="text-xs break-words">{warning.message}</p>
                        <p className="text-[11px] text-gray-500">Count: {warning.count}</p>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default ApplicationDetails;
