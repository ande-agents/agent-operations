# Running a Personal Agent Like a Product Organisation

Your AI assistant does not stay a chatbot for long. It accumulates scheduled jobs, topic threads, watchers and standing instructions, until most of your token budget goes on runs that find nothing and arithmetic a script could do for free.

This repo is an operating model for that problem. Treat each recurring domain as a product. Staff it with four roles: PM, Analyst, Engineer, QA. Separate deterministic work from judgment and script the deterministic half. Budget a finite weekly token allowance so shares sum to 100%. Tier memory like an operating system. Route every new use case through a fixed intake process. Then keep the whole organisation honest with an incident desk, a performance system that pays in tokens, a grievance channel for when management is the failure mode, and shift-based execution so no run drowns in its own context.


![Workflow flowchart: intake, product lane, deterministic-versus-judgment routing, shift execution, QA, outcome, with incident, grievance and performance feedback loops and tiered memory](assets/agent-operations-workflow.png)

*The operating model on one page. Full explanation in [WHITEPAPER.md](WHITEPAPER.md).*

## What is here

- [WHITEPAPER.md](WHITEPAPER.md) - the full paper, about 5,500 words
- [MEMFS-ASSESSMENT.md](MEMFS-ASSESSMENT.md) - MemFS pattern assessment: borrow the git audit trail, rollback and doctor audit, skip the migration
- [assets/agent-operations-workflow.png](assets/agent-operations-workflow.png) - workflow flowchart (SVG version alongside)
- [SHOWCASE.md](SHOWCASE.md) - ten genericised use cases, win points, demo script and FAQ
- [templates/product-intake.md](templates/product-intake.md) - the intake every new use case must pass
- [templates/handoff-note.md](templates/handoff-note.md) - shift handoff format, distilled to 1-2k tokens
- [templates/parked-blockers.md](templates/parked-blockers.md) - parked-blocker registry and report gate: PM ownership, incoming QA verification, fail-closed checks
- [templates/scorecard.md](templates/scorecard.md) - performance weights and pay bands
- [templates/incident-log.md](templates/incident-log.md) - generic incident examples with severity levels
- [templates/grievance-log.md](templates/grievance-log.md) - generic grievance examples
- [scripts/incident_desk.py](scripts/incident_desk.py) - failure log with severity, dedupe, escalation, lessons
- [scripts/grievance_forum.py](scripts/grievance_forum.py) - structured complaints about management, no retaliation
- [scripts/product_performance.py](scripts/product_performance.py) - scorecard, promote/demote pairing, anti-Goodhart caps
- [scripts/repeat_blocker_check.py](scripts/repeat_blocker_check.py) - deterministic repeat-blocker checker: SUPPRESS parked repeats, REPORT new or retry-reached, UNKNOWN fail-closed, report-gate FAIL
- [Job Hunt Pipeline](https://github.com/ande-agents/job-hunt-pipeline) - worked example built on this operating system: usable referral-first job hunt templates with Tier A/B/C scoring, a 24-hour referral hold, referral and application logs, verified story bank, outreach placeholders, quiet-watch log, and a guardrail checker script. Honest status: process running, results pending

## Adopt it in a weekend

Saturday morning: list your recurring domains. Those are your products. Give each a budget share of your weekly allowance. Shares must sum to 100%, so something has to shrink when something grows.

Saturday afternoon: for each product, estimate the deterministic percentage. Arithmetic, dedupe, diffing, threshold checks and parsing are deterministic. Taste, mood, risk appetite and trade-offs are judgment, even when the maths under them is scriptable. Convert the biggest deterministic chunk into a script or checker.

Sunday: set memory tiers. A small always-loaded core with pointers, per-product files loaded just in time, dated history archived and searched, never loaded wholesale. Extraction before archiving, always.

Sunday evening: write your intake rule down where your agent will actually read it. Smallest container that works. No new thread for a one-off, no cron for an event, no agent for arithmetic, no unbounded browsing.

Then run it for a month. Log incidents with lessons. Score products on outcomes per token. Let agents file grievances when your instructions are the problem. Publish your measured numbers, including the ones that embarrass the model.

## Honest novelty

The components exist in the literature: workflows versus agents, context engineering, virtual memory for LLMs, verbal reflection after failure, skill libraries. The contribution here is the integration into one operating model for a personal, long-running agent system, including the management layer most setups skip: payroll, incidents, grievances and shifts.

## Limitations

Savings figures in the paper are estimates until measured over weeks. Small efficient products saturate near the top of the scorecard. The management layer itself can become overhead if it grows past a small share of budget. Agents are not employees; the payroll metaphor is a resource-allocation feedback loop, not a claim about incentives or feelings.

## Links

- Blog version: [link]
- Discussion: [link]
- References are listed at the end of the white paper.

## Licence

MIT. See [LICENSE](LICENSE).
