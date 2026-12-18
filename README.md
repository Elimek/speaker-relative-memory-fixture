# speaker-relative-memory-fixture

A fixture for false merges of speaker-relative references, shaped after arXiv 2612.25673, "My Mom Is Not Your Mom: Measuring False Merges of Context-Dependent Reference in Agent Memory". Standard library only. It is a simplified rule-based implementation, not the authors' code and not a reproduction.

"My order" or "my refund" means different things depending on who said it. The fixture compares three storage keys: the phrase alone, the speaker, and an anchor (person, relation, era). `draft_gate.py` checks a synthetic customer-support draft against that customer's own records before the draft states a refund amount or order status. Not found, undetermined, or mismatched means 需人工核对 (needs human check).

All data is synthetic: customers CustA / CustB / CustC, orders A-1042 (40 USD) and B-2077 (25 USD).

## Run

```bash
bash self_check.sh
```

Exit code 0 means the 10 synthetic histories, 8 draft cases, the property check, and the mutation test all passed. `NOTES.md` is the study note (Chinese).

The same check is wired into the synthetic draft flow in `synthetic-cs-draft-memory-checks`.

## License

MIT. Copyright (c) 2026 Elimek. See `LICENSE`.
