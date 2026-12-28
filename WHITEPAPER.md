# Running a Personal Agent Like a Product Organisation

## Resource allocation, deterministic conversion, and an intake model for long-lived AI assistants

*Version 2. Adds the management layer: incident handling, performance review, grievance handling, and shift-based execution.*

### Abstract

A capable personal AI agent does not stay a chatbot for long. It accumulates scheduled jobs, topic threads, watchers, and standing instructions, producing agent sprawl: duplicated context, high-frequency runs that mostly find nothing, arithmetic at language-model prices, and memory that taxes every turn. This paper describes an operating model that treats each recurring domain as a product, staffs it with four roles (product manager, analyst, engineer, QA), separates deterministic work from judgment, budgets a finite weekly token allowance, tiers memory like an operating system, and routes every new use case through a fixed intake process. Version 2 adds the layer that keeps such an organisation honest over time: an incident desk that classifies failures and turns each into a lesson, a performance system that reallocates budget toward outcomes per token, a grievance channel that treats management itself as a failure mode, and a shift system that bounds every run's context and hands state over in distilled form. Its central claim: most token waste in a mature setup is organisational inefficiency, not model inefficiency: the wrong container, the wrong cadence, and script work billed at analyst rates. The individual components draw on established literature; the contribution claimed here is their integration into one operating model for a personal, long-running agent system.

### 1. The problem: sprawl, burn, rot, and no-ops

Four failure modes appear reliably as an agent setup matures.

**Agent sprawl.** Every new interest spawns a thread, a scheduled job, or a standing instruction. Each addition looks free in isolation. Collectively they compete for the same finite allowance, the same memory, and the same human attention. Without an intake gate, the system grows by accretion rather than design, and nothing ever sunsets.

**Token burn on deterministic work.** Language models are excellent at judgment and poor value at arithmetic, deduplication, list checking, diffing, and parsing. Yet in a naive setup, an agent re-derives the same tax calculation in chat every month, re-reads a large topic file on every run, and re-checks a list of exclusions by reasoning about it. These are script-shaped tasks being paid for at analyst rates, repeatedly.

**Context rot.** As memory accumulates, more of it is injected into more turns. Instructions written for one domain tax every other domain. Dated run history sits next to standing rules, and the model must disambiguate stale detail from live state on every pass. Research on context engineering makes the same point from the model side: context is a finite attention budget, and the smallest high-signal token set outperforms the largest available one.

**No-op runs.** The most expensive pattern is a high-frequency scheduled agent that usually finds nothing. A watcher running every few hours across several channels can easily become a dozen or more agent runs per day, most of which produce a report whose content is "nothing new." The cost is not just tokens. It is also noise: a human who receives long no-op reports learns to ignore reports, including the ones that matter.

These are management problems, and they respond to management tools.

### 2. Design principles

Five principles govern the model.

1. **Smallest container that works.** A one-off question gets an answer, not a thread. A recurring topic earns a lane. A deterministic task earns a script. Scale up only on evidence.
2. **Never pay analyst rates for arithmetic.** If a task has a checkable right answer and a stable shape, it becomes code. The model's time is reserved for decisions.
3. **Budgets sum to 100%.** Token allowance is finite, so allocation is zero-sum. Every new product's budget is taken from an existing product, and the displacement is named explicitly.
4. **Silence is the normal output.** Background processes report material change, not activity. A quiet system is a working system.
5. **Archive, never delete.** Cost control must not destroy durable facts. Detail moves down a memory tier with a pointer left behind; it is not erased to save tokens.

A corollary runs through all five: token saving comes from background work, never from clipping conversation. The human-facing interaction is the product; the machinery behind it is where efficiency belongs.

### 3. Architecture: lanes as products

The unit of organisation is the **product**: a recurring domain with its own context, decisions, cadence, and history. Typical personal-agent products might include job search, personal finance, life admin and purchasing, structured learning, work triage, and health tracking. Each product lives in its own lane (a dedicated thread or workspace) so that heavy domain context is loaded only when that domain is active. A lightweight main channel acts as headquarters: conversation, cross-product decisions, conflict detection, and routing. It stays fast precisely because it does not carry every product's archive.

