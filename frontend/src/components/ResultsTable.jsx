// Results table: one row per classified reading, with the Result cell
// color-coded PASS/INSPECT/FAIL.

const RESULT_CLASS = {
  PASS: "result-pass",
  INSPECT: "result-inspect",
  FAIL: "result-fail",
};

export default function ResultsTable({ readings }) {
  if (!readings || readings.length === 0) {
    return <p className="empty">No readings to display.</p>;
  }

  return (
    <div className="table-wrap">
      <table className="results-table">
        <thead>
          <tr>
            <th>Timestamp</th>
            <th>Component</th>
            <th>Type</th>
            <th>Fault %</th>
            <th>Result</th>
          </tr>
        </thead>
        <tbody>
          {readings.map((r, i) => (
            <tr key={i} className={i % 2 ? "alt" : ""}>
              <td>{r.timeStamp}</td>
              <td>{r.component}</td>
              <td>{r.type}</td>
              <td>{r.fault}</td>
              <td className={RESULT_CLASS[r.result] || ""}>{r.result}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
