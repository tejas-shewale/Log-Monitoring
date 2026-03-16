import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { getApplications, getErrors } from "../services/api";

function LogsTable() {
  const navigate = useNavigate();
  const [applications, setApplications] = useState([]);
  const [selectedApps, setSelectedApps] = useState(new Set());
  const [errorDetails, setErrorDetails] = useState({});
  const [startTime, setStartTime] = useState('');
  const [endTime, setEndTime] = useState('');

  const fetchApplications = async (start = '', end = '') => {
    try {
      const params = {};
      if (start) params.start_time = start;
      if (end) params.end_time = end;
      const res = await getApplications(params);
      console.log(res.data);
      setApplications(res.data);
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    fetchApplications(); // eslint-disable-line react-hooks/set-state-in-effect
  }, []);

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
      const allApps = applications.map(app => app.application);
      setSelectedApps(new Set(allApps));
      allApps.forEach(app => fetchErrorDetails(app));
    }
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
              <th className="text-left p-3 font-semibold">
                Application
              </th>
              <th className="text-left p-3 font-semibold">
                Monitoring Period
              </th>
              <th className="text-left p-3 font-semibold">
                Error Types
              </th>
              <th className="text-left p-3 font-semibold">
                Warns
              </th>
            </tr>
          </thead>
          <tbody>
            {applications.map((app) => (
              <tr
                key={app.application}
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
                <td className="p-3 text-gray-500">
                  {app.error_types}
                </td>
                <td className="p-3 font-mono text-gray-800">
                  {app.warns}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {Object.keys(errorDetails).length > 0 && (
        <div className="mt-8">
          <h3 className="text-xl font-semibold mb-4">Error Details</h3>
          {Object.entries(errorDetails).map(([appName, errors]) => (
            <div key={appName} className="mb-6">
              <h4 className="text-lg font-medium mb-2">{appName} Errors</h4>
              <ul className="list-disc list-inside space-y-1">
                {errors.map((error, index) => (
                  <li key={index} className="text-gray-700">
                    {error.message} ({error.count})
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

export default LogsTable;