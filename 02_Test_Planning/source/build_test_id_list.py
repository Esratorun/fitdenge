"""Test_Design.md'deki test ID'lerinden test_id_listesi.md üretir.

Kullanım (02_Test_Planning/source klasöründen veya kökten):
    python 02_Test_Planning/source/build_test_id_list.py

Kontroller:
- Her test ID'si yalnızca bir kez tanımlanmıştır.
- Her seviyede numaralar 1'den başlar ve boşluksuzdur.
- FR-01..FR-21 (FR-20, FR-21: SRS ekleri), NFR-01..NFR-10 ve BR-01..BR-13'ün her biri en az bir testte izlenir.
Bir kontrol başarısız olursa script hata koduyla çıkar ve dosyayı yazmaz.
"""

from __future__ import annotations

import re
import sys
from collections import OrderedDict
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "Test_Design.md"
TARGET = HERE / "test_id_listesi.md"

LEVELS = OrderedDict(
    [
        ("U", "Unit"),
        ("I", "Integration"),
        ("S", "System"),
        ("N", "Fonksiyonel olmayan"),
        ("A", "UAT senaryosu"),
    ]
)
ROW = re.compile(r"^\|\s*(TC-([UISNA])-(\d+))\s*\|(.*)\|\s*$")
REQ = re.compile(r"\b((?:FR|NFR|BR)-\d{2})\b")
EXPECTED = (
    [f"FR-{i:02d}" for i in range(1, 22)]
    + [f"NFR-{i:02d}" for i in range(1, 11)]
    + [f"BR-{i:02d}" for i in range(1, 14)]
)


def parse(text: str) -> list[dict]:
    rows, section = [], ""
    for line in text.splitlines():
        if line.startswith("### ") or line.startswith("## "):
            section = line.lstrip("#").strip()
        match = ROW.match(line)
        if not match:
            continue
        cells = [c.strip() for c in match.group(4).split("|")]
        if len(cells) != 4:
            raise ValueError(f"{match.group(1)}: 5 sütun bekleniyordu: {line}")
        rows.append(
            {
                "id": match.group(1),
                "level": match.group(2),
                "num": int(match.group(3)),
                "input": cells[0],
                "expected": cells[1],
                "sign": cells[2],
                "trace": cells[3],
                "section": section,
            }
        )
    return rows


def check(rows: list[dict]) -> list[str]:
    errors, seen = [], set()
    for row in rows:
        if row["id"] in seen:
            errors.append(f"Tekrarlanan ID: {row['id']}")
        seen.add(row["id"])
    for level in LEVELS:
        nums = sorted(r["num"] for r in rows if r["level"] == level)
        if nums and nums != list(range(1, len(nums) + 1)):
            errors.append(f"TC-{level} numaralarında boşluk/sıra hatası")
    covered = {req for r in rows for req in REQ.findall(r["trace"])}
    for req in EXPECTED:
        if req not in covered:
            errors.append(f"Test edilmeyen gereksinim: {req}")
    return errors


def render(rows: list[dict]) -> str:
    out = [
        "# FitDenge – Test ID listesi",
        "",
        "Bu dosya `build_test_id_list.py` ile `Test_Design.md`'den üretilir; elle düzenlenmez.",
        "Aynı ID'ler `Test_Cases.xlsx` içinde aynen kullanılır.",
        "",
        "## Seviye bazında sayılar",
        "",
        "| Seviye | Önek | Pozitif (+) | Negatif (−) | Karma (+/−) | Toplam |",
        "|---|---|---|---|---|---|",
    ]
    for level, name in LEVELS.items():
        part = [r for r in rows if r["level"] == level]
        pos = sum(r["sign"] == "+" for r in part)
        neg = sum(r["sign"] == "−" for r in part)
        out.append(
            f"| {name} | TC-{level} | {pos} | {neg} | {len(part) - pos - neg} | {len(part)} |"
        )
    out += [f"| **Toplam** | | | | | **{len(rows)}** |", ""]

    for level, name in LEVELS.items():
        out += [
            f"## {name} (TC-{level})",
            "",
            "| Test ID | Girdi / koşul | +/− | İzlenen ID | Test_Design bölümü |",
            "|---|---|---|---|---|",
        ]
        for r in (r for r in rows if r["level"] == level):
            out.append(
                f"| {r['id']} | {r['input']} | {r['sign']} | {r['trace']} | {r['section']} |"
            )
        out.append("")

    out += [
        "## Gereksinim → test eşlemesi (FR, NFR, BR)",
        "",
        "| Gereksinim | Test sayısı | Test ID'leri |",
        "|---|---|---|",
    ]
    for req in EXPECTED:
        ids = [r["id"] for r in rows if req in REQ.findall(r["trace"])]
        out.append(f"| {req} | {len(ids)} | {', '.join(ids)} |")
    out.append("")
    return "\n".join(out)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    rows = parse(SOURCE.read_text(encoding="utf-8"))
    errors = check(rows)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    TARGET.write_text(render(rows), encoding="utf-8", newline="\n")
    counts = {lvl: sum(r["level"] == lvl for r in rows) for lvl in LEVELS}
    print(f"{TARGET.name} yazıldı: {len(rows)} test ID, seviye bazında {counts}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