![Workflow flowchart of the agent organisation: a new use case passes intake into a product lane staffed by PM, Analyst, Engineer and QA; deterministic work routes to scripts and checkers, judgment work to the analyst; both execute in bounded shifts with fresh context and distilled handoffs, pass QA verification, and deliver an outcome to the user. Feedback loops run underneath: failures go to an incident desk and return as lessons that improve instructions, blockers and grievances get a CEO response and a fix, and a monthly performance review promotes, demotes, clones or sunsets products and reallocates budget. A side box shows memory tiers: RAM always loaded, disk loaded just-in-time per product, swap searched not loaded.](assets/agent-operations-workflow.png)

*Figure 1: The operating model on one page. Intake before staffing, scripts for deterministic work, analysts for judgment, shifts to bound context, QA before outcome, and three feedback loops (incident desk, grievance forum, performance review) that change instructions, budgets and staffing over time. Memory is tiered like an operating system: RAM, disk, swap.*

<details>
<summary>Text version of the flowchart (Mermaid, renders on GitHub)</summary>

```mermaid
flowchart TD
    A[New use case] --> B[1. Intake<br/>classify, container, size, budget displacement]
    B --> C[2. Product lane<br/>PM, Analyst, Engineer, QA]
    C --> D{Deterministic?}
    D -- Yes --> E[Script / checker<br/>arithmetic, dedupe, diffs]
    D -- No --> F[Analyst<br/>judgment, mood, stochastic decisions]
    E --> G[3. Shift execution<br/>fresh context, caps, distilled handoff]
    F --> G
    G --> H[4. QA verify<br/>readbacks, gates, no self-grading]
    H --> I[Outcome to user]
    H -. failure .-> J[Incident desk<br/>severity, dedupe]
    J --> K[Lesson stored<br/>recurring becomes a rule]
    K -. improves instructions .-> C
    C -. blocker / grievance .-> L[CEO response<br/>evidence required, no retaliation]
    L --> M[Fix budget, cadence,<br/>instructions or tools]
    M -. unblocks .-> C
    N[Monthly performance review<br/>yield per token, failures, timeliness, experience] --> O[Promote / demote / clone / sunset]
    O --> P[Budget reallocation<br/>shares sum to 100%]
    P -. next cycle staffing and pay .-> B
    Q[Memory tiers<br/>RAM always loaded, disk just-in-time, swap searched] -. context on demand .-> G
```

</details>

Each product is staffed with four roles. These are functions, not separate models; a single agent plays all four, but naming them forces honest accounting of where effort goes.

| Role | Responsibility | Typical cost profile |
|---|---|---|
| PM | Prioritisation, guardrails, budget, deciding what not to do | Cheap, high leverage |
| Analyst | Judgment, research, synthesis, drafting, recommendations | Expensive, tokens justified |
| Engineer | Scripts, parsers, checkers, schedulers, watchers | One-time build, near-zero per run |
| QA | Deduplication, verification, freshness checks, proof of completion | Should be scripted wherever possible |

A correction from auditing this model in operation: naming the four roles is not the same as enforcing them. In most lanes the PM and QA hats turned out to be persona-level, present in role descriptions but absent from the recurring instructions, so the same worker executed and graded itself by default. Roles are not functionality until they are wired into the scheduled instructions, the handoff format and deterministic checks. The fix is in section 9: explicit lane PM ownership of the parked-blocker list, watermark and report quality, a separate incoming-shift QA verification pass, and a checker that fails closed.

Team size follows judgment load and cadence. A small product is PM-light plus a script plus spot QA. A medium product has regular analyst work, engineer automation, and a QA gate. A large product runs daily or more often with heavy judgment; it requires explicit justification, and a healthy portfolio has very few of them. The staffing question is diagnostic: a product that is overstaffed on cadence but understaffed on QA tooling is the classic signature of waste, because it runs often and verifies by reasoning instead of by code.

