"""NFR-02 resmi ölçümü – TC-N-02 (Test_Design §7, §7.1). pytest toplamaz (ad ``test_*`` değil).

30 fotoğraf (``etiketler.csv``'de ``nfr02_secili = evet``) gerçek AI servisine sırayla birer kez
gönderilir; her isteğin yükleme → aday listesi süresi ölçülür. Hedef: isteklerin ≥ %90'ında
≤ 5 sn; 503/504 alan istek hedefi karşılamayan sayılır ve ayrıca raporlanır. 10 sn zaman aşımı
(V-05) mock ile ayrıca TC-N-03'te (``test_nfr02_zaman_asimi.py``) doğrulanır.

Kullanım (03_Application klasöründe; fotoğraf seti hazır ve doğrulanmış olmalı)::

    ..\\.venv\\Scripts\\python.exe tests\\nfr\\olc_ai_sure.py
    (varsayılan set: ..\\02_Test_Planning\\Test_Data\\ai_50)
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

APP_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(APP_DIR))

from scripts.nfr_ai_olcum import VARSAYILAN_SET, olc, rapor_yaz, sure_ozeti  # noqa: E402

KARAR = {True: "karşılandı", False: "KARŞILANMADI"}
CIKTI = APP_DIR.parent / "05_Dynamic_Testing" / "NFR02_Olcum"


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="NFR-02 ölçümü (TC-N-02)")
    parser.add_argument("--set", type=Path, default=VARSAYILAN_SET)
    parser.add_argument("--bekleme", type=int, default=7, help="istekler arası sn (kota)")
    parser.add_argument("--cikti", type=Path, default=CIKTI)
    args = parser.parse_args(argv)
    rows, model, basla = olc(args.set, yalniz_secili=True, bekleme=args.bekleme)
    ozet = sure_ozeti(rows)
    satirlar = [
        f"- ≤ 5 sn ve servis hatasız: **{ozet['hedefi_karsilayan']}/{ozet['istek']} = "
        f"%{ozet['oran_yuzde']}** – hedef ≥ %90: **{KARAR[ozet['tuttu']]}**",
        f"- p90 (nearest-rank): {ozet['p90_sn']} sn; min {ozet['min_sn']}, maks {ozet['maks_sn']}",
        f"- Servis hatası (503/504): {len(ozet['servis_hatasi'])}",
    ]
    rapor_yaz(
        args.cikti, "NFR-02 resmi ölçümü (TC-N-02)", satirlar, rows, model, basla, args.bekleme
    )
    print("\n".join(satirlar))
    return 0


if __name__ == "__main__":
    sys.exit(main())
