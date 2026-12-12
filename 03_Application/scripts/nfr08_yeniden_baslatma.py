"""NFR-08 gerçek sunucu yeniden başlatma testi – TC-N-20; ek kontroller TC-N-06 (NFR-04) ve
TC-N-23 / TC-N-22 (NFR-09) gerçek süreç üzerinde (Adım 8-A).

Akış (``olcum_ortami``: geçici SQLite, ``.env`` okunmaz, AI anahtarı yok):
1. Migration + normal seed; gerçek uvicorn süreci A başlatılır.
2. HTTP ile veri girilir: admin FR-20 ile onaylı uzman ekler (V-49); danışan kaydolur (FR-01),
   öğün (FR-05), su hedefi + su (FR-06), egzersiz (FR-07), abonelik + oda (FR-12), odaya mesaj
   (FR-13), gönderi (FR-17).
3. Anlık görüntü: aynı kayıtlar API'den okunur.
4. Süreç A işletim sistemi düzeyinde sonlandırılır (Windows: TerminateProcess – zorla; POSIX:
   SIGTERM); sürecin bittiği ve portun yanıt vermediği doğrulanır.
5. Aynı veritabanı dosyasıyla süreç B başlatılır; kayıtlar (eski oturum çereziyle ve yeni
   girişle) yeniden okunur ve 3. adımla birebir karşılaştırılır (TC-N-20).
6. NFR-04 (TC-N-06): veritabanındaki her ``password_hash`` bcrypt ve cost ≥ 10; kullanılan
   parolalar veritabanı dosyasının hiçbir baytında düz metin olarak geçmez.
7. NFR-09: AI servisi kapalıyken (anahtar yok) ``POST /food-recognition`` 503 ve
   ``{code, message, fieldErrors}``; metinle arama, su, egzersiz, abonelik, topluluk çalışır
   (TC-N-23); hata yanıtlarında stack trace / SQL yok; log satırları zaman damgalı (+03:00).

Çıktı: ``05_Dynamic_Testing/NFR08_Yeniden_Baslatma/`` (``kanit.json``, ``rapor.md``,
``sunucu_fitdenge.log``). Kontrol başarısızsa çıkış kodu 1 (sonuç yine yazılır).

Kullanım (03_Application klasöründe)::

    ..\\.venv\\Scripts\\python.exe scripts\\nfr08_yeniden_baslatma.py
"""

from __future__ import annotations

import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

import httpx

APP_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP_DIR))

from scripts.nfr01_yuk_testi import git_bilgisi, simdi  # noqa: E402
from scripts.olcum_ortami import (  # noqa: E402
    ADMIN_EMAIL,
    Sunucu,
    ayarlar,
    rastgele_parola,
    temel_seed,
    veritabani_kur,
)

CIKTI = APP_DIR.parent / "05_Dynamic_Testing" / "NFR08_Yeniden_Baslatma"
DANISAN = "olcum.danisan@ornek.com"
UZMAN = "olcum.uzman@ornek.com"
BCRYPT = re.compile(r"^\$2[aby]\$(\d{2})\$[./A-Za-z0-9]{53}$")
LOG_SATIRI = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}\+03:00 [A-Z]+ ")
SIZINTI = ("Traceback", 'File "', "sqlalchemy", "sqlite3", "SELECT ", "INSERT ")
JPEG = b"\xff\xd8\xff\xe0" + b"\0" * 2048


def kayit_govdesi(email: str, parola: str, **ek: object) -> dict[str, object]:
    return {
        "fullName": "Ölçüm Kişi",
        "email": email,
        "password": parola,
        "birthDate": "1995-03-03",
        "heightCm": 170,
        "weightKg": 65,
        "role": "USER",
        "kvkkConsent": True,
        **ek,
    }


def beklenen(yanit: httpx.Response, kod: int, adim: str) -> dict:
    if yanit.status_code != kod:
        raise AssertionError(
            f"{adim}: beklenen {kod}, gelen {yanit.status_code} {yanit.text[:200]}"
        )
    return yanit.json() if yanit.content else {}


