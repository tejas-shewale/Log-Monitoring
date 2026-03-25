function ContextPanel({ item, expandedId }) {
  const isExpanded = expandedId === item._id;

  if (!isExpanded) return null;

  return (
    <div className="mt-2 p-2 bg-gray-50 rounded text-xs font-mono">
      {item.context_before && (
        <div className="mb-2">
          <strong>Before:</strong>
          <pre className="whitespace-pre-wrap">{item.context_before}</pre>
        </div>
      )}
      <div className="mb-2">
        <strong>Error:</strong>
        <pre className="whitespace-pre-wrap text-red-600">{item.message}</pre>
      </div>
      {item.context_after && (
        <div>
          <strong>After:</strong>
          <pre className="whitespace-pre-wrap">{item.context_after}</pre>
        </div>
      )}
    </div>
  );
}


export default ContextPanel;    