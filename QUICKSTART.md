# Quickstart

How to fork this template and have a Level 1 Drafter running by Sunday evening.

> Read the [thought-leadership gist](https://gist.github.com/butchsonik/618e4dd1acb9d717ed808db27bfca056) first. This file is the how, that file is the why.

> **Prerequisite:** a six-month-rich Karpathy-style wiki and a voice corpus already exist. If they don't, build the [Work Brain](https://github.com/butchsonik/work-brain-template) first. The agent on a thin wiki produces beige output.

---

## 1. Fork and clone

```bash
gh repo fork butchsonik/clone-phil-template --clone --remote=false
mv clone-phil-template ~/projects/clone-phil
cd ~/projects/clone-phil
```

`git remote rm origin && gh repo create <your-handle>/clone-phil --private --source=. --remote=origin --push` if you want a private mirror.

## 2. Move the skill into Claude Code

```bash
mkdir -p ~/.claude/skills/clone-phil-poll
mv skills/clone-phil-poll.md ~/.claude/skills/clone-phil-poll/SKILL.md
```

Open the SKILL.md and customize the `<TODO: ...>` markers — channels to poll, your private review channel ID, paths to your wiki and voice corpus.

## 3. Initialize the audit DB

```bash
sqlite3 audit.db < audit_schema.sql
```

## 4. Customize the boundary list

```bash
$EDITOR config/boundaries.yaml
```

**Read this file carefully.** The boundaries are what keep the agent from blowing up your career. The starter list is conservative; only soften it if you understand the consequence.

## 5. Customize the autonomy level config

```bash
$EDITOR config/autonomy_levels.yaml
```

Start everything at Level 1. Resist the urge to start higher. Resist the urge to put any high-stakes category into the graduable set.

## 6. Customize the Python helpers

The four files in `agent/` are starter docstrings. You need to actually write the logic before running. Read them. They tell you what each one does and what shape the input/output should take.

```bash
$EDITOR agent/triage.py
$EDITOR agent/boundary_check.py
$EDITOR agent/confidence.py
$EDITOR agent/audit.py
```

This is the part that takes a weekend. There is no shortcut. The judgment is yours; the helpers encode it.

## 7. First dry run (Level 0 — Observer)

Before scheduling anything, run the skill manually in Claude Code with autonomy level forced to 0:

```
Run the clone-phil-poll skill, observer mode (no drafts posted).
```

The skill will run end-to-end but log to `audit.db` instead of posting. Read the audit log. Are the triage decisions right? Are the boundary checks catching the right messages? Are the confidence scores reasonable?

Iterate until the observer-mode behavior matches what you'd want at Level 1.

## 8. Bump to Level 1 (Drafter)

Edit `config/autonomy_levels.yaml`, set default to Level 1. Run the skill manually one more time. Verify drafts post to your private review channel and nowhere else.

## 9. Schedule via LaunchAgent (macOS)

```bash
cp examples/com.<your-handle>.clone-phil-poll.plist ~/Library/LaunchAgents/
launchctl load ~/Library/LaunchAgents/com.<your-handle>.clone-phil-poll.plist
```

(The plist isn't in this template; you write it. 5-minute interval, weekday hours.)

## 10. First two weeks

- Review every draft.
- When a draft is wrong, write down *why* in `voice/agent-calibration-notes.md` (in your wiki).
- When a draft is missing a wiki concept, propose adding the concept.
- When the boundary check misses something, tighten the list.

After two weeks: pull the audit log. Approval rate by category. Most-rejected patterns. Wiki gaps the agent hit. This is the calibration loop.

## 11. (Maybe) graduate one category to Level 2

Only after sustained 90%+ approval at Level 1 in a specific category, and only for low-stakes categories (meeting RSVPs, scheduling acks, simple factual replies). Strategic categories never graduate. Most users sit at Level 1 forever and that's correct.

---

## What to expect

- **Day 1:** the agent will draft something embarrassing. Reject it. Write down why.
- **Week 1:** approval rate around 30%. Lots of calibration. This is normal.
- **Week 2–4:** approval rate climbing toward 50–70% as the calibration notes feed back into the skill.
- **Month 2:** the agent has cleared 30%+ of the noise out of your evenings. Tangible.
- **Month 6:** Level 1 in your most active categories at 70–80% approval. Some operational categories ready to graduate.

The compounding curve is real. The freed builder time is real. The autonomy ceiling is intentional.

---

*Questions / improvements: file an issue at [butchsonik/clone-phil-template](https://github.com/butchsonik/clone-phil-template/issues).*
