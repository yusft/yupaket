"""Bulgu ve rapor modeli."""
from __future__ import annotations

from dataclasses import dataclass, field, asdict


@dataclass
class Finding:
    severity: str          # high | medium | low
    ecosystem: str         # npm | pypi
    package: str
    title: str
    detail: str = ""


@dataclass
class Report:
    findings: list[Finding] = field(default_factory=list)

    def add(self, *args, **kw) -> None:
        self.findings.append(Finding(*args, **kw))

    @property
    def has_high(self) -> bool:
        return any(f.severity == "high" for f in self.findings)

    def to_dict(self) -> dict:
        return {"findings": [asdict(f) for f in self.findings],
                "high": self.has_high}
