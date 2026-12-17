"""package.json ve requirements.txt dosyalarını okuyup bağımlılık ve
npm yaşam döngüsü betiklerini çıkarır."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

# requirements satırından paket adını ayıklar: "Django>=4.0 ; extra" -> django
_REQ = re.compile(r"^\s*([A-Za-z0-9._-]+)")


@dataclass
class Manifest:
    ecosystem: str
    path: str
    deps: list[str] = field(default_factory=list)
    scripts: dict[str, str] = field(default_factory=dict)   # yalnızca npm


def _pypi_normalize(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def read_package_json(path: str | Path) -> Manifest:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    deps: list[str] = []
    for key in ("dependencies", "devDependencies", "optionalDependencies"):
        deps += list(data.get(key, {}).keys())
    scripts = {k: v for k, v in data.get("scripts", {}).items()}
    return Manifest("npm", str(path), deps, scripts)


def read_requirements(path: str | Path) -> Manifest:
    deps = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith(("#", "-")):
            continue
        if (m := _REQ.match(line)):
            deps.append(_pypi_normalize(m.group(1)))
    return Manifest("pypi", str(path), deps)


def discover(root: str | Path) -> list[Manifest]:
    """Bir dosya ya da klasör verilir; bulunan manifestleri döndürür."""
    p = Path(root)
    if p.is_file():
        if p.name == "package.json":
            return [read_package_json(p)]
        return [read_requirements(p)]
    out: list[Manifest] = []
    pj = p / "package.json"
    if pj.exists():
        out.append(read_package_json(pj))
    for name in ("requirements.txt", "requirements-dev.txt"):
        if (p / name).exists():
            out.append(read_requirements(p / name))
    return out
