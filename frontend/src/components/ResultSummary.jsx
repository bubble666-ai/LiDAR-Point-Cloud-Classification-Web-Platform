function formatPercent(value) {
  return `${Number(value ?? 0).toFixed(2)}%`;
}

export default function ResultSummary({ summary = {}, totalPoints = 0 }) {
  const classes = Object.entries(summary);

  if (!classes.length) {
    return <p>No classification results available yet.</p>;
  }

  return (
    <div className="result-summary">
      <h2>Classification Summary</h2>
      <p>Total points: {totalPoints}</p>
      <table>
        <thead>
          <tr>
            <th>Class</th>
            <th>Count</th>
            <th>Percent</th>
          </tr>
        </thead>
        <tbody>
          {classes.map(([className, stats]) => (
            <tr key={className}>
              <td>{className}</td>
              <td>{stats.count}</td>
              <td>{formatPercent(stats.percent)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
