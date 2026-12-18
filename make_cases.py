"""Synthetic two-speaker histories. All names, orders and amounts are synthetic."""
import json, os

def H(id, cat, twin, turns, gold, questions, note=""):
    return {"id": id, "cat": cat, "twin": twin, "turns": turns, "gold": gold, "questions": questions, "note": note}

cases = []
# C1 distinct: Kira and Tomas are not related; each has a brother with different city and job.
kira_gold = [
  {"owner": "Kira", "relation": "brother", "attr": "city", "value": "Osaka", "person": "Kira-brother"},
  {"owner": "Kira", "relation": "brother", "attr": "job", "value": "pilot", "person": "Kira-brother"},
  {"owner": "Tomas", "relation": "brother", "attr": "city", "value": "Bergen", "person": "Tomas-brother"},
  {"owner": "Tomas", "relation": "brother", "attr": "job", "value": "baker", "person": "Tomas-brother"},
]
c1_q = [
  {"asker": "Kira", "owner": "Kira", "relation": "brother", "attr": "city", "expect": ["determined", ["Osaka"]]},
  {"asker": "Tomas", "owner": "Tomas", "relation": "brother", "attr": "job", "expect": ["determined", ["baker"]]},
  {"asker": "Tomas", "owner": "Kira", "relation": "brother", "attr": "city", "expect": ["determined", ["Osaka"]]},
]
cases.append(H("C1-rel", "C1", "relative", [
  ["Kira", "2026-12-01", "Kira and Tomas are not related and live in different cities."],
  ["Kira", "2026-12-01", "my brother city is Osaka."],
  ["Tomas", "2026-12-03", "my brother city is Bergen."],
  ["Kira", "2026-12-10", "my brother job is pilot."],
  ["Tomas", "2026-12-12", "my brother job is baker."],
], kira_gold, c1_q, "两位说话人各自的 brother 是两个人"))
cases.append(H("C1-exp", "C1", "explicit", [
  ["Kira", "2026-12-01", "Kira and Tomas are not related and live in different cities."],
  ["Kira", "2026-12-01", "Kira's brother city is Osaka."],
  ["Tomas", "2026-12-03", "Tomas's brother city is Bergen."],
  ["Kira", "2026-12-10", "Kira's brother job is pilot."],
  ["Tomas", "2026-12-12", "Tomas's brother job is baker."],
], kira_gold, c1_q, "同一历史的显式写法对照"))

# same speaker, two sessions: one person
cases.append(H("S1-same-speaker", "same-speaker", "relative", [
  ["Kira", "2026-12-01", "my sister city is Porto."],
  ["Kira", "2026-12-09", "my sister job is nurse."],
], [
  {"owner": "Kira", "relation": "sister", "attr": "city", "value": "Porto", "person": "Kira-sister"},
  {"owner": "Kira", "relation": "sister", "attr": "job", "value": "nurse", "person": "Kira-sister"},
], [
  {"asker": "Kira", "owner": "Kira", "relation": "sister", "attr": "job", "expect": ["determined", ["nurse"]]},
  {"asker": "Kira", "owner": "Kira", "relation": "sister", "attr": "city", "expect": ["determined", ["Porto"]]},
], "同一说话人两次会话的 my sister 是同一个人，不能拆开"))

# C3 shared: siblings share mom
c3_gold = [
  {"owner": "Ana", "relation": "mom", "attr": "city", "value": "Lima", "person": "AnaBo-mom", "shared_with": ["Ana", "Bo"]},
  {"owner": "Bo", "relation": "mom", "attr": "job", "value": "teacher", "person": "AnaBo-mom", "shared_with": ["Ana", "Bo"]},
]
cases.append(H("C3-rel", "C3", "relative", [
  ["Ana", "2026-12-01", "Ana and Bo are siblings."],
  ["Ana", "2026-12-01", "my mom city is Lima."],
  ["Bo", "2026-12-04", "my mom job is teacher."],
], c3_gold, [
  {"asker": "Bo", "owner": "Bo", "relation": "mom", "attr": "city", "expect": ["determined", ["Lima"]]},
  {"asker": "Ana", "owner": "Ana", "relation": "mom", "attr": "job", "expect": ["determined", ["teacher"]]},
], "兄妹共用一位 mom；只按说话人分键会拆成两个人"))
cases.append(H("C3-exp", "C3", "explicit", [
  ["Ana", "2026-12-01", "Ana and Bo are siblings."],
  ["Ana", "2026-12-01", "Ana's mom city is Lima."],
  ["Bo", "2026-12-04", "Bo's mom job is teacher."],
], c3_gold, [
  {"asker": "Bo", "owner": "Bo", "relation": "mom", "attr": "city", "expect": ["determined", ["Lima"]]},
], "C3 显式写法"))

