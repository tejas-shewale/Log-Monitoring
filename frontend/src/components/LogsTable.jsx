import React, { useEffect, useState, useCallback } from "react";
import { useNavigate } from "react-router-dom";
import { getApplications, getErrors, resetDatabase, sendReport } from "../services/api";
import ReportModal from "./ReportModal";

function LogsTable() {
  const navigate = useNavigate();
  const [applications, setApplications] = useState([]);
  const [selectedApps, setSelectedApps] = useState(new Set());
  const [errorDetails, setErrorDetails] = useState({});
  const [appStatus, setAppStatus] = useState({});
  const [startTime, setStartTime] = useState('');
  const [endTime, setEndTime] = useState('');
  const [autoRefreshInterval, setAutoRefreshInterval] = useState(0);
  const [isAutoRefreshing, setIsAutoRefreshing] = useState(false);
  const [reportOpen, setReportOpen] = useState(false);
  const [reportTarget, setReportTarget] = useState('');
  const [reportErrorMsg, setReportErrorMsg] = useState('');
  const [reportFeedback, setReportFeedback] = useState('');

const fetchApplications = useCallback(async (start = '', end = '') => {
  try {
    const params = {};
    if (start) params.start_time = new Date(start).toISOString();
    if (end) params.end_time = new Date(end).toISOString();

    const res = await getApplications(params);
    setApplications(res.data);

    // Load status from backend if available, otherwise keep existing manual status
    setAppStatus((prev) => {
      const status = {};
      res.data.forEach((app) => {
        status[app.application] = app.status || prev[app.application] || 'Not Open';
      });
      return { ...prev, ...status };
    });

  } catch (err) {
    console.error(err);
  }
}, []);   // ✅ EMPTY DEPENDENCY

  useEffect(() => {
    // fetchApplications sets component state; we are intentionally calling it once on mount.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    fetchApplications(startTime, endTime);
  }, [fetchApplications, startTime, endTime]);

  useEffect(() => {
    let timer = null;
    if (autoRefreshInterval > 0) {
      setIsAutoRefreshing(true);
      timer = setInterval(() => {
        fetchApplications(startTime, endTime);
      }, autoRefreshInterval);
    } else {
      setIsAutoRefreshing(false);
    }

    return () => {
      if (timer) {
        clearInterval(timer);
      }
    };
  }, [autoRefreshInterval, startTime, endTime, fetchApplications]);

  const handleCheckboxChange = (appName) => {
    const newSelected = new Set(selectedApps);
    if (newSelected.has(appName)) {
      newSelected.delete(appName);
      setErrorDetails(prev => {
        const newDetails = { ...prev };
        delete newDetails[appName];
        return newDetails;
      });
    } else {
      newSelected.add(appName);
      fetchErrorDetails(appName);
    }
    setSelectedApps(newSelected);
  };

  const fetchErrorDetails = async (appName) => {
    try {
      const res = await getErrors(appName);
      setErrorDetails(prev => ({ ...prev, [appName]: res.data }));
    } catch (err) {
      console.error(err);
    }
  };

  const handleSelectAll = () => {
    if (selectedApps.size === applications.length) {
      setSelectedApps(new Set());
      setErrorDetails({});
    } else {
      const allApps = applications.map((app) => app.application);
      setSelectedApps(new Set(allApps));
      allApps.forEach((app) => fetchErrorDetails(app));
    }
  };

  const handleStatusChange = (appName, status) => {
    setAppStatus((prev) => ({ ...prev, [appName]: status }));
  };

  const buildErrorSummary = (appName) => {
    const errorsForApp = errorDetails[appName] || [];
    if (!errorsForApp.length) {
      return 'No errors available for this app.';
    }

    const countGroup = errorsForApp.reduce((acc, err) => {
      const root = err.message.split('\n')[0];
      acc[root] = (acc[root] || 0) + (err.count || 1);
      return acc;
    }, {});

    const typeLines = Object.entries(countGroup)
      .map(([errorText, count]) => `- ${count} x ${errorText}`)
      .join('\n');

    const details = errorsForApp
      .map((err, idx) => `${idx + 1}. [${err.count}] ${err.message}`)
      .join('\n\n');

    return `Application: ${appName}\n` +
      `Types today: ${Object.keys(countGroup).length} (see list below)\n\n` +
      `Type counts:\n${typeLines}\n\n` +
      `All entries:\n${details}`;
  };

  const handleResetDatabase = async () => {
    try {
      await resetDatabase();
      await fetchApplications(startTime, endTime);
      alert('Database reset completed; logs will be ingested again.');
    } catch (err) {
      console.error(err);
      alert('Database reset failed. Check console logs.');
    }
  };

  const submitReport = async (data) => {
    try {
      const payload = {
        application: data.application,
        reporter: data.reporter,
        subject: data.subject,
        message: data.message,
        developers: data.developers,
        cc: data.cc,
        error_summary: data.error_summary,
      };
      const res = await sendReport(payload);
      if (res.data?.status === 'ok' && res.data?.email_sent) {
        setReportFeedback('Report sent successfully.');
      } else if (res.data?.status === 'ok' && !res.data?.email_sent) {
        setReportFeedback('Report saved but email could not be sent.');
      } else {
        setReportFeedback('Report could not be sent.');
      }
    } catch (err) {
      console.error(err);
      setReportFeedback('Report submission failed.');
    }
    setReportOpen(false);
  };

  const openReport = (appName, errorMsg = '') => {
    setReportTarget(appName);
    setReportErrorMsg(errorMsg);
    setReportOpen(true);
  };

  return (
    <div className="bg-white border shadow-sm rounded-lg p-6">
      <div className="flex justify-between items-center mb-6 border-b pb-2">
        <h2 className="text-2xl font-semibold">
          Applications Summary
        </h2>
        <div className="flex gap-4 items-end">
          <div>
            <label className="block text-sm font-medium text-gray-700">Start Time</label>
            <input
              type="datetime-local"
              value={startTime}
              onChange={(e) => setStartTime(e.target.value)}
              className="mt-1 block w-full border-gray-300 rounded-md shadow-sm"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">End Time</label>
            <input
              type="datetime-local"
              value={endTime}
              onChange={(e) => setEndTime(e.target.value)}
              className="mt-1 block w-full border-gray-300 rounded-md shadow-sm"
            />
          </div>
          <button
            onClick={() => fetchApplications(startTime, endTime)}
            className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600"
          >
            Fetch Data
          </button>
        </div>
      </div>
      <div className="flex flex-wrap justify-start items-center mb-2 gap-2">
        <button
          onClick={() => fetchApplications(startTime, endTime)}
          className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600"
        >
          Refresh
        </button>
        <button
          onClick={handleResetDatabase}
          className="px-4 py-2 bg-red-500 text-white rounded hover:bg-red-600"
        >
          Reset Database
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
      <div className="overflow-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b bg-gray-50">
              <th className="text-left p-3 font-semibold">
                <input
                  type="checkbox"
                  checked={selectedApps.size === applications.length && applications.length > 0}
                  onChange={handleSelectAll}
                />
              </th>
              <th className="text-left p-3 font-semibold">Application</th>
              <th className="text-left p-3 font-semibold">Time Range</th>
              <th className="text-left p-3 font-semibold">Errors</th>
              <th className="text-left p-3 font-semibold">Warns</th>
              <th className="text-left p-3 font-semibold">STATUS</th>
            </tr>
          </thead>
          <tbody>
            {applications.map((app) => (
              <React.Fragment key={app.application}>
                <tr
                  className="border-b hover:bg-gray-50 transition"
                >
                  <td className="p-3">
                    <input
                      type="checkbox"
                      checked={selectedApps.has(app.application)}
                      onChange={() => handleCheckboxChange(app.application)}
                    />
                  </td>
                  <td className="p-3">
                    <button
                      onClick={() => navigate(`/application/${app.application}`)}
                      className="text-blue-600 hover:text-blue-800 underline"
                    >
                      {app.application}
                    </button>
                  </td>
                  <td className="p-3 text-gray-600">
                    {app.monitoring_from && app.monitoring_to ?
                      `${new Date(app.monitoring_from).toLocaleString()} - ${new Date(app.monitoring_to).toLocaleString()}` :
                      'No logs yet'}
                  </td>
                  <td className="p-3 text-gray-500">{app.error_types}</td>
                  <td className="p-3 font-mono text-gray-800">{app.warns}</td>
                  <td className="p-3">
                    <div className="flex items-center gap-2">
                      <select
                        value={appStatus[app.application] || 'Not Open'}
                        onChange={(e) => handleStatusChange(app.application, e.target.value)}
                        className="border rounded px-2 py-1 text-sm"
                      >
                        <option>Not Open</option>
                        <option>Open</option>
                        <option>Close</option>
                        <option>Resolved</option>
                      </select>
                      <button
                        onClick={() => openReport(app.application)}
                        className="px-2 py-1 text-xs rounded bg-red-500 text-white hover:bg-red-600"
                      >
                        Report
                      </button>
                    </div>
                  </td>
                </tr>
                {selectedApps.has(app.application) && errorDetails[app.application] && (
                  <tr className="bg-gray-50">
                    <td colSpan="6" className="p-4">
                      <h4 className="text-lg font-medium mb-2">{app.application} Errors</h4>
                      <ul className="list-disc list-inside space-y-1">
                        {errorDetails[app.application].map((error, index) => (
                          <li key={error.id || index} className="text-gray-700">
                            <strong>Type {index + 1}:</strong> {error.message} (<span className="font-semibold">{error.count}</span>)
                          </li>
                        ))}
                      </ul>
                    </td>
                  </tr>
                )}
              </React.Fragment>
            ))}
          </tbody>
        </table>
      </div>
      <ReportModal
        open={reportOpen}
        onClose={() => setReportOpen(false)}
        appName={reportTarget}
        errorMessage={reportErrorMsg}
        onSubmit={submitReport}
      />
      {reportFeedback && (
        <div className="fixed bottom-4 right-4 bg-green-100 text-green-700 border border-green-300 p-2 rounded">
          {reportFeedback}
        </div>
      )}
    </div>
  );
}

export default LogsTable;