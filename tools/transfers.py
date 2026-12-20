#!/usr/bin/env python3
"""Helper for the real-transfers feed (data/transfers.json) of Ultra Manager.

Each entry of "list":
  v     version tag of the batch that added it, "YYYY-MM-DD" (or "YYYY-MM-DD-b"): the game applies entries with v > the save's
  d     date the move was officially announced, "YYYY-MM-DD"
  n     player's full name as in data/era2026.json (column "name"); s = short name (optional)
  nat   3-letter nationality code as in era2026 (BRA, ARG, ENG...)
  age   current age
  from  team key (era2026 tcols "key") of the old club, or "" if unknown / free agent
  to    team key of the new club; "" = left for a league the game does not have; with "ret": 1 = retired
  loan  1 for a loan (ly = loan length in seasons, default 1), 0 for a permanent move
  fee   fee in euros (number, 0 if free or undisclosed)
  src   URL of the official announcement or of a reliable report
  p     only for players NOT in era2026: {"pos","alt","ovr","pot","foot","h","a":[pac,sho,pas,dri,def,phy],"num"}

Usage:
  python3 tools/transfers.py team <words>     find team keys by name
  python3 tools/transfers.py player <words>   find players in era2026 (id, name, nat, age, club key, ovr)
  python3 tools/transfers.py check            validate data/transfers.json against era2026 (keys, players, fields)
  python3 tools/transfers.py add <batch.json> append a JSON list of entries (v filled in), dedupe, bump "ver"
"""
import json, sys, unicodedata, datetime, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ERA = os.path.join(ROOT, 'data', 'era2026.json')
FEED = os.path.join(ROOT, 'data', 'transfers.json')

def norm(s):
    s = unicodedata.normalize('NFD', str(s or ''))
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn').lower()
    return ' '.join(''.join(c if c.isalnum() else ' ' for c in s).split())

def load():
    d = json.load(open(ERA, encoding='utf-8'))
    T, P = d['tcols'], d['pcols']
    teams = [dict(zip(T, r)) for r in d['teams']]
    players = [dict(zip(P, r)) for r in d['players']]
    byid = {t['id']: t for t in teams}
    return teams, players, byid

def feed():
    return json.load(open(FEED, encoding='utf-8'))

def cmd_team(words):
    teams, _, _ = load(); q = norm(' '.join(words))
    for t in teams:
        if q in norm(t['name']) or q in norm(t['key']) or q == norm(t['short']):
            print(f"{t['key']:<22} {t['name']:<32} {t['country']}")

def cmd_player(words):
    _, players, byid = load(); q = norm(' '.join(words))
    for p in players:
        if q in norm(p['name']) or q == norm(p['short']):
            t = byid.get(p['team']); print(f"{p['id']:>6} {p['name']:<30} {p['nat']} {p['age']:>2}  {t['key'] if t else '-':<20} ovr {p['ovr']}")

def cmd_check():
    teams, players, byid = load(); keys = {t['key'] for t in teams}
    idx = {}
    for p in players: idx.setdefault((norm(p['name']), p['nat']), []).append(p)
    f = feed(); bad = 0
    for i, e in enumerate(f['list']):
        tag = f"#{i} {e.get('n')}"
        for k in ('v', 'd', 'n', 'nat', 'to'):
            if k not in e: print(tag, 'missing', k); bad += 1
        for k in ('from', 'to'):
            if e.get(k) and e[k] not in keys: print(tag, f'unknown team key {k}={e[k]}'); bad += 1
        found = idx.get((norm(e.get('n')), e.get('nat')))
        if not found and not e.get('p') and e.get('to'):
            print(tag, 'player not in era2026 and no "p" block (the game cannot create him)'); bad += 1
    print(f"{len(f['list'])} entries, {bad} problems")
    return bad

def cmd_add(path):
    f = feed(); new = json.load(open(path, encoding='utf-8'))
    today = datetime.date.today().isoformat()
    v = today
    used = {e['v'] for e in f['list']}
    k = 0
    while v in used and v <= (f.get('ver') or ''): k += 1; v = today + '-' + 'bcdefghij'[k - 1]
    if f.get('ver') and v <= f['ver']: v = f['ver'] + 'x'
    seen = {(norm(e['n']), e.get('nat'), e.get('to'), bool(e.get('loan'))) for e in f['list']}
    added = 0
    for e in new:
        key = (norm(e['n']), e.get('nat'), e.get('to'), bool(e.get('loan')))
        if key in seen: continue
        e['v'] = v; f['list'].append(e); seen.add(key); added += 1
    if added: f['ver'] = v
    f['updated'] = today
    json.dump(f, open(FEED, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'added {added} entries as batch {v}; feed ver = {f["ver"]}')

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(0)
    {'team': lambda: cmd_team(a[1:]), 'player': lambda: cmd_player(a[1:]), 'check': lambda: sys.exit(1 if cmd_check() else 0), 'add': lambda: cmd_add(a[1])}[a[0]]()