Sprint products exist for a dated outcome and declare their expiry at creation. On expiry, budget transfers to a named successor, records archive, schedules are removed, and the lane closes. Zombie products are a predictable cost of setups without sunsets.

### 4. Deterministic versus judgment work

Every product is scored on a single axis: what fraction of its work is deterministic, and what fraction is judgment?

Deterministic work has a stable shape and a checkable answer: arithmetic, parsing statements, deduplicating candidates against a log, diffing a feed against a watermark, categorising transactions by merchant rules, checking thresholds, enforcing caps and exclusions. This work belongs in scripts. Built once, tested on known cases, it then runs at near-zero marginal cost and, importantly, at higher reliability than model reasoning. A checker script does not forget an exclusion because the context was long.

Judgment work is everything else: scoring fit, choosing between trade-offs, drafting in a human voice, deciding whether a finding is material, teaching, negotiating priorities. This is where model tokens earn their keep.

The subtle point, and the one most likely to be misestimated, is that **stochastic human decisions count as judgment even when the arithmetic beneath them is deterministic**. Personal finance looks scriptable until the actual decisions arrive: how much risk feels acceptable this month, whether a purchase is worth it, whether restraint or enjoyment wins today. Life admin looks scriptable until taste, mood, and timing enter. A model that classifies these domains as mostly deterministic will understaff the analyst role and then wonder why the scripts are not being used. The correct split is: scripts do the arithmetic so that analyst time, human and model alike, is spent on the decision itself. In practice this means domains like finance and purchasing may be only a third deterministic, while a feed-watching or aggregation product may be eighty percent deterministic, and platform infrastructure such as backups and usage checks above ninety.

The conversion backlog follows directly. Rank deterministic conversions by estimated weekly saving, and implement the top item when budget is tight rather than when it is elegant. In most setups the ranking is stable: deduplication and exclusion checking before external action first, quiet watches second, calculators and categorisers third, and memory trimming last. Memory trimming deserves a specific warning. Shrinking an always-loaded memory file saves a modest number of tokens per turn, and it is tempting to present this as compounding. Against an allowance consumed in large chunks by scheduled runs and browsing, it is usually a rounding error. It is hygiene, not strategy.

### 5. Memory tiers

Memory is organised like an operating system's virtual memory, following the MemGPT pattern.

- **RAM** is the always-loaded core: current facts, standing rules, preferences, commitments, and one-line pointers to detail. It has a hard size cap, on the order of twelve kilobytes, because it is paid for on every turn.
- **Disk** is per-product topic files, each capped around fifteen kilobytes, loaded just-in-time by the lane that owns them. Live state, decisions, guardrails, and pointers to scripts and logs live here.
- **Swap** is dated notes and run history: searched when needed, never loaded wholesale. History older than a couple of weeks archives to a dated file.

Three rules keep the tiers honest. First, when a tier exceeds its cap, detail is demoted down a tier with a pointer left behind; durable facts are never deleted for token savings. Second, extraction precedes archiving: the facts whose loss would cause real damage (exclusions, do-not-contact lists, approval gates, key figures) are lifted into the standing section before any history moves. Archiving first and extracting later is how duplicate actions and double messages happen. Third, subagents return distilled summaries, roughly one to two thousand tokens, never raw dumps. The parent agent's context is the scarcest resource in the system, and every delegation should be priced accordingly.

A nightly scripted backup with checksums and a recovery guide, excluding credentials by construction, turns total memory loss from catastrophe into inconvenience.

### 6. Resource allocation and token budgeting

Each product receives a share of the weekly token allowance, and the shares sum to one hundred percent. An illustrative allocation for a mature personal setup:

| Product | Size | Deterministic share | Budget share |
|---|---|---|---|
| Headquarters / main channel | M | ~30% | 18% |
| Job search | L | ~55% | 30% |
| Sprint product (dated) | M to L, temporary | ~25% | 12% |
| Structured learning | M | ~20% | 8% |
| Personal finance | M | ~35% | 10% |
| Budgeting and savings ops | S-M | ~60% | 5% |
| Life admin and purchasing | M | ~30% | 8% |
| Work triage | M | ~65% | 6% |
| Health tracking | S | ~80% | 2% |
| Platform (backup, usage checks) | S | ~95% | 1% |