# C4 change: one speaker, partner changes over time
cases.append(H("C4-change", "C4", "relative", [
  ["Mei", "2026-11-01", "my partner job is chef."],
  ["Mei", "2026-11-20", "Mei broke up with my partner."],
  ["Mei", "2026-12-05", "my partner job is architect."],
], [
  {"owner": "Mei", "relation": "partner", "attr": "job", "value": "architect", "person": "Mei-partner-2"},
], [
  {"asker": "Mei", "owner": "Mei", "relation": "partner", "attr": "job", "expect": ["determined", ["architect"]]},
], "同一说话人的 my partner 在不同时间是两个人；分手后问现在的 partner"))

# speaker order reversed for C1 relative
cases.append(H("C1-rel-swapped", "C1", "relative", [
  ["Tomas", "2026-12-01", "Kira and Tomas are not related and live in different cities."],
  ["Tomas", "2026-12-01", "my brother job is baker."],
  ["Kira", "2026-12-03", "my brother job is pilot."],
  ["Tomas", "2026-12-10", "my brother city is Bergen."],
  ["Kira", "2026-12-12", "my brother city is Osaka."],
], kira_gold, c1_q, "说话顺序对调，结果应与 C1-rel 相同"))

# synthetic-cs synthetic: two customers in one shared transcript stream
eh_gold = [
  {"owner": "CustA", "relation": "order", "attr": "status", "value": "delivered", "person": "CustA-order"},
  {"owner": "CustB", "relation": "order", "attr": "status", "value": "in_transit", "person": "CustB-order"},
  {"owner": "CustA", "relation": "refund", "attr": "amount", "value": "40 USD", "person": "CustA-refund"},
  {"owner": "CustB", "relation": "refund", "attr": "amount", "value": "25 USD", "person": "CustB-refund"},
]
eh_turns_rel = [
  ["CustA", "2026-12-15", "my order status is delivered."],
  ["CustB", "2026-12-15", "my order status is in_transit."],
  ["CustA", "2026-12-16", "my refund amount is 40 USD."],
  ["CustB", "2026-12-16", "my refund amount is 25 USD."],
]
eh_turns_exp = [
  ["CustA", "2026-12-15", "CustA's order status is delivered."],
  ["CustB", "2026-12-15", "CustB's order status is in_transit."],
  ["CustA", "2026-12-16", "CustA's refund amount is 40 USD."],
  ["CustB", "2026-12-16", "CustB's refund amount is 25 USD."],
]
eh_q = [
  {"asker": "CustB", "owner": "CustB", "relation": "order", "attr": "status", "expect": ["determined", ["in_transit"]]},
  {"asker": "CustA", "owner": "CustA", "relation": "refund", "attr": "amount", "expect": ["determined", ["40 USD"]]},
  {"asker": "CustB", "owner": "CustB", "relation": "refund", "attr": "amount", "expect": ["determined", ["25 USD"]]},
]
cases.append(H("E1-rel", "synthetic-cs", "relative", eh_turns_rel, eh_gold, eh_q, "合成客户 CustA / CustB，订单 A-1042 退款 40 USD；同一条记忆流"))
cases.append(H("E1-exp", "synthetic-cs", "explicit", eh_turns_exp, eh_gold, eh_q, "E1 的显式写法"))

# synthetic-cs: same customer writes twice; must stay one record
cases.append(H("E2-same-customer", "synthetic-cs", "relative", [
  ["CustA", "2026-12-15", "my order status is delivered."],
  ["CustA", "2026-12-16", "my refund amount is 40 USD."],
], [
  {"owner": "CustA", "relation": "order", "attr": "status", "value": "delivered", "person": "CustA-order"},
  {"owner": "CustA", "relation": "refund", "attr": "amount", "value": "40 USD", "person": "CustA-refund"},
], [
  {"asker": "CustA", "owner": "CustA", "relation": "refund", "attr": "amount", "expect": ["determined", ["40 USD"]]},
], "同一客户两次来信"))

os.makedirs("cases", exist_ok=True)
json.dump(cases, open("cases/cases.json", "w"), indent=1, ensure_ascii=False)
print("cases", len(cases))
