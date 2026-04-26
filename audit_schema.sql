-- audit_schema.sql
-- Initialize: sqlite3 audit.db < audit_schema.sql
--
-- Append-only by convention. Do not enable DELETE. Audit history is immutable.

CREATE TABLE IF NOT EXISTS poll_runs (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    ts                  TEXT NOT NULL,                  -- UTC ISO8601
    messages_scanned    INTEGER NOT NULL DEFAULT 0,
    drafts_generated    INTEGER NOT NULL DEFAULT 0,
    boundary_hits       INTEGER NOT NULL DEFAULT 0,
    skipped             INTEGER NOT NULL DEFAULT 0,
    runtime_ms          INTEGER NOT NULL DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_poll_runs_ts ON poll_runs(ts DESC);

CREATE TABLE IF NOT EXISTS drafts (
    id                       INTEGER PRIMARY KEY AUTOINCREMENT,
    ts                       TEXT NOT NULL,
    run_id                   INTEGER NOT NULL,
    channel                  TEXT NOT NULL,
    sender                   TEXT NOT NULL,
    original_content         TEXT NOT NULL,
    triage_classification    TEXT NOT NULL,
    boundary_hit             INTEGER NOT NULL DEFAULT 0,
    boundary_category        TEXT,
    wiki_files_read          TEXT,                       -- comma-separated paths
    few_shot_examples_used   TEXT,
    draft_content            TEXT,                       -- NULL if boundary_hit or skipped
    confidence_score         REAL,
    factor_scores            TEXT,                       -- str(dict) or JSON
    action_taken             TEXT NOT NULL,              -- logged | drafted_to_private | sent_to_originating | skipped
    FOREIGN KEY (run_id) REFERENCES poll_runs(id)
);

CREATE INDEX IF NOT EXISTS idx_drafts_ts ON drafts(ts DESC);
CREATE INDEX IF NOT EXISTS idx_drafts_run_id ON drafts(run_id);
CREATE INDEX IF NOT EXISTS idx_drafts_channel ON drafts(channel);

CREATE TABLE IF NOT EXISTS user_actions (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    ts          TEXT NOT NULL,
    draft_id    INTEGER NOT NULL,
    action      TEXT NOT NULL,                            -- approved | edited | rejected | ignored
    edit_diff   TEXT,                                     -- NULL unless action=edited
    notes       TEXT,
    FOREIGN KEY (draft_id) REFERENCES drafts(id)
);

CREATE INDEX IF NOT EXISTS idx_user_actions_ts ON user_actions(ts DESC);
CREATE INDEX IF NOT EXISTS idx_user_actions_draft_id ON user_actions(draft_id);
