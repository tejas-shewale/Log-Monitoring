import React, { useEffect, useState, useRef } from 'react';

function ReportModal({ open, onClose, appName, errorMessage, onSubmit }) {
  const [reporter, setReporter] = useState('tejas.shewale@definedge.com');
  const [subject, setSubject] = useState('');
  const [message, setMessage] = useState('');
  const [developers, setDevelopers] = useState([]);
  const [ccMembers, setCcMembers] = useState([]);
  const [devDropdownOpen, setDevDropdownOpen] = useState(false);
  const [ccDropdownOpen, setCcDropdownOpen] = useState(false);

  const reporterOptions = [
    'tejas.shewale@definedge.com',
    'vishakha.dadhe@definedge.com',
    'divyanshu.bisen@definedge.com',

  ];

  const developerList = [
    { name: 'Vishakha Dadhe', email: 'vishakha.dadhe@definedge.com' },
    { name: 'Tejas Shewale', email: 'tejasshewale0502@gmail.com' },
    { name: 'Divyanshu Bisen', email: 'divyanshu.bisen@definedge.com' },
    
  ];

  const ccList = [
      { name: 'Tejas Shewale', email: 'tejshewale007@gmail.com' },
      { name: 'Vishakha Dadhe', email: 'vishakha.dadhe@definedge.com' },
      { name: 'Prasad Bhosale', email: 'prasad.bhosale@definedge.com' },
    
  ];

  // MultiSelect component
  const MultiSelect = ({ label, options, selected, onChange, isOpen, setIsOpen }) => {
    const dropdownRef = useRef(null);

    useEffect(() => {
      const handleClickOutside = (event) => {
        if (dropdownRef.current && !dropdownRef.current.contains(event.target)) {
          setIsOpen(false);
        }
      };
      document.addEventListener('mousedown', handleClickOutside);
      return () => document.removeEventListener('mousedown', handleClickOutside);
    }, [setIsOpen]);

    const toggleOption = (email) => {
      if (selected.includes(email)) {
        onChange(selected.filter(item => item !== email));
      } else {
        onChange([...selected, email]);
      }
    };

    const selectedNames = options.filter(opt => selected.includes(opt.email)).map(opt => opt.name);

    return (
      <div className="relative" ref={dropdownRef}>
        <label className="block text-sm font-medium text-gray-700">{label}</label>
        <div
          className="w-full border rounded px-2 py-1 mt-1 cursor-pointer bg-white min-h-[2.5rem] flex flex-wrap items-center gap-1"
          onClick={() => setIsOpen(!isOpen)}
        >
          {selectedNames.length > 0 ? (
            selectedNames.map(name => (
              <span key={name} className="bg-blue-100 text-blue-800 px-2 py-1 rounded text-sm">
                {name}
              </span>
            ))
          ) : (
            <span className="text-gray-500">Select </span>
          )}
          <span className="ml-auto text-gray-400">▼</span>
        </div>
        {isOpen && (
          <div className="absolute z-10 w-full bg-white border rounded mt-1 max-h-48 overflow-y-auto shadow-lg">
            {options.map((option) => (
              <label key={option.email} className="flex items-center px-3 py-2 hover:bg-gray-100 cursor-pointer">
                <input
                  type="checkbox"
                  checked={selected.includes(option.email)}
                  onChange={() => toggleOption(option.email)}
                  className="mr-2"
                />
                {option.name} ({option.email})
              </label>
            ))}
          </div>
        )}
      </div>
    );
  };

  useEffect(() => {
    const today = new Date().toISOString().slice(0, 10);
    setSubject(`Regarding ${appName || 'Application'} errors for Date [${today}]`);
    const summary = errorMessage || '';
    setMessage(`These are below errors observed today for ${appName || 'Application'}:\n\n${summary}`);
  }, [appName, errorMessage]);

  const submit = (event) => {
    event.preventDefault();

    if (developers.length === 0) {
      alert("Please select at least one developer");
      return;
  }

    if (!reporter.trim()) {
      return;
    }

    onSubmit({
      application: appName,
      reporter: reporter.trim(),
      subject: subject.trim(),
      message: message.trim(),
      developers: developers.join(', '),
      cc: ccMembers.join(', '),
      error_summary: message.trim(),
    });
  };

  if (!open) return null;

  return (
    <div className="fixed inset-0 bg-gray bg-opacity-10 z-50 flex items-center justify-center p-4">
      <div className="bg-white rounded-lg w-full max-w-lg p-6 shadow-lg">
        <h3 className="text-xl font-bold mb-3">Report Error</h3>
        <form onSubmit={submit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700">Reporter</label>
            <select
              className="w-full border rounded px-2 py-1 mt-1"
              value={reporter}
              onChange={(e) => setReporter(e.target.value)}
              required
            >
              {reporterOptions.map((email) => (
                <option key={email} value={email}>{email}</option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700">Subject</label>
            <input
              className="w-full border rounded px-2 py-1 mt-1"
              value={subject}
              onChange={(e) => setSubject(e.target.value)}
              required
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700">Developer list</label>
            <MultiSelect
              
              options={developerList}
              selected={developers}
              onChange={setDevelopers}
              isOpen={devDropdownOpen}
              setIsOpen={setDevDropdownOpen}
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700">CC members</label>
            <MultiSelect
              options={ccList}
              selected={ccMembers}
              onChange={setCcMembers}
              isOpen={ccDropdownOpen}
              setIsOpen={setCcDropdownOpen}
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700">Message</label>
            <textarea
              className="w-full border rounded px-2 py-1 mt-1"
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              rows={6}
              required
            />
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
  );
}

export default ReportModal;
