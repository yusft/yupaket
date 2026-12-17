"""Bağımlılıklarda yazım taklidi ve tehlikeli kurulum betiği kontrolleri."""
from __future__ import annotations

import re

from .distance import levenshtein
from .manifests import Manifest
from .model import Report
from .popular import POPULAR_NPM, POPULAR_PYPI

_POPULAR = {"npm": POPULAR_NPM, "pypi": POPULAR_PYPI}

# Kurulumda kod indirip çalıştırmanın klasik izleri.
_BAD_SCRIPT = re.compile(
    r"curl\s|wget\s|https?://|node\s+(-e|--eval)|\beval\(|base64|child_process|"
    r"powershell|bash\s+-c|/dev/null|chmod\s+\+x|\|\s*(sh|bash)", re.I)
# npm'de kurulumda otomatik çalışan yaşam döngüsü betikleri.
_LIFECYCLE = {"preinstall", "install", "postinstall", "prepare", "prepublish"}


def _closest(name: str, popular: set[str]) -> tuple[str, int] | None:
    """İsme en yakın popüler paketi (ad, mesafe) verir; yoksa None. Tam eşitlik atlanır."""
    best, best_d = None, 99
    for pop in popular:
        d = levenshtein(name, pop)
        if 0 < d < best_d:
            best, best_d = pop, d
    return (best, best_d) if best else None


def _is_typosquat(name: str, popular: set[str]) -> str | None:
    if name in popular or len(name) < 4:
        return None
    hit = _closest(name, popular)
    if not hit:
        return None
    pop, d = hit
    if d == 1:
        return pop
    # Harf yer değiştirmesi (loadsh<->lodash) mesafe 2 çıkar; aynı uzunluk + önek ister.
    if d == 2 and len(name) == len(pop) and name[:2] == pop[:2]:
        return pop
    return None


def scan(manifests: list[Manifest]) -> Report:
    report = Report()
    for man in manifests:
        popular = _POPULAR[man.ecosystem]
        for dep in man.deps:
            name = dep.lower()
            if man.ecosystem == "npm" and (dep != name or " " in dep):
                report.add("medium", "npm", dep, "Geçersiz/şüpheli paket adı",
                           "npm adları küçük harf ve boşluksuz olmalı.")
            if (pop := _is_typosquat(name, popular)):
                report.add("high", man.ecosystem, dep,
                           "Yazım taklidi (typosquat) olabilir",
                           f"'{dep}' popüler '{pop}' paketine çok benziyor.")

        for key, cmd in man.scripts.items():
            if key in _LIFECYCLE and _BAD_SCRIPT.search(cmd):
                report.add("high", "npm", man.path,
                           f"Tehlikeli kurulum betiği: {key}", cmd.strip())
    return report
