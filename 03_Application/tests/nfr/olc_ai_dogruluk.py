"""NFR-03 resmi ölçümü – TC-N-05 (Test_Design §7, §7.1). pytest toplamaz (ad ``test_*`` değil).

50 etiketli fotoğraf (≥ 20 farklı besin, adlar veritabanındakiyle birebir) gerçek AI servisine
sırayla birer kez gönderilir. İsabet: doğru besin, kullanıcıya gösterilen ilk 3 aday arasında
(V-03 eşlemesi + BR-11 eşiği sonrası). Hedef ≥ %70; 503/504 isabetsiz sayılır (paydada kalır)
ve ayrıca raporlanır.

Kullanım (03_Application klasöründe; fotoğraf seti hazır ve doğrulanmış olmalı)::

    ..\\.venv\\Scripts\\python.exe tests\\nfr\\olc_ai_dogruluk.py
    (varsayılan set: ..\\02_Test_Planning\\Test_Data\\ai_50)
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

APP_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(APP_DIR))

from scripts.nfr_ai_olcum import VARSAYILAN_SET, isabet_ozeti, olc, rapor_yaz  # noqa: E402

CIKTI = APP_DIR.parent / "05_Dynamic_Testing" / "NFR03_Olcum"


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="NFR-03 ölçümü (TC-N-05)")
    parser.add_argument("--set", type=Path, default=VARSAYILAN_SET)
    parser.add_argument("--bekleme", type=int, default=7, help="istekler arası sn (kota)")
    parser.add_argument("--cikti", type=Path, default=CIKTI)
    args = parser.parse_args(argv)
    rows, model, basla = olc(args.set, yalniz_secili=False, bekleme=args.bekleme)
    ozet = isabet_ozeti(rows)
    satirlar = [
        f"- İsabet (ilk 3 aday): **{ozet['isabet']}/{ozet['foto']} = %{ozet['oran_yuzde']}** – "
        f"hedef ≥ %70: **{'karşılandı' if ozet['tuttu'] else 'KARŞILANMADI'}**",
        f"- Servis hatası (503/504, isabetsiz sayıldı): {len(ozet['servis_hatasi'])}",
    ]
    rapor_yaz(
        args.cikti, "NFR-03 resmi ölçümü (TC-N-05)", satirlar, rows, model, basla, args.bekleme
    )
    print("\n".join(satirlar))
    return 0


if __name__ == "__main__":
    sys.exit(main())
