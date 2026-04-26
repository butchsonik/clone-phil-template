"""
confidence.py — Score a draft on a 0.0–1.0 scale.

Confidence factors:
  1. Wiki coverage of the topic (does the wiki have relevant concept/entity notes?)
  2. Message-type routine vs. novel (routine scores higher)
  3. Recency of similar user-handled messages (last 30 days — has the user
     replied to similar messages and what was the pattern?)
  4. Recipient familiarity (is there an entity note? has the user drafted to
     them before?)

Output (dict):
  {
    "score": float in [0.0, 1.0],
    "factor_scores": {
      "wiki_coverage": float,
      "message_type": float,
      "recency": float,
      "recipient_familiarity": float,
    },
    "reason": "short human-readable explanation",
  }

Calibration:
  - score >= 0.85 — confident
  - score 0.65–0.84 — moderately confident
  - score 0.40–0.64 — low confidence (always Level 1, even if category graduated)
  - score < 0.40 — abort, draft "I'd want to handle this myself" notice instead

Tune the weights based on your actual approval rate by factor. Audit the audit
log monthly to see which factors are over- or under-predictive.
"""

from typing import Dict, List


def score_wiki_coverage(message: str, wiki_hits: List[Dict]) -> float:
    """
    Score how well the wiki covers the topic.

    Args:
      message: the message text
      wiki_hits: list of {path, similarity} dicts from semantic search

    Returns:
      0.0 (no relevant wiki content) to 1.0 (multiple high-similarity hits)
    """
    if not wiki_hits:
        return 0.0
    top_sim = wiki_hits[0].get("similarity", 0.0)
    n_strong = sum(1 for h in wiki_hits if h.get("similarity", 0) > 0.6)
    return min(1.0, top_sim * 0.6 + n_strong * 0.15)


def score_message_type(message: str, msg_type: str) -> float:
    """Score based on whether the message type is routine or novel."""
    routine_types = {"scheduling", "rsvp", "ack", "factual_question"}
    if msg_type in routine_types:
        return 0.9
    return 0.5


def score_recency(message: str, similar_recent: List[Dict]) -> float:
    """
    Score based on how recently the user handled similar messages.

    Args:
      similar_recent: list of {ts, content, user_response} from audit.db,
                      filtered to last 30 days
    """
    if not similar_recent:
        return 0.3
    return min(1.0, len(similar_recent) / 5.0)


def score_recipient_familiarity(recipient: str, has_entity_note: bool, prior_drafts: int) -> float:
    """Score based on whether we know the recipient."""
    base = 0.4 if has_entity_note else 0.1
    return min(1.0, base + 0.1 * prior_drafts)


def score_draft(
    message: str,
    msg_type: str,
    wiki_hits: List[Dict],
    similar_recent: List[Dict],
    recipient: str,
    has_entity_note: bool,
    prior_drafts: int,
) -> Dict:
    """
    Composite confidence score.

    TODO: tune the weights based on your approval-rate audit.
    """
    weights = {
        "wiki_coverage": 0.40,
        "message_type": 0.20,
        "recency": 0.20,
        "recipient_familiarity": 0.20,
    }

    factors = {
        "wiki_coverage": score_wiki_coverage(message, wiki_hits),
        "message_type": score_message_type(message, msg_type),
        "recency": score_recency(message, similar_recent),
        "recipient_familiarity": score_recipient_familiarity(
            recipient, has_entity_note, prior_drafts
        ),
    }

    score = sum(weights[k] * factors[k] for k in weights)

    return {
        "score": score,
        "factor_scores": factors,
        "reason": _explain(score, factors),
    }


def _explain(score: float, factors: Dict) -> str:
    if score >= 0.85:
        strongest = max(factors.items(), key=lambda x: x[1])
        return f"high confidence — strongest signal: {strongest[0]} ({strongest[1]:.2f})"
    weakest = min(factors.items(), key=lambda x: x[1])
    return f"score {score:.2f} — weakest factor: {weakest[0]} ({weakest[1]:.2f})"
