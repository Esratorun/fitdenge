"""NFR-03 ön denemesi – TC-N-04 (STP §8 "NFR-03 ön deneme": 10 fotoğraf).

Etiketli 10 fotoğrafın her biri GERÇEK ``GeminiFoodRecognizer`` ile tanınır; adaylar
uygulamadaki yolun aynısından geçer: 10 sn zaman aşımı (NFR-02, V-05), V-03 eşlemesi ve
BR-11 filtresi (eşik 0.40, en fazla 3 aday). İsabet: beklenen besin gösterilen ilk 3
aday arasında (NFR-03). Ücretsiz katman sınırına takılmamak için istekler arasında beklenir.

Çıktılar ``05_Dynamic_Testing/NFR03_On_Deneme/`` altına yazılır:
``kosu<N>_sonuclar.csv`` (fotoğraf başına satır) ve ``kosu<N>_rapor.md`` (özet ve ölçüler).
Koşuların karşılaştırması ve başarısız örneklerin yorumu ``rapor.md``'ye elle yazılır.
"servis_hatasi" sütunu Gemini isteğinin hata türü ve HTTP kodudur (anahtar veya içerik yok).

API anahtarı yalnızca ``.env`` içindeki ``AI_SERVICE_API_KEY``'den okunur; hiçbir yere
yazılmaz. Bu betik ön deneme için BİR KEZ çalıştırılır (sonuçlar seçilmez).

Kullanım (03_Application klasöründe)::

    python scripts/nfr03_on_deneme.py --kosu N [--set KLASÖR] [--out KLASÖR] [--bekleme SN]
"""

import argparse
import csv
import logging
import math
import sys
import time
from dataclasses import dataclass, field
from datetime import datetime
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

from sqlalchemy import create_engine, select  # noqa: E402
from sqlalchemy.orm import Session, sessionmaker  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402

from fitdenge.config import get_settings  # noqa: E402
from fitdenge.core.errors import AppError  # noqa: E402
from fitdenge.db import create_session_factory  # noqa: E402
from fitdenge.models import Base, Food  # noqa: E402
from fitdenge.services.food_recognition import (  # noqa: E402
    read_photo,
    recognize_with_timeout,
    select_candidates,
)
from fitdenge.services.food_recognizer import build_food_recognizer  # noqa: E402
from fitdenge.services.foods import fold  # noqa: E402
from seed.run import SeedResult, seed_foods  # noqa: E402

DEFAULT_SET = ROOT.parent / "02_Test_Planning" / "Test_Data" / "nfr03_on_deneme"
DEFAULT_OUT = ROOT.parent / "05_Dynamic_Testing" / "NFR03_On_Deneme"
TARGET_HIT_PERCENT = Decimal("70")  # NFR-03
TARGET_P90_SECONDS = Decimal("5")  # NFR-02 (ön gösterge)
TZ = ZoneInfo("Europe/Istanbul")
JUSTIFICATION = (
    "Ön deneme seti bilerek gerçekçi ve kısmen zorlayıcı örneklerden seçilmiştir (ör. koyu "
    "kıvamlı cacık ile haydari/süzme yoğurt, bütün yumurtalı menemen ile sahanda yumurta "
    "benzerliği); kolay örnekler başarıyı olduğundan yüksek gösterirdi."
)


@dataclass
class Row:
    """Bir fotoğrafın sonucu."""

    file: str
    expected: str
    seconds: Decimal = Decimal("0")
    raw: list[str] = field(default_factory=list)
    shown: list[str] = field(default_factory=list)
    hit: bool = False
    error: str = ""
    service_error: str = ""


class ServiceErrors(logging.Handler):
    """Gemini adaptörünün log'a yazdığı hata türü ve kodunu toplar (anahtar içermez)."""

    def __init__(self) -> None:
        super().__init__(logging.WARNING)
        self.messages: list[str] = []

    def emit(self, record: logging.LogRecord) -> None:
        self.messages.append(record.getMessage())


