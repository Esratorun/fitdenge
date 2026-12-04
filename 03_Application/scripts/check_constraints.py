"""Kilit dosyası denetimi – PR#2 onay notu 2; NFR-10, CO-01, STP §6.

Ortamda kurulu her dağıtımın ``constraints.txt`` içinde ``==`` ile ve AYNI sürümle
yer aldığını denetler; eksik ya da farklı sürüm varsa 1 koduyla çıkar (CI'da adımı
başarısız yapar). Böylece kilit dosyasında unutulmuş bir dolaylı bağımlılık, CI'da
o günün en yeni sürümüyle sessizce kurulamaz (04.12.2026 run 47400207393 dersi).

Kullanım (03_Application klasöründe, kurulumdan sonra):
``python scripts/check_constraints.py [constraints.txt]``
"""

import re
import sys
from collections.abc import Iterable
from importlib import metadata
from pathlib import Path

DEFAULT_FILE = Path(__file__).resolve().parents[1] / "constraints.txt"
# Kurulum aracının kendisi ve düzenlenebilir kurulan uygulama paketi kilitlenmez.
IGNORED = {"pip", "setuptools", "wheel", "fitdenge"}
PIN = re.compile(r"^([A-Za-z0-9][A-Za-z0-9._-]*)==([^;\s]+)")


def normalize(name: str) -> str:
    """PEP 503 ad normalizasyonu (Flask = flask, typing_extensions = typing-extensions)."""
    return re.sub(r"[-_.]+", "-", name).lower()


def read_pins(text: str) -> dict[str, str]:
    """``ad==sürüm[; işaretçi]`` satırlarını sözlüğe çevirir; yorum ve boş satır atlanır."""
    pins = {}
    for line in text.splitlines():
        match = PIN.match(line.strip())
        if match:
            pins[normalize(match.group(1))] = match.group(2)
    return pins


def problems(installed: Iterable[tuple[str, str]], pins: dict[str, str]) -> list[str]:
    """Kilitte olmayan veya kilitten farklı sürümde kurulu paketlerin açıklamaları."""
    messages = []
    for name, version in sorted(installed):
        key = normalize(name)
        if key in IGNORED:
            continue
        if key not in pins:
            messages.append(f"Kilitte yok: {name}=={version}")
        elif pins[key] != version:
            messages.append(f"Sürüm farklı: {name} kurulu {version}, kilit {pins[key]}")
    return messages


def installed_distributions() -> list[tuple[str, str]]:
    return [(d.metadata["Name"], d.version) for d in metadata.distributions()]


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    path = Path(args[0]) if args else DEFAULT_FILE
    if not path.is_file():
        print(f"Kilit dosyası bulunamadı: {path}")
        return 1
    pins = read_pins(path.read_text(encoding="utf-8"))
    found = problems(installed_distributions(), pins)
    for message in found:
        print(message)
    print(f"Kilitli paket: {len(pins)}; sorun: {len(found)}")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
