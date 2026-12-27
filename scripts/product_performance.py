#!/usr/bin/env python3
"""Performance management / payroll for agent products.

CEO/HR model: the main agent reviews each product (lane) weekly/monthly and pays in
tokens. Higher pay = larger budget share / cadence / autonomy. Lower pay =
smaller budget, slower cadence, container downgrade, stricter QA.

Anti-Goodhart guardrails (hard constraints, never tradeable for score):
- Yield is capped per product (yield_cap). Activity above the cap earns
  nothing, so a product cannot inflate volume to look productive.
  Example: a search product capped at 8 submissions/day; exclusions and dedupe are absolute.
- Score is outcomes per token, not activity counts.
- Quality caps, exclusions, approval gates sit outside scoring entirely.

Weights (transparent, sum 100):
  outcome yield per token 35 | reliability/failures 20 | timeliness 15
  token efficiency vs budget 15 | customer experience 15
"""
import argparse, json, os, sys, tempfile
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(os.environ.get("PERFORMANCE_DIR", Path(__file__).resolve().parent.parent / "data" / "performance"))
LOG = BASE / "metrics.jsonl"
REPORT_MD = BASE / "scorecard.md"
INCIDENTS = Path(os.environ.get("INCIDENT_LOG", Path(__file__).resolve().parent.parent / "data" / "incident-desk" / "incidents.jsonl"))
WEIGHTS = {"yield_per_token": 35, "reliability": 20, "timeliness": 15,
           "token_efficiency": 15, "customer_experience": 15}
SEVERITY_COST = {"S0": 0.5, "S1": 2.0, "S2": 5.0, "S3": 10.0}

BASELINE = [
    # product, budget%, usage%, yield, target, cap, runs, noop_rate, ontime, corrections
    ("Main HQ",     18, 18, 8, 10, 10, 0, 0.0, 1.00, 1),
    ("Search",      30, 35, 6, 10, 10, 91, 0.85, 0.90, 2),
    ("Sprint",      12, 14, 9, 10, 10, 0, 0.0, 1.00, 0),
    ("Learning",     8, 0, 0, 10, 10, 0, 0.0, 1.00, 0),
    ("Finance",     10, 8, 8, 10, 10, 0, 0.0, 0.95, 1),
    ("Savings Ops",  5, 4, 9, 10, 10, 0, 0.0, 1.00, 0),
    ("Life Admin",   8, 10, 7, 10, 10, 0, 0.0, 0.90, 2),
    ("Work Triage",  6, 5, 9, 10, 10, 0, 0.0, 1.00, 0),
    ("Health",       2, 1, 8, 10, 10, 0, 0.0, 1.00, 0),
    ("Platform",     1, 1, 9, 10, 10, 0, 0.0, 1.00, 0),
]

def incident_counts():
    counts = {}
    if INCIDENTS.exists():
        for line in INCIDENTS.read_text().splitlines():
            if not line.strip():
                continue
            inc = json.loads(line)
            p = inc.get("product", "?")
            counts.setdefault(p, {"S0":0,"S1":0,"S2":0,"S3":0})
            sev = inc.get("severity", "S0")
            counts[p][sev] = counts[p].get(sev, 0) + int(inc.get("repeat_count", 1))
    return counts

def score(m):
    """m: metric dict. Returns (total, breakdown dict)."""
    budget = max(float(m.get("budget_share", 1)), 0.1)
    usage = float(m.get("usage_share", 0))
    cap = float(m.get("yield_cap", 10))
    target = max(float(m.get("yield_target", 10)), 0.1)
    capped_yield = min(float(m.get("yield_events", 0)), cap)  # gaming guard
    burn_ratio = usage / budget if usage > 0 else 0.0
    # Outcomes per token: yield vs target, discounted by burn vs budget.
    ypt_ratio = (capped_yield / target) / max(burn_ratio, 0.25) if usage > 0 else 0.0
    s_yield = WEIGHTS["yield_per_token"] * min(1.0, ypt_ratio)
    fails = m.get("failures", {}) or {}
    deduction = sum(SEVERITY_COST.get(k, 0) * float(v) for k, v in fails.items())
    s_rel = max(0.0, WEIGHTS["reliability"] - deduction)
    s_time = WEIGHTS["timeliness"] * min(1.0, max(0.0, float(m.get("on_time_rate", 1.0))))
    if usage <= 0:
        s_tok = WEIGHTS["token_efficiency"] * 0.5  # idle/dormant: neutral, yield decides
    else:
        s_tok = WEIGHTS["token_efficiency"] * min(1.0, budget / usage)
        noop = min(1.0, max(0.0, float(m.get("noop_rate", 0))))
        s_tok *= (1 - 0.5 * noop)  # no-op runs are paid work with no outcome
    corrections = float(m.get("customer_corrections", 0))
    cx = max(0.0, 1 - corrections / 5.0)
    if m.get("ping_precision") is not None:
        cx = 0.7 * cx + 0.3 * min(1.0, max(0.0, float(m["ping_precision"])))
    s_cx = WEIGHTS["customer_experience"] * cx
    breakdown = {"yield_per_token": round(s_yield,1), "reliability": round(s_rel,1),
                 "timeliness": round(s_time,1), "token_efficiency": round(s_tok,1),
                 "customer_experience": round(s_cx,1)}
    total = sum(breakdown.values())
    # Reliability gate: severe failures cap the score regardless of yield.
    if float(fails.get("S3",0)) >= 1 or float(fails.get("S2",0)) >= 2:
        total = min(total, 54.0)
    return round(total, 1), breakdown