def two(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def percentile_nearest_rank(values: list[Decimal], percent: int) -> Decimal:
    """Nearest-rank yüzdeliği (p90: sıralı listede ceil(0,9·n). eleman)."""
    ordered = sorted(values)
    rank = max(1, math.ceil(percent * len(ordered) / 100))
    return ordered[rank - 1]


def load_labels(photo_set: Path) -> list[tuple[str, str]]:
    with (photo_set / "etiketler.csv").open(encoding="utf-8", newline="") as handle:
        return [(item["dosya"], item["beklenen_besin"]) for item in csv.DictReader(handle)]


def run_one(
    recognizer, foods: list[Food], path: Path, expected: str, timeout: int, errors: ServiceErrors
) -> Row:
    row = Row(file=path.name, expected=expected)
    errors.messages.clear()
    with path.open("rb") as handle:
        data = read_photo(handle)
    started = time.perf_counter()
    try:
        candidates = recognize_with_timeout(recognizer, data, timeout)
    except AppError as exc:
        row.error = f"{exc.status_code} {exc.message}"
        candidates = []
    row.seconds = two(Decimal(str(time.perf_counter() - started)))
    row.service_error = " | ".join(errors.messages)
    row.raw = [f"{item.name} ({item.score})" for item in candidates]
    shown = select_candidates(candidates, foods)
    row.shown = [f"{item.food.name} ({item.score})" for item in shown]
    row.hit = any(fold(item.food.name) == fold(expected) for item in shown)
    return row


def write_csv(rows: list[Row], out: Path) -> None:
    with out.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(
            [
                "dosya",
                "beklenen_besin",
                "aday_1",
                "aday_2",
                "aday_3",
                "isabet",
                "sure_sn",
                "hata",
                "servis_hatasi",
                "ham_adaylar",
            ]
        )
        for row in rows:
            shown = (row.shown + ["", "", ""])[:3]
            writer.writerow(
                [
                    row.file,
                    row.expected,
                    *shown,
                    "evet" if row.hit else "hayır",
                    row.seconds,
                    row.error,
                    row.service_error,
                    "; ".join(row.raw),
                ]
            )


def summary_lines(rows: list[Row]) -> list[str]:
    hits = sum(row.hit for row in rows)
    percent = two(Decimal(hits) * 100 / len(rows))
    times = [row.seconds for row in rows]
    p90 = percentile_nearest_rank(times, 90)
    within = sum(value <= TARGET_P90_SECONDS for value in times)
    mean = two(sum(times, Decimal("0")) / len(times))
    hit_verdict = "karşılandı" if percent >= TARGET_HIT_PERCENT else "KARŞILANMADI"
    p90_verdict = "karşılandı" if p90 <= TARGET_P90_SECONDS else "KARŞILANMADI"
    return [
        f"- İsabet (doğru besin ilk 3 aday arasında): **{hits}/{len(rows)} = %{percent}** "
        f"– hedef ≥ %{TARGET_HIT_PERCENT}: **{hit_verdict}**",
        f"- Hata veren istek: {sum(bool(row.error) for row in rows)}/{len(rows)}",
        f"- Süre (sn): min {min(times)}, ortalama {mean}, maks {max(times)}",
        f"- p90 (nearest-rank): **{p90} sn** – hedef ≤ {TARGET_P90_SECONDS} sn: "
        f"**{p90_verdict}** (≤ {TARGET_P90_SECONDS} sn: {within}/{len(rows)})",
    ]


def write_report(
    rows: list[Row], out: Path, model: str, started: datetime, wait: int, run: int
) -> None:
    lines = [
        f"# NFR-03 ön denemesi (TC-N-04) – koşu {run}",
        "",
        f"- Tarih-saat (Europe/Istanbul): {started:%d.%m.%Y %H:%M:%S}",
        f"- Model: `{model}` (google-genai SDK); zaman aşımı 10 sn (NFR-02, V-05)",
        f"- Set: 10 fotoğraf, `02_Test_Planning/Test_Data/nfr03_on_deneme/`; istekler arası "
        f"bekleme {wait} sn",
        "- Yol: GeminiFoodRecognizer → V-03 eşlemesi → BR-11 (eşik 0.40, en fazla 3 aday)",
        "- Süre: istemci tarafında tanıma çağrısının başından yanıt/hata anına kadar",
        "",
        "## Özet",
        "",
        *summary_lines(rows),
        "",
        "p90 ön göstergedir; resmi ölçüm 30 fotoğrafla yapılır (TC-N-02).",
        "",
        JUSTIFICATION,
        "",
        "## Fotoğraf başına sonuç",
        "",
        "| Dosya | Beklenen | Gösterilen adaylar (skor) | İsabet | Süre (sn) | Hata | Servis |",
        "|---|---|---|---|---|---|---|",
    ]
    for row in rows:
        shown = "<br>".join(row.shown) or "–"
        lines.append(
            f"| {row.file} | {row.expected} | {shown} | {'evet' if row.hit else 'hayır'} "
            f"| {row.seconds} | {row.error or '–'} | {row.service_error or '–'} |"
        )
    lines += ["", "Başarısız örneklerin analizi: `rapor.md`.", ""]
    out.write_text("\n".join(lines), encoding="utf-8", newline="\n")


def foods_from_seed() -> tuple[list[Food], sessionmaker[Session]]:
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    factory = create_session_factory(engine)
    with factory() as session:
        seed_foods(session, SeedResult())
        session.commit()
    session = factory()
    return list(session.scalars(select(Food))), factory


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--set", type=Path, default=DEFAULT_SET)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--bekleme", type=int, default=7, help="istekler arası saniye")
    parser.add_argument("--kosu", type=int, required=True, help="koşu numarası (1, 2, ...)")
    args = parser.parse_args()
    settings = get_settings()
    foods, factory = foods_from_seed()
    recognizer = build_food_recognizer(settings, factory)
    if recognizer is None:
        print("AI_SERVICE_API_KEY tanımlı değil; ön deneme yapılamaz.")
        return 2
    args.out.mkdir(parents=True, exist_ok=True)
    errors = ServiceErrors()
    logging.getLogger("fitdenge.recognition.gemini").addHandler(errors)
    started = datetime.now(TZ)
    rows: list[Row] = []
    for index, (name, expected) in enumerate(load_labels(args.set)):
        if index:
            time.sleep(args.bekleme)
        row = run_one(
            recognizer, foods, args.set / name, expected, settings.ai_timeout_seconds, errors
        )
        print(f"{row.file}: isabet={row.hit} süre={row.seconds} hata={row.error or '-'}")
        rows.append(row)
    prefix = f"kosu{args.kosu}_"
    write_csv(rows, args.out / f"{prefix}sonuclar.csv")
    write_report(
        rows, args.out / f"{prefix}rapor.md", settings.ai_model, started, args.bekleme, args.kosu
    )
    print("\n".join(summary_lines(rows)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
