"""
boundary_check.py — Hard-stop categories that the agent never auto-handles.

Reads `config/boundaries.yaml` and matches the message content against
keyword patterns, regex patterns, and heuristics.

Output (dict):
  {
    "boundary_hit": bool,
    "category": str or None,           # e.g., "compensation", "legal", "empathy_required"
    "matched_patterns": [str, ...],
    "reason": "short human-readable explanation",
  }

Default behavior on uncertainty: treat as boundary hit. Better to have the user
handle a non-boundary message than have the agent draft a boundary message.

The categories you should never auto-send (regardless of confidence or autonomy
level — these are HARD-coded into the boundary list):

  - compensation: salary, headcount, offer negotiation
  - performance: feedback to a report, perf review, PIP-adjacent
  - legal: lawsuits, NDA, contracts, IP claims
  - empathy_required: bad news, condolences, apologies, family/health emergencies
  - external_stakeholders: customers, partners, vendors, recruiting candidates
  - novel_topic: first time this topic has come up (no prior wiki coverage)
  - irreversible: commits, approvals, anything where "we can fix it tomorrow" doesn't apply
  - confidential_strategy: board-level, M&A signals, reorg conversations
  - manager_position_change: anything to your manager that signals a stance they
    haven't seen yet
  - personal_to_someone: birthday wishes, get-wells, anniversary notes

Implementation:
  - Each category has a list of keyword patterns and regex patterns in
    config/boundaries.yaml
  - This function loads the config, matches against the message content, and
    returns the first category that hits (or boundary_hit=False if none)
  - You can also implement heuristic functions per category (e.g., novel_topic
    requires checking the wiki for prior coverage)
"""

import re
import yaml
from pathlib import Path
from typing import Dict, List

CONFIG_PATH = Path(__file__).parent.parent / "config" / "boundaries.yaml"


def load_boundaries() -> Dict:
    """Load and parse the boundaries YAML."""
    with open(CONFIG_PATH) as f:
        return yaml.safe_load(f)


def check(content: str, context: Dict = None) -> Dict:
    """
    Check a message against the boundary list.

    Args:
      content: the message text
      context: optional dict with metadata (sender role, channel type, wiki coverage, etc.)

    Returns:
      A dict with boundary_hit, category, matched_patterns, reason.
    """
    boundaries = load_boundaries()
    context = context or {}

    matched = []
    for category, rules in boundaries.get("categories", {}).items():
        for kw in rules.get("keywords", []):
            if kw.lower() in content.lower():
                matched.append((category, f"keyword: {kw}"))

        for rx in rules.get("regex", []):
            if re.search(rx, content, re.IGNORECASE):
                matched.append((category, f"regex: {rx}"))

    # TODO: implement heuristic checks (e.g., novel_topic needs to query the wiki)
    # TODO: implement context-based checks (e.g., external_stakeholders triggered
    #       when sender's domain is not your employer's)

    if matched:
        first_category, first_pattern = matched[0]
        return {
            "boundary_hit": True,
            "category": first_category,
            "matched_patterns": [m[1] for m in matched],
            "reason": f"hit {first_category} via {first_pattern}",
        }

    return {
        "boundary_hit": False,
        "category": None,
        "matched_patterns": [],
        "reason": "no boundary triggered",
    }
