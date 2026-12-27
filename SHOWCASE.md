# Agent Operations Showcase

Ten use cases from a live personal-agent operating model. Each domain runs as a product with a team shape, a deterministic-versus-judgment split, a cadence, and a share of a finite weekly token budget.

All examples are genericised. Metrics are illustrative or estimated unless described as a measurement method. No outcome below should be read as a guaranteed saving or result.

## How to read each case

- **Team shape:** PM prioritises, Analyst judges, Engineer scripts, QA verifies.
- **Deterministic share:** work that should cost few or no tokens once built.
- **Budget share:** percentage of weekly agent allowance. Shares across products sum to 100%.
- **Outcome to show:** the evidence a peer should ask for before believing the design.

## Win points / stars

Illustrative outcomes from a live system, genericised and without personal specifics:

- **Multiple referrals secured through a strategic pipeline:** referral-first handling for top-fit roles, direct application plus a single nudge for strong fits, and a hard cap on daily submissions kept quality ahead of volume.
- **Advance-tax shortfall found months before the deadline:** reconciling income from more than one source exposed a withholding gap early enough to reserve for it calmly instead of discovering it at filing time.
- **Regular-plan fee drag quantified:** an audit-first portfolio review turned a vague sense of underperformance into an estimated annual cost range, with tax-aware consolidation options rather than blind selling.
- **Booking-versus-travel conflict caught and rescheduled:** a household service booked for a travel day was spotted, moved to the next viable slot, and verified with no fee and no disruption to the recurring schedule.
- **Graded mock exams with targeted drills:** timed practice was scored by reasoning quality and execution errors separately, then converted into narrow drills for the exact failure modes.
- **Nightly verified backup:** memory, preferences and documents are archived on a schedule, hash-checked, retained in a small rolling set, and excluded from secrets by design.
- **Token fail-safe preventing rationing:** threshold warnings and a pre-agreed pause order protect conversation and dated work, so background jobs shrink before the human feels it.
- **Duplicate and excluded applications blocked by a checker:** a deterministic gate runs before browser work and blocks duplicates, excluded organisations, repeat contacts and wrong-email submissions.
- **Salary system with a fixed savings rate:** payday allocation is decided in advance, tracked as sub-ledgers, and reconciled without double-counting card and instant-payment spending.
- **Incident lessons preventing repeats:** failures close only with a one-line lesson, repeats escalate, and recurring lessons are promoted into standing instructions.

The pattern across the stars is not raw model power. It is earlier detection, fewer repeats, bounded background work, and decisions made with reconciled numbers.

## 1. Strategic job-search pipeline

**Problem.** High-frequency scanning creates duplicates, weak applications, repeat outreach and expensive no-op runs. Volume looks productive while quietly damaging quality.

**Product setup.** Large team. PM owns tiering rules, Analyst scores fit and drafts outreach, Engineer maintains the candidate checker and logs, QA verifies identity, exclusions and submission state. Deterministic share: about 55%. Cadence: scheduled scans plus a daily replies check. Illustrative budget share: 30%.

**Workflow.** A candidate is checked before any browser work. Hard exclusions, duplicates, one-active-role-per-organisation, daily caps, approved contact history and correct email are deterministic gates. Top-fit roles use referral-first handling with a bounded hold. Strong fits apply directly with one nudge. Marginal roles queue or drop. Quiet watches turn no-new-material runs into one-line logs.

**Guardrails.** No repeat message without a reply or explicit instruction. No application above the daily cap. No excluded organisation in any tier. Screening facts come from a verified fact sheet, not model memory.

**Outcome to show.** Yield per run, no-op rate, duplicate blocks, referral conversion, and usage share versus budget. Illustrative target: most quiet runs should cost a log line, not a full analyst report.

**Asset suggestion.** Flow diagram: candidate, checker, tier, referral or application, QA readback, log.

## 2. Personal finance operations

**Problem.** Salary, tax, investments, cards and everyday spending interact. Recomputing the same numbers in chat is slow, error-prone and mood-sensitive.

**Product setup.** Medium team. PM owns approval gates, Analyst handles allocation and risk trade-offs, Engineer builds calculators and statement categorisers, QA reconciles totals. Deterministic share: about 35%, because arithmetic is scriptable but decisions remain stochastic and human. Cadence: payday monthly, weekly portfolio check, dated tax reviews. Illustrative budget share: 10% for investing plus 5% for salary operations.

**Workflow.** Payday split is pre-decided into fixed commitments, savings, investing and discretionary categories. Statements are categorised by rules, with edge cases reviewed. Tax calculators accept updated inputs and return shortfall and reserve needs. Portfolio review is audit-first: overlap, fees, tax lots, exit costs and missing asset classes before any trade proposal.

**Guardrails.** No trades or money movement without approval. No double-counting card purchases and later bill payments. Estimates are labelled with assumptions and missing documents.

**Outcome to show.** Fixed savings rate maintained, leakage category trend, fee drag estimate, tax reserve coverage, and number of decisions made from reconciled figures rather than screenshots alone.

**Asset suggestion.** Payday allocation Sankey diagram with generic percentages, plus a calculator input/output table.

