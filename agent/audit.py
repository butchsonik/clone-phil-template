"""
audit.py — Append-only SQLite logging for every Clone Phil action.

Schema is defined in `audit_schema.sql`. Initialize with:
  sqlite3 audit.db < audit_schema.sql

Three tables:
  - poll_runs           — one row per scheduled invocation
  - drafts              — one row per draft generated (or boundary hit, or skipped)
  - user_actions        — one row per action you take on a draft

Convention: this module never DELETEs. Audit history is immutable. You need it
to spot drift, justify autonomy graduation, and debug when things go wrong.

If you find yourself wanting to delete rows: don't. Add a `voided=true` column
or write a new corrective row. Audit logs are forensic, not editable.
"""

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Optional

DB_PATH = Path(__file__).parent.parent / "audit.db"


def _utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


def _conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def log_poll_run(
    messages_scanned: int,
    drafts_generated: int,
    boundary_hits: int,
    skipped: int,
    runtime_ms: int,
) -> int:
    """Log a complete poll run. Returns the run_id."""
    with _conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO poll_runs (
                ts, messages_scanned, drafts_generated, boundary_hits, skipped, runtime_ms
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (_utcnow(), messages_scanned, drafts_generated, boundary_hits, skipped, runtime_ms),
        )
        return cur.lastrowid


def log_draft(
    run_id: int,
    channel: str,
    sender: str,
    original_content: str,
    triage_classification: str,
    boundary_hit: bool,
    boundary_category: Optional[str],
    wiki_files_read: list,
    few_shot_examples_used: list,
    draft_content: Optional[str],
    confidence_score: Optional[float],
    factor_scores: Optional[Dict],
    action_taken: str,  # "logged" | "drafted_to_private" | "sent_to_originating" | "skipped"
) -> int:
    """Log a single draft (or skip / boundary hit). Returns the draft_id."""
    with _conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO drafts (
                ts, run_id, channel, sender, original_content,
                triage_classification, boundary_hit, boundary_category,
                wiki_files_read, few_shot_examples_used,
                draft_content, confidence_score, factor_scores,
                action_taken
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                _utcnow(),
                run_id,
                channel,
                sender,
                original_content,
                triage_classification,
                int(boundary_hit),
                boundary_category,
                ",".join(wiki_files_read),
                ",".join(few_shot_examples_used),
                draft_content,
                confidence_score,
                str(factor_scores) if factor_scores else None,
                action_taken,
            ),
        )
        return cur.lastrowid


def log_user_action(
    draft_id: int,
    action: str,  # "approved" | "edited" | "rejected" | "ignored"
    edit_diff: Optional[str] = None,
    notes: Optional[str] = None,
) -> int:
    """Log what the user did with a draft. Returns the action_id."""
    with _conn() as conn:
        cur = conn.execute(
            """
            INSERT INTO user_actions (ts, draft_id, action, edit_diff, notes)
            VALUES (?, ?, ?, ?, ?)
            """,
            (_utcnow(), draft_id, action, edit_diff, notes),
        )
        return cur.lastrowid


def approval_rate(category: Optional[str] = None, days: int = 14) -> Dict:
    """
    Compute approval rate over a rolling window.

    Returns:
      {
        "drafts": int,
        "approved": int,
        "edited": int,
        "rejected": int,
        "approval_rate": float,
      }
    """
    # TODO: implement filtering by category (requires joining drafts + user_actions
    #       and parsing categories — your schema should grow a category column on
    #       drafts table for clean filtering)
    with _conn() as conn:
        rows = conn.execute(
            """
            SELECT ua.action, COUNT(*) as n
            FROM user_actions ua
            JOIN drafts d ON ua.draft_id = d.id
            WHERE ua.ts >= datetime('now', ?)
            GROUP BY ua.action
            """,
            (f"-{days} days",),
        ).fetchall()

    counts = {r["action"]: r["n"] for r in rows}
    drafts = sum(counts.values())
    approved = counts.get("approved", 0)
    edited = counts.get("edited", 0)
    return {
        "drafts": drafts,
        "approved": approved,
        "edited": edited,
        "rejected": counts.get("rejected", 0),
        "approval_rate": (approved + edited) / drafts if drafts else 0.0,
    }
