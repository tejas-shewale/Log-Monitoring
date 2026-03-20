import React, { useEffect, useState } from 'react';

function ReportModal({ open, onClose, appName, errorMessage, onSubmit }) {
  const [reporter, setReporter] = useState('');
  const [subject, setSubject] = useState('');
  const [message, setMessage] = useState('');
  const [developers, setDevelopers] = useState(['dev1@example.com', 'dev2@example.com']);
  const [ccMembers, setCcMembers] = useState(['cc1@example.com']);

  const developerList = [
    { name: 'Dev A', email: 'dev1@example.com' },
    { name: 'Dev B', email: 'dev2@example.com' },
    { name: 'Dev C', email: 'dev3@example.com' },
  ];

  const ccList = [
    { name: 'CC A', email: 'cc1@example.com' },
    { name: 'CC B', email: 'cc2@example.com' },
    { name: 'CC C', email: 'cc3@example.com' },
  ];

  useEffect(() => {
    const today = new Date().toISOString().slice(0, 10);
    setSubject(`Regarding ${appName || 'Application'} errors for Date [${today}]`);
    const summary = errorMessage || '';
    setMessage(
      `These are below errors observed today for ${appName || 'Application'}:\n\n${summary}`
    );
  }, [appName, errorMessage]);


  const submit = (event) => {
    event.preventDefault();
    onSubmit({
      appName,
      reporter,
      subject,
      message,
      developers: developers.join(', '),
      cc: ccMembers.join(', '),
      error_summary: message,
    });
  };

  if (!open) return null;

  return (
    <>
    <div className="fixed inset-0 bg-gray-50 box-shadow bg-opacity-30 z-50 flex items-center justify-center p-4">
      <div className="bg-white rounded-lg w-full max-w-lg p-6 shadow-lg">
        <h3 className="text-xl font-bold mb-3">Report Error</h3>
        <form onSubmit={submit} className="space-y-3">
          <div>
            <label className="block text-sm font-medium text-gray-700">Reporter</label>
            <input
              className="w-full border rounded px-2 py-1 mt-1"
              value={reporter}
              onChange={(e) => setReporter(e.target.value)}
              placeholder="Your name"
              required />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Subject</label>
            <input
              className="w-full border rounded px-2 py-1 mt-1"
              value={subject}
              onChange={(e) => setSubject(e.target.value)}
              required />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Developer list (select one or more)</label>
            <div className="mt-1 border rounded p-2 bg-white max-h-32 overflow-y-auto">
              {developerList.map((dev) => (
                <label key={dev.email} className="flex items-center gap-2 text-sm">
                  <input
                    type="checkbox"
                    checked={developers.includes(dev.email)}
                    onChange={(e) => {
                      if (e.target.checked) {
                        setDevelopers((prev) => [...new Set([...prev, dev.email])]);
                      } else {
                        setDevelopers((prev) => prev.filter((d) => d !== dev.email));
                      }
                    } } />
                  <span>{dev.name} ({dev.email})</span>
                </label>
              ))}
            </div>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">CC members (select one or more)</label>
            <div className="mt-1 border rounded p-2 bg-white max-h-32 overflow-y-auto">
              {ccList.map((cc) => (
                <label key={cc.email} className="flex items-center gap-2 text-sm">
                  <input
                    type="checkbox"
                    checked={ccMembers.includes(cc.email)}
                    onChange={(e) => {
                      if (e.target.checked) {
                        setCcMembers((prev) => [...new Set([...prev, cc.email])]);
                      } else {
                        setCcMembers((prev) => prev.filter((c) => c !== cc.email));
                      }
                    }} />
                  <span>{cc.name} ({cc.email})</span>
                </label>
              ))}
            </div>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Message</label>
            <textarea
              className="w-full border rounded px-2 py-1 mt-1"
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              rows={6}
              required />
          </div>
          <div className="flex justify-end gap-2">
            <button type="button" className="px-3 py-1 rounded bg-slate-200" onClick={onClose}>
              Cancel
            </button>
            <button type="submit" className="px-3 py-1 rounded bg-blue-600 text-white">
              Submit Report
            </button>
          </div>
        </form>
      </div>
    </div>
  </>
  );
}

export default ReportModal;