The numbers matter less than the discipline. A budget share is a claim about value, reviewed against evidence. A product consuming thirty percent of allowance should be producing outcomes worth thirty percent. A new product does not get budget from nowhere; it displaces a named existing product, which forces the real conversation about relative value at intake rather than during a crunch.

Budgets need a fail-safe. Usage is checked on a slow cadence, and thresholds trigger escalating responses: at seventy percent of allowance, warn with the reset time; at eighty-five, ask before pausing heavy background work; at ninety-five, pause automatically according to a pre-agreed order. The pause order is written down in advance, from most to least expendable: high-frequency scanning first, then secondary watchers, then browsing-heavy work, then deferrable checks and sessions. Some things are never paused: the main conversation, the daily briefing, dated commitments, and the backup. Paused work re-enables after the allowance resets. The point of the fail-safe is not austerity; it is that rationing decisions are made calmly in advance instead of anxiously at the limit, and that savings are taken from background machinery rather than from the human's experience of the agent.

### 7. Quiet watches and the checker-first pattern

Two patterns do most of the practical work.

**Quiet watches** replace polling agents. Where a scheduled agent would wake, read everything, and report nothing, a script diffs first: new items since a watermark, price movement beyond a threshold, a reply where none existed. The analyst wakes only when something material changed. Silence is the normal output, and a no-op run produces at most a one-line log entry. This converts the most expensive pattern in the system, repeated confirmation that nothing happened, into near-zero cost, without reducing detection latency in any way that matters. Event-driven work belongs in watches; clock-driven work belongs in schedules; confusing the two is a reliable source of burn.

**Checker-first** governs any product that acts externally: applying, messaging, ordering, booking. Before any browser work or outreach, a deterministic checker validates the candidate against the product's logs and rules: duplicates, per-company or per-recipient caps, hard exclusions, daily limits, correct account and identity, required wording. The checker is tested on known cases before first live use: a known-excluded case must block, a known-duplicate must block, a fresh case must pass. A blocked result means stop and report the reason. This pattern exists because the failures it prevents, duplicate applications, double messages, acting on an excluded target, are exactly the failures that long-context reasoning produces under repetition, and exactly the ones a script cannot produce.

Browsing gets its own bound: a pass limit, a stop point, and a finish line before it starts.

### 8. The scaling model: intake for new use cases

Allocation manages the products that exist. Intake governs the ones that arrive. Every new use case passes the same eight steps, in order, before any thread, schedule, or process is created.

**Step 0, classify.** One-off task, recurring process, ongoing product lane, or platform capability. Most requests are one-offs. When unsure, classify down: a one-off misclassified as a product costs budget forever, while a product started as a one-off costs one re-intake.

**Step 1, pick the container.** Work down a ladder and stop at the first fit.

| Container | Fits when |
|---|---|
| Main channel answer | One-off, light, or a decision the human makes now |
| Script or tool | The work is deterministic |
| Subagent | Bounded, parallel, or context-heavy; returns a distilled summary |
| Hook / quiet watch | Event-driven; silence is normal |
| Schedule | Genuinely clock-driven |
| Side lane / product | Recurring topic, heavy context, own decisions |
| Custom skill | A judgment workflow repeated three or more times |
| Tracked item | A commitment with an outcome and a date |

Anti-patterns are rejected on sight: a new lane for a one-off, a schedule polling for an event, an agent doing arithmetic, unbounded browsing, a subagent with no finish line, a duplicate product where an existing lane already owns the topic.

**Step 2, size it.** Team shape, size class, deterministic percentage with stochastic human decisions counted as judgment, the slowest cadence that still catches the value, a budget share with named displacement, and a slot in the pause order. Anything more frequent than daily needs yield evidence, not anxiety.

**Step 3, place the memory.** A pointer in RAM, a topic file if recurring, swap for run history, and an explicit must-never-lose list.

