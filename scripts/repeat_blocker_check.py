#!/usr/bin/env python3
"""Deterministic repeat-blocker / report gate.

Fail-closed: a failed/unparseable parked list reports UNKNOWN, never clean.

Parked sources:
  - JSON: [{"id": "...", "title": "...", "retry_after": "YYYY-MM-DD"}]
  - Markdown lines containing PARKED ... Retry no earlier than DD Mon YYYY
    (also accepts YYYY-MM-DD). Title = text after PARKED (...): up to first '.'

Usage:
  repeat_blocker_check.py --parked FILE --candidate "Example Vendor portal outage" [--today YYYY-MM-DD]
  repeat_blocker_check.py --parked FILE --report FILE [--today YYYY-MM-DD]
  repeat_blocker_check.py --self-test

Exit: 0 report allowed / clean, 2 suppress (parked repeat before retry),
3 unknown (source missing/unparseable), 4 report contains suppressed repeat.
"""
import argparse, json, re, sys
from datetime import date, datetime

MONTHS={m:i+1 for i,m in enumerate(['jan','feb','mar','apr','may','jun','jul','aug','sep','oct','nov','dec'])}

def parse_date(s):
    s=s.strip().lower()
    m=re.match(r'(\d{4})-(\d{2})-(\d{2})',s)
    if m: return date(int(m.group(1)),int(m.group(2)),int(m.group(3)))
    m=re.match(r'(\d{1,2})\s+([a-z]{3,9})\s+(\d{4})',s)
    if m and m.group(2)[:3] in MONTHS:
        return date(int(m.group(3)),MONTHS[m.group(2)[:3]],int(m.group(1)))
    raise ValueError(f'unparseable date: {s}')

def load_parked(path):
    text=open(path).read()
    if path.endswith('.json'):
        data=json.loads(text)
        return [{'id':str(d.get('id','')), 'title':str(d.get('title','')),
                 'retry_after':parse_date(str(d['retry_after']))} for d in data]
    out=[]
    for line in text.splitlines():
        if 'PARKED' not in line.upper(): continue
        m=re.search(r'[Rr]etry no earlier than\s+([0-9]{1,2}\s+[A-Za-z]{3,9}\s+[0-9]{4}|[0-9]{4}-[0-9]{2}-[0-9]{2})',line)
        if not m: continue
        title=re.sub(r'^.*?PARKED[^:]*:\s*','',line,flags=re.I).split('.')[0].strip(' -')
        ids=re.findall(r'\b\d{6,}\b',line)
        out.append({'id':ids[0] if ids else '','title':title,'retry_after':parse_date(m.group(1))})
    return out

def norm(s): return set(re.findall(r'[a-z0-9]+',s.lower()))-{'the','a','an','parked','retry','blocker','outage','still','down','persists'}

def match(candidate, parked):
    ct=norm(candidate)
    for p in parked:
        if p['id'] and p['id'] in candidate: return p
        pt=norm(p['title'])
        ordered=[w for w in re.findall(r'[a-z0-9]+',p['title'].lower()) if w in pt]
        # distinctive head token (usually the service name) or 2-token overlap
        if ordered and len(ordered[0])>=4 and ordered[0] in ct: return p
        if pt and ct and len(ct & pt) >= min(2,len(pt)): return p
    return None

def classify(candidate, parked, today):
    p=match(candidate,parked)
    if p is None: return ('REPORT','new blocker, not parked')
    if today < p['retry_after']:
        return ('SUPPRESS',f"parked repeat: {p['title']} retry {p['retry_after'].isoformat()}")
    return ('REPORT',f"retry date reached: {p['title']} retry {p['retry_after'].isoformat()}")

def self_test():
    parked=[{'id':'123456','title':'Example Vendor portal outage 123456','retry_after':date(2030,1,31)}]
    cases=[
      ('Example Vendor portal outage persists',date(2030,1,28),'SUPPRESS'),
      ('123456 still down',date(2030,1,30),'SUPPRESS'),
      ('New blocker: Other Service site 500',date(2030,1,28),'REPORT'),
      ('Example Vendor portal outage persists',date(2030,1,31),'REPORT'),
      ('Example Vendor portal outage persists',date(2030,2,2),'REPORT'),
    ]
    for cand,today,want in cases:
        got,why=classify(cand,parked,today)
        assert got==want,(cand,today,got,want,why)
        print(f'ok {today} {got}: {cand}')
    # markdown parse known case
    import tempfile,os
    with tempfile.NamedTemporaryFile('w',suffix='.md',delete=False) as f:
        f.write('- PARKED (do not check until retry date): Example Vendor portal outage 123456. Retry no earlier than 31 Jan 2030.\n'); path=f.name
    try:
        p=load_parked(path); assert p and p[0]['retry_after']==date(2030,1,31) and p[0]['id']=='123456',p
        print('ok markdown parked parse')
    finally: os.unlink(path)
    print('self-test PASS (6 cases)')

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--parked'); ap.add_argument('--candidate')
    ap.add_argument('--report'); ap.add_argument('--today'); ap.add_argument('--self-test',action='store_true')
    a=ap.parse_args()
    if a.self_test: self_test(); return 0
    today=parse_date(a.today) if a.today else date.today()
    try:
        parked=load_parked(a.parked)
        if not parked: raise ValueError('no parked entries parsed')
    except Exception as e:
        print(f'UNKNOWN: parked source unreadable/unparseable ({e}); fail-closed, do not claim clean'); return 3
    if a.candidate:
        verdict,why=classify(a.candidate,parked,today); print(f'{verdict}: {why}')
        return 2 if verdict=='SUPPRESS' else 0
    if a.report:
        bad=[]
        for line in open(a.report):
            if not line.strip(): continue
            v,why=classify(line,parked,today)
            if v=='SUPPRESS': bad.append((line.strip()[:160],why))
        if bad:
            for l,w in bad: print(f'REPORT-GATE FAIL: {w} :: {l}')
            return 4
        print('REPORT-GATE PASS: no parked repeat before retry date'); return 0
    ap.error('--candidate or --report required')

if __name__=='__main__': sys.exit(main())