## 3. Learning sprint with sunset

**Problem.** Exam preparation needs intensity for a short window, then becomes waste if the sprint product keeps its budget forever.

**Product setup.** Medium team, temporarily large. PM owns curriculum and pacing, Analyst teaches and grades, Engineer maintains drill banks and timers, QA checks timed performance. Deterministic share: about 25%. Cadence: focused sessions during the sprint, then closure. Illustrative budget share: 12% during the sprint, transferring to a long-term curriculum product afterwards.

**Workflow.** Diagnose first, teach the weak syntax or concept, run timed mixed sets, grade reasoning separately from execution, then assign targeted drills. The sprint has a sunset date at creation. On closure, notes archive, budget transfers, and the long-term product inherits the weak-area list.

**Guardrails.** Practice only; the agent never sits the real assessment. Variants instead of copyable answers. Rest is scheduled, not treated as failure.

**Outcome to show.** Mock score trend, error-category reduction, review time actually used, and budget released at sunset.

**Asset suggestion.** Before/after error taxonomy chart and a sunset timeline.

## 4. Life admin operations

**Problem.** Groceries, renewals, bookings, deliveries and household services create many small decisions. Open-ended browsing is the token leak; missed conflicts are the human cost.

**Product setup.** Medium team. PM owns priorities and approval gates, Analyst handles taste and trade-offs, Engineer maintains renewal calendars and comparison logic, QA verifies price, slot and confirmation. Deterministic share: about 30%, because mood, taste and restraint are judgment. Cadence: user-driven plus dated reminders. Illustrative budget share: 8%.

**Workflow.** Grocery comparison uses full delivered total including fees across outlets, splitting only when net saving survives extra charges. Renewals enter a calendar with lead time. Bookings are checked against travel and existing commitments before confirmation. Browsing is one bounded pass with a stop point.

**Guardrails.** Payment approval stays with the human. Card-first only where accepted without surcharge. No purchase from a browsing session that was meant to be research unless explicitly approved.

**Outcome to show.** Delivered-total saving per basket, renewal misses avoided, conflicts caught, and browsing passes that ended on time.

**Asset suggestion.** Three-outlet basket comparison table including fees, and a conflict-catch timeline.

## 5. Work triage

**Problem.** Chat and email contain a small amount of material signal inside a large amount of routine noise. Reading everything twice a day burns context.

**Product setup.** Medium team. PM owns priorities, Analyst judges materiality and drafts, Engineer maintains watermark diffs and filters, QA verifies freshness and account identity. Deterministic share: about 65%. Cadence: morning briefing plus one weekday material check. Illustrative budget share: 6%.

**Workflow.** Only messages after the last watermark enter context. Mentions, direct messages and named priority channels are separated. The briefing reports decisions needed, waiting items and material changes. Quiet periods produce a short quiet report, not a fabricated summary.

**Guardrails.** Read-only by default. Drafts in the human voice require approval before sending. Stale or wrong-account data is flagged, not smoothed over.

**Outcome to show.** Material items caught, false alarms, briefing length, and percentage of checks that were quiet.

**Asset suggestion.** Watermark diff diagram: last check, new items, material filter, briefing.

## 6. Health tracking

**Problem.** Activity data is easy to collect and easy to over-interpret. Daily dashboards can create guilt without improving behaviour.

**Product setup.** Small team. PM owns the goal, Analyst writes the human summary, Engineer aggregates device data, QA checks sync coverage. Deterministic share: about 80%. Cadence: weekly summary. Illustrative budget share: 2%.

**Workflow.** Steps, distance, sessions and active energy aggregate deterministically. Missing data types are named as missing. The weekly note focuses on trend, consistency and one next action. Outcome measurement can be practical, such as how clothes fit, rather than a single noisy scale reading.

**Guardrails.** No medical diagnosis. No daily nagging. Sync lag is disclosed before conclusions are drawn.

**Outcome to show.** Consistency trend, session count, data coverage, and whether the summary changed behaviour without adding pressure.

**Asset suggestion.** Weekly trend chart with coverage gaps shaded.

## 7. Platform reliability

**Problem.** A long-running agent accumulates memory, preferences, documents and schedules. Losing them is costly; running out of tokens mid-week is disruptive.

**Product setup.** Small team. PM owns thresholds, Analyst handles exceptions, Engineer builds backup and usage checks, QA verifies hashes and readbacks. Deterministic share: about 95%. Cadence: nightly backup, daily usage check. Illustrative budget share: 1%.

**Workflow.** A nightly archive includes memory, preferences, skills and documents, excludes secrets and credentials, verifies hashes, uploads privately and retains a small rolling set. Usage checks stay silent below threshold, warn at agreed levels, and pause background products in a pre-agreed order.

**Guardrails.** Conversation and dated critical work are never paused to save tokens. Backup success is silent; failure or approval need is reported. Recovery requires human reauthorisation for accounts.

**Outcome to show.** Backup verification rate, restore drill result, threshold warnings issued, and background work paused before rationing reached conversation.

