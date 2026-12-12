"""openpyxl ile yazılan formül hücrelerine hesaplanmış değeri (formül önbelleği, ``<v>``) ekler.

openpyxl formülü yazar ama hesaplamaz; önbellek boş kalırsa Excel dışındaki okuyucular
(openpyxl ``data_only=True``, önizleyiciler, pandas) hücreyi boş görür. Üretici değeri Python'da
aynı kayıttan hesaplar ve bu modülle dosyaya yazar; ``fullCalcOnLoad`` açık kaldığı için Excel
açılışta formülü yeniden hesaplar. Değer ile formülün aynı sonucu verdiği, üreticilerin
çapraz kontrolleriyle (Test_Cases Ozet ↔ yürütme kaydı ↔ RTM ↔ raporlar) doğrulanır.
"""

from __future__ import annotations

import re
import shutil
import tempfile
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

from openpyxl import load_workbook


def _sayfa_dosyalari(zf: zipfile.ZipFile) -> dict[str, str]:
    """Sayfa adı → ``xl/worksheets/sheetN.xml`` (workbook.xml sırası, openpyxl çıktısı)."""
    adlar = re.findall(r'<sheet [^>]*name="([^"]+)"', zf.read("xl/workbook.xml").decode("utf-8"))
    return {ad: f"xl/worksheets/sheet{i}.xml" for i, ad in enumerate(adlar, start=1)}


def _hucre_yaz(xml: str, ref: str, deger: object) -> str:
    # Boş (<v />) veya daha önce yazılmış önbellek; tekrar çalıştırmada değer yenilenir.
    desen = re.compile(rf'<c r="{ref}"([^>]*)><f>(.*?)</f>(?:<v ?/>|<v>[^<]*</v>)</c>')
    m = desen.search(xml)
    if m is None:
        raise ValueError(f"{ref}: formül hücresi bulunamadı")
    nitelik = re.sub(r' t="[^"]*"', "", m.group(1))
    if isinstance(deger, str):
        yeni = f'<c r="{ref}"{nitelik} t="str"><f>{m.group(2)}</f><v>{escape(deger)}</v></c>'
    else:
        yeni = f'<c r="{ref}"{nitelik}><f>{m.group(2)}</f><v>{deger!r}</v></c>'
    return xml[:m.start()] + yeni + xml[m.end():]


def onbellek_yaz(yol: Path, degerler: dict[str, dict[str, object]]) -> None:
    """``degerler``: sayfa adı → {hücre: değer}. Dosyadaki her formül hücresinin değeri verilmeli."""
    with zipfile.ZipFile(yol) as zf:
        dosyalar = _sayfa_dosyalari(zf)
        icerik = {i.filename: zf.read(i.filename) for i in zf.infolist()}
    for sayfa, hucreler in degerler.items():
        ad = dosyalar[sayfa]
        xml = icerik[ad].decode("utf-8")
        for ref, deger in hucreler.items():
            xml = _hucre_yaz(xml, ref, deger)
        icerik[ad] = xml.encode("utf-8")
    with tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx", dir=yol.parent) as tmp:
        gecici = Path(tmp.name)
    with zipfile.ZipFile(gecici, "w", zipfile.ZIP_DEFLATED) as zf:
        for ad, veri in icerik.items():
            zf.writestr(ad, veri)
    shutil.move(gecici, yol)
    bos = bos_onbellekler(yol)
    if bos:
        raise ValueError(f"{yol.name}: önbelleği boş formül hücreleri kaldı: {bos[:10]}")


def bos_onbellekler(yol: Path) -> list[str]:
    """Formülü olup hesaplanmış değeri olmayan hücreler (``Sayfa!A1``)."""
    formul = load_workbook(yol)
    deger = load_workbook(yol, data_only=True)
    bos = []
    for ws in formul.worksheets:
        for row in ws.iter_rows():
            for c in row:
                if c.data_type == "f" and deger[ws.title][c.coordinate].value is None:
                    bos.append(f"{ws.title}!{c.coordinate}")
    return bos
