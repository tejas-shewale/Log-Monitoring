
// This component displays the similar errors panel with the base error and its similar errors.
function SimilarErrorsPanel({ similarData, onClose }) {
  if (!similarData) return null;

  return (
    <div className="mt-4 p-3 bg-green-50 border border-green-200 rounded">
      <div className="flex justify-between items-center mb-2">
        <h3 className="font-semibold">Similar Errors (Total: {similarData.total_similar_count})</h3>
        <button
          onClick={onClose}
          className="text-sm text-red-500 hover:text-red-700"
        >
          Close Similar
        </button>
      </div>

      <div className="space-y-3">
        <div className="p-2 bg-white rounded border">
          <p className="text-xs text-gray-600">Base Error:</p>
          {similarData.base_error.context_before && (
            <div className="text-xs text-gray-500 mb-1">
              <strong>Before:</strong>
              <pre className="whitespace-pre-wrap">{similarData.base_error.context_before}</pre>
            </div>
          )}
          <pre className="whitespace-pre-wrap text-sm text-red-600">{similarData.base_error.message}</pre>
          {similarData.base_error.context_after && (
            <div className="text-xs text-gray-500 mt-1">
              <strong>After:</strong>
              <pre className="whitespace-pre-wrap">{similarData.base_error.context_after}</pre>
            </div>
          )}
          <p className="text-xs text-gray-500">Count: {similarData.base_error.count}</p>
        </div>

        {similarData.similar_errors.map((sim) => (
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
  );
}

export default SimilarErrorsPanel;
