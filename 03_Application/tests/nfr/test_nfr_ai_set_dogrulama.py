"""NFR-02 / NFR-03 ölçüm araçlarının kendi testleri (Adım 8-A).

Yalnızca set doğrulayıcısını (``scripts/nfr_etiket_dogrula.py``) ve özet hesaplarını
(``scripts/nfr_ai_olcum.py``) sahte dosyalarla sınar; AI servisine istek gönderilmez, resmi
ölçüm (TC-N-02, TC-N-05) yapılmaz. Fotoğraflar uydurma baytlardır.
"""

from __future__ import annotations

import csv
from decimal import Decimal
from pathlib import Path

import pytest

from scripts.nfr03_on_deneme import Row
from scripts.nfr_ai_olcum import isabet_ozeti, sure_ozeti
from scripts.nfr_etiket_dogrula import SUTUNLAR, dogrula

pytestmark = pytest.mark.nfr

JPG = b"\xff\xd8\xff\xe0"
BESINLER = {f"Besin {i:02d}" for i in range(25)}


def _set(
    klasor: Path, *, n: int = 50, secili: int = 30, farkli: int = 25, kaynak_bozuk: bool = False
) -> list[dict[str, str]]:
    satirlar = []
    for i in range(n):
        ad = f"foto_{i:02d}.jpg"
        (klasor / ad).write_bytes(JPG + i.to_bytes(4, "big"))
        satirlar.append(
            {
                "dosya": ad,
                "beklenen_besin": f"Besin {i % farkli:02d}",
                "kaynak_turu": "Pexels",
                "kaynak_url": f"https://ornek.test/{i}",
                "lisans": "Pexels License",
                "nfr02_secili": "evet" if i < secili else "hayır",
            }
        )
    with (klasor / "etiketler.csv").open("w", encoding="utf-8", newline="") as f:
        yazici = csv.DictWriter(f, fieldnames=SUTUNLAR)
        yazici.writeheader()
        yazici.writerows(satirlar)
    kaynak = ["Set - kaynaklar"] + [
        f"{Path(s['dosya']).stem} - {s['kaynak_turu']} - "
        f"{'https://baska.test' if kaynak_bozuk and j == 0 else s['kaynak_url']}"
        for j, s in enumerate(satirlar)
    ]
    (klasor / "kaynaklar.txt").write_text("\n".join(kaynak), encoding="utf-8")
    return satirlar


def test_nfr03_nfr02_gecerli_set_hatasiz(tmp_path: Path) -> None:
    _set(tmp_path)
    assert dogrula(tmp_path, BESINLER) == []


@pytest.mark.parametrize(
    ("ayar", "parca"),
    [
        ({"n": 49}, "Satır sayısı 49"),
        ({"secili": 29}, "evet sayısı 29"),
        ({"farkli": 19}, "Farklı besin sayısı 19"),
        ({"kaynak_bozuk": True}, "uyuşmuyor"),
    ],
)
def test_nfr03_nfr02_sayi_ve_kaynak_ihlalleri(tmp_path: Path, ayar: dict, parca: str) -> None:
    _set(tmp_path, **ayar)
    assert any(parca in h for h in dogrula(tmp_path, BESINLER))


def test_nfr03_besin_adi_birebir_olmali_ve_tekrar_icerik_yakalanir(tmp_path: Path) -> None:
    _set(tmp_path)
    (tmp_path / "foto_01.jpg").write_bytes((tmp_path / "foto_00.jpg").read_bytes())
    (tmp_path / "fazla.jpg").write_bytes(JPG)
    hatalar = dogrula(tmp_path, BESINLER - {"Besin 03"} | {"besin 03"})
    assert any("'Besin 03'" in h and "birebir" in h for h in hatalar)
    assert any("Aynı içerik" in h for h in hatalar)
    assert any("fazla.jpg" in h for h in hatalar)


def test_nfr03_yanlis_sutunlar_reddedilir(tmp_path: Path) -> None:
    (tmp_path / "etiketler.csv").write_text("dosya,beklenen_besin,kaynak\n", encoding="utf-8")
    assert "Sütunlar" in dogrula(tmp_path, BESINLER)[0]


def _row(sure: str, hata: str = "", isabet: bool = True) -> Row:
    return Row(file="f.jpg", expected="E", seconds=Decimal(sure), hit=isabet, error=hata)


def test_nfr02_servis_hatasi_hedefi_karsilamayan_sayilir() -> None:
    """Test_Design §7.1: 503 hızlı dönse de ≤ 5 sn hedefini karşılamaz."""
    rows = [_row("1.00")] * 8 + [_row("0.50", "503 Servis kullanılamıyor"), _row("5.01")]
    ozet = sure_ozeti(rows)
    assert (ozet["hedefi_karsilayan"], ozet["oran_yuzde"], ozet["tuttu"]) == (
        8,
        Decimal("80.00"),
        False,
    )
    assert ozet["p90_sn"] == Decimal("1.00")


def test_nfr03_servis_hatasi_isabetsiz_ve_paydada() -> None:
    rows = (
        [_row("1", isabet=True)] * 7
        + [_row("1", "504 Zaman aşımı", isabet=True)]
        + [_row("1", isabet=False)] * 2
    )
    ozet = isabet_ozeti(rows)
    assert (ozet["isabet"], ozet["foto"], ozet["oran_yuzde"], ozet["tuttu"]) == (
        7,
        10,
        Decimal("70.00"),
        True,
    )
