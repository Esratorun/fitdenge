/*
 * M4 arayüz senaryoları – UI-02, UI-04, FR-09, V-04, V-25, AC-06.1, AC-06.3, UC-03 4a, NFR-05.
 *
 * Gerçek api.js, hesap.js ve uzman.js sahte DOM'da (sahte_dom.js) çalıştırılır; API sahte fetch
 * ile yanıtlanır. Sonuçlar JSON olarak yazılır; denetim tests/integration/test_ui_uzman_sayfalari.py
 * içindedir. Gerçek tarayıcı denemesinin (360/1280 px, belge yükleme) yerine geçmez.
 * Kullanım: node uzman_senaryolari.js <static/js klasörü>
 */
"use strict";

var dom = require("./sahte_dom");

var jsDir = process.argv[2];
var SCRIPTS = ["api.js", "hesap.js", "uzman.js"];

function FakeFormData() {
  this.entries = [];
}
FakeFormData.prototype.append = function (name, value, filename) {
  this.entries.push(filename === undefined ? [name, value] : [name, "dosya:" + filename]);
};

function page(document, attrs, children) {
  Object.keys(attrs).forEach(function (k) { document.body.setAttribute(k, attrs[k]); });
  document.body.append(dom.el(document, "main", { id: "app-main" }, children));
}

// --- Rol sayfası yönlendirmesi (UI-02, V-04; PR #3 notu 4) --------------------------------
async function redirect(me, pathname) {
  var document = new dom.Document();
  page(document, { "data-page": "korumali" }, []);
  function fetch(url) {
    if (url === "/me") return Promise.resolve(dom.jsonResponse(200, me));
    return Promise.resolve(dom.jsonResponse(403, { code: "FORBIDDEN", message: "Bu işlem için yetkiniz yok." }));
  }
  var context = dom.runScripts(document, fetch, jsDir, ["api.js", "hesap.js"], { pathname: pathname });
  await dom.wait(20);
  return context.assigned || null;
}

async function redirectScenario() {
  var user = { role: "USER", homePath: "/bugun" };
  var pending = { role: "DIETITIAN", homePath: "/basvuru-durumu" };
  var approved = { role: "COACH", homePath: "/danisanlarim" };
  var admin = { role: "ADMIN", homePath: "/bekleyen-basvurular" };
  return {
    kullaniciBekleyenBasvurular: await redirect(user, "/bekleyen-basvurular"),
    kullaniciDanisanlarim: await redirect(user, "/danisanlarim"),
    kullaniciYenidenBasvuru: await redirect(user, "/yeniden-basvuru"),
    bekleyenUzmanDanisanlarim: await redirect(pending, "/danisanlarim"),
    bekleyenUzmanBekleyenBasvurular: await redirect(pending, "/bekleyen-basvurular"),
    bekleyenUzmanBasvuruDurumu: await redirect(pending, "/basvuru-durumu"),
    bekleyenUzmanYenidenBasvuru: await redirect(pending, "/yeniden-basvuru"),
    onayliUzmanBasvuruDurumu: await redirect(approved, "/basvuru-durumu"),
    onayliUzmanDanisanlarim: await redirect(approved, "/danisanlarim"),
    adminDanisanlarim: await redirect(admin, "/danisanlarim"),
    adminBugun: await redirect(admin, "/bugun"),
    adminYenidenBasvuru: await redirect(admin, "/yeniden-basvuru"),
  };
}

// --- Kayıt: uzman alanları ve multipart gövde (FR-09, BR-09) -------------------------------
function field(document, tag, name, attrs) {
  return dom.el(document, "div", { class: "form-field" }, [
    dom.el(document, tag, Object.assign({ id: name, name: name }, attrs || {})),
  ]);
}

