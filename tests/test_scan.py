from pathlib import Path

from yupaket import discover, scan
from yupaket.distance import levenshtein

SAMPLES = Path(__file__).resolve().parent.parent / "samples"


def _report(name):
    return scan(discover(SAMPLES / name))


def test_levenshtein():
    assert levenshtein("express", "expresss") == 1
    assert levenshtein("django", "djanga") == 1
    assert levenshtein("lodash", "loadsh") == 2


def test_temiz_proje():
    assert _report("temiz").findings == []


def test_zararli_proje_typosquat():
    pkgs = {(f.ecosystem, f.package) for f in _report("zararli").findings}
    assert ("npm", "expresss") in pkgs
    assert ("npm", "loadsh") in pkgs
    assert ("pypi", "djanga") in pkgs
    assert ("pypi", "python3-dateutil") in pkgs


def test_zararli_kurulum_betigi():
    report = _report("zararli")
    assert any("kurulum betiği" in f.title.lower() for f in report.findings)
    assert report.has_high
