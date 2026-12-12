"""Markdown belgelerinden PDF üretir: STP, Test Design, SRS ekleri (FR-20, FR-21), test raporları, CR,
kod inceleme, statik analiz ve NFR-04 kod incelemesi raporları, bireysel katkılar, yapay zekâ kullanım
beyanı, kalite metrikleri ve V&V özet raporu.

Yöntem: markdown → HTML (tablolar, kod blokları, A4 CSS, sayfa numarası) → yüklü
Google Chrome veya Microsoft Edge ile headless --print-to-pdf. Mermaid diyagramları
mermaid.js (CDN) ile render edilir; render doğrulanamazsa diyagram kodu çıkarılır ve
yerinde yalnızca belgedeki geçiş tablosu kalır.

Kullanım (depo kökünden):
    .venv\\Scripts\\python 02_Test_Planning/source/build_pdfs.py
"""

from __future__ import annotations

import html
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import markdown

HERE = Path(__file__).resolve().parent
OUT_DIR = HERE.parent
DOCS = [
    ("Software_Test_Plan.md", "Software_Test_Plan.pdf", "FitDenge – Yazılım Test Planı"),
    ("Test_Design.md", "Test_Design.pdf", "FitDenge – Test Tasarımı"),
    # FR-20: SRS v1.0 eki; kaynak ve PDF 01_Requirements/ altında (SRS.pdf değişmez).
    ("../../01_Requirements/SRS_Ek_FR-20.md", "../01_Requirements/SRS_Ek_FR-20.pdf",
     "FitDenge – SRS v1.0 Eki: FR-20"),
    # Adım 8-A dinamik test raporları (kaynak build_test_reports.py ile araç çıktısından üretilir).
    ("../../05_Dynamic_Testing/Unit_Test_Report.md", "../05_Dynamic_Testing/Unit_Test_Report.pdf",
     "FitDenge – Birim Testi Raporu"),
    ("../../05_Dynamic_Testing/Integration_Test_Report.md",
     "../05_Dynamic_Testing/Integration_Test_Report.pdf", "FitDenge – Entegrasyon Testi Raporu"),
    ("../../05_Dynamic_Testing/System_Test_Report.md",
     "../05_Dynamic_Testing/System_Test_Report.pdf", "FitDenge – Sistem Testi Raporu"),
    # v1.1 (CR-01): SRS eki FR-21, Change Request ve regresyon raporu.
    ("../../01_Requirements/SRS_Ek_FR-21.md", "../01_Requirements/SRS_Ek_FR-21.pdf",
     "FitDenge – SRS v1.0 Eki: FR-21"),
    ("../../07_Defect_Management/Change_Request.md", "../07_Defect_Management/Change_Request.pdf",
     "FitDenge – Change Request CR-01"),
    ("../../07_Defect_Management/Regression_Test_Report.md",
     "../07_Defect_Management/Regression_Test_Report.pdf", "FitDenge – v1.1 Regresyon Testi Raporu"),
    # Statik doğrulama (yönerge 4.3) ve final değerlendirme belgeleri.
    ("../../04_Static_Verification/Code_Review_Report.md",
     "../04_Static_Verification/Code_Review_Report.pdf", "FitDenge – Kod İnceleme Raporu"),
    ("../../04_Static_Verification/Static_Analysis_Report.md",
     "../04_Static_Verification/Static_Analysis_Report.pdf", "FitDenge – Statik Analiz Raporu"),
    ("../../08_Final_Assessment/Individual_Contributions.md",
     "../08_Final_Assessment/Individual_Contributions.pdf", "FitDenge – Bireysel Katkılar"),
    ("../../08_Final_Assessment/AI_Usage_Declaration.md",
     "../08_Final_Assessment/AI_Usage_Declaration.pdf", "FitDenge – Yapay Zekâ Kullanım Beyanı"),
    # NFR-04 / TC-N-07 kod incelemesi ve final değerlendirme raporları (kalite metrikleri, V&V özeti).
    ("../../04_Static_Verification/NFR-04_Sifre_Kod_Incelemesi.md",
     "../04_Static_Verification/NFR-04_Sifre_Kod_Incelemesi.pdf", "FitDenge – NFR-04 Şifre Saklama Kod İncelemesi"),
    ("../../08_Final_Assessment/Quality_Metrics_Report.md",
     "../08_Final_Assessment/Quality_Metrics_Report.pdf", "FitDenge – Kalite Metrikleri Raporu"),
    ("../../08_Final_Assessment/VV_Summary_Report.md",
     "../08_Final_Assessment/VV_Summary_Report.pdf", "FitDenge – V&V Özet Raporu"),
    # Geçerleme: NFR-07 görev testi sonucu (TC-N-19, Hülya Cerit) ve işveren UAT raporunun ekip eki.
    ("../../06_Validation/NFR-07_Sonuc_Raporu.md", "../06_Validation/NFR-07_Sonuc_Raporu.pdf",
     "FitDenge – NFR-07 Görev Testi Sonuç Raporu"),
    ("../../06_Validation/UAT_Report_Ek.md", "../06_Validation/UAT_Report_Ek.pdf",
     "FitDenge – UAT Raporu Eki (geliştirici ekip)"),
]
# Chrome önce: bu makinede Edge headless modda PDF yazmadan çıkıyor (03.12.2026 denemesi).
BROWSERS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    "google-chrome", "chromium", "msedge",
]
MERMAID_JS = "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js"
VIRTUAL_TIME_MS = "20000"

