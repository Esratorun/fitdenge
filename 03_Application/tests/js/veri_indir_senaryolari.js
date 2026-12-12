/*
 * FR-21 (CR-01) "Verilerimi indir" arayüz senaryoları – UI-04, NFR-05, NFR-06, V-56..V-60.
 *
 * Gerçek profil.html'in ağacı sahte DOM'a kurulur; gerçek api.js, veri-indir.js ve hesap.js
 * çalıştırılır, API sahte fetch ile yanıtlanır. Sonuçlar JSON olarak yazılır; denetim
 * tests/integration/test_ui_veri_indir.py içindedir. Gerçek tarayıcı denemesinin (360/1280 px)
 * yerine geçmez. Kullanım: node veri_indir_senaryolari.js <static/js klasörü> <profil.html>
 */
"use strict";

var fs = require("fs");
var dom = require("./sahte_dom");

var jsDir = process.argv[2];
var HTML = fs.readFileSync(process.argv[3], "utf8");
var SCRIPTS = ["api.js", "veri-indir.js", "hesap.js"];
var USER_ME = { role: "USER", homePath: "/bugun", fullName: "Ayşe Deneme", email: "a@ornek.com",
  birthDate: "1990-01-01", heightCm: 170, weightKg: "65.0" };
var DIETITIAN_ME = Object.assign({}, USER_ME, { role: "DIETITIAN", homePath: "/danisanlarim" });
var FILE_NAME = "fitdenge_verilerim_20261208.csv";

function csvResponse() {
  return {
    ok: true,
    status: 200,
    headers: { get: function (name) {
      return name === "Content-Disposition" ? 'attachment; filename="' + FILE_NAME + '"' : null;
    } },
    blob: function () { return Promise.resolve({ type: "text/csv" }); },
  };
}

function errorResponse(status, code, message, fieldErrors) {
  var body = { code: code, message: message, fieldErrors: fieldErrors || {} };
  return {
    ok: false,
    status: status,
    headers: { get: function () { return null; } },
    json: function () { return Promise.resolve(body); },
    text: function () { return Promise.resolve(JSON.stringify(body)); },
  };
}

async function open(me, exportResponse) {
  var document = new dom.Document();
  dom.parseHtml(document, HTML);
  var nav = document.createElement("nav");
  nav.id = "app-nav";
  document.body.append(nav);
  var calls = [];
  var downloads = [];
  var revoked = [];
  // Gerçek tarayıcıdaki <a download>.click() yerine indirme kaydı.
  Object.getPrototypeOf(document.createElement("a")).click = function () {
    downloads.push({ href: this.href, download: this.download });
  };
  function fetch(url) {
    if (url === "/me") return Promise.resolve(dom.jsonResponse(200, me));
    calls.push(url);
    return Promise.resolve(exportResponse());
  }
  var url = {
    createObjectURL: function () { return "blob:fitdenge/1"; },
    revokeObjectURL: function (href) { revoked.push(href); },
  };
  var context = dom.runScripts(document, fetch, jsDir, SCRIPTS,
    { pathname: "/profil", globals: { URL: url } });
  await dom.wait(30);
  return { document: document, calls: calls, downloads: downloads, revoked: revoked, context: context };
}

function byId(page, id) {
  return page.document.getElementById(id);
}

async function submit(page, values) {
  var form = byId(page, "veri-indir-formu");
  Object.keys(values || {}).forEach(function (name) { form.elements[name].value = values[name]; });
  form.dispatch("submit");
  await dom.wait(30);
  return form;
}

function state(page, form) {
  var result = byId(page, "veri-indir-sonuc");
  return { istekler: page.calls, indirilen: page.downloads, iptal: page.revoked,
    sonuc: result.textContent, sinif: result.className, alanHatalari: dom.fieldErrors(form),
    yonlendirme: page.context.assigned || null };
}

// --- FR-21: danışan tüm kayıtlarını indirir (tarih yok) -----------------------------------------
async function allScenario() {
  var page = await open(USER_ME, csvResponse);
  var out = { bolumGizli: byId(page, "veri-indir-bolumu").hidden };
  return Object.assign(out, state(page, await submit(page)));
}

// --- V-56: tarih aralığı sorguya eklenir ---------------------------------------------------------
async function rangeScenario() {
  var page = await open(USER_ME, csvResponse);
  return state(page, await submit(page, { startDate: "2026-12-01", endDate: "2026-12-07" }));
}

// --- V-56: başlangıç > bitiş → 400, mesaj alanın yanında (UI-04) ---------------------------------
async function invalidRangeScenario() {
  var page = await open(USER_ME, function () {
    return errorResponse(400, "VALIDATION_ERROR", "Lütfen hatalı alanları düzeltin.",
      { startDate: "Başlangıç tarihi bitiş tarihinden sonra olamaz" });
  });
  return state(page, await submit(page, { startDate: "2026-12-08", endDate: "2026-12-01" }));
}

// --- V-60: kayıt yok → 404 NO_RECORDS, mesaj düğmenin altında, dosya inmez -----------------------
async function emptyScenario() {
  var page = await open(USER_ME, function () {
    return errorResponse(404, "NO_RECORDS", "Seçilen aralıkta indirilecek kayıt bulunamadı");
  });
  return state(page, await submit(page));
}

// --- NFR-05: oturum ortada sona ererse /giris ----------------------------------------------------
async function expiredScenario() {
  var page = await open(USER_ME, function () {
    return errorResponse(401, "UNAUTHORIZED", "Bu işlem için giriş yapmalısınız.");
  });
  return state(page, await submit(page));
}

// --- FR-21: uzman profilinde bölüm görünmez --------------------------------------------------------
async function expertScenario() {
  var page = await open(DIETITIAN_ME, csvResponse);
  return { bolumGizli: byId(page, "veri-indir-bolumu").hidden, istekler: page.calls };
}

(async function main() {
  var out = {
    tumu: await allScenario(),
    aralik: await rangeScenario(),
    gecersizAralik: await invalidRangeScenario(),
    bos: await emptyScenario(),
    oturumBitti: await expiredScenario(),
    uzman: await expertScenario(),
  };
  process.stdout.write(JSON.stringify(out));
})().catch(function (error) {
  process.stderr.write(String(error && error.stack ? error.stack : error));
  process.exit(1);
});
