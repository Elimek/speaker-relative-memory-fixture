"""Order independence: shuffle turn order within a history is not always valid (partner eras depend on order),
so check that reversing speaker order across speakers and re-running gives the same anchor answers, and that
undetermined answers never collapse to one value."""
import json, random
from relref import Memory
cases = {h["id"]: h for h in json.load(open("cases/cases.json"))}
bad = 0
base = cases["C1-rel"]; swap = cases["C1-rel-swapped"]
for s in ["phrase", "speaker", "anchor"]:
    outs = []
    for h in (base, swap):
        m = Memory(s)
        for sp, d, t in h["turns"]:
            m.write(sp, d, t)
        outs.append([m.query(q["asker"], q["owner"], q["relation"], q["attr"]) for q in h["questions"]])
    same = [ (a[0], sorted(a[1])) for a in outs[0] ] == [ (b[0], sorted(b[1])) for b in outs[1] ]
    print(f"speaker-order swap [{s}]: same answers = {same}; base = {outs[0]}")
    if not same: bad += 1
# undetermined must list more than one value
m = Memory("phrase")
for sp, d, t in base["turns"]:
    m.write(sp, d, t)
st, vals = m.query("Kira", "Kira", "brother", "city")
print("phrase C1-rel Kira's brother city:", st, vals)
if st == "undetermined" and len(vals) < 2: bad += 1
print("prop_check", "PASS" if bad == 0 else "FAIL")
raise SystemExit(0 if bad == 0 else 1)
