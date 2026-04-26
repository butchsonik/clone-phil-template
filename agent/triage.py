"""
triage.py — Classify an incoming Slack message.

Output one of:
  - addressed_to_user    — DM, @mention, direct reply to user's message
  - channel_broadcast    — info shared in a channel but not addressed
  - fyi                  — copied/cc'd for awareness, no action needed
  - not_relevant         — skip entirely

Input shape (dict):
  {
    "channel": "C0XXXXXX",
    "channel_type": "im" | "channel" | "thread",
    "sender": "U0XXXXXX",
    "user_id": "U0YYYYYY",            # the user (you)
    "content": "...",
    "mentions": ["U0YYYYYY", ...],   # user IDs @-mentioned
    "thread_ts": "..." or None,
    "user_in_thread": bool,           # has the user previously posted in this thread?
  }

Output (dict):
  {
    "classification": one of the above strings,
    "reason": "short human-readable explanation",
  }

Rules of thumb (you customize):
  - If channel_type == "im" → addressed_to_user
  - If user_id in mentions → addressed_to_user
  - If thread_ts and user_in_thread → addressed_to_user (likely a reply to user)
  - If channel_type == "channel" and content matches a topic the user owns → channel_broadcast
  - If sender in user's "fyi senders" set → fyi
  - Else → not_relevant

Tune the rules to your channel landscape. The default in this stub is conservative:
  it returns addressed_to_user for DMs and @mentions, not_relevant for everything else.
"""

from typing import Dict


def classify(msg: Dict) -> Dict:
    """
    Classify a single Slack message.

    Returns a dict with `classification` and `reason`.
    """
    if msg.get("channel_type") == "im":
        return {
            "classification": "addressed_to_user",
            "reason": "direct message",
        }

    user_id = msg.get("user_id")
    if user_id and user_id in msg.get("mentions", []):
        return {
            "classification": "addressed_to_user",
            "reason": "@mention",
        }

    if msg.get("thread_ts") and msg.get("user_in_thread"):
        return {
            "classification": "addressed_to_user",
            "reason": "reply in thread user is part of",
        }

    # TODO: customize. Add channel_broadcast detection for channels the user owns.
    # TODO: customize. Add fyi detection for known fyi-only senders.

    return {
        "classification": "not_relevant",
        "reason": "no addressing signal detected",
    }