def band(total):
    if total >= 85: return "Elite (promote)"
    if total >= 75: return "Strong (promote candidate)"
    if total >= 55: return "Standard (hold)"
    if total >= 40: return "Probation (clone pattern / watch)"
    return "PIP (demote / sunset review)"

def recommendation(total):
    if total >= 75: return "PROMOTE"
    if total >= 55: return "HOLD"
    if total >= 40: return "CLONE-PATTERN"
    return "DEMOTE"

def evaluate(records):
    rows = []
    for m in records:
        total, bd = score(m)
        dormant = float(m.get("usage_share",0)) == 0 and float(m.get("yield_events",0)) == 0
        rows.append({**m, "score": total, "breakdown": bd,
                     "band": "Dormant (not yet launched)" if dormant else band(total),
                     "recommendation": "DORMANT" if dormant else recommendation(total)})
    rows.sort(key=lambda r: r["score"], reverse=True)
    # Displacement pairing: top promote funded by bottom demote.
    promotes = [r for r in rows if r["recommendation"] == "PROMOTE"]
    demotes = [r for r in rows if r["recommendation"] in ("DEMOTE", "CLONE-PATTERN")]
    pairing = None
    if promotes and demotes and promotes[0]["product"] != demotes[-1]["product"]:
        delta = 2.0  # percentage points; >3 needs owner approval
        pairing = {"promote": promotes[0]["product"], "funded_by": demotes[-1]["product"],
                   "delta_pp": delta, "needs_approval": delta > 3}
    return rows, pairing

