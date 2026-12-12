"""NFR-01 yük senaryoları – TC-N-01 (Test_Design §7), V-35, V-51, V-52, V-53, V-54.

pytest bu dosyayı toplamaz (adı ``test_*`` değil). ``scripts/nfr01_yuk_testi.py`` tarafından,
geçici yük veritabanı üzerinde çalışan gerçek sunucuya karşı başlatılır::

    locust -f tests/nfr/locustfile.py --headless -u 20 -r 5 -t 5m --host <url> AnaYuk
    locust -f tests/nfr/locustfile.py --headless -u 20 -r 5 -t 5m --host <url> OdaYoklama

Ortam değişkenleri: ``YUK_PAROLA`` (yük kullanıcılarının tek kullanımlık parolası, dosyaya
yazılmaz), ``YUK_HAM_CSV`` (her isteğin ham kaydı: zaman, ad, kod, süre ms, hata).

İstek adları raporlama gruplarıdır (NFR-01'in üç uç noktası ayrı raporlanır):
``akis_listeleme`` (GET /posts; ilk sayfa + ``before`` imleciyle 2. sayfa; Tümü/Takip – V-53),
``uzman_listeleme`` (GET /experts; filtresiz veya ``type`` – V-53),
``besin_arama`` (GET /foods?q=; DB'deki bir besin adının ilk 3 harfi – V-53, V-54),
``oda_yoklama`` (GET /rooms/{id}/messages?after=<son id>; 10 sn'de bir – V-35, V-52).
``giris`` ve ``hazirlik`` istekleri kurulum içindir, hedefe dahil edilmez.
Başarı: HTTP 200; başka her kod veya bağlantı hatası Locust'ta hata sayılır.
"""

from __future__ import annotations

import csv
import itertools
import os
import random
import sys
import threading
import time
from pathlib import Path

from locust import HttpUser, between, constant, events, task

APP_DIR = Path(__file__).resolve().parents[2]
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

from scripts.nfr01_yuk_seed import KULLANICI_SAYISI, kullanici_epostasi  # noqa: E402
from seed.foods import FOODS  # noqa: E402

ONEKLER = sorted({ad[:3] for ad, *_ in FOODS})
_sira = itertools.count(1)
_sira_kilit = threading.Lock()
_ham_kilit = threading.Lock()
_ham_dosya = None
_ham_yazici = None


def _sonraki_kullanici() -> str:
    with _sira_kilit:
        sira = (next(_sira) - 1) % KULLANICI_SAYISI + 1
    return kullanici_epostasi(sira)


@events.test_start.add_listener
def _ham_ac(**_kwargs: object) -> None:
    global _ham_dosya, _ham_yazici
    yol = os.environ.get("YUK_HAM_CSV")
    if yol:
        _ham_dosya = open(yol, "w", newline="", encoding="utf-8")  # noqa: SIM115
        _ham_yazici = csv.writer(_ham_dosya)
        _ham_yazici.writerow(["zaman_unix", "ad", "yontem", "kod", "sure_ms", "hata"])


@events.request.add_listener
def _ham_yaz(
    request_type: str,
    name: str,
    response_time: float,
    response: object = None,
    exception: object = None,
    **_kwargs: object,
) -> None:
    if _ham_yazici is None:
        return
    kod = getattr(response, "status_code", 0) if response is not None else 0
    with _ham_kilit:
        _ham_yazici.writerow(
            [
                f"{time.time():.3f}",
                name,
                request_type,
                kod,
                f"{response_time:.2f}",
                "" if exception is None else str(exception),
            ]
        )


@events.test_stop.add_listener
def _ham_kapat(**_kwargs: object) -> None:
    if _ham_dosya is not None:
        _ham_dosya.close()


class _Oturumlu(HttpUser):
    abstract = True

    def giris(self) -> None:
        with self.client.post(
            "/auth/login",
            name="giris",
            catch_response=True,
            json={"email": _sonraki_kullanici(), "password": os.environ["YUK_PAROLA"]},
        ) as yanit:
            if yanit.status_code != 200:
                yanit.failure(f"giriş {yanit.status_code}")

    def al(self, yol: str, ad: str, **params: object) -> dict | None:
        with self.client.get(yol, params=params or None, name=ad, catch_response=True) as yanit:
            if yanit.status_code != 200:
                yanit.failure(f"HTTP {yanit.status_code}")
                return None
            return yanit.json()


class AnaYuk(_Oturumlu):
    """NFR-01 ana senaryo: akış, uzman listesi, besin arama (eşit ağırlık); 1–3 sn (V-51)."""

    wait_time = between(1, 3)

    def on_start(self) -> None:
        self.giris()

    @task
    def akis_listeleme(self) -> None:
        filtre = random.choice(["all", "following"])
        sayfa = self.al("/posts", "akis_listeleme", filter=filtre)
        if sayfa and sayfa.get("nextBefore"):
            self.al("/posts", "akis_listeleme", filter=filtre, before=sayfa["nextBefore"])

    @task
    def uzman_listeleme(self) -> None:
        tur = random.choice([None, "DIETITIAN", "COACH"])
        if tur is None:
            self.al("/experts", "uzman_listeleme")
        else:
            self.al("/experts", "uzman_listeleme", type=tur)

    @task
    def besin_arama(self) -> None:
        self.al("/foods", "besin_arama", q=random.choice(ONEKLER))


class OdaYoklama(_Oturumlu):
    """V-35/V-52 ayrı senaryo: her kullanıcı kendi ACTIVE odasını 10 sn'de bir yoklar."""

    wait_time = constant(10)

    def on_start(self) -> None:
        self.giris()
        self.oda_id = None
        self.son_id = 0
        abonelikler = self.al("/me/subscriptions", "hazirlik") or {"subscriptions": []}
        aktif = [a for a in abonelikler["subscriptions"] if a.get("status") == "ACTIVE"]
        if aktif:
            self.oda_id = aktif[0]["roomId"]
            ilk = self.al(f"/rooms/{self.oda_id}/messages", "hazirlik") or {"messages": []}
            self.son_id = max([m["id"] for m in ilk["messages"]], default=0)

    @task
    def oda_yoklama(self) -> None:
        if self.oda_id is None:
            return
        yanit = self.al(f"/rooms/{self.oda_id}/messages", "oda_yoklama", after=self.son_id)
        if yanit and yanit["messages"]:
            self.son_id = max(m["id"] for m in yanit["messages"])
