"""Komut satırı: yupaket [yol] [--json]. Yüksek bulgu varsa çıkış kodu 1 (CI için)."""
from __future__ import annotations

import argparse
import json
import sys

from .manifests import discover
from .scan import scan

_SEV = {"high": "YUKSEK", "medium": "ORTA", "low": "DUSUK"}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="yupaket",
                                 description="npm/PyPI bağımlılık zararlı paket tarayıcı")
    ap.add_argument("path", nargs="?", default=".", help="Proje klasörü veya manifest dosyası")
    ap.add_argument("--json", action="store_true", help="Bulguları JSON ver")
    args = ap.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    manifests = discover(args.path)
    report = scan(manifests)

    if args.json:
        print(json.dumps(report.to_dict(), ensure_ascii=False, indent=2))
    else:
        srcs = ", ".join(m.path for m in manifests) or "(manifest bulunamadi)"
        print(f"Taranan: {srcs}")
        print("=" * 56)
        if not report.findings:
            print("Temiz: supheli bagimlilik yok.")
        for f in sorted(report.findings, key=lambda x: x.severity):
            print(f"[{_SEV.get(f.severity, f.severity):6}] {f.ecosystem}: {f.package}")
            print(f"         {f.title} — {f.detail}")
    return 1 if report.has_high else 0


if __name__ == "__main__":
    raise SystemExit(main())
