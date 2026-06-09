import { useState, useEffect } from "react";
import { RunSummary, RunDetail } from "../types";
import RunCard from "./RunCard";

export default function RunHistory() {
  const [runs, setRuns] = useState<RunSummary[]>([]);
  const [loading, setLoading] = useState(false);
  const [expandedId, setExpandedId] = useState<string | null>(null);
  const [detailCache, setDetailCache] = useState<Record<string, RunDetail>>({});

  const fetchRuns = async () => {
    setLoading(true);
    try {
      const res = await fetch("/api/runs");
      if (res.ok) {
        const data = await res.json();
        setRuns(data.runs);
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchRuns();
  }, []);

  const handleToggle = async (runId: string) => {
    if (expandedId === runId) {
      setExpandedId(null);
      return;
    }
    setExpandedId(runId);
    if (!detailCache[runId]) {
      const res = await fetch(`/api/runs/${runId}`);
      if (res.ok) {
        const detail: RunDetail = await res.json();
        setDetailCache((prev) => ({ ...prev, [runId]: detail }));
      }
    }
  };

  return (
    <div>
      <div className="run-history-header">
        <h2>Run History</h2>
        <button className="btn-refresh" onClick={fetchRuns} disabled={loading}>
          {loading ? "Loading…" : "Refresh"}
        </button>
      </div>
      {loading && runs.length === 0 && <p>Loading…</p>}
      {!loading && runs.length === 0 && (
        <p className="empty-state">No factory runs yet</p>
      )}
      {runs.map((run) => (
        <RunCard
          key={run.run_id}
          summary={run}
          isExpanded={expandedId === run.run_id}
          onToggle={() => handleToggle(run.run_id)}
          detail={detailCache[run.run_id] ?? null}
        />
      ))}
    </div>
  );
}