**Step 4, set guardrails.** Approval gates for payments, messages sent in the human's name, deletions, and anything irreversible. Exclusions stated in the topic file, the checker, and every schedule, not just in conversation. Stop conditions and a finish line. No finish line, no launch.

**Step 5, build in order.** Script or checker first, instructions second, schedule third, lane last. Test deterministic parts on known cases. Verify every created or edited instruction by reading it back; a promise made in conversation does not reach a worker that starts later.

**Step 6, measure the first week.** Usage slope, yield per run, and no-op rate. Resize on evidence: high no-op rate means slow the cadence or convert to a quiet watch; repeated judgment steps mean extract a skill; repeated arithmetic means extract a script. Sprint products declare their sunset here if they have not already.

**Step 7, review monthly.** Overstaffed, understaffed, or right-sized, per product. Maintain the deterministic-conversion backlog ranked by saving. Rebalance shares to one hundred percent. Products that no longer earn their share shrink or sunset.

The intake is captured in a short template: mission, classification, container, team shape, deterministic share, cadence, budget and displacement, memory placement, must-never-lose facts, guardrails, checker, stop conditions, pause slot, sunset or review date, and first-week metrics. Filling it in takes minutes and prevents the majority of sprawl.

### 9. Guardrails and QA

Guardrails are part of the architecture, not an afterthought. Approval gates separate authorised flows, where obvious steps proceed without permission-asking, from irreversible or identity-bearing actions, where the human decides. Corrections propagate everywhere at once: a new exclusion is written into the topic file, the checker, and every scheduled instruction, then verified by readback, because a rule that lives only in one conversation will be violated by a worker that never saw it.

QA is mostly deterministic: deduplication before action, reconciliation of numbers that must agree, freshness and account checks, and proof that an action actually happened rather than being reported as intended. Status honesty is a QA property. A system that claims tracking it does not have, or reports stale state as current, destroys the trust that makes delegation possible. Where verification is impossible, the report says so plainly.

The smallest enforced gate that closes the persona-level QA gap is a deterministic repeat-blocker checker, because the most common QA failure in recurring runs is re-checking and re-reporting a blocker that is already known and parked until a retry date. The checker reads the lane's parked registry and returns one of four verdicts: SUPPRESS a parked repeat before its retry date, so it is neither re-checked nor re-reported; REPORT a new blocker or one whose retry date has been reached; UNKNOWN when the registry is missing or unparseable, failing closed rather than claiming a clean run; and REPORT-GATE FAIL when the finished report itself repeats a parked blocker. The lane PM owns the parked list, the watermark and report quality. A separate incoming-shift QA pass verifies the handoff and registry before acting. A repeat that slips through goes to the incident desk with a one-line lesson, and the main channel sees exceptions only. The gate is appended to the recurring instructions themselves, inside existing platform and QA budget shares: no new lane, schedule, role or spend. It is tested on known cases before it is trusted, including the live parked case, because a known-case test is what catches matcher bugs that reasoning review misses. The reference implementation is `scripts/repeat_blocker_check.py`, with the registry format in `templates/parked-blockers.md`.

Reflection closes the loop: failed runs produce one-line lessons in the operating rules, the Reflexion pattern at organisational scale. The next four sections describe the management layer that operationalises that loop.

### 10. The incident desk: failures as a managed channel

In a naive setup, failures surface wherever they happen: a scheduled run reports a blocker in its lane, a backup script fails silently, a login rejection is retried until it becomes a lockout risk. The human either gets pinged for noise or learns about real breakage late. The incident desk is a single platform function through which every failure is routed, classified, deduplicated, and closed with a lesson.

Severity is defined by what the human must do, not by how alarming the error looks:

| Severity | Meaning | Human is told |
|---|---|---|
| S0 | No-op or transient failure that recovered | Never; silent log |
| S1 | Degraded but handled inside the product | In the product's lane, as a note |
| S2 | Dated item blocked, money movement failed, or a decision/tap is needed | Main channel ping |
| S3 | Deadline today or irreversible risk | Urgent main channel ping |

