#!/usr/bin/env python3
"""Grievance forum for employee agents (Platform product, size S).

Structured feedback channel where subagents/products report blockers caused
by management (CEO/HR the agent): unclear instructions, unrealistic
budget/cadence, missing tools/access, conflicting rules, unfair score,
context overload, duplicate work.

Rules:
  - Evidence required: a grievance without evidence is rejected.
  - No retaliation: filing never lowers a performance score. Validated
    grievances can raise budget or fix instructions.
  - CEO response SLA: acknowledge by next monthly review, or immediately
    if blocking dated work (severity G2).
  - Appeal path: a product can appeal its performance score; appeal is a
    grievance in category unfair-score linked to the review period.
  - Monthly grievance summary feeds the performance review.

Severity:
  G0 note (logged, reviewed monthly)
  G1 friction (degrading yield/quality, fix in next review)
  G2 blocking (dated work blocked or rule conflict prevents safe action;
     CEO responds immediately)

Dedupe: same product+category+title within 7 days increments repeat
count; 3rd repeat escalates severity one level (cap G2).

Usage:
  grievance_forum.py log --product Jobs --category context-overload \
      --severity G1 --title "..." --evidence "..." [--ask "..."]
  grievance_forum.py list [--open]
  grievance_forum.py resolve --id GRV-0001 --resolution "..." [--validated]
  grievance_forum.py appeal --product Jobs --period 2026-01 \
      --evidence "..." [--ask "..."]
  grievance_forum.py summary
  grievance_forum.py --test
"""
import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timedelta, timezone

