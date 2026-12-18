import json
from relref import Memory

STRATS = ["phrase", "speaker", "anchor"]

def run_history(h, strat):
    m = Memory(strat)
    for sp, d, t in h["turns"]:
        m.write(sp, d, t)
    store = m.read_store(h["gold"])
    qs = []
    for q in h["questions"]:
        st, vals = m.query(q["asker"], q["owner"], q["relation"], q["attr"])
        exp_st, exp_vals = q["expect"]
        ok = (st == exp_st) and (sorted(vals) == sorted(exp_vals))
        qs.append({"q": f'{q["owner"]}\'s {q["relation"]} {q["attr"]}', "got": [st, vals], "expect": q["expect"], "ok": ok})
    return {"store": store, "questions": qs}

def main():
    cases = json.load(open("cases/cases.json"))
    out = {}
    for h in cases:
        out[h["id"]] = {s: run_history(h, s) for s in STRATS}
    json.dump(out, open("out/results.json", "w"), indent=1, ensure_ascii=False)
    print(f'{"case":18} ' + " ".join(f"{s:>22}" for s in STRATS))
    fails = 0
    for h in cases:
        cells = []
        for s in STRATS:
            r = out[h["id"]][s]
            qok = sum(q["ok"] for q in r["questions"])
            flag = "merge" if r["store"]["merge"] else ("misfiled" if r["store"]["misfiled"] else "clean")
            cells.append(f"{flag:>10} q {qok}/{len(r['questions'])}")
            if s == "anchor":
                fails += sum(not q["ok"] for q in r["questions"]) + (1 if r["store"]["write_error"] else 0)
        print(f'{h["id"]:18} ' + " ".join(f"{c:>22}" for c in cells))
    # pair comparison relative vs explicit twin, phrase strategy: write errors
    pairs = [("C1-rel", "C1-exp"), ("E1-rel", "E1-exp")]
    for s in STRATS:
        rel = sum(out[a][s]["store"]["write_error"] for a, b in pairs)
        exp = sum(out[b][s]["store"]["write_error"] for a, b in pairs)
        print(f"pair write errors [{s}]: relative {rel}/{len(pairs)}, explicit {exp}/{len(pairs)}")
    # conflict visibility: phrase keying on C1-rel / E1-rel must report undetermined, never pick one value
    for cid, q in [("C1-rel", ("Kira", "Kira", "brother", "city")), ("E1-rel", ("CustA", "CustA", "refund", "amount"))]:
        h = next(x for x in cases if x["id"] == cid)
        m = Memory("phrase")
        for sp, d, t in h["turns"]:
            m.write(sp, d, t)
        st, vals = m.query(*q)
        good = st == "undetermined" and len(vals) == 2
        print(f"phrase conflict visible [{cid}]: {st} {vals} {'OK' if good else 'FAIL'}")
        fails += 0 if good else 1
    print("anchor strategy failures:", fails)
    return 0 if fails == 0 else 1

if __name__ == "__main__":
    import sys
    sys.exit(main())