async function register(role) {
  var document = new dom.Document();
  var el = function (tag, attrs, children) { return dom.el(document, tag, attrs, children); };
  var expert = el("fieldset", { id: "uzman-alanlari", hidden: "" }, [
    field(document, "input", "specialtyDescription"),
    field(document, "textarea", "bio"),
    field(document, "input", "monthlyFee"),
    field(document, "input", "documents", { type: "file" }),
  ]);
  var form = el("form", { id: "kayit-formu" }, [
    field(document, "input", "fullName"),
    field(document, "select", "role"),
    expert,
    field(document, "input", "kvkkConsent", { type: "checkbox" }),
    el("button", { type: "submit" }),
  ]);
  page(document, { "data-page": "kayit", "data-uzman": "kayit" }, [form]);
  var f = form.elements;
  f.fullName.value = "Deniz Deneme";
  f.kvkkConsent.checked = true;
  f.specialtyDescription.value = "Spor beslenmesi";
  f.bio.value = "Özgeçmiş metni";
  f.monthlyFee.value = "750.50";
  f.documents.files = [{ name: "diploma.pdf" }, { name: "sertifika.png" }];
  var sent = null;
  function fetch(url, options) {
    if (url === "/me") return Promise.resolve(dom.jsonResponse(401, { code: "UNAUTHORIZED", message: "x" }));
    sent = options.body;
    return Promise.resolve(dom.jsonResponse(201, { homePath: role === "USER" ? "/bugun" : "/basvuru-durumu" }));
  }
  var context = dom.runScripts(document, fetch, jsDir, SCRIPTS, { globals: { FormData: FakeFormData } });
  await dom.wait(20);
  f.role.value = role;
  f.role.dispatch("change");
  var hiddenAfterChange = expert.hidden;
  form.dispatch("submit");
  await dom.wait(20);
  return {
    uzmanAlanlariGizli: hiddenAfterChange,
    multipart: sent instanceof FakeFormData,
    govde: sent instanceof FakeFormData ? sent.entries : JSON.parse(sent),
    gidilen: context.assigned || null,
  };
}

// --- Başvuru durumu (V-04, AC-06.1, UC-03 4a, AC-06.3, V-25) -------------------------------
async function status(data) {
  var document = new dom.Document();
  var el = function (tag, attrs, children) { return dom.el(document, tag, attrs, children); };
  var keys = ["status", "submittedAt", "decidedAt", "rejectionReason", "reapplyDate", "applicationCount"];
  page(document, { "data-page": "korumali", "data-uzman": "basvuru-durumu" }, [
    el("p", { id: "durum-hata", hidden: "" }),
    el("p", { id: "durum-mesaji" }),
    el("dl", { id: "durum-bilgileri", hidden: "" }, keys.map(function (k) { return el("dd", { "data-durum": k }); })),
    el("p", { id: "yeniden-engel", hidden: "" }),
    el("p", { id: "yeniden-baglanti", hidden: "" }),
  ]);
  function fetch(url) {
    if (url === "/me") return Promise.resolve(dom.jsonResponse(200, { role: "DIETITIAN", homePath: "/basvuru-durumu" }));
    return Promise.resolve(dom.jsonResponse(200, data));
  }
  dom.runScripts(document, fetch, jsDir, SCRIPTS, { pathname: "/basvuru-durumu" });
  await dom.wait(20);
  var shown = {};
  document.body.querySelectorAll("[data-durum]").forEach(function (n) { shown[n.getAttribute("data-durum")] = n.textContent; });
  var block = document.getElementById("yeniden-engel");
  return {
    mesaj: document.getElementById("durum-mesaji").textContent,
    alanlar: shown,
    engel: block.hidden ? null : block.textContent,
    yenidenBasvurBaglantisi: !document.getElementById("yeniden-baglanti").hidden,
  };
}

var BASE = {
  submittedAt: "2026-12-01T23:30:00+03:00",
  decidedAt: null,
  rejectionReason: null,
  reapplyDate: null,
  applicationCount: 1,
  maxApplications: 3,
  reapplyBlock: null,
  approvedExpert: false,
  profile: null,
};

async function statusScenario() {
  return {
    bekleyen: await status(Object.assign({}, BASE, {
      status: "PENDING", message: "Başvurunuz incelemede", reapplyBlock: "Başvurunuz incelemede",
    })),
    reddedilenErken: await status(Object.assign({}, BASE, {
      status: "REJECTED", message: null, decidedAt: "2026-12-08T10:00:00+03:00",
      rejectionReason: "Belge okunaklı değil.", reapplyDate: "2026-12-15",
      reapplyBlock: "Yeniden başvuru 15.12.2026 tarihinden itibaren yapılabilir",
    })),
    reddedilenUygun: await status(Object.assign({}, BASE, {
      status: "REJECTED", message: null, decidedAt: "2026-12-01T10:00:00+03:00",
      rejectionReason: "Belge okunaklı değil.", reapplyDate: "2026-12-08", applicationCount: 2,
    })),
    hakBitti: await status(Object.assign({}, BASE, {
      status: "REJECTED", message: null, decidedAt: "2026-11-01T10:00:00+03:00",
      rejectionReason: "Belge okunaklı değil.", reapplyDate: "2026-11-08", applicationCount: 3,
      reapplyBlock: "En fazla 3 başvuru yapılabilir; başvuru hakkınız bitti",
    })),
  };
}

