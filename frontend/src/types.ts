export interface RunSummary {
  run_id: string;
  timestamp: string;
  risk_level: string;
  release_decision: string | null;
}

export interface RunDetail extends RunSummary {
  user_stories_md: string | null;
  technical_spec_md: string | null;
  policy_decision: Record<string, unknown> | null;
}
