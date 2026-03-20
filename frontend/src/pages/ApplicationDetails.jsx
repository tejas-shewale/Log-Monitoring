import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { getApplication, getErrors, getWarnings, getWarningRows, getSimilarErrors } from '../services/api';

function ApplicationDetails() {
  const { appName } = useParams();
  const navigate = useNavigate();

  const [appDetails, setAppDetails] = useState(null);
  const [errors, setErrors] = useState([]);
  const [warnings, setWarnings] = useState([]);
  const [warningSummary, setWarningSummary] = useState({ count: 0 });
  const [warningPage, setWarningPage] = useState(0);
  const [hasMoreWarnings, setHasMoreWarnings] = useState(true);
  const [warningLoading, setWarningLoading] = useState(false);
  const [similarErrorsMap, setSimilarErrorsMap] = useState({});

  const [startTime, setStartTime] = useState('');
  const [endTime, setEndTime] = useState('');
  const WARNING_PAGE_LIMIT = 10;

  const [expandedError, setExpandedError] = useState(null);

  const [showAllErrors, setShowAllErrors] = useState(false);
  const [showWarningsDetail, setShowWarningsDetail] = useState(false);
  const [autoRefreshInterval, setAutoRefreshInterval] = useState(0);
  const [isAutoRefreshing, setIsAutoRefreshing] = useState(false);

  const [loading, setLoading] = useState(true);

  const buildParams = () => {
    const params = {};
    if (startTime) params.start_time = new Date(startTime).toISOString();
    if (endTime) params.end_time = new Date(endTime).toISOString();
    return params;
  };


  const fetchData = async () => {
    setLoading(true);
    setSimilarErrorsMap({});

    const params = buildParams();

    try {
      const [appRes, errorsRes, warningsRes] = await Promise.all([
        getApplication(appName),
        getErrors(appName, params),
        getWarnings(appName, params),
      ]);
      setAppDetails(appRes.data);
      setErrors(errorsRes.data);
      setWarningSummary(warningsRes.data?.[0] || { count: 0 });
      setWarnings([]);
      setWarningPage(0);
      setHasMoreWarnings(true);
      await loadWarnings(true);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [appName]);

  useEffect(() => {
    let timer = null;
    if (autoRefreshInterval > 0) {
      setIsAutoRefreshing(true);
      timer = setInterval(fetchData, autoRefreshInterval);
    } else {
      setIsAutoRefreshing(false);
    }

    return () => {
      if (timer) clearInterval(timer);
    };
  }, [autoRefreshInterval, fetchData]);

  

  const refresh = () => {
    fetchData();
  };

  const loadWarnings = async (reset = false) => {
    if (warningLoading) return;
    setWarningLoading(true);

    try {
      const page = reset ? 0 : warningPage;
      const offset = page * WARNING_PAGE_LIMIT;
      const params = buildParams();
      params.offset = offset;
      params.limit = WARNING_PAGE_LIMIT;

      const res = await getWarningRows(appName, params);
      const newWarnings = res.data || [];

      setWarnings((prev) => (reset ? newWarnings : [...prev, ...newWarnings]));
      setHasMoreWarnings(newWarnings.length === WARNING_PAGE_LIMIT);

      if (reset) {
        setWarningPage(1);
      } else {
        setWarningPage(page + 1);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setWarningLoading(false);
    }
  };

  const handleWarningScroll = (event) => {
    const element = event.target;
    if (!hasMoreWarnings || warningLoading) return;
    if (element.scrollHeight - element.scrollTop <= element.clientHeight + 10) {
      loadWarnings();
    }
  };

  const handleFetchSimilar = async (errorId) => {
    try {
      const params = buildParams();
      const res = await getSimilarErrors(appName, errorId, params);
      setSimilarErrorsMap((prev) => ({ ...prev, [errorId]: res.data }));
    } catch (err) {
      console.error(err);
    }
  };

  const handleCloseSimilar = (errorId) => {
    setSimilarErrorsMap((prev) => {
      const updated = { ...prev };
      delete updated[errorId];
      return updated;
    });
  };

  if (loading) {
    return <div className="min-h-screen p-8">Loading...</div>;
  }

  const warnSummary = warningSummary || { count: 0, message: 'Warnings' };
  const totalErrorCount = errors.reduce((sum, e) => sum + (e.count || 0), 0);

  return (
    <div className="bg-gray-100 min-h-screen p-8">
      <div className="max-w-6xl mx-auto">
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
          <div className="flex items-center gap-2">
            <label className="text-sm">Auto refresh:</label>
            <select
              value={autoRefreshInterval}
              onChange={(e) => setAutoRefreshInterval(Number(e.target.value))}
              className="border rounded px-2 py-1"
            >
              <option value={0}>Off</option>
              <option value={10000}>10 sec</option>
              <option value={20000}>20 sec</option>
              <option value={30000}>30 sec</option>
              <option value={60000}>1 min</option>
              <option value={1800000}>30 min</option>
            </select>
            <span className="text-xs text-gray-600">{isAutoRefreshing ? 'Auto refresh ON' : 'Auto refresh OFF'}</span>
          </div>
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
                <h2 className="text-lg font-semibold">Time Range</h2>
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
                  <pre className="text-gray-700 text-sm whitespace-pre-wrap mb-2">{error.message}</pre>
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

                  {similarErrorsMap[error.id] && (
                    <div className="mt-4 p-3 bg-green-50 border border-green-200 rounded">
                      <div className="flex justify-between items-center mb-2">
                        <h3 className="font-semibold">Similar Errors (Total: {similarErrorsMap[error.id].total_similar_count})</h3>
                        <button
                          onClick={() => handleCloseSimilar(error.id)}
                          className="text-sm text-red-500 hover:text-red-700"
                        >
                          Close Similar
                        </button>
                      </div>
                      <div className="space-y-3">
                        <div className="p-2 bg-white rounded border">
                          <p className="text-xs text-gray-600">Base Error:</p>
                          {similarErrorsMap[error.id].base_error.context_before && (
                            <div className="text-xs text-gray-500 mb-1">
                              <strong>Before:</strong>
                              <pre className="whitespace-pre-wrap">{similarErrorsMap[error.id].base_error.context_before}</pre>
                            </div>
                          )}
                          <pre className="whitespace-pre-wrap text-sm text-red-600">{similarErrorsMap[error.id].base_error.message}</pre>
                          {similarErrorsMap[error.id].base_error.context_after && (
                            <div className="text-xs text-gray-500 mt-1">
                              <strong>After:</strong>
                              <pre className="whitespace-pre-wrap">{similarErrorsMap[error.id].base_error.context_after}</pre>
                            </div>
                          )}
                          <p className="text-xs text-gray-500">Count: {similarErrorsMap[error.id].base_error.count}</p>
                        </div>
                        {similarErrorsMap[error.id].similar_errors.map((sim) => (
                          <div key={sim.id} className="p-2 bg-white rounded border">
                            <p className="text-xs text-gray-600">Similar Error (count: {sim.count})</p>
                            {sim.context_before && (
                              <div className="text-xs text-gray-500 mb-1">
                                <strong>Before:</strong>
                                <pre className="whitespace-pre-wrap">{sim.context_before}</pre>
                              </div>
                            )}
                            <pre className="whitespace-pre-wrap text-sm text-red-600">{sim.message}</pre>
                            {sim.context_after && (
                              <div className="text-xs text-gray-500 mt-1">
                                <strong>After:</strong>
                                <pre className="whitespace-pre-wrap">{sim.context_after}</pre>
                              </div>
                            )}
                          </div>
                        ))}
                      </div>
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
                  onClick={() => {
                    setShowWarningsDetail(!showWarningsDetail);
                    if (!showWarningsDetail) {
                      setWarnings([]);
                      setWarningPage(0);
                      setHasMoreWarnings(true);
                      loadWarnings(true);
                    }
                  }}
                  className="px-3 py-1 bg-yellow-500 text-white rounded hover:bg-yellow-600 text-sm"
                >
                  {showWarningsDetail ? 'Hide Warning Logs' : 'Show Warning Logs'}
                </button>
              </div>

              {showWarningsDetail && (
                <div
                  className="mt-4 max-h-72 overflow-y-auto space-y-2 border rounded p-2"
                  onScroll={handleWarningScroll}
                >
                  {warnings.map((warning) => (
                    <div key={warning.id} className="p-2 bg-white border rounded">
                      <p className="text-xs break-words whitespace-pre-wrap">{warning.message}</p>
                      <p className="text-[11px] text-gray-500">Count: {warning.count}</p>
                      <p className="text-[11px] text-gray-400">{warning.first_seen} - {warning.last_seen}</p>
                    </div>
                  ))}
                  {warningLoading && <p className="text-xs text-gray-500">Loading more warnings...</p>}
                  {!hasMoreWarnings && !warningLoading && warnings.length > 0 && (
                    <p className="text-xs text-gray-500">No more warnings</p>
                  )}
                  {!warningLoading && warnings.length === 0 && (
                    <p className="text-xs text-gray-500">No warning logs yet.</p>
                  )}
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
