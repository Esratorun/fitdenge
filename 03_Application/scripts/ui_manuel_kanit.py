"""TC-S-15..TC-S-19 tarayıcı kanıtı – UI-01, UI-02, UI-03, UI-04, FR-10, BR-04, AC-08.2 (Adım 8-A).

Bu TC'ler Test_Cases'te "Manuel" (Chrome, 1280 px ve 360 px; kanıt ekran görüntüsü) olarak
planlanmıştır. Yürütme uygulama içi tarayıcıda yapıldı; bu script aynı kontrolleri yüklü Google
Chrome'da (headless, DevTools protokolü) tekrarlayıp ekran görüntülerini ve ölçümleri dosyaya
yazar. Sunucu, seed ``--demo`` verisiyle kurulmuş GEÇİCİ bir ölçüm veritabanında çalışmalıdır
(demo veritabanı değil); parolalar ortam değişkenlerinden okunur, dosyaya yazılmaz.

Kontroller:
* TC-S-15 (UI-01): danışan, uzman, admin ve oturumsuz ana ekranlar 360 × 800 ve 1280 × 800'de;
  ``document.documentElement.scrollWidth ≤ clientWidth``.
* TC-S-16 (UI-03): Bugün 360 × 640; "+ Su" ve "Fotoğrafla Besin Ekle" düğmeleri kaydırmadan
  görünür (dikdörtgen tamamen görünüm alanında).
* TC-S-17 (UI-04, NFR-06): kayıt ve profil formlarında geçersiz alanlar → hata mesajı ilgili
  alanın kapsayıcısında (``.form-field``) ve Türkçe.
* TC-S-18 (UI-02, FR-10): admin girişi → "Bekleyen Başvurular"; belge bağlantısı açılır (PDF 200).
* TC-S-19 (BR-04, AC-08.2): kontenjanı dolu uzmanın profilinde "Abone Ol" pasif, "Kontenjan
  dolu" görünür; düğmeye basılınca ödeme ekranı açılmaz, abonelik oluşmaz.

Kullanım (03_Application klasöründe, sunucu çalışırken)::

    $env:UI_DEMO_PAROLA = "..."; $env:UI_ADMIN_PAROLA = "..."
    ..\\.venv\\Scripts\\python.exe scripts\\ui_manuel_kanit.py --url http://127.0.0.1:8815
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import httpx
import websocket

APP_DIR = Path(__file__).resolve().parents[1]
CIKTI = APP_DIR.parent / "05_Dynamic_Testing" / "TC-S_Manuel"
CHROME = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    "google-chrome",
]
DANISAN, UZMAN, ADMIN = (
    "demo.kullanici1@ornek.com",
    "demo.diyetisyen1@ornek.com",
    "olcum.admin@ornek.com",
)
GENISLIKLER = (360, 1280)


class Cdp:
    """Tek sekmeye bağlı en küçük DevTools istemcisi (yalnızca komut/yanıt)."""

    def __init__(self, port: int) -> None:
        hedef = httpx.put(f"http://127.0.0.1:{port}/json/new?about:blank").json()
        self.ws = websocket.create_connection(hedef["webSocketDebuggerUrl"], timeout=60)
        self.sira = 0

    def __call__(self, method: str, **params: object) -> dict:
        self.sira += 1
        self.ws.send(json.dumps({"id": self.sira, "method": method, "params": params}))
        while True:
            mesaj = json.loads(self.ws.recv())
            if mesaj.get("id") == self.sira:
                if "error" in mesaj:
                    raise RuntimeError(f"{method}: {mesaj['error']}")
                return mesaj.get("result", {})

    def js(self, ifade: str) -> object:
        sonuc = self("Runtime.evaluate", expression=ifade, awaitPromise=True, returnByValue=True)
        if "exceptionDetails" in sonuc:
            raise RuntimeError(sonuc["exceptionDetails"].get("text"))
        return sonuc["result"].get("value")

    def boyut(self, genislik: int, yukseklik: int) -> None:
        self(
            "Emulation.setDeviceMetricsOverride",
            width=genislik,
            height=yukseklik,
            deviceScaleFactor=1,
            mobile=genislik < 768,
        )

    def git(self, url: str, bekle: float = 1.5) -> None:
        self("Page.navigate", url=url)
        for _ in range(100):
            time.sleep(0.1)
            if self.js("document.readyState") == "complete":
                break
        time.sleep(bekle)  # sayfa betiklerinin API yanıtları

    def goruntu(self, ad: str) -> str:
        veri = self("Page.captureScreenshot", format="png")["data"]
        (CIKTI / f"{ad}.png").write_bytes(base64.b64decode(veri))
        return f"{ad}.png"


def giris(cdp: Cdp, url: str, email: str, parola: str) -> str:
    cdp("Network.clearBrowserCookies")
    cdp.git(url + "/giris", bekle=0.3)
    yanit = cdp.js(
        f"fetch('/auth/login',{{method:'POST',headers:{{'content-type':'application/json'}},"
        f"body:JSON.stringify({{email:{json.dumps(email)},password:{json.dumps(parola)}}})}})"
        ".then(r=>r.json())"
    )
    return yanit["homePath"]


def yatay(cdp: Cdp) -> dict[str, object]:
    return cdp.js(
        "({path: location.pathname, sw: document.documentElement.scrollWidth, "
        "cw: document.documentElement.clientWidth})"
    )


def tc_s_15(cdp: Cdp, url: str, parolalar: dict[str, str], ctx: dict) -> list[dict]:
    ekranlar = {
        None: ["/", "/giris", "/kayit", "/kvkk-aydinlatma"],
        DANISAN: [
            "/bugun",
            "/besin-ekle",
            "/fotograf-tara",
            "/su-hedefi",
            "/egzersiz",
            "/son-7-gun",
            "/profil",
            "/uzmanlar",
            f"/uzmanlar/{ctx['uzman']}",
            "/aboneliklerim",
            f"/oda/{ctx['oda']}",
            "/topluluk",
            "/nasil-kullanilir",
        ],
        UZMAN: ["/danisanlarim", "/profil", f"/oda/{ctx['oda']}", "/topluluk", "/nasil-kullanilir"],
        ADMIN: ["/bekleyen-basvurular", "/yonetim", "/nasil-kullanilir"],
    }
    sonuc = []
    for kim, yollar in ekranlar.items():
        if kim is None:
            cdp("Network.clearBrowserCookies")
        else:
            giris(cdp, url, kim, parolalar[kim])
        for yol in yollar:
            for genislik in GENISLIKLER:
                cdp.boyut(genislik, 800)
                cdp.git(url + yol)
                olcum = yatay(cdp)
                rol = (kim or "oturumsuz").split("@")[0]
                sayfa = yol.strip("/").replace("/", "_") or "tanitim"
                ad = f"tc_s_15_{rol}_{sayfa}_{genislik}"
                sonuc.append(
                    {
                        "rol": kim or "oturumsuz",
                        "istenen": yol,
                        "genislik": genislik,
                        **olcum,
                        "gecti": olcum["sw"] <= olcum["cw"],
                        "goruntu": cdp.goruntu(ad),
                    }
                )
    return sonuc


def tc_s_16(cdp: Cdp, url: str, parolalar: dict[str, str]) -> dict:
    giris(cdp, url, DANISAN, parolalar[DANISAN])
    cdp.boyut(360, 640)
    cdp.git(url + "/bugun")
    olcum = cdp.js("""(() => { const h = innerHeight, w = innerWidth;
      return ['su-ekle', 'fotografi-tara'].map(id => { const e = document.getElementById(id);
        const r = e.getBoundingClientRect(); return {id, metin: e.textContent.trim(),
        top: Math.round(r.top), bottom: Math.round(r.bottom), gorunur: e.offsetParent !== null,
        ekranda: r.top >= 0 && r.bottom <= h && r.left >= 0 && r.right <= w}; }); })()""")
    return {
        "gorunum": "360x640",
        "dugmeler": olcum,
        "scrollY": cdp.js("scrollY"),
        "gecti": all(d["gorunur"] and d["ekranda"] for d in olcum)
        and [d["metin"] for d in olcum][1] == "Fotoğrafı Tara",  # UI-03 adı (BUG-009)
        "goruntu": cdp.goruntu("tc_s_16_bugun_360x640"),
    }


_HATALAR = """(() => [...document.querySelectorAll('.field-error')].map(e => {
  const alan = e.getAttribute('data-alan');
  const girdi = (alan && document.querySelector(`[name="${alan}"]`))
    || document.querySelector(`[aria-describedby="${e.id}"]`);
  const kap = girdi && girdi.closest('.form-field');
  return {alan, mesaj: e.textContent, yaninda: !!kap && kap.contains(e),
          aria: girdi && girdi.getAttribute('aria-describedby') === e.id}; }))()"""


def _doldur(alanlar: dict[str, str]) -> str:
    return ";".join(
        f"document.querySelector('[name=\"{k}\"]').value={json.dumps(v)}"
        for k, v in alanlar.items()
    )


def tc_s_17(cdp: Cdp, url: str, parolalar: dict[str, str]) -> dict:
    cdp("Network.clearBrowserCookies")
    cdp.boyut(360, 900)
    cdp.git(url + "/kayit")
    cdp.js(
        _doldur(
            {
                "fullName": "   ",
                "email": "gecersiz-eposta",
                "password": "123",
                "birthDate": "2015-01-01",
                "heightCm": "99",
                "weightKg": "29",
            }
        )
        + ";document.getElementById('passwordConfirm').value='123'"
        + ";document.querySelector('form').requestSubmit()"
    )
    time.sleep(1.5)
    kayit = {"hatalar": cdp.js(_HATALAR), "goruntu": cdp.goruntu("tc_s_17_kayit_360")}
    giris(cdp, url, DANISAN, parolalar[DANISAN])
    cdp.git(url + "/profil")
    cdp.js(
        _doldur({"heightCm": "251", "weightKg": "300.5"})
        + ";document.querySelector('form').requestSubmit()"
    )
    time.sleep(1.5)
    profil = {"hatalar": cdp.js(_HATALAR), "goruntu": cdp.goruntu("tc_s_17_profil_360")}
    turkce = all(
        any(c in h["mesaj"] for c in "çğıöşüÇĞİÖŞÜ") or h["mesaj"].endswith(".")
        for f in (kayit, profil)
        for h in f["hatalar"]
    )
    hepsi = kayit["hatalar"] + profil["hatalar"]
    return {
        "kayit": kayit,
        "profil": profil,
        "gecti": bool(kayit["hatalar"])
        and bool(profil["hatalar"])
        and turkce
        and all(h["yaninda"] for h in hepsi),
    }


def tc_s_18(cdp: Cdp, url: str, parolalar: dict[str, str]) -> dict:
    hedef = giris(cdp, url, ADMIN, parolalar[ADMIN])
    cdp.boyut(1280, 800)
    cdp.git(url + hedef, bekle=2)
    bilgi = cdp.js("""(async () => { const a = [...document.querySelectorAll('a')]
        .find(x => x.href.includes('/documents/') || x.href.includes('/belge'));
      const r = a ? await fetch(a.href) : null;
      return {path: location.pathname, baslik: document.querySelector('h1')?.textContent,
        belge: a ? a.href.replace(location.origin, '') : null, belge_kod: r && r.status,
        belge_tur: r && r.headers.get('content-type')}; })()""")
    return {
        "homePath": hedef,
        **bilgi,
        "goruntu": cdp.goruntu("tc_s_18_admin_1280"),
        "gecti": hedef == "/bekleyen-basvurular"
        and bilgi["path"] == "/bekleyen-basvurular"
        and bilgi["belge_kod"] == 200
        and "pdf" in (bilgi["belge_tur"] or ""),
    }


def tc_s_19(cdp: Cdp, url: str, parolalar: dict[str, str], dolu_id: int) -> dict:
    giris(cdp, url, DANISAN, parolalar[DANISAN])
    say = "fetch('/me/subscriptions').then(r=>r.json()).then(b=>b.subscriptions.length)"
    once = cdp.js(say)
    sonuclar = {}
    for genislik in GENISLIKLER:
        cdp.boyut(genislik, 800)
        cdp.git(url + f"/uzmanlar/{dolu_id}")
        durum = cdp.js("""(() => { const b = document.getElementById('abone-ol');
          const k = document.getElementById('kontenjan-dolu'); b.click();
          return {abone_pasif: b.disabled, abone_gorunur: !b.hidden, kontenjan: k.textContent,
                  kontenjan_gorunur: !k.hidden,
                  odeme_acildi: !document.getElementById('odeme-paneli').hidden}; })()""")
        time.sleep(1)
        sonuclar[genislik] = {**durum, "goruntu": cdp.goruntu(f"tc_s_19_kontenjan_dolu_{genislik}")}
    sonra = cdp.js(say)
    return {
        "uzman_id": dolu_id,
        "abonelik_once": once,
        "abonelik_sonra": sonra,
        **{str(k): v for k, v in sonuclar.items()},
        "gecti": once == sonra
        and all(
            v["abone_pasif"]
            and v["abone_gorunur"]
            and v["kontenjan_gorunur"]
            and not v["odeme_acildi"]
            and v["kontenjan"] == "Kontenjan dolu"
            for v in sonuclar.values()
        ),
    }


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", required=True)
    parser.add_argument("--port", type=int, default=9333)
    args = parser.parse_args()
    parolalar = {
        DANISAN: os.environ["UI_DEMO_PAROLA"],
        UZMAN: os.environ["UI_DEMO_PAROLA"],
        ADMIN: os.environ["UI_ADMIN_PAROLA"],
    }
    CIKTI.mkdir(parents=True, exist_ok=True)
    profil = Path(tempfile.mkdtemp(prefix="fitdenge_cdp_"))
    chrome = next(p for p in CHROME if Path(p).exists() or shutil.which(p))
    surec = subprocess.Popen(
        [
            chrome,
            "--headless=new",
            f"--remote-debugging-port={args.port}",
            f"--user-data-dir={profil}",
            "--no-first-run",
            "--hide-scrollbars",
            "about:blank",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        for _ in range(50):
            try:
                httpx.get(f"http://127.0.0.1:{args.port}/json/version", timeout=1)
                break
            except httpx.HTTPError:
                time.sleep(0.2)
        cdp = Cdp(args.port)
        cdp("Page.enable")
        giris(cdp, args.url, DANISAN, parolalar[DANISAN])
        ctx = cdp.js("""(async () => { const s = await (await fetch('/me/subscriptions')).json();
          const e = await (await fetch('/experts')).json();
          return {oda: s.subscriptions.find(x => x.roomId).roomId, uzman: e.experts[0].id,
                  dolu: e.experts.find(x => x.isFull).id}; })()""")
        kanit = {
            "url": "yerel geçici demo sunucusu (seed --demo)",
            "tarayici": cdp.js("navigator.userAgent"),
            "baglam": ctx,
            "TC-S-15": tc_s_15(cdp, args.url, parolalar, ctx),
            "TC-S-16": tc_s_16(cdp, args.url, parolalar),
            "TC-S-17": tc_s_17(cdp, args.url, parolalar),
            "TC-S-18": tc_s_18(cdp, args.url, parolalar),
            "TC-S-19": tc_s_19(cdp, args.url, parolalar, ctx["dolu"]),
        }
    finally:
        surec.terminate()
        surec.wait(timeout=15)
        shutil.rmtree(profil, ignore_errors=True)
    s15 = kanit["TC-S-15"]
    ozet = {
        "TC-S-15": f"{sum(r['gecti'] for r in s15)}/{len(s15)} ölçüm yatay kaydırmasız",
        **{k: kanit[k]["gecti"] for k in ("TC-S-16", "TC-S-17", "TC-S-18", "TC-S-19")},
    }
    kanit["ozet"] = ozet
    (CIKTI / "kanit.json").write_text(
        json.dumps(kanit, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(ozet, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