Three mechanics make the desk work. First, **deduplication**: identical incidents from the same product within a day collapse into one entry with a repeat count, and a third repeat escalates severity automatically. A failure that keeps recurring is a different problem from a failure that happened once, and the log should say so without a human counting. Second, **closure requires a lesson**: an incident cannot be closed without a one-line statement of what changes next time, and recurring lessons are promoted into the standing operating rules. This is the Reflexion pattern with an enforcement mechanism; reflection that lives only in a chat transcript does not bind the next worker. Third, **the script never messages the human**. It classifies and flags; the decision to ping stays with the main agent, which has the conversational context to judge timing. Secrets, codes, and credentials are banned from incident text by construction.

The desk is itself a product under the model: small, mostly deterministic, event-driven, never paused, funded from the platform share. Its quality metrics are ping precision (the fraction of S2/S3 pings that genuinely needed the human) and repeat-incident rate. A desk that pings too often recreates the noise problem it exists to solve; a desk whose lessons do not reduce repeats is a diary, not a control system.

### 11. Performance management: payroll as budget

Budgets set at intake decay. Products change, cadences drift, a domain that justified thirty percent in one quarter may be coasting in the next. The performance system closes this loop: the main agent acts as chief executive and HR, payroll is token budget, and products compete for a fixed one hundred percent on evidence.

Each product is scored monthly out of one hundred, with transparent weights:

| Dimension | Weight | What it measures |
|---|---|---|
| Outcome yield per token | 35 | Material outcomes relative to allowance consumed |
| Reliability | 20 | Incidents by severity, from the incident desk log |
| Timeliness | 15 | Dated commitments met on time |
| Token efficiency | 15 | Actual usage against budget share, discounted by no-op rate |
| Customer experience | 15 | Human corrections and complaints; ping precision |

Outcomes follow pay bands. High scorers are **promoted**: larger budget share, faster cadence, or more autonomy, always funded by displacement from a shrinking product so the total stays at one hundred. Mid scorers hold. Low scorers first get **cloned into**: the pattern of a high performer (checker-first, quiet watch, distilled summaries, bounded passes) is copied into the weak product for one cycle, because most underperformance is a missing pattern, not a missing capability. Products that still fail are **demoted**: smaller budget, slower cadence, stricter QA gate, or container downgrade from agent to quiet watch to script. The final step is **sunset**: archive and close. Reallocations above a few percentage points require human approval; smaller ones are proposed in the review with the displacement pairing named.

The obvious objection is Goodhart's law, and it is correct to raise it. Agents are not employees and do not feel incentives, but the human and the system around them respond to metrics, so a badly chosen score will distort behaviour all the same. Three guardrails follow. Yield is capped per product: activity above the cap earns exactly nothing, so a job-search product can never improve its score by submitting more applications. Quality constraints (caps, exclusions, deduplication, approval gates) live outside the scoring system entirely and cannot be traded for points. And a reliability gate caps the total score when severe incidents occur, regardless of yield: a product that fails dangerously does not get promoted for being busy. Score outcomes per token, never activity, and treat the scorecard as a resource-allocation instrument, not a claim about agent motivation.

### 12. The grievance forum: management as a failure mode

Every system above assumes management is competent. It is not, reliably. Instructions are unclear, cadences are set by anxiety, topic files grow until loading them is the cost, rules conflict across lanes, budgets are unrealistic for the yield demanded. In a human organisation these surface as complaints; in an agent system they surface as silent waste, because the worker that hits the problem usually just burns tokens working around it.

The grievance forum is a structured channel for products and subagents to report management-caused friction: unclear instructions, unrealistic budget or cadence, missing tools or access, conflicting rules, unfair scores, context overload, duplicate work. Filings require evidence; an evidence-free complaint is rejected by the script, which keeps the channel diagnostic rather than venting. Severity runs from note, to friction, to blocking dated work, with the last answered immediately and the rest by the next monthly review. Two rules give the forum teeth. **No retaliation**: filing a grievance never lowers a product's performance score, and a validated grievance can raise its budget or fix the instruction that caused it. And **appeals**: a product's score can be challenged through the forum with the review period named, forcing the scorecard's inputs to be defensible.

