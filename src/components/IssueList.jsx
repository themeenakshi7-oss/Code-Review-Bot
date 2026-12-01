const SEVERITY_COLORS = {
  high: "var(--danger)",
  medium: "var(--warn)",
  low: "var(--info)",
};

export default function IssueList({ issues }) {
  if (!issues.length) {
    return <p className="muted">No issues found. Nice work.</p>;
  }
  return (
    <ul className="issues">
      {issues.map((issue, i) => (
        <li key={`${issue.rule}-${issue.line}-${i}`} className="issue">
          <span className="badge" style={{ background: SEVERITY_COLORS[issue.severity] }}>
            {issue.severity}
          </span>
          <div>
            <p className="issue-msg">{issue.message}</p>
            <p className="muted small">
              Line {issue.line || "—"} · <code>{issue.rule}</code>
            </p>
          </div>
        </li>
      ))}
    </ul>
  );
}