def veri_gir(url: str, admin_parola: str, parola: str, bugun: str) -> dict[str, object]:
    admin = httpx.Client(base_url=url, timeout=30)
    beklenen(
        admin.post("/auth/login", json={"email": ADMIN_EMAIL, "password": admin_parola}),
        200,
        "admin giriş",
    )
    uzman = beklenen(
        admin.post(
            "/admin/users",
            json=kayit_govdesi(
                UZMAN,
                parola,
                role="DIETITIAN",
                specialtyDescription="Klinik beslenme",
                bio="Ölçüm için oluşturulmuş uydurma uzman profili; gerçek bir kişiye ait değil.",
                monthlyFee="750",
            ),
        ),
        201,
        "FR-20 uzman ekleme",
    )
    danisan = httpx.Client(base_url=url, timeout=30)
    beklenen(
        danisan.post("/auth/register", json=kayit_govdesi(DANISAN, parola)), 201, "FR-01 kayıt"
    )
    besin = beklenen(danisan.get("/foods", params={"q": "pirinç pilavı"}), 200, "FR-03")["items"][0]
    beklenen(
        danisan.post(
            "/meal-items",
            json={"foodId": besin["id"], "quantityG": 200, "mealType": "LUNCH", "entryDate": bugun},
        ),
        201,
        "FR-05",
    )
    beklenen(
        danisan.put("/water-goal", json={"dailyGoalMl": 2000, "glassSizeMl": 250}), 200, "FR-06"
    )
    beklenen(danisan.post("/water-logs", json={"entryDate": bugun}), 201, "FR-06 su")
    beklenen(
        danisan.post(
            "/workouts", json={"workoutType": "RUNNING", "durationMin": 30, "entryDate": bugun}
        ),
        201,
        "FR-07",
    )
    abonelik = beklenen(
        danisan.post("/subscriptions", json={"expertId": uzman["id"]}), 201, "FR-12"
    )
    beklenen(
        danisan.post(f"/rooms/{abonelik['roomId']}/messages", json={"body": "Merhaba"}),
        201,
        "FR-13",
    )
    beklenen(
        danisan.post(
            "/posts", data={"body": "Yeniden başlatma öncesi gönderi", "progressCard": "false"}
        ),
        201,
        "FR-17",
    )
    return {"danisan": danisan, "oda": abonelik["roomId"], "uzman_id": uzman["id"]}


def goruntu(istemci: httpx.Client, oda: int, bugun: str) -> dict[str, object]:
    """Kalıcılığı karşılaştırılacak kayıtlar (yalnızca veritabanından gelen alanlar)."""

    def al(yol: str, **params: object) -> object:
        return beklenen(istemci.get(yol, params=params or None), 200, yol)

    return {
        "kullanici": al("/me"),
        "ogun": al("/meal-items", date=bugun),
        "su": al("/water-logs", date=bugun),
        "egzersiz": al("/workouts", date=bugun),
        "abonelik": al("/me/subscriptions"),
        "oda": al(f"/rooms/{oda}"),
        "mesajlar": al(f"/rooms/{oda}/messages"),
        "gonderiler": al("/posts"),
    }


def db_parola_kontrolu(db_yolu: Path, parolalar: list[str]) -> dict[str, object]:
    import sqlite3

    with sqlite3.connect(db_yolu) as baglanti:
        ozetler = [r[0] for r in baglanti.execute("SELECT password_hash FROM users")]
    costlar = [int(m.group(1)) for m in map(BCRYPT.match, ozetler) if m]
    ham = db_yolu.read_bytes()
    return {
        "kullanici": len(ozetler),
        "bcrypt_bicimli": len(costlar),
        "en_dusuk_cost": min(costlar) if costlar else None,
        "duz_metin_parola_bulundu": any(p.encode() in ham for p in parolalar),
    }