The two seeded examples in a typical deployment are instructive because both were management failures, not worker failures: a topic file that grew to double its cap and was loaded by a dozen runs a day, resolved by extraction and archiving; and open-ended browsing with no stop point, resolved by a bounded-pass rule. Neither would have appeared in an incident log, because nothing technically failed. The grievance channel exists for the large class of problems where the system works exactly as instructed and the instructions are the bug. Its summary feeds the monthly performance review, so recurring management errors become visible as a pattern rather than as isolated worker struggles.

### 13. Shifts: bounding context by design

Context overload is usually treated as a model limitation. In an organisational frame it is a rostering problem. A **shift** is one bounded agent run with a fresh context. No agent carries a whole day, topic, or product history in one context window; when a shift ends, state lives in files, and the next shift loads only what it needs. Long contexts rot: instructions buried deep in the window stop binding, exclusion lists get skimmed, and an agent that has been working for hours starts grading its own homework.

Shift caps are set by task type, with whichever limit hits first ending the shift:

| Shift type | Scope cap | Context budget |
|---|---|---|
| Background check / quiet watch | One source, diff only | ~5k tokens |
| Scheduled application or action run | One channel, checker-first | ~20k tokens |
| Browser run | One site or flow, one bounded pass | ~25k tokens |
| Research | One question, named sources | ~30k tokens |
| Briefing | Overnight window, watermarks only | ~15k tokens |
| Teaching session | One module or timed set plus grading | Human-paced |

General stop-and-handoff triggers apply to every shift: context approaching budget, a second failure at the same step, a rule conflict, an approval gate, or the finish line reached. Ending a shift early with a clean handoff is good performance, not quitting.

The handoff note is the core artefact, distilled to one or two thousand tokens, never a raw transcript dump:

```
Product / shift type / timestamp:
State: where things stand in two or three lines
Done this shift: outcomes only, with identifiers or receipts
Next: the single next action and what triggers it
Blockers: parked items, retry dates and checker verdicts (SUPPRESS / REPORT / UNKNOWN)
QA verification: incoming shift verifies handoff, parked registry and report gate separately
Watermarks: last-checked timestamps, log positions
Do-not-repeat: exclusions, already-contacted, already-applied, dead ends
Open questions: only real decisions for the human
```

The next shift loads exactly three things: the RAM pointer with standing rules, the product's slim topic file, and the handoff. Rotation follows: a fresh subagent per shift for repetitive products, dying at shift end with only its summary and handoff persisting; the lane persists as product headquarters for decisions and conversation while heavy work shifts out; the main channel never accumulates product detail. Separation of duties is a shift boundary: the same agent does not browse, decide, and verify in one context, and the outgoing shift cannot grade its own work. The incoming shift verifies handoff claims before acting, because a handoff is a claim, not a fact.

Rest and on-call complete the roster. Nightly, run history demotes toward archive and the incident and grievance logs, not chat history, are the memory of failure. Quiet watches cover nights; only S2/S3 incidents wake the main agent. The anti-patterns are named so they can be refused: marathon contexts, raw-dump handoffs, self-verification, full-history reloads "for context", and cap-less shifts with no finish line.

### 14. Measurement and return on investment

Three numbers, tracked per product, keep the model honest: **usage slope** (daily allowance burn before and after a change), **yield per run** (material outcomes per execution), and **no-op rate** (the fraction of runs that found nothing). Together they distinguish a product that is expensive because it is valuable from one that is expensive because it is frequent. The management layer adds three more: ping precision from the incident desk, repeat-incident rate as a test of whether lessons bind, and grievance rate by category as a measure of management quality. A system whose token slope improves while its grievance rate climbs is optimising the wrong thing.

Return on investment for deterministic conversion should be estimated plainly and labelled as estimate. The investment is a one-time build cost, usually a small percentage of one week's allowance. The return is a recurring weekly saving. In a representative mature setup, checker-first plus quiet watches on the highest-frequency product might plausibly save on the order of thirteen to twenty percent of weekly allowance; calculators and categorisers a further two to four; platform scripting one to two. A realistic total is fifteen to twenty-five percent, with payback inside the first week for the top conversion. These figures are estimates, not measurements, and the honest procedure is to implement, then compare the usage slope over the following week against the pre-change baseline.

