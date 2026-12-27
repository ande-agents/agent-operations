# Product intake template

Run this before creating any new thread, subagent pattern, cron, hook, script or process. Default to the smallest container that works. Scale up only on evidence.

## Step 0: Classify

- [ ] One-off task
- [ ] Recurring process
- [ ] Ongoing product / lane
- [ ] Platform capability

Classify down when unsure.

## Step 1: Container

Pick the smallest that fits:

1. Main chat answer: one-off, light, conversational
2. Script: deterministic, stable shape, checkable answer
3. Subagent: bounded, parallel, distilled summary back (1-2k tokens)
4. Hook / quiet watch: event-driven, script diffs first, agent wakes on material change
5. Cron: clock-driven, slowest viable cadence
6. Side chat / product lane: recurring topic, heavy context, own decisions
7. Custom skill: workflow has repeated three times
8. Tracked item / goal: commitment with an outcome and a date

Anti-patterns: no new thread for a one-off, no cron for an event, no agent for arithmetic, no unbounded browsing, no duplicate products.

## Step 2: Size

- Product name:
- Mission, one line:
- Team shape: PM / Analyst / Engineer / QA emphasis
- Size: S / M / L
- Deterministic % vs judgment %: (mood, taste and stochastic decisions count as judgment)
- Cadence:
- Weekly token budget share: ___% taken from ___ (displacement named, total stays 100%)
- Pause slot in fail-safe order:
- Shift pattern: type, context cap, handoff location
- Grievance triggers: what would make this product complain about management?

## Step 3: Memory placement

- RAM: one-line pointer only
- Disk: topic file if recurring, cap about 15 KB
- Swap: dated run history, searched not loaded
- Must-never-lose facts, extracted before any archiving:

## Step 4: Guardrails

- Approval gates: payments, messages in the human's name, deletions, sign-ups, irreversible actions
- Exclusions, stated in topic file, checker and every schedule:
- Dedupe / QA check before external action:
- Stop conditions and finish line:

## Step 5: Build order

Script or checker first, then instructions, then schedule, then chat last. Test deterministic parts on known cases: excluded blocks, duplicate blocks, fresh passes. Verify readbacks.

## Step 6: Launch measurement

First week: usage slope, yield per run, no-op rate. Resize cadence and team on evidence. Sprint products declare a sunset date at creation: budget transfers, archive, close.

## Step 7: Monthly review

Overstaffed or understaffed verdict. Deterministic conversion backlog ranked by saving. Rebalance budget to 100%. Grievance summary reviewed. Score appeals heard.