def nfr09_kontrolu(url: str, istemci: httpx.Client) -> dict[str, object]:
    tanima = istemci.post("/food-recognition", files={"photo": ("yemek.jpg", JPEG, "image/jpeg")})
    hatalar = {
        "tanima_ai_kapali": tanima,
        "olmayan_kaynak_404": istemci.get("/rooms/999999"),
        "gecersiz_govde_400": istemci.post("/meal-items", json={"foodId": "abc"}),
        "bozuk_json_400": istemci.post(
            "/meal-items", content=b"{bozuk", headers={"content-type": "application/json"}
        ),
        "oturumsuz_401": httpx.get(url + "/me"),
    }
    calisan = {
        "metinle_arama": istemci.get("/foods", params={"q": "elma"}).status_code,
        "su": istemci.post("/water-logs", json={}).status_code,
        "egzersiz_tahmin": istemci.get(
            "/workouts/estimate", params={"workoutType": "WALKING", "durationMin": 20}
        ).status_code,
        "abonelikler": istemci.get("/me/subscriptions").status_code,
        "topluluk": istemci.get("/posts").status_code,
    }
    return {
        "hata_yanitlari": {
            ad: {
                "kod": y.status_code,
                "anahtarlar": sorted(y.json())
                if y.headers.get("content-type", "").startswith("application/json")
                else None,
                "govde": y.text[:200],
                "sizinti": [s for s in SIZINTI if s in y.text],
            }
            for ad, y in hatalar.items()
        },
        "calisan_islevler": calisan,
    }


def log_kontrolu(klasor: Path) -> dict[str, object]:
    log = klasor / "logs" / "fitdenge.log"
    satirlar = log.read_text(encoding="utf-8").splitlines() if log.exists() else []
    kayitlar = [s for s in satirlar if LOG_SATIRI.match(s)]
    return {
        "satir": len(satirlar),
        "zaman_damgali_kayit": len(kayitlar),
        "ilk_kayit": kayitlar[0] if kayitlar else None,
        "zaman_damgasiz_kayit_basi": [
            s
            for s in satirlar
            if s
            and not s[0].isspace()
            and not LOG_SATIRI.match(s)
            and not s.startswith(("Traceback", "During", "The above"))
        ][:5],
    }


def degerlendir(kanit: dict) -> dict[str, bool]:
    once, sonra_eski, sonra_yeni = (
        kanit["once"],
        kanit["sonra_eski_oturum"],
        kanit["sonra_yeni_giris"],
    )
    hata = kanit["nfr09"]["hata_yanitlari"]
    beklenen_kod = {
        "tanima_ai_kapali": 503,
        "olmayan_kaynak_404": 404,
        "gecersiz_govde_400": 400,
        "bozuk_json_400": 400,
        "oturumsuz_401": 401,
    }
    db = kanit["nfr04_db"]
    return {
        "TC-N-20 süreç gerçekten durdu": kanit["durdurma"]["port_kapali"],
        "TC-N-20 kayıtlar korunur (eski oturum)": once == sonra_eski,
        "TC-N-20 kayıtlar korunur (yeni giriş)": once == sonra_yeni,
        "TC-N-06 tüm parolalar bcrypt, cost ≥ 10": db["kullanici"] == db["bcrypt_bicimli"]
        and (db["en_dusuk_cost"] or 0) >= 10,
        "TC-N-06 düz metin parola yok": not db["duz_metin_parola_bulundu"],
        "NFR-09 hata kodları": all(hata[a]["kod"] == k for a, k in beklenen_kod.items()),
        "NFR-09 {code, message, fieldErrors}": all(
            h["anahtarlar"] == ["code", "fieldErrors", "message"] for h in hata.values()
        ),
        "NFR-09 yanıtta stack trace/SQL yok": all(not h["sizinti"] for h in hata.values()),
        "TC-N-23 AI kapalıyken diğer işlevler": all(
            k in (200, 201) for k in kanit["nfr09"]["calisan_islevler"].values()
        ),
        "NFR-09 log zaman damgalı": kanit["log"]["zaman_damgali_kayit"] > 0
        and not kanit["log"]["zaman_damgasiz_kayit_basi"],
    }


