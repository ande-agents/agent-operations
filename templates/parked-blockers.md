# Parked blockers and the report gate

A recurring run that keeps re-checking and re-reporting the same known blocker burns tokens and trains the human to ignore reports. Parking fixes that only if it is enforced by a deterministic check, not by a role description. Roles are not functionality until they are wired into the recurring instructions, the handoff and a checker.

## Ownership

- **Lane PM / team lead** owns the parked list, the watermark and report quality for that lane. Parking, retry dates and unparking are PM decisions, recorded in the registry, not rediscovered by each run.
- **Incoming shift QA** verifies the handoff and the parked registry before acting, as a separate pass from the worker that produced the report. The outgoing shift never grades its own work.
- **Exceptions only upward.** A repeat that slips through the gate goes to the incident desk with a one-line lesson. The coordinating main channel sees exceptions, not routine parked repeats.

## Registry format

JSON, one entry per parked blocker:

```json
[{"id": "123456", "title": "Example Vendor portal outage 123456", "retry_after": "2030-01-31"}]
```

Or Markdown lines the checker can parse:

```markdown
- PARKED (do not check until retry date): Example Vendor portal outage 123456. Retry no earlier than 31 Jan 2030.
```

Keep entries generic in any shared copy: service, symptom and retry date are enough. No credentials, account identifiers or private context belong in a parked registry.

## The gate

Run `scripts/repeat_blocker_check.py` before re-checking a candidate blocker and again over the finished report:

```bash
python3 scripts/repeat_blocker_check.py --parked parked.json --candidate "Example Vendor portal outage"
python3 scripts/repeat_blocker_check.py --parked parked.json --report report.txt
python3 scripts/repeat_blocker_check.py --self-test
```

Verdicts:

- **SUPPRESS** - parked repeat before its retry date. Do not re-check it, do not report it again. Quiet is the correct output.
- **REPORT** - a new blocker, or a parked blocker whose retry date has been reached. Check it and report the result.
- **UNKNOWN** - the parked source is missing or unparseable. Fail closed: never claim the run was clean when the registry could not be read.
- **REPORT-GATE FAIL** - the finished report repeats a parked blocker before its retry date. The report does not go out until the repeat is removed.

Exit codes: 0 report allowed, 2 suppress, 3 unknown, 4 report-gate fail.

## Wiring it in

Append the gate to the recurring instructions themselves, where the worker will actually read it: PM owns the parked list and watermark, checker runs before checking and over the report, incoming QA verifies separately, repeat slips become incidents with lessons. A gate described in a persona file but absent from the scheduled instructions does not exist.

Test the checker on known cases before trusting it, including the live parked case: suppress before the retry date, report on the retry date, fail a report that repeats it, and UNKNOWN when the registry cannot be parsed.