CSS = """
@page { size: A4; margin: 18mm 14mm 18mm 14mm;
  @bottom-center { content: "Sayfa " counter(page) " / " counter(pages);
                   font: 9pt 'Segoe UI', Arial, sans-serif; color: #555; }
  @top-right { content: "%(title)s"; font: 8pt 'Segoe UI', Arial, sans-serif; color: #888; } }
body { font-family: 'Segoe UI', Arial, sans-serif; font-size: 10pt; line-height: 1.4; color: #111; }
h1 { font-size: 18pt; border-bottom: 2px solid #1F4E78; padding-bottom: 4px; color: #1F4E78; }
h2 { font-size: 14pt; color: #1F4E78; margin-top: 18px; break-after: avoid; }
h3 { font-size: 11.5pt; color: #1F4E78; break-after: avoid; }
table { border-collapse: collapse; width: 100%%; margin: 6px 0 10px; font-size: 8.5pt;
        page-break-inside: auto; }
tr { break-inside: avoid; }
thead { display: table-header-group; }
th { background: #1F4E78; color: #fff; text-align: left; }
th, td { border: 1px solid #9aa9b8; padding: 3px 5px; vertical-align: top; overflow-wrap: break-word; hyphens: manual; }
tr:nth-child(even) td { background: #f3f6f9; }
code { font-family: Consolas, 'Courier New', monospace; font-size: 8.5pt; background: #eef1f4;
       padding: 0 2px; }
pre { background: #eef1f4; padding: 6px; white-space: pre-wrap; font-size: 8.5pt; }
pre code { background: none; }
.mermaid { text-align: center; margin: 8px 0; break-inside: avoid; }
.mermaid svg { max-width: 100%%; height: auto; }
.not { font-style: italic; color: #555; }
"""

MERMAID_BLOCK = re.compile(r'<pre><code class="language-mermaid">(.*?)</code></pre>', re.S)


def find_browser() -> str:
    for cand in BROWSERS:
        path = shutil.which(cand) or (cand if Path(cand).exists() else None)
        if path:
            return path
    raise SystemExit("Edge veya Chrome bulunamadı")


def to_html(md_text: str, title: str, with_mermaid: bool) -> tuple[str, int]:
    body = markdown.markdown(md_text, extensions=["tables", "fenced_code", "sane_lists"])
    count = len(MERMAID_BLOCK.findall(body))
    if with_mermaid:
        body = MERMAID_BLOCK.sub(lambda m: f'<pre class="mermaid">{m.group(1)}</pre>', body)
        script = (f'<script src="{MERMAID_JS}"></script>'
                  '<script>mermaid.initialize({startOnLoad: true, theme: "neutral", '
                  'securityLevel: "strict"});</script>')
    else:
        body = MERMAID_BLOCK.sub('<p class="not">(Durum diyagramı yerine aşağıdaki geçiş '
                                 'tablosu geçerlidir.)</p>', body)
        script = ""
    page = (f'<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8">'
            f"<title>{html.escape(title)}</title><style>{CSS % {'title': title}}</style>"
            f"</head><body>{body}{script}</body></html>")
    return page, count


def run_browser(browser: str, args: list[str], profile: Path) -> subprocess.CompletedProcess:
    base = [browser, "--headless=new", "--disable-gpu", "--no-first-run",
            "--no-default-browser-check", f"--user-data-dir={profile}",
            f"--virtual-time-budget={VIRTUAL_TIME_MS}"]
    return subprocess.run(base + args, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=180)


def rendered_svgs(browser: str, html_file: Path, profile: Path) -> int:
    res = run_browser(browser, ["--dump-dom", html_file.as_uri()], profile)
    return len(re.findall(r'<pre class="mermaid"[^>]*data-processed="true"[^>]*>\s*<svg', res.stdout))


FRONT_MATTER = re.compile(r"\A---\n(.*?)\n---\n", re.S)


def strip_front_matter(md_text: str) -> str:
    """YAML ön bilgisi (NFR-07_Sonuc_Raporu.md) PDF'e ham metin olarak girmesin: title → H1."""
    m = FRONT_MATTER.match(md_text)
    if not m:
        return md_text
    title = re.search(r'^title:\s*"?(.*?)"?\s*$', m.group(1), re.M)
    return (f"# {title.group(1)}\n\n" if title else "") + md_text[m.end():]


def build(browser: str, src: str, dst: str, title: str, work: Path) -> str:
    md_text = strip_front_matter((HERE / src).read_text(encoding="utf-8").replace("\r\n", "\n"))
    page, count = to_html(md_text, title, with_mermaid=True)
    html_file = work / (Path(src).stem + ".html")
    html_file.write_text(page, encoding="utf-8")
    status = "Mermaid yok"
    if count:
        ok = rendered_svgs(browser, html_file, work / "profile")
        if ok == count:
            status = f"Mermaid {ok}/{count} render edildi"
        else:
            page, _ = to_html(md_text, title, with_mermaid=False)
            html_file.write_text(page, encoding="utf-8")
            status = f"Mermaid render edilemedi ({ok}/{count}); geçiş tabloları kaldı"
    out = OUT_DIR / dst
    res = run_browser(browser, ["--no-pdf-header-footer", f"--print-to-pdf={out}",
                                html_file.as_uri()], work / "profile")
    if not out.exists() or out.stat().st_size == 0:
        raise SystemExit(f"{dst} üretilemedi: {res.stderr[-500:]}")
    return status


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    browser = find_browser()
    with tempfile.TemporaryDirectory(prefix="fitdenge_pdf_", ignore_cleanup_errors=True) as tmp:
        work = Path(tmp)
        # İsteğe bağlı bağımsız değişkenler: yalnızca adında bu parçalardan biri geçen PDF'ler
        # üretilir (ör. "Change_Request"); verilmezse hepsi.
        only = sys.argv[1:]
        for src, dst, title in DOCS:
            if only and not any(part in dst for part in only):
                continue
            status = build(browser, src, dst, title, work)
            print(f"{dst} yazıldı ({Path(browser).name}); {status}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