def kos(klasor: Path) -> dict[str, object]:
    from fitdenge.core.clock import SystemClock, today

    db_yolu = klasor / "olcum.db"
    admin_parola, parola = rastgele_parola(), rastgele_parola()
    veritabani_kur(db_yolu)
    temel_seed(ayarlar(klasor, db_yolu, admin_parola))
    bugun = today(SystemClock()).isoformat()
    kanit: dict[str, object] = {"baslangic": simdi(), "ortam": git_bilgisi()}
    a = Sunucu(klasor, db_yolu, admin_parola, 8813)
    kanit["a_acilis_sn"] = round(a.baslat(), 2)
    try:
        girdi = veri_gir(a.url, admin_parola, parola, bugun)
        istemci: httpx.Client = girdi["danisan"]
        kanit["once"] = goruntu(istemci, girdi["oda"], bugun)
        kanit["a_pid"] = a.pid
    finally:
        kod = a.durdur()
    try:
        httpx.get(a.url + "/health", timeout=2)
        port_kapali = False
    except httpx.HTTPError:
        port_kapali = True
    kanit["durdurma"] = {
        "yontem": "Popen.terminate (Windows TerminateProcess / POSIX SIGTERM)",
        "cikis_kodu": kod,
        "port_kapali": port_kapali,
        "zaman": simdi(),
    }
    b = Sunucu(klasor, db_yolu, admin_parola, 8813)
    kanit["b_acilis_sn"] = round(b.baslat(), 2)
    try:
        kanit["b_pid"] = b.pid
        kanit["sonra_eski_oturum"] = goruntu(istemci, girdi["oda"], bugun)
        yeni = httpx.Client(base_url=b.url, timeout=30)
        beklenen(
            yeni.post("/auth/login", json={"email": DANISAN, "password": parola}), 200, "giriş"
        )
        kanit["sonra_yeni_giris"] = goruntu(yeni, girdi["oda"], bugun)
        kanit["nfr09"] = nfr09_kontrolu(b.url, yeni)
    finally:
        b.durdur()
    kanit["nfr04_db"] = db_parola_kontrolu(db_yolu, [admin_parola, parola])
    kanit["log"] = log_kontrolu(klasor)
    log = klasor / "logs" / "fitdenge.log"
    if log.exists():
        shutil.copyfile(log, CIKTI / "sunucu_fitdenge.log")
    kanit["bitis"] = simdi()
    return kanit


def rapor_yaz(kanit: dict, sonuc: dict[str, bool]) -> None:
    satir = [
        "# NFR-08 gerçek yeniden başlatma + NFR-04 / NFR-09 kontrolleri – ham sonuç",
        "",
        f"Üretim: `scripts/nfr08_yeniden_baslatma.py`, {kanit['bitis']}; commit "
        f"{kanit['ortam']['commit']} ({kanit['ortam']['dal']}). Sayılar araç çıktısıdır.",
        "",
        f"Süreç A pid {kanit['a_pid']} (açılış {kanit['a_acilis_sn']} sn) → durdurma "
        f"{kanit['durdurma']} → süreç B pid {kanit['b_pid']} (açılış {kanit['b_acilis_sn']} sn).",
        "",
        "| Kontrol | Sonuç |",
        "|---|---|",
    ]
    satir += [f"| {ad} | {'Geçti' if ok else 'KALDI'} |" for ad, ok in sonuc.items()]
    satir += [
        "",
        "Karşılaştırılan kayıt grupları: " + ", ".join(kanit["once"]),
        "",
        f"NFR-04 veritabanı: `{json.dumps(kanit['nfr04_db'], ensure_ascii=False)}`",
        "",
        "NFR-09 hata yanıtları:",
        "",
        "| Senaryo | Kod | Anahtarlar | Sızıntı |",
        "|---|---|---|---|",
    ]
    for ad, h in kanit["nfr09"]["hata_yanitlari"].items():
        satir.append(f"| {ad} | {h['kod']} | {h['anahtarlar']} | {h['sizinti'] or '-'} |")
    satir += [
        "",
        f"AI kapalıyken çalışan işlevler: `{kanit['nfr09']['calisan_islevler']}`",
        "",
        f"Log: `{json.dumps(kanit['log'], ensure_ascii=False)}`",
        "",
    ]
    (CIKTI / "rapor.md").write_text("\n".join(satir), encoding="utf-8")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    CIKTI.mkdir(parents=True, exist_ok=True)
    klasor = Path(tempfile.mkdtemp(prefix="fitdenge_nfr08_"))
    try:
        kanit = kos(klasor)
    finally:
        shutil.rmtree(klasor, ignore_errors=True)
    sonuc = degerlendir(kanit)
    kanit["sonuc"] = sonuc
    (CIKTI / "kanit.json").write_text(
        json.dumps(kanit, ensure_ascii=False, indent=2, default=str), encoding="utf-8"
    )
    rapor_yaz(kanit, sonuc)
    print((CIKTI / "rapor.md").read_text(encoding="utf-8"))
    return 0 if all(sonuc.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
