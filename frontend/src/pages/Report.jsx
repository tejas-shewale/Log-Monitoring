import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { getErrors, sendReport } from '../services/api';
import ReportModal from '../components/ReportModal';

function Report() {
  const { appName } = useParams();
  const navigate = useNavigate();
  const [errorSummary, setErrorSummary] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const res = await getErrors(appName);
        const errors = res.data;
        if (!errors.length) {
          setErrorSummary('No errors available for this app.');
        } else {
          const details = errors
            .map((err, idx) => `${idx + 1}. [${err.count}] ${err.message}`)
            .join('\n\n');

          setErrorSummary(`Application: ${appName}\n` +
            `Total errors: ${errors.length}\n\n` +
            `Error Details:\n${details}`);
        }
      } catch (err) {
        console.error(err);
        setErrorSummary('Failed to load errors.');
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, [appName]);

  const handleSubmit = async (data) => {
    try {
      const payload = {
        application: appName,
        reporter: data.reporter,
        subject: data.subject,
        message: data.message,
        developers: data.developers,
        cc: data.cc,
        error_summary: errorSummary,
      };
      const res = await sendReport(payload);
      if (res.data?.status === 'ok') {
        alert('Report sent successfully.');
        navigate('/');
      } else if (res.data?.saved) {
        const detail = res.data?.error ? ` (${res.data.error})` : '';
        alert(`Report saved to DB but email not sent${detail}. Please verify SMTP settings.`);
        navigate('/');
      } else {
        const detail = res.data?.error || 'unknown reason';
        alert(`Report could not be sent. ${detail}`);
      }
    } catch (err) {
      console.error(err);
      const detail = err.response?.data?.detail || err.message || 'unknown error';
      alert(`Report submission failed: ${detail}`);
    }
  };

  if (loading) return <div className="p-8">Loading...</div>;

  return (
    <div className="bg-gray-50 min-h-screen p-8">
      <div className="max-w-7xl mx-auto">
        <h1 className="text-2xl font-bold mb-4">Report for {appName}</h1>
        <ReportModal
          open={true}
          onClose={() => navigate('/')}
          appName={appName}
          errorMessage={errorSummary}
          onSubmit={handleSubmit}
        />
      </div>
    </div>
  );
}

export default Report;