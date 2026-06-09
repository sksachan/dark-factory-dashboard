import ReactMarkdown from "react-markdown";
import { RunSummary, RunDetail } from "../types";

interface Props {
  summary: RunSummary;
  isExpanded: boolean;
  onToggle: () => void;
  detail: RunDetail | null;
}

function decisionClass(decision: string | null): string {
  if (!decision) return "decision-grey";
  if (decision === "AUTO_MERGE_ALLOWED") return "decision-green";
  if (decision === "NEEDS_HUMAN_REVIEW") return "decision-amber";
  if (decision === "REJECTED") return "decision-red";
  return "decision-grey";
}

export default function RunCard({ summary, isExpanded, onToggle, detail }: Props) {
  return (
    <div className="run-card">
      <div
        className="run-card-header"
        onClick={onToggle}
        role="button"
        tabIndex={0}
        onKeyDown={(e) => e.key === "Enter" && onToggle()}
      >
        <span className="run-id">{summary.run_id}</span>
        <div className="run-meta">
          <span>{summary.timestamp}</span>
          <span>risk: {summary.risk_level}</span>
          <span className={decisionClass(summary.release_decision)}>
            {summary.release_decision ?? "—"}
          </span>
          <span>{isExpanded ? "▲" : "▼"}</span>
        </div>
      </div>
      {isExpanded && (
        <div className="run-card-body">
          <div className="artifact-section">
            <h3>User Stories</h3>
            {detail?.user_stories_md ? (
              <ReactMarkdown>{detail.user_stories_md}</ReactMarkdown>
            ) : (
              <p className="artifact-placeholder">Not available for this run</p>
            )}
          </div>
          <div className="artifact-section">
            <h3>Technical Spec</h3>
            {detail?.technical_spec_md ? (
              <ReactMarkdown>{detail.technical_spec_md}</ReactMarkdown>
            ) : (
              <p className="artifact-placeholder">Not available for this run</p>
            )}
          </div>
          <div className="artifact-section">
            <h3>Policy Decision</h3>
            {detail?.policy_decision ? (
              <pre className="policy-json">
                <code>{JSON.stringify(detail.policy_decision, null, 2)}</code>
              </pre>
            ) : (
              <p className="artifact-placeholder">Not available for this run</p>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
