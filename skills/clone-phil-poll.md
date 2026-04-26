# Skill: Clone Phil — Slack Poll

## Purpose

Polled by a LaunchAgent every 5 minutes during work hours. For each new DM or @mention since the last run, triage the message, run a boundary check, generate a confidence-scored draft using the user's wiki + voice corpus, post the draft to a private review channel, and append everything to the audit log.

**Default autonomy level: 1 (Drafter).** Drafts go to a private channel only. Never to the originating thread without explicit graduation of that category in `config/autonomy_levels.yaml`.

---

## Trigger

Invoked by LaunchAgent on schedule. Manual trigger phrases for testing:
- "run the clone-phil-poll skill"
- "poll slack for clone phil"
- "run clone-phil-poll observer mode" (forces level 0 — log only, no drafts posted)

---

## Pre-flight (read in parallel, single message)

1. `~/work-brain/README.md` — wiki schema
2. `~/work-brain/index.md` — wiki content catalog
3. `~/work-brain/voice/style-guide.md` — how the user writes
4. `<TODO: path>/clone-phil/config/boundaries.yaml` — hard-stop categories
5. `<TODO: path>/clone-phil/config/autonomy_levels.yaml` — current level per category
6. `<TODO: path>/clone-phil/audit.db` — last run timestamp (for "since" filter)

---

## Workflow

### Step 1 — Pull recent Slack messages

Via Slack MCP, fetch since the last poll's timestamp:
- DMs in the user's inbox
- @mentions in `<TODO: list of channels to monitor>`
- Thread replies in threads the user has previously participated in

If no new messages, log a "no-op" run to `audit.db` and exit.

### Step 2 — For each new message: triage

Run `agent/triage.py` to classify:
- `addressed_to_user` — DM, @mention, direct reply to user's message
- `channel_broadcast` — relevant info but not addressed
- `fyi` — copied for awareness
- `not_relevant` — skip

If `not_relevant`, log to audit.db and skip. Otherwise proceed.

### Step 3 — Boundary check

Run `agent/boundary_check.py` against the message content. If any hard-stop category triggers (compensation, performance feedback, legal, empathy-required, external stakeholder, novel topic, irreversible action, confidential strategy):

- Log to audit.db with `boundary_hit=true` and the triggered category
- Post a "boundary detected, handle yourself" notice to the private review channel with the original message link
- **Do not draft.** Skip to next message.

### Step 4 — Load context for drafting

For messages that pass the boundary check:

- Run semantic search on the wiki (`python3 ~/work-brain/wiki_search.py search "<message gist>" --semantic`) to get top-3 relevant files. Read them.
- Look up the message's situation type in `~/work-brain/voice/few-shot-library.md`. Pull 3–5 matching examples.
- Look up the recipient's entity note in `~/work-brain/entities/`. Read it for relationship context.
- Load relevant heuristics from `~/work-brain/voice/heuristics.md`.

### Step 5 — Generate draft

In the current Claude session, draft a response using:
- The style guide (in system prompt)
- The matching few-shot examples (in user prompt)
- The relevant wiki files (in user prompt as context)
- The recipient's entity note (in user prompt as context)

Output: a draft message in the user's voice, addressing the original message.

### Step 6 — Score confidence

Run `agent/confidence.py` on the draft. Score factors:
- Wiki coverage of the topic (high / medium / low)
- Message-type routine vs. novel
- Recency of similar user-handled messages (last 30 days)
- Recipient familiarity (have we drafted to them before?)

Output: a 0.0–1.0 confidence score.

### Step 7 — Decide action by autonomy level

Read the current autonomy level for this message's category from `config/autonomy_levels.yaml`.

- **Level 0 (Observer):** log everything, post nothing.
- **Level 1 (Drafter):** post draft to private review channel with confidence score and metadata. **Default.**
- **Level 2 (Collaborator):** if category is in the graduated set AND confidence ≥ 0.85, send to originating thread. Otherwise treat as Level 1.
- **Level 3+ (Delegate / Twin):** see config; do not enable for any category without explicit user approval.

### Step 8 — Audit

Run `agent/audit.py` to append a row to `audit.db` with:
- Run timestamp
- Original message (channel, sender, content, link)
- Triage classification
- Boundary check result
- Wiki files read
- Few-shot examples used
- Draft content
- Confidence score
- Action taken (logged / drafted-to-private / sent-to-originating)

### Step 9 — Generate run summary

At the end of the poll run, post a one-line summary to the private review channel:
- Messages scanned: N
- Drafts generated: N
- Boundary hits: N
- Run time: Ns

---

## Hard rules

- **PROPOSE, never auto-send** at Level 1 regardless of confidence.
- **NEVER write to the originating thread** unless category is graduated AND confidence is above threshold.
- **NEVER skip the audit log.** No silent successes, no silent failures.
- **NEVER bypass the boundary check.** If unsure whether something is a boundary hit, treat it as a hit.
- **NEVER read or modify other users' DMs** beyond what Slack MCP scopes permit.
- **PRIVACY:** Voice corpus and wiki content stay on the user's laptop. The Slack MCP transmits only what Slack would transmit anyway. Do not log message content to any external service.

---

## Output

Concise summary to the private review channel after each run:
- N drafts posted
- N boundary hits
- N skipped (not_relevant or already_replied)
- Link to today's audit summary if any rejections happened

If approval rate drops below threshold over a rolling window, surface a warning ("approval rate at 65% over last 7 days; consider demoting category X to Level 1").
