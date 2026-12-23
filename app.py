"""
Escalation CRM - a small, honest prototype.

I built this from how Tier 2 fintech escalations actually feel on the floor:
Reg E timelines, KYC/AML flags, angry repeat contacts, and an SLA clock
that does not care how busy the queue is.

The "AI-assisted" triage here is deliberately transparent: a weighted
scoring model over case signals (keywords, amount, repeat contact, age).
No black box, no customer data, nothing leaves the machine. It is a
starting point I can later swap for a trained classifier once I have
labelled, consented data to train on.
"""
from dataclasses import dataclass, field
from datetime import datetime, timedelta


SIGNALS = {
    "fraud": 30, "unauthorized": 30, "chargeback": 25, "reg e": 25,
    "kyc": 18, "aml": 22, "bsa": 22, "account frozen": 24,
    "lawyer": 20, "regulator": 28, "cfpb": 28, "repeat": 14,
    "urgent": 10, "refund": 8, "login": 6,
}

SLA_HOURS = {"P1": 4, "P2": 24, "P3": 72, "P4": 168}


@dataclass
class Case:
    customer: str
    summary: str
    amount: float = 0.0
    repeat_contacts: int = 0
    opened_at: datetime = field(default_factory=datetime.now)
    status: str = "open"
    owner: str = "unassigned"

    def triage(self):
        """Return (score, priority, reasons) - explainable by design."""
        text = self.summary.lower()
        score, reasons = 0, []
        for word, weight in SIGNALS.items():
            if word in text:
                score += weight
                reasons.append(f"'{word}' +{weight}")
        if self.amount >= 1000:
            score += 15; reasons.append("amount >= 1000 +15")
        elif self.amount >= 100:
            score += 7; reasons.append("amount >= 100 +7")
        if self.repeat_contacts >= 3:
            score += 14; reasons.append("3+ repeat contacts +14")
        elif self.repeat_contacts == 2:
            score += 7; reasons.append("2 repeat contacts +7")
        priority = "P1" if score >= 55 else "P2" if score >= 35 else "P3" if score >= 15 else "P4"
        return score, priority, reasons

    @property
    def sla_deadline(self):
        _, priority, _ = self.triage()
        return self.opened_at + timedelta(hours=SLA_HOURS[priority])

    def sla_state(self, now=None):
        now = now or datetime.now()
        left = self.sla_deadline - now
        if left.total_seconds() < 0:
            return "BREACHED"
        return "at risk" if left < timedelta(hours=2) else "on track"


class Queue:
    def __init__(self):
        self.cases = []

    def add(self, case):
        self.cases.append(case)
        return case

    def ordered(self):
        """Highest triage score first; oldest first inside a priority."""
        return sorted(self.cases, key=lambda c: (-c.triage()[0], c.opened_at))

    def report(self):
        lines = []
        for case in self.ordered():
            score, priority, reasons = case.triage()
            lines.append(
                f"[{priority}] score={score:<3} {case.customer}: {case.summary} "
                f"| SLA {case.sla_state()} by {case.sla_deadline:%d %b %H:%M} "
                f"| why: {', '.join(reasons) or 'no strong signals'}"
            )
        return "\n".join(lines)


if __name__ == "__main__":
    q = Queue()
    q.add(Case("A. Customer", "Unauthorized chargeback, Reg E claim, repeat caller", 1450, 3))
    q.add(Case("B. Customer", "KYC document rejected twice", 0, 2))
    q.add(Case("C. Customer", "Login help and refund question", 40, 0))
    print(q.report())