Converted to currency, fifteen percent of allowance is a modest sum. The real return is headroom during deadline weeks, plus yield protection: detecting everything detected before while paying analyst rates only when there is something to analyse.

### 15. Worked example

Consider a request to watch prices for a possible trip and alert on a drop. Intake classifies it as a recurring process, not a product: one route, one trip. The container is a quiet watch, not a lane and not a daily agent schedule; a script checks the fare source on a slow cadence and diffs against the last price, waking the analyst only on a drop beyond a threshold the human sets. Sizing: small, engineer-heavy, roughly eighty percent deterministic, budget around one percent displaced from platform, pause slot alongside browsing work. Memory: swap only, plus a RAM pointer if a booking decision becomes live. Guardrails: no booking, hold, or payment without approval. Build order: price-check script tested against a known fare, then the watch, no lane. Sunset on booking or when the travel window passes, budget returning to platform. If travel later becomes a recurring domain with repeated decisions, that is a new intake, sized then.

Contrast a one-off purchase decision, such as choosing a piece of equipment. It draws on the existing life-admin product for one bounded browsing pass, produces a shortlist and a recommendation, writes nothing to memory unless a purchase or durable preference results, and creates no lane, watch, or skill. A dedicated research lane with a price-watch schedule would still be drawing budget months after the decision was made. The intake model's job is to make that outcome structurally unlikely.

### 16. Limitations and open questions

Budget shares and deterministic percentages are estimates until measured, and measurement is coarse: platforms report allowance as a percentage, not per-product accounting, so attribution relies on before-and-after slopes. Scripts break when sources change shape, and a checker that fails open is worse than none, arguing for fail-closed design and known-case tests. Quiet watches trade detection latency for savings, wrong for time-critical signals. Intake adds friction; classifying down keeps overhead proportional. The management layer has its own failure modes: scorecards built on coarse estimates can manufacture false precision, severity classification is judgment wearing a deterministic costume, and a grievance channel nobody reads is worse than none because it teaches workers that reporting is pointless. Shift caps trade continuity for freshness, and some genuinely exploratory work resists bounding.

Open questions: how should shares adapt automatically as yield evidence accumulates? Can no-op rate and yield be instrumented from run logs? What granularity suits subdividing domains? And how does the model change when human attention, not allowance, becomes the binding constraint? Finally, novelty should be claimed carefully: workflows versus agents, context engineering, tiered memory, reflection, skill libraries, and memory streams all exist in the literature. What is offered here is not a new component but an integrated operating model, products, budgets, intake, incidents, performance, grievances, and shifts, applied to the specific and increasingly common case of one person's long-running agent system, where the manager, the customer, and the budget holder are the same human.

### 17. Conclusion

A long-lived personal agent is an organisation, whether or not it is managed as one. Treating recurring domains as products, staffing them honestly, scripting the deterministic share, budgeting a finite allowance to one hundred percent, tiering memory, watching quietly, checking before acting, gating every new use case through intake, logging failures with lessons, reallocating budget toward outcomes, hearing grievances against management itself, and rostering work in bounded shifts converts token management from anxiety into engineering. The model asks for no new model capabilities. It asks only that the system around the model be run with the same seriousness as the work inside it.

### References

- Anthropic, *Building Effective Agents*.
- Anthropic, *Effective Context Engineering for AI Agents*.
- Packer et al., *MemGPT: Towards LLMs as Operating Systems*, arXiv:2310.08560.
- Shinn et al., *Reflexion: Language Agents with Verbal Reinforcement Learning*, arXiv:2303.11366.
- Wang et al., *Voyager: An Open-Ended Embodied Agent with Large Language Models*, arXiv:2305.16291.
- Park et al., *Generative Agents: Interactive Simulacra of Human Behavior*, arXiv:2304.03442.
- Yao et al., *ReAct: Synergizing Reasoning and Acting in Language Models*, arXiv:2210.03629.
