"""Mutation test: break one piece of the anchor strategy at a time and check that run_cases / draft_gate notice."""
import json, subprocess, sys, shutil, os

SRC = open("relref.py").read()
MUTS = {
  "anchor_ignores_sibling_frame": ('            if rel in SHARED_RELS:\n                for pair in self.siblings:\n                    if owner in pair:\n                        anchor = "family:" + "+".join(sorted(pair))\n            era', '            era'),
  "anchor_ignores_partner_era": ('era = self.era.get(owner, 0) if rel == "partner" else 0', 'era = 0'),
  "anchor_keys_relative_by_phrase": ('        owner = speaker if f["relative"] else f["owner_name"]', '        owner = speaker if f["relative"] else f["owner_name"]\n        if f["relative"]:\n            owner = "anyone"'),
  "query_returns_first_value_when_many": ('        return "undetermined", sorted(vals)', '        return "determined", vals[:1]'),
}
results = {}
rc_all = 0
for name, (a, b) in MUTS.items():
    n = SRC.count(a)
    if n == 0:
        print("mutation pattern not found:", name); rc_all = 1; continue
    os.makedirs("mut", exist_ok=True)
    for f in ["make_cases.py", "run_cases.py", "draft_gate.py"]:
        shutil.copy(f, "mut/" + f)
    shutil.copytree("cases", "mut/cases", dirs_exist_ok=True)
    os.makedirs("mut/out", exist_ok=True)
    open("mut/relref.py", "w").write(SRC.replace(a, b))
    e1 = subprocess.run([sys.executable, "run_cases.py"], cwd="mut", capture_output=True, text=True)
    e2 = subprocess.run([sys.executable, "draft_gate.py"], cwd="mut", capture_output=True, text=True)
    caught = e1.returncode != 0 or e2.returncode != 0
    fails = [l.split()[0] for l in e1.stdout.splitlines() if l.strip() and not l.startswith(("case", "pair", "anchor strategy")) and "anchor" in l and ("q 0/" in l or "q 1/2" in l or "q 2/3" in l or "q 1/3" in l or "merge" in l or "misfiled" in l)]
    dfail = [l.split()[0] for l in e2.stdout.splitlines() if "FAIL" in l]
    results[name] = {"replacements": n, "run_cases_exit": e1.returncode, "draft_gate_exit": e2.returncode, "caught": caught, "case_lines": fails, "draft_fails": dfail}
    print(f"{name}: replacements={n} run_cases exit {e1.returncode}, draft_gate exit {e2.returncode}, caught={caught}; cases={fails}; drafts={dfail}")
    if not caught:
        rc_all = 1
shutil.rmtree("mut", ignore_errors=True)
json.dump(results, open("out/mutation-results.json", "w"), indent=1, ensure_ascii=False)
print("mutation test", "PASS" if rc_all == 0 else "FAIL")
sys.exit(rc_all)
