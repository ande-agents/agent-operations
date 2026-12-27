# MemFS Pattern Assessment: Borrow the Audit Trail, Skip the Migration

A short assessment of Letta Code's MemFS memory pattern against the operating model in [WHITEPAPER.md](WHITEPAPER.md). Source: [letta-ai/letta-code](https://github.com/letta-ai/letta-code) and the Letta MemFS documentation.

## Verdict

Borrow the pattern, do not migrate platforms.

MemFS is highly relevant as a design reference and weak as a replacement. The memory architecture it describes is largely the one this model already runs. The valuable delta is stricter bookkeeping: a git audit trail for memory edits, isolated worktrees for background memory work, rollback, and a doctor-style audit of placement, duplication and prompt-token cost. Those can be adopted inside an existing system without handing personal memory to another cloud, buying extra model capacity, or letting agents rewrite their own prompts and harness unsupervised.

## What MemFS does

- Stateful agents learn by rewriting their own memory, skills and prompts, and through extensions, parts of the harness itself.
- All context, including memory blocks, is tracked via git and can sync to a custom GitHub repository.
- Root memory files load into the system prompt every turn. Directories with their own index stay out of context until needed, with names acting as signposts.
- Every memory edit is committed, giving version history, conflict resolution and a clear saved-versus-uncommitted boundary. Background consolidation agents use git worktrees so concurrent memory edits stay isolated.
- A doctor command audits memory placement, duplication and system-prompt token usage. A memory view exposes files, commit history and diffs.

## Fit with tiered memory

The mapping to the tiers in the white paper is close:

- **RAM**, the always-loaded core with a hard size cap, is the same idea as MemFS root files loaded every turn.
- **Disk**, topic files loaded just in time, matches indexed directories that stay out of context until needed.
- **Swap**, dated history that is searched rather than loaded, matches separating conversation search from curated memory.

So MemFS does not offer a new memory architecture here. It offers better bookkeeping for the existing one. That matters because the common failure mode of a long-running agent is not a lack of memory. It is stale, duplicated or wrongly placed memory causing wrong answers and corrections, plus background self-improvement edits landing before anyone reviews the diff.

## What to borrow

1. **A git audit trail for durable edits.** Every change to always-loaded memory, standing rules, personas or governance carries a diff, the author role, the source evidence and the reason, in the commit or change note.
2. **Isolation before merge.** Background consolidation or cleanup work happens on a branch or worktree, reviewed by a QA role before it merges into RAM-tier files. Review moves before the edit lands, not after.
3. **Rollback.** A bad memory edit can be reverted without losing later good edits. Memory mistakes become recoverable incidents instead of silent corruption.
4. **A monthly doctor audit.** Check RAM size against its cap, duplication across core and topic files, stale claims, prompt-token cost of always-loaded material, and how many corrections in the month were caused by memory errors. Report it alongside the performance scorecard.
5. **A saved-versus-proposed boundary.** Proposed memory is visibly separate from accepted memory until review, so an unreviewed consolidation pass never quietly becomes ground truth.

## What not to borrow

- **Platform migration.** Running two agent harnesses means two memory stores, sync conflicts and unclear ownership of truth. The pattern transfers; the platform does not need to.
- **Cloud sync of personal memory.** Syncing intimate context to another service, even a private repository, creates a second copy with its own privacy surface. A public repository must never contain it.
- **Unsupervised self-rewriting.** Agents rewriting their own prompts, skills or harness can persist a bad instruction or injected content. Guardrail, governance and publishing changes stay with human-approved roles.
- **Unmeasured background dreaming.** Consolidation subagents spend tokens, and review-before-applying spends more. Against a finite weekly allowance, that is a token leak until measured. Root-loaded memory is also a per-turn tax: the saving only appears if RAM actually shrinks and stays shrunk.
- **Git history versus forgetting.** Deleting a line does not delete it from history. Secrets, codes, financial identifiers and private detail must be excluded by design, and any forget or redaction requirement needs a history-rewrite and verification step, not a simple delete commit.

## Pilot shape

**Phase 0, no spend.** Adopt the pattern for non-personal operating documents only: governance, personas and templates. Change-note convention, diff review for governance edits, and a monthly doctor-audit line in the scorecard. Measure for one month: core and topic file sizes, duplicate claims found, memory-caused corrections, and tokens spent re-reading context.

**Phase 1, sandbox only if Phase 0 shows value.** Test a MemFS-style setup on synthetic data only, with no personal memory, no cloud sync and a hard token cap. Compare consolidation, worktree edits, rollback, search quality and doctor output against the current memory search on the same synthetic corpus. The success bar is fewer stale or duplicate retrievals, or materially lower context tokens at equal answer quality, with diffs a human can review in minutes.

**Phase 2, private-memory pilot only on explicit decision.** Private encrypted storage, secret scanning, a passed forget and history-rewrite test, a verified export and exit plan, and a named owner of truth between the two stores. The default answer stays no unless Phase 1 evidence is strong.

## Bottom line

The components already exist in this model: tiered memory, intake, QA and incident lessons. MemFS adds one genuinely missing piece, an audit trail with rollback and a doctor audit, and that piece is worth borrowing. Migration would buy a second platform to get bookkeeping that a change-note convention, branch isolation and a monthly audit already provide.
