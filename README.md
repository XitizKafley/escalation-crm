# Escalation CRM

A working prototype I am building from my day job: Tier 2 fintech escalations.

When a queue mixes Reg E chargebacks, KYC rejections, AML flags and a customer on their third call, "first in, first out" is the wrong order. This project scores each case, explains *why* it scored that way, puts an SLA clock on it, and sorts the queue so the riskiest work surfaces first.

## What works today

- **Explainable triage scoring** — weighted signals for fraud/unauthorized/chargeback language, KYC/AML/BSA flags, regulator mentions, amount, and repeat contacts. Every score prints its reasons; there is no black box.
- **Priority bands** P1–P4 derived from the score, each with its own SLA window (4h / 24h / 72h / 7d).
- **SLA state** per case: on track, at risk (<2h left), or breached.
- **Queue ordering** by score, oldest first inside a band.

The triage is AI-*assisted* in the honest sense: a transparent scoring model I can tune from real outcomes. Swapping in a trained classifier is on the roadmap, and only with labelled data I am allowed to use. No customer data lives in this repo — the demo cases are invented.

## Run it

```bash
python3 app.py
```

Sample output:

```
[P1] score=113 A. Customer: Unauthorized chargeback, Reg E claim, repeat caller | SLA on track ... | why: 'unauthorized' +30, 'chargeback' +25, 'reg e' +25, 'repeat' +14, amount >= 1000 +15, 3+ repeat contacts +14
```

## Architecture

```
Case (dataclass) ──► triage() ──► (score, priority, reasons)
       │                                    │
       └──► sla_deadline / sla_state        ▼
Queue ──► ordered() ──► report()   (what a supervisor sees first)
```

Single file on purpose for now (`app.py`, stdlib only). I would rather get the scoring and SLA logic right before splitting it into services.

## Roadmap

- [ ] Persist cases (SQLite) + a small CLI to add/assign/close
- [ ] Root-cause tags and weekly RCA summary (the part supervisors actually ask for)
- [ ] FCR and SLA-breach reporting by priority band
- [ ] Web UI (probably FastAPI + a plain HTML queue board)
- [ ] Optional LLM summary of a case thread, with the score kept rule-based and auditable
- [ ] Tests around scoring edge cases

## Why I am building this

I supervise escalations for OnePay via iEnergizer and previously built automation for immersive rooms at Mystery Rooms India. This is where those two worlds meet: operations judgement, turned into software.

— Kshitij Sharma, Gangtok · [LinkedIn](https://www.linkedin.com/in/kshitij-s-7025041a6) · [GitHub](https://github.com/XitizKafley) · [HackerOne](https://hackerone.com/mechmacho) · [Instagram](https://instagram.com/mech_macho)