**Asset suggestion.** Pause-order ladder and backup verification checklist.

## 8. Incident desk and grievance forum

**Problem.** Failures repeat when lessons live only in chat history. Management instructions can also be the failure mode: unclear rules, unrealistic cadence, missing access or overloaded context.

**Product setup.** Small platform team. PM owns severity and response, Analyst writes lessons, Engineer builds logs and dedupe, QA checks closure quality. Deterministic share: about 90%. Cadence: event-driven, reviewed monthly. Illustrative budget share: included in Platform 1%.

**Workflow.** Incidents are classified by what the human must do, deduplicated within a window, escalated on repeat, and closed only with a one-line lesson. Grievances require evidence, carry no retaliation, and can appeal performance scores or request budget and instruction fixes.

**Guardrails.** No secrets in logs. Scripts never message the human directly; the main agent decides whether a ping is warranted. Filing a grievance never lowers a score.

**Outcome to show.** Repeat-incident rate, ping precision, lesson promotion count, and grievances validated versus rejected.

**Asset suggestion.** Severity ladder beside a grievance category list.

## 9. Performance and payroll review

**Problem.** Without feedback, high-burn products keep their budget and efficient products starve. With naive feedback, agents game activity metrics.

**Product setup.** Platform capability, monthly. PM owns reallocations, Analyst interprets evidence, Engineer computes scorecards, QA audits gaming risks. Deterministic share: about 85%. Cadence: monthly review. Illustrative budget share: included in Platform 1%.

**Workflow.** Products score on outcome yield per token, reliability, timeliness, token efficiency and customer experience. Promotion means more budget, cadence or autonomy, funded by a demoted product. Demotion can shrink budget, slow cadence, downgrade container or tighten QA. Clone a high performer pattern before replacing a weak product.

**Guardrails.** Yield is capped so extra activity earns nothing. Quality constraints sit outside scoring. Severe failures cap total score. Large reallocations need human approval.

**Outcome to show.** Score movement, budget displacement pairs, no-op rate change after demotion, and whether cloned patterns improved the weak product.

**Asset suggestion.** Scorecard table with weights and one promote/demote displacement pair.

## 10. Shift handoffs

**Problem.** Long contexts rot. One agent browsing, deciding and verifying in a single marathon run produces confident errors and expensive summaries.

**Product setup.** Cross-product pattern. PM sets shift caps, Analyst does bounded work, Engineer maintains handoff templates and watermarks, QA is the incoming shift. Deterministic share varies by product. Cadence: every background run is a shift. Illustrative budget share: no separate share; it protects every product budget.

**Workflow.** Each shift has a context cap by type: quiet watch smallest, research larger but one question only. Handoff notes contain state, done, next, blockers, watermarks, do-not-repeat items and open questions, distilled to a short note. The next shift loads the core pointer, slim product file and handoff only.

**Guardrails.** Incoming shift verifies claims before acting. Outgoing shift does not grade its own work. Stop triggers include cap reached, repeated failure at one step, rule conflict and approval gates.

**Outcome to show.** Handoff length, context loaded per run, repeat-work incidents, and verification catches by incoming shifts.

**Asset suggestion.** One-page handoff example with fields annotated.

## Five-minute demo script

**Minute 1: The org chart.** Show products, budget shares summing to 100%, and the displacement rule. Point: this is resource allocation, not prompt decoration.

**Minute 2: Checker-first job pipeline.** Run a duplicate and an excluded candidate through the gate. Point: deterministic QA before expensive browser work.

**Minute 3: Finance calculators.** Change one tax input and show reserve impact. Point: scripts do arithmetic, analyst and human decide.

**Minute 4: Incident to lesson to grievance.** Show a failure closing with a lesson, then a grievance where management instructions caused the problem. Point: feedback runs both ways.

**Minute 5: Scorecard and shift handoff.** Show promote/demote displacement and a distilled handoff. Close with the honest limitation: savings are estimates until measured over weeks.

## FAQ and objections

**Is this overkill for one person?**
For one chatbot, yes. For scheduled jobs, watchers, topic threads and standing instructions running every day, the management layer is what stops sprawl. Start with budget shares, one checker and one intake rule. Add payroll only when products compete for tokens.

**Is the employee language anthropomorphism?**
It is a resource-allocation metaphor. Agents are not employees and do not need motivation. The useful part is feedback: measured yield, reliability, timeliness and customer experience deciding future budget.

**Are the savings real?**
Treat early figures as estimates. Measure usage slope, yield per run and no-op rate before and after each conversion for at least a week. Publish the embarrassing numbers too.

**What about privacy?**
Keep personal data out of shared artefacts. Generalise examples, scrub identifiers, exclude secrets from backups and logs, and let the human approve payments, messages and publication.

**Why not just use a bigger model or larger plan?**
Capacity helps, but it does not fix duplicate work, no-op runs, context rot or unclear ownership. Better allocation makes any plan go further.

**What is actually novel?**
The components exist in literature and practice. The contribution is the integrated operating model: products, intake, memory tiers, deterministic conversion, incident lessons, grievances, payroll and shifts as one system for a long-running personal agent.
