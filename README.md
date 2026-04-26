# Clone Phil — Template

**A Slack-drafter agent built on your own Karpathy-style wiki and your own voice corpus, with a graduated autonomy ladder.**

*Maintained by [your name] + Claude*
*Bootstrapped: YYYY-MM-DD*

> **The thought-leadership writeup is at [this gist](https://gist.github.com/butchsonik/618e4dd1acb9d717ed808db27bfca056). Read it first.**
> **Companion to [butchsonik/work-brain-template](https://github.com/butchsonik/work-brain-template) (the wiki layer this agent reads from).**
> **Quickstart: see [QUICKSTART.md](./QUICKSTART.md).**

---

## What's in this template

The minimum viable scaffold for a personal Slack-drafter agent. Light by design. You will need to customize every file before running.

```
clone-phil-template/
├── README.md                # this file
├── QUICKSTART.md            # how to fork, customize, and bootstrap
├── LICENSE                  # MIT
├── .gitignore
│
├── skills/
│   └── clone-phil-poll.md   # the orchestration SKILL.md (move to ~/.claude/skills/)
│
├── agent/
│   ├── triage.py            # is this message for me?
│   ├── boundary_check.py    # does it hit a hard-stop category?
│   ├── confidence.py        # score the draft
│   └── audit.py             # append-only SQLite logging
│
├── config/
│   ├── boundaries.yaml      # hard-stop categories
│   └── autonomy_levels.yaml # the five-level ladder
│
└── audit_schema.sql         # initial DB schema
```

## Prerequisites

- A working Karpathy-style wiki at `~/work-brain/` (or wherever). Three months of disciplined use minimum. The agent on a thin wiki produces beige output.
- A voice corpus at `~/work-brain/voice/`: examples folder, style guide, few-shot library, heuristics. See the [Work Brain gist](https://gist.github.com/butchsonik/a9e643f69217c1584f407f491e3f22b0) for the wiki layer; this template assumes it exists.
- Slack MCP installed and working in Claude Code. Authenticated to your work Slack with read scopes for the channels you want polled.
- macOS for LaunchAgent polling (or substitute cron/systemd on other platforms).
- Python 3.11+ for the agent helpers.

## What you do, what the agent does

You at Level 1 (where this template starts you):

- The agent polls Slack every 5 minutes during weekday work hours.
- For each new DM or @mention, it triages, boundary-checks, scores confidence, generates a draft using your wiki + voice corpus.
- It posts the draft to a private review channel. **Never to the originating thread at Level 1.**
- You review. Copy/paste-send the good ones. Edit the borderline ones. Reject the wrong ones.
- Every action gets logged to `audit.db`.

## Hard rules

- **Level 1 by default. Don't graduate without an approval-rate track record.**
- **The boundary list is non-negotiable.** Comp/HR, legal, empathy-required, external stakeholders, novel topics, irreversible actions, confidential strategy — never auto-send, regardless of confidence or autonomy level.
- **Voice corpus stays on your laptop.** Real Slack messages with real names. Treat it like credentials.
- **Audit trail is append-only.** Don't enable DELETE on `audit.db`. You'll need the full history to spot drift and justify graduation.

---

*Template maintained at [butchsonik/clone-phil-template](https://github.com/butchsonik/clone-phil-template). Originating thought-leadership writeup: [the gist](https://gist.github.com/butchsonik/618e4dd1acb9d717ed808db27bfca056).*