def render_md(rows, pairing, title):
    lines = [f"# {title}", "",
             "Weights: yield/token 35, reliability 20, timeliness 15, token efficiency 15, customer experience 15.",
             "Yield capped per product; activity above cap earns nothing. Quality caps/exclusions are hard constraints outside scoring.", "",
             "| Rank | Product | Score | Band | Budget% | Usage% | Yield (capped) | No-op | Failures | Corrections | Action |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(rows, 1):
        fails = r.get("failures", {}) or {}
        fstr = ",".join(f"{k}:{v}" for k, v in fails.items() if v) or "-"
        lines.append(f"| {i} | {r['product']} | {r['score']} | {r['band']} | {r.get('budget_share')} | "
                     f"{r.get('usage_share')} | {min(r.get('yield_events',0), r.get('yield_cap',10))}/{r.get('yield_cap',10)} | "
                     f"{r.get('noop_rate',0)} | {fstr} | {r.get('customer_corrections',0)} | {r['recommendation']} |")
    lines += ["", "## Breakdown"]
    for r in rows:
        lines.append(f"- {r['product']}: {r['breakdown']}" + (" (estimated/baseline)" if r.get("estimated") else ""))
    if pairing:
        lines += ["", f"## Displacement pairing",
                  f"Promote {pairing['promote']} by {pairing['delta_pp']}pp funded by {pairing['funded_by']}. "
                  f"Approval needed: {pairing['needs_approval']} (threshold >3pp)."]
    lines += ["", "Promotion = larger budget/cadence/autonomy from a demoted product. "
              "Demotion = smaller budget, slower cadence, container downgrade, stricter QA. "
              "Clone = copy high-performer pattern (checker-first, quiet watch, distilled summaries) before replacing. "
              "Sunset = archive and close."]
    return "\n".join(lines) + "\n"

def seed_baseline():
    BASE.mkdir(parents=True, exist_ok=True)
    inc = incident_counts()
    records = []
    for (p, budget, usage, y, target, cap, runs, noop, ontime, corr) in BASELINE:
        records.append({"week": "baseline", "product": p, "budget_share": budget,
                        "usage_share": usage, "yield_events": y, "yield_target": target,
                        "yield_cap": cap, "runs": runs, "noop_rate": noop,
                        "on_time_rate": ontime, "customer_corrections": corr,
                        "failures": inc.get(p, {}), "estimated": True,
                        "note": "baseline/estimated, coarse; Learning dormant until sprint ends"})
    with LOG.open("a") as f:
        for r in records:
            f.write(json.dumps(r) + "\n")
    rows, pairing = evaluate(records)
    REPORT_MD.write_text(render_md(rows, pairing, "Product scorecard — baseline (estimated)"))
    return rows, pairing

def latest_records():
    if not LOG.exists():
        return []
    recs = [json.loads(l) for l in LOG.read_text().splitlines() if l.strip()]
    if not recs:
        return []
    week = recs[-1].get("week")
    return [r for r in recs if r.get("week") == week]

def run_tests():
    base = dict(budget_share=10, usage_share=8, yield_events=9, yield_target=10, yield_cap=10,
                runs=20, noop_rate=0.1, on_time_rate=1.0, customer_corrections=0, failures={})
    hi, _ = score(base)
    assert recommendation(hi) == "PROMOTE", hi
    print(f"PASS: high yield low burn promotes ({hi})")
    burn = dict(base, usage_share=25, yield_events=1, noop_rate=0.9)
    lo, _ = score(burn)
    assert recommendation(lo) in ("DEMOTE", "CLONE-PATTERN"), lo
    print(f"PASS: high burn no yield demotes ({lo})")
    fail = dict(base, failures={"S2": 2, "S3": 1})
    fs, bd = score(fail)
    assert fs < hi - 15 and bd["reliability"] == 0, (fs, bd)
    print(f"PASS: failure-heavy demoted despite yield ({fs} vs {hi})")
    capped, _ = score(dict(base, yield_events=10))
    gamed, _ = score(dict(base, yield_events=100))
    assert gamed == capped, (gamed, capped)
    print(f"PASS: gaming guard, yield above cap earns nothing ({gamed} == {capped})")
    rows, pairing = evaluate([dict(base, product="Star"), dict(burn, product="Sink")])
    assert pairing and pairing["promote"] == "Star" and pairing["funded_by"] == "Sink", pairing
    print(f"PASS: displacement pairing {pairing}")
    print("ALL TESTS PASS")

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--seed-baseline", action="store_true")
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--record", action="store_true")
    ap.add_argument("--product"); ap.add_argument("--week", default="current")
    ap.add_argument("--budget-share", type=float); ap.add_argument("--usage-share", type=float)
    ap.add_argument("--yield-events", type=float); ap.add_argument("--yield-target", type=float, default=10)
    ap.add_argument("--yield-cap", type=float, default=10); ap.add_argument("--runs", type=int, default=0)
    ap.add_argument("--noop-rate", type=float, default=0); ap.add_argument("--on-time-rate", type=float, default=1.0)
    ap.add_argument("--customer-corrections", type=int, default=0)
    ap.add_argument("--ping-precision", type=float)
    args = ap.parse_args()
    if args.test:
        run_tests(); return
    if args.seed_baseline:
        rows, pairing = seed_baseline()
        print(render_md(rows, pairing, "Product scorecard — baseline (estimated)")); return
    if args.record:
        BASE.mkdir(parents=True, exist_ok=True)
        inc = incident_counts()
        rec = {"week": args.week, "product": args.product, "budget_share": args.budget_share,
               "usage_share": args.usage_share, "yield_events": args.yield_events,
               "yield_target": args.yield_target, "yield_cap": args.yield_cap, "runs": args.runs,
               "noop_rate": args.noop_rate, "on_time_rate": args.on_time_rate,
               "customer_corrections": args.customer_corrections, "ping_precision": args.ping_precision,
               "failures": inc.get(args.product, {}), "estimated": False,
               "recorded_at": datetime.now(timezone.utc).isoformat()}
        with LOG.open("a") as f:
            f.write(json.dumps(rec) + "\n")
        total, bd = score(rec)
        print(f"{args.product}: {total} {band(total)} {bd}"); return
    if args.report:
        rows, pairing = evaluate(latest_records())
        BASE.mkdir(parents=True, exist_ok=True)
        md = render_md(rows, pairing, "Product scorecard — latest")
        REPORT_MD.write_text(md); print(md); return
    ap.print_help()

if __name__ == "__main__":
    main()