// --- Yeniden başvuru: BR-07 engeli varken form gösterilmez (PR #9 notu 4) -----------------
async function reapplyPage(data) {
  var document = new dom.Document();
  var el = function (tag, attrs, children) { return dom.el(document, tag, attrs, children); };
  var form = el("form", { id: "yeniden-basvuru-formu", hidden: "" }, [
    field(document, "input", "specialtyDescription"),
    field(document, "textarea", "bio"),
    field(document, "input", "monthlyFee"),
    field(document, "input", "documents", { type: "file" }),
    el("button", { type: "submit" }),
  ]);
  page(document, { "data-page": "korumali", "data-uzman": "yeniden-basvuru" }, [form]);
  function fetch(url) {
    if (url === "/me") return Promise.resolve(dom.jsonResponse(200, { role: "DIETITIAN", homePath: "/basvuru-durumu" }));
    return Promise.resolve(dom.jsonResponse(200, data));
  }
  var context = dom.runScripts(document, fetch, jsDir, SCRIPTS, { pathname: "/yeniden-basvuru" });
  await dom.wait(20);
  return { formGizli: form.hidden, gidilen: context.assigned || null, ucret: form.elements.monthlyFee.value };
}

async function reapplyScenario() {
  var profile = { specialtyDescription: "Klinik beslenme", bio: "x".repeat(60), monthlyFee: "750.00" };
  return {
    bekleyen: await reapplyPage(Object.assign({}, BASE, {
      status: "PENDING", reapplyBlock: "İncelemede bir başvurunuz var; yeni başvuru yapılamaz", profile: profile,
    })),
    onayli: await reapplyPage(Object.assign({}, BASE, {
      status: "APPROVED", reapplyBlock: "Başvurunuz onaylandı; yeniden başvuru yapılamaz", profile: profile,
    })),
    reddedilenUygun: await reapplyPage(Object.assign({}, BASE, {
      status: "REJECTED", reapplyDate: "2026-12-08", applicationCount: 2, profile: profile,
    })),
    // PR #12 onay notu 3: BR-07'yi sağlamayan reddedilmiş uzman (AC-06.3, UC-03 2b).
    reddedilenErken: await reapplyPage(Object.assign({}, BASE, {
      status: "REJECTED", reapplyDate: "2026-12-15", applicationCount: 1, profile: profile,
      reapplyBlock: "Yeniden başvuru 15.12.2026 tarihinden itibaren yapılabilir",
    })),
    hakBitti: await reapplyPage(Object.assign({}, BASE, {
      status: "REJECTED", reapplyDate: "2026-11-08", applicationCount: 3, profile: profile,
      reapplyBlock: "En fazla 3 başvuru yapılabilir; başvuru hakkınız bitti",
    })),
  };
}

// --- Danışanlarım: ACTIVE abonelikler ve odaya bağlantı (V-04, V-31, M5) -------------------
async function clientsPage() {
  var document = new dom.Document();
  var el = function (tag, attrs, children) { return dom.el(document, tag, attrs, children); };
  var list = el("ul", { id: "danisan-listesi" });
  page(document, { "data-page": "korumali", "data-uzman": "danisanlarim" }, [
    el("span", { id: "onay-rozeti", hidden: "" }), el("p", { id: "danisan-hata", hidden: "" }),
    el("p", { id: "bos-danisan", hidden: "" }), list,
  ]);
  function fetch(url) {
    if (url === "/me") return Promise.resolve(dom.jsonResponse(200, { role: "DIETITIAN", homePath: "/danisanlarim" }));
    return Promise.resolve(dom.jsonResponse(200, { clients: [{
      clientId: 3, fullName: "Ayşe Deneme", startedAt: "2026-12-08T10:00:00+03:00",
      endsAt: "2027-01-07T10:00:00+03:00", roomId: 9,
    }] }));
  }
  dom.runScripts(document, fetch, jsDir, SCRIPTS, { pathname: "/danisanlarim" });
  await dom.wait(20);
  return list.children.map(function (li) {
    var link = li.querySelector("a");
    return { metin: li.textContent, oda: link ? link.href : null };
  });
}

(async function main() {
  var out = {
    danisanlarim: await clientsPage(),
    yenidenBasvuru: await reapplyScenario(),
    yonlendirme: await redirectScenario(),
    kayitUzman: await register("DIETITIAN"),
    kayitKullanici: await register("USER"),
    basvuruDurumu: await statusScenario(),
  };
  process.stdout.write(JSON.stringify(out));
})().catch(function (error) {
  process.stderr.write(String(error && error.stack ? error.stack : error));
  process.exit(1);
});
