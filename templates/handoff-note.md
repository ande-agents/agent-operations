# Shift handoff note

One bounded run, fresh context. The outgoing shift writes this note, distilled to roughly 1-2k tokens. The incoming shift loads only the core pointer, the slim topic file and this note, then verifies claims before acting. The outgoing shift never grades its own work.

## Template

**Product:**
**Shift type and cap:** (quiet watch ~5k tokens, scheduled run ~20k, browser run ~25k and one pass, research ~30k and one question, briefing ~15k, teaching one module)
**Date and time:**

**State:** where things stand right now, in three lines or fewer.

**Done:** what this shift completed, with proof (confirmation, readback, test result).

**Next:** the single next action, and who owns it.

**Blockers:** what is stuck, since when, retry date if parked. Parked repeats are checked against the lane's parked registry (see parked-blockers.md): SUPPRESS before the retry date, REPORT when new or retry reached, UNKNOWN fail-closed if the registry cannot be read.

**QA verification:** incoming shift verifies this handoff, the parked registry and the report gate as a separate pass. The outgoing shift never grades its own work; a repeat that slips through becomes an incident with a lesson.

**Watermarks:** last checked timestamps, IDs or positions, so the next shift diffs instead of re-reading.

**Do not repeat:** actions already taken that must not happen again. Messages sent, applications submitted, purchases made, people contacted.

**Open questions:** decisions only the human can make, stated as choices.

## Stop-and-handoff triggers

Hand off before overload, not after: context cap hit, second failure at the same step, rule conflict, approval gate reached, finish line reached.

## Anti-patterns

Marathon contexts. Raw-dump handoffs. Same agent browsing, deciding and verifying in one context. Reloading full history every run. Cap-less shifts.
