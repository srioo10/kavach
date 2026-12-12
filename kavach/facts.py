from dataclasses import dataclass
from enum import IntEnum


class Severity(IntEnum):
    INFO = 0
    CAUTION = 1
    DANGER = 2

    def __str__(self):
        return self.name.lower()


@dataclass(frozen=True)
class Fact:
    id: str
    severity: Severity
    evidence: dict
    text: str


@dataclass(frozen=True)
class Verdict:
    level: Severity
    facts: list


def verdict(facts):
    return Verdict(max((f.severity for f in facts), default=Severity.INFO), list(facts))


def run_rules(rules, ctx):
    """rules: rows of (id, severity, predicate, template). A predicate returns an evidence dict or None."""
    facts = []
    for rule_id, severity, predicate, template in rules:
        evidence = predicate(ctx)
        if evidence is not None:
            facts.append(Fact(rule_id, severity, evidence, template.format(**evidence)))
    return facts
