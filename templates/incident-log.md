# Incident log

Failures route through one log. Severity is set by what the human must do, not by how the failure felt.

- **S0** silent log: no-ops, transient retries that recovered
- **S1** lane note: degraded but handled
- **S2** main-channel ping: blocked dated item, money failure, human decision needed
- **S3** urgent ping: deadline today, irreversible risk

Identical incidents dedupe within 24 hours and count repeats. The third repeat escalates severity one level. Closing an incident requires a one-line lesson. Recurring lessons get promoted into standing instructions. The log never contains secrets or codes, and scripts never message the human directly. Ping precision is a quality metric: a desk that cries wolf gets ignored.

## Generic examples

### INC-0001 [S1] Search product: saved login rejected

Detail: scheduled run could not sign in with the stored credential. No action taken, nothing submitted.
Action: human to re-authenticate through the secure flow.
Lesson: prefer the identity-provider sign-in path, and stop retrying a rejected credential.

### INC-0002 [S1] Life admin: verification code expired

Detail: booking change paused at a code prompt. Fresh code requested, change completed, fee waived.
Action: none.
Lesson: codes are single-use and short-lived. Request fresh, never store.

### INC-0003 [S0] Search product: third-party careers site outage

Detail: target site returned a vendor outage page on repeated checks. Candidate queued, not applied.
Action: recheck in normal cadence.
Lesson: queue and recheck on schedule. Hammering an outage burns budget and goodwill.

## Summary

Open: 0. Closed: 3. Ping-worthy: none.
