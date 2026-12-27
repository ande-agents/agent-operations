#!/usr/bin/env python3
"""Incident desk for a long-running personal agent system (Platform product, size S).

Routes failures through one log with severity, dedupe and lessons.
The script never messages the human; ping decision stays with the main agent.

Severity:
  S0 silent log (no-ops, transient retries)
  S1 lane-chat note (degraded but handled)
  S2 main-chat ping (blocked dated item, money failure, needs a human decision)
  S3 urgent main ping (deadline today, irreversible risk)

Dedupe: same product+title within 24h increments repeat count instead of
creating a new incident. On the 3rd repeat severity escalates one level
(capped at S3). Closed incidents require a one-line Reflexion lesson.

Usage:
  incident_desk.py log --product Jobs --severity S1 --title "..." \
      [--detail "..."] [--action "..."]
  incident_desk.py list [--open]
  incident_desk.py close --id INC-0001 --lesson "..."
  incident_desk.py summary
  incident_desk.py --test
"""
import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timedelta, timezone

DEFAULT_DIR = os.environ.get("INCIDENT_DESK_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "incident-desk"))
SEVERITIES = ["S0", "S1", "S2", "S3"]
DEDUPE_WINDOW = timedelta(hours=24)
ESCALATE_AT = 3


def now():
    return datetime.now(timezone.utc)


def norm(s):
    return re.sub(r"\s+", " ", s.strip().lower())


def fingerprint(product, title):
    return hashlib.sha256(f"{norm(product)}|{norm(title)}".encode()).hexdigest()[:16]


class Desk:
    def __init__(self, directory=DEFAULT_DIR):
        self.dir = directory
        os.makedirs(self.dir, exist_ok=True)
        self.jsonl = os.path.join(self.dir, "incidents.jsonl")
        self.md = os.path.join(self.dir, "incidents.md")
        self.incidents = self._load()

    def _load(self):
        if not os.path.exists(self.jsonl):
            return []
        out = []
        with open(self.jsonl) as f:
            for line in f:
                line = line.strip()
                if line:
                    out.append(json.loads(line))
        return out

    def _save(self):
        with open(self.jsonl, "w") as f:
            for inc in self.incidents:
                f.write(json.dumps(inc, ensure_ascii=False) + "\n")
        self._write_md()

    def _write_md(self):
        lines = ["# Incident Desk", "",
                 "Severity: S0 silent log · S1 lane note · S2 main ping · S3 urgent main ping.",
                 "Dedupe within 24h; 3rd repeat escalates. Closed incidents carry a one-line lesson.", ""]
        open_inc = [i for i in self.incidents if i["status"] == "open"]
        closed = [i for i in self.incidents if i["status"] == "closed"]
        lines.append(f"## Open ({len(open_inc)})")
        lines.append("")
        if not open_inc:
            lines.append("None.")
            lines.append("")
        for i in sorted(open_inc, key=lambda x: (x["severity"], x["first_seen"]), reverse=True):
            lines.append(f"- **{i['id']} [{i['severity']}] {i['product']}** — {i['title']}"
                         f" (x{i['repeat_count']}, first {i['first_seen'][:16]}Z, last {i['last_seen'][:16]}Z)")
            if i.get("detail"):
                lines.append(f"  - Detail: {i['detail']}")
            if i.get("action_needed"):
                lines.append(f"  - Action needed: {i['action_needed']}")
        lines.append("")
        lines.append(f"## Closed ({len(closed)})")
        lines.append("")
        for i in sorted(closed, key=lambda x: x.get("closed_at", ""), reverse=True):
            lines.append(f"- **{i['id']} [{i['severity']}] {i['product']}** — {i['title']}"
                         f" (x{i['repeat_count']}, closed {i.get('closed_at','')[:16]}Z)")
            if i.get("lesson"):
                lines.append(f"  - Lesson: {i['lesson']}")
        lines.append("")
        with open(self.md, "w") as f:
            f.write("\n".join(lines))

    def log(self, product, severity, title, detail="", action_needed=""):
        if severity not in SEVERITIES:
            raise ValueError(f"severity must be one of {SEVERITIES}")
        fp = fingerprint(product, title)
        ts = now()
        for inc in self.incidents:
            if inc["fingerprint"] != fp:
                continue
            last = datetime.fromisoformat(inc["last_seen"])
            if ts - last <= DEDUPE_WINDOW:
                inc["repeat_count"] += 1
                inc["last_seen"] = ts.isoformat()
                if inc["status"] == "closed":
                    inc["status"] = "open"
                    inc["closed_at"] = None
                escalated = False
                if inc["repeat_count"] >= ESCALATE_AT:
                    idx = SEVERITIES.index(inc["severity"])
                    if idx < len(SEVERITIES) - 1:
                        inc["severity"] = SEVERITIES[idx + 1]
                        escalated = True
                if detail:
                    inc["detail"] = detail
                if action_needed:
                    inc["action_needed"] = action_needed
                self._save()
                return inc, True, escalated
        inc = {
            "id": f"INC-{len(self.incidents) + 1:04d}",
            "fingerprint": fp,
            "product": product,
            "severity": severity,
            "title": title,
            "detail": detail,
            "action_needed": action_needed,
            "status": "open",
            "repeat_count": 1,
            "first_seen": ts.isoformat(),
            "last_seen": ts.isoformat(),
            "closed_at": None,
            "lesson": None,
        }
        self.incidents.append(inc)
        self._save()
        return inc, False, False

    def close(self, inc_id, lesson):
        if not lesson or not lesson.strip():
            raise ValueError("closing requires a one-line lesson")
        for inc in self.incidents:
            if inc["id"] == inc_id:
                inc["status"] = "closed"
                inc["closed_at"] = now().isoformat()
                inc["lesson"] = lesson.strip()
                self._save()
                return inc
        raise KeyError(f"no incident {inc_id}")

    def summary(self):
        open_inc = [i for i in self.incidents if i["status"] == "open"]
        by_sev = {s: sum(1 for i in open_inc if i["severity"] == s) for s in SEVERITIES}
        ping = [i for i in open_inc if i["severity"] in ("S2", "S3")]
        lessons = [i["lesson"] for i in self.incidents if i.get("lesson")]
        return {"open": len(open_inc), "by_severity": by_sev,
                "ping_worthy": [f"{i['id']} [{i['severity']}] {i['product']}: {i['title']}" for i in ping],
                "closed": len(self.incidents) - len(open_inc), "lessons": lessons}


def describe(inc, deduped, escalated):
    ping = inc["severity"] in ("S2", "S3")
    route = {"S0": "silent log", "S1": "lane-chat note",
             "S2": "PING main chat", "S3": "URGENT ping main chat"}[inc["severity"]]
    msg = (f"{inc['id']} [{inc['severity']}] {inc['product']}: {inc['title']} "
           f"(x{inc['repeat_count']}) -> {route}")
    if deduped:
        msg += " [deduped]"
    if escalated:
        msg += " [ESCALATED on repeat]"
    if ping and inc.get("action_needed"):
        msg += f" | action: {inc['action_needed']}"
    return msg


def run_tests():
    results = []
    with tempfile.TemporaryDirectory() as td:
        d = Desk(td)
        # 1. S0 silent
        inc, ded, esc = d.log("Platform", "S0", "Transient retry succeeded", "no-op")
        results.append(("S0 logs silent, not ping-worthy",
                        inc["severity"] == "S0" and not d.summary()["ping_worthy"]))
        # 2. duplicate dedupes and counts
        inc2, ded2, _ = d.log("Platform", "S0", "Transient retry succeeded")
        results.append(("duplicate dedupes, count=2, same id",
                        ded2 and inc2["repeat_count"] == 2 and inc2["id"] == inc["id"]
                        and len(d.incidents) == 1))
        # 3. third repeat escalates S0->S1
        inc3, ded3, esc3 = d.log("Platform", "S0", "Transient retry succeeded")
        results.append(("third repeat escalates to S1",
                        ded3 and esc3 and inc3["severity"] == "S1" and inc3["repeat_count"] == 3))
        # 4. S2 flagged ping-worthy
        inc4, _, _ = d.log("Money", "S2", "Payment blocked", action_needed="needs approval tap")
        results.append(("S2 flagged ping-worthy",
                        any(inc4["id"] in p for p in d.summary()["ping_worthy"])))
        # 5. close with lesson
        closed = d.close(inc4["id"], "Verify amount and account before payment day.")
        results.append(("close with lesson works",
                        closed["status"] == "closed" and bool(closed["lesson"])
                        and not d.summary()["ping_worthy"]))
        # 6. close without lesson rejected
        try:
            d.close(inc["id"], "")
            results.append(("close without lesson rejected", False))
        except ValueError:
            results.append(("close without lesson rejected", True))
        # 7. files written
        results.append(("JSONL + MD written",
                        os.path.exists(d.jsonl) and os.path.exists(d.md)))
    ok = True
    for name, passed in results:
        print(f"{'PASS' if passed else 'FAIL'}: {name}")
        ok = ok and passed
    print("ALL TESTS PASS" if ok else "SOME TESTS FAILED")
    return 0 if ok else 1


def main(argv=None):
    p = argparse.ArgumentParser(description="Incident desk")
    p.add_argument("--dir", default=DEFAULT_DIR)
    p.add_argument("--test", action="store_true")
    sub = p.add_subparsers(dest="cmd")
    lg = sub.add_parser("log")
    lg.add_argument("--product", required=True)
    lg.add_argument("--severity", required=True, choices=SEVERITIES)
    lg.add_argument("--title", required=True)
    lg.add_argument("--detail", default="")
    lg.add_argument("--action", default="")
    ls = sub.add_parser("list")
    ls.add_argument("--open", action="store_true")
    cl = sub.add_parser("close")
    cl.add_argument("--id", required=True)
    cl.add_argument("--lesson", required=True)
    sub.add_parser("summary")
    args = p.parse_args(argv)
    if args.test:
        return run_tests()
    desk = Desk(args.dir)
    if args.cmd == "log":
        inc, ded, esc = desk.log(args.product, args.severity, args.title, args.detail, args.action)
        print(describe(inc, ded, esc))
    elif args.cmd == "list":
        items = [i for i in desk.incidents if not args.open or i["status"] == "open"]
        if not items:
            print("No incidents.")
        for i in items:
            print(f"{i['id']} [{i['severity']}] {i['status']} x{i['repeat_count']} "
                  f"{i['product']}: {i['title']}")
    elif args.cmd == "close":
        inc = desk.close(args.id, args.lesson)
        print(f"Closed {inc['id']} with lesson: {inc['lesson']}")
    elif args.cmd == "summary":
        s = desk.summary()
        print(f"Open: {s['open']} {s['by_severity']}  Closed: {s['closed']}")
        if s["ping_worthy"]:
            print("Ping-worthy (S2/S3):")
            for x in s["ping_worthy"]:
                print(f"  {x}")
        else:
            print("Ping-worthy: none")
    else:
        p.print_help()
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
