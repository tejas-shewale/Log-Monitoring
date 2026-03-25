import React from 'react';

function WarningLogsPanel({ warnings, warningLoading, hasMoreWarnings, showWarningsDetail, onToggle, onScroll }) {
  if (!showWarningsDetail) return null;

  return (
    <div className="mt-4 max-h-72 overflow-y-auto space-y-2 border rounded p-2" onScroll={onScroll}>
      {warnings.map((warning, idx) => (
        <div key={warning._id} className="p-2 bg-white border rounded">
          <p className="text-xs font-semibold">Type {idx + 1} (warn):</p>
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
  );
}

export default WarningLogsPanel;