DEFAULT_DIR = os.environ.get("GRIEVANCE_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "grievance"))
CATEGORIES = [
    "unclear-instructions", "unrealistic-budget", "unrealistic-cadence",
    "missing-tools", "missing-access", "conflicting-rules",
    "unfair-score", "context-overload", "duplicate-work", "other",
]
SEVERITIES = ["G0", "G1", "G2"]
DEDUPE_WINDOW = timedelta(days=7)
ESCALATE_AT = 3


def now():
    return datetime.now(timezone.utc)


def norm(s):
    return re.sub(r"\s+", " ", s.strip().lower())


def fingerprint(product, category, title):
    return hashlib.sha256(
        f"{norm(product)}|{category}|{norm(title)}".encode()).hexdigest()[:16]


class Forum:
    def __init__(self, directory=DEFAULT_DIR):
        self.dir = directory
        os.makedirs(self.dir, exist_ok=True)
        self.jsonl = os.path.join(self.dir, "grievances.jsonl")
        self.md = os.path.join(self.dir, "grievances.md")
        self.items = self._load()

    def _load(self):
        items = []
        if os.path.exists(self.jsonl):
            with open(self.jsonl) as f:
                for line in f:
                    line = line.strip()
                    if line:
                        items.append(json.loads(line))
        return items

    def _save(self):
        with open(self.jsonl, "w") as f:
            for it in self.items:
                f.write(json.dumps(it) + "\n")
        self._render_md()

    def _render_md(self):
        lines = ["# Grievance forum", "",
                 "No-retaliation rule: filing never lowers a performance "
                 "score. Validated grievances can raise budget or fix "
                 "instructions. CEO SLA: acknowledge by next monthly "
                 "review, immediately if G2 (blocking dated work).", ""]
        for it in self.items:
            lines.append(
                f"- {it['id']} [{it['severity']}] {it['product']} / "
                f"{it['category']}: {it['title']} "
                f"(status: {it['status']}, repeats: {it['repeats']})")
            lines.append(f"  - Evidence: {it['evidence']}")
            if it.get("ask"):
                lines.append(f"  - Ask: {it['ask']}")
            if it.get("resolution"):
                lines.append(f"  - Resolution: {it['resolution']} "
                             f"(validated: {it.get('validated', False)})")
        with open(self.md, "w") as f:
            f.write("\n".join(lines) + "\n")

    def log(self, product, category, severity, title, evidence, ask=""):
        if category not in CATEGORIES:
            raise ValueError(f"category must be one of {CATEGORIES}")
        if severity not in SEVERITIES:
            raise ValueError(f"severity must be one of {SEVERITIES}")
        if not evidence or not evidence.strip():
            raise ValueError("evidence is required")
        fp = fingerprint(product, category, title)
        for it in self.items:
            if it["fingerprint"] == fp:
                created = datetime.fromisoformat(it["created"])
                if now() - created <= DEDUPE_WINDOW:
                    it["repeats"] += 1
                    it["status"] = "open"
                    if it["repeats"] >= ESCALATE_AT:
                        idx = min(SEVERITIES.index(it["severity"]) + 1,
                                  len(SEVERITIES) - 1)
                        it["severity"] = SEVERITIES[idx]
                    it["updated"] = now().isoformat()
                    self._save()
                    return it, True
        item = {
            "id": f"GRV-{len(self.items) + 1:04d}",
            "fingerprint": fp, "product": product, "category": category,
            "severity": severity, "title": title, "evidence": evidence,
            "ask": ask, "status": "open", "repeats": 1,
            "created": now().isoformat(), "updated": now().isoformat(),
            "resolution": "", "validated": False,
        }
        self.items.append(item)
        self._save()
        return item, False

    def appeal(self, product, period, evidence, ask=""):
        return self.log(product, "unfair-score", "G1",
                        f"Score appeal for {period}", evidence, ask)

    def resolve(self, gid, resolution, validated=False):
        if not resolution or not resolution.strip():
            raise ValueError("resolution is required")
        for it in self.items:
            if it["id"] == gid:
                it["status"] = "resolved"
                it["resolution"] = resolution
                it["validated"] = validated
                it["updated"] = now().isoformat()
                self._save()
                return it
        raise KeyError(f"no grievance {gid}")

    def summary(self):
        open_items = [i for i in self.items if i["status"] == "open"]
        by_cat = {}
        for i in self.items:
            by_cat[i["category"]] = by_cat.get(i["category"], 0) + 1
        return {
            "open": len(open_items),
            "resolved": len(self.items) - len(open_items),
            "blocking_g2_open": [i["id"] for i in open_items
                                 if i["severity"] == "G2"],
            "validated": sum(1 for i in self.items if i.get("validated")),
            "by_category": by_cat,
        }


def run_tests():
    with tempfile.TemporaryDirectory() as d:
        f = Forum(d)
        it, dup = f.log("Jobs", "context-overload", "G1",
                        "Topic file too large", "31.5KB loaded per run")
        assert not dup and it["severity"] == "G1"
        print("PASS: grievance logs with evidence")
        try:
            f.log("Jobs", "other", "G0", "Vibes", "")
            raise AssertionError("evidence-free grievance accepted")
        except ValueError:
            print("PASS: evidence-free grievance rejected")
        it2, dup = f.log("Jobs", "context-overload", "G1",
                         "Topic file too large", "still large")
        assert dup and it2["repeats"] == 2 and it2["id"] == it["id"]
        print("PASS: duplicate dedupes, count=2, same id")
        it3, _ = f.log("Jobs", "context-overload", "G1",
                       "Topic file too large", "third time")
        assert it3["severity"] == "G2"
        print("PASS: third repeat escalates to G2")
        ap, _ = f.appeal("Life Admin", "2026-01",
                         "Browsing burn counted twice")
        assert ap["category"] == "unfair-score"
        print("PASS: score appeal logs as unfair-score")
        f.resolve(it["id"], "File slimmed", validated=True)
        s = f.summary()
        assert s["resolved"] == 1 and s["validated"] == 1
        print("PASS: resolve with validated flag + summary")
        assert os.path.exists(os.path.join(d, "grievances.jsonl"))
        assert os.path.exists(os.path.join(d, "grievances.md"))
        print("PASS: JSONL + MD written")
    print("ALL TESTS PASS")


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--test", action="store_true")
    sub = p.add_subparsers(dest="cmd")
    lg = sub.add_parser("log")
    lg.add_argument("--product", required=True)
    lg.add_argument("--category", required=True, choices=CATEGORIES)
    lg.add_argument("--severity", default="G1", choices=SEVERITIES)
    lg.add_argument("--title", required=True)
    lg.add_argument("--evidence", required=True)
    lg.add_argument("--ask", default="")
    ls = sub.add_parser("list")
    ls.add_argument("--open", action="store_true")
    rs = sub.add_parser("resolve")
    rs.add_argument("--id", required=True)
    rs.add_argument("--resolution", required=True)
    rs.add_argument("--validated", action="store_true")
    ap = sub.add_parser("appeal")
    ap.add_argument("--product", required=True)
    ap.add_argument("--period", required=True)
    ap.add_argument("--evidence", required=True)
    ap.add_argument("--ask", default="")
    sub.add_parser("summary")
    args = p.parse_args(argv)
    if args.test:
        run_tests()
        return 0
    forum = Forum()
    if args.cmd == "log":
        it, dup = forum.log(args.product, args.category, args.severity,
                            args.title, args.evidence, args.ask)
        print(f"{it['id']} [{it['severity']}] {it['product']}: "
              f"{it['title']} (repeats={it['repeats']}"
              f"{', deduped' if dup else ''})")
        if it["severity"] == "G2":
            print("G2 blocking: CEO response SLA is immediate.")
    elif args.cmd == "list":
        for it in forum.items:
            if args.open and it["status"] != "open":
                continue
            print(f"{it['id']} [{it['severity']}] {it['product']} / "
                  f"{it['category']}: {it['title']} ({it['status']}, "
                  f"repeats={it['repeats']})")
    elif args.cmd == "resolve":
        it = forum.resolve(args.id, args.resolution, args.validated)
        print(f"{it['id']} resolved (validated={it['validated']})")
    elif args.cmd == "appeal":
        it, _ = forum.appeal(args.product, args.period, args.evidence,
                             args.ask)
        print(f"{it['id']} appeal logged for {it['product']}")
    elif args.cmd == "summary":
        print(json.dumps(forum.summary(), indent=2))
    else:
        p.print_help()
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
