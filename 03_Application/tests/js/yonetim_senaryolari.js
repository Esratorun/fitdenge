/*
 * FR-20 admin kullanıcı yönetimi arayüz senaryoları – UI-02, UI-04, NFR-05, NFR-06, V-49, V-50.
 *
 * Gerçek yonetim.html'in <main> ağacı sahte DOM'a kurulur; gerçek api.js, hesap.js ve yonetim.js
 * çalıştırılır, API sahte fetch ile yanıtlanır. Sonuçlar JSON olarak yazılır; denetim
 * tests/integration/test_ui_yonetim_sayfasi.py içindedir. Gerçek tarayıcı denemesinin
 * (360/1280 px) yerine geçmez. Kullanım: node yonetim_senaryolari.js <static/js klasörü> <yonetim.html>
 */
"use strict";

var fs = require("fs");
var dom = require("./sahte_dom");

var jsDir = process.argv[2];
var HTML = fs.readFileSync(process.argv[3], "utf8");
var SCRIPTS = ["api.js", "hesap.js", "yonetim.js"];
var ADMIN_ME = { role: "ADMIN", homePath: "/bekleyen-basvurular" };
var PASSWORD = "Yeni2026sifre";

function user(id, name, role, active, applicationStatus) {
  return { id: id, fullName: name, email: "kisi" + id + "@ornek.com", role: role, active: active,
    applicationStatus: applicationStatus || null, createdAt: "2026-12-0" + id + "T10:00:00+03:00" };
}

var PAGE1 = { users: [user(4, "Ali <b>Veli</b>", "USER", true), user(3, "Can Koç", "COACH", true, "APPROVED"),
  user(2, "Pasif Kişi", "USER", false)], nextBefore: 2 };
var PAGE2 = { users: [user(1, "İlk Kişi", "DIETITIAN", true, "PENDING")], nextBefore: null };
var DETAIL = Object.assign({}, user(3, "Can Koç", "COACH", true, "APPROVED"), {
  birthDate: "1990-01-01", heightCm: 180, weightKg: "75.0",
  profile: { specialtyDescription: "Fitness", bio: "Özgeçmiş", monthlyFee: "600.00" },
});

function apiError(status, code, message, fieldErrors) {
  return [status, { code: code, message: message, fieldErrors: fieldErrors || {} }];
}

/** Sahte API: "YÖNTEM yol" → yanıt ya da sırayla tüketilen yanıt listesi. */
function fakeApi(routes, me) {
  var calls = [];
  function fetch(url, options) {
    var method = (options && options.method) || "GET";
    if (url === "/me") return Promise.resolve(dom.jsonResponse(200, me));
    calls.push(method + " " + url + (options && options.body ? " " + options.body : ""));
    var route = routes[method + " " + url];
    if (route && Array.isArray(route[0])) {
      route = route.length > 1 ? route.shift() : route[0];
    }
    route = route || [404, { code: "NOT_FOUND", message: "Bulunamadı", fieldErrors: {} }];
    return Promise.resolve(dom.jsonResponse(route[0], route[1]));
  }
  return { fetch: fetch, calls: calls };
}

async function open(routes, me, pathname) {
  var document = new dom.Document();
  dom.parseHtml(document, HTML);
  var nav = document.createElement("nav");
  nav.id = "app-nav";
  document.body.append(nav);
  var api = fakeApi(routes, me || ADMIN_ME);
  var context = dom.runScripts(document, api.fetch, jsDir, SCRIPTS, { pathname: pathname || "/yonetim" });
  await dom.wait(30);
  return { document: document, api: api, context: context };
}

function byId(page, id) {
  return page.document.getElementById(id);
}

function rows(page) {
  return byId(page, "kullanici-listesi").children.map(function (row) {
    var value = function (name) { return row.querySelector("[data-kullanici=" + name + "]"); };
    return { ad: value("fullName").textContent, rol: value("role").textContent,
      durum: value("status").textContent, tarih: value("createdAt").textContent,
      islemGizli: value("actions").hidden };
  });
}

function rowButton(page, id, action) {
  return page.document.querySelector("[data-kullanici-id=" + id + "]").querySelector("[data-islem=" + action + "]");
}

function lastCall(page, prefix) {
  return page.api.calls.filter(function (c) { return c.indexOf(prefix) === 0; }).pop() || null;
}

function body(call) {
  return JSON.parse(call.split(" ").slice(2).join(" "));
}

// --- Liste, filtre, sayfalama, menü ---------------------------------------------------------
async function listScenario() {
  var page = await open({
    "GET /admin/users": [200, PAGE1],
    "GET /admin/users?before=2": [200, PAGE2],
    "GET /admin/users?q=ali%20veli&role=COACH&status=PASSIVE": [200, { users: [], nextBefore: null }],
  });
  var out = { ilk: rows(page), dahaFazlaGizli: byId(page, "daha-fazla").hidden,
    menu: byId(page, "app-nav").querySelectorAll("a").map(function (a) { return a.textContent; }),
    not: byId(page, "sifre-notu").textContent };
  byId(page, "daha-fazla").dispatch("click");
  await dom.wait(20);
  out.ikinci = rows(page).map(function (r) { return r.ad; });
  out.ikinciDahaFazlaGizli = byId(page, "daha-fazla").hidden;
  var form = byId(page, "filtre-formu");
  form.elements.q.value = " ali veli ";
  form.elements.role.value = "COACH";
  form.elements.status.value = "PASSIVE";
  form.dispatch("submit");
  await dom.wait(20);
  out.filtreIstegi = lastCall(page, "GET /admin/users");
  out.bos = { liste: rows(page).length, mesajGizli: byId(page, "bos-liste").hidden };
  return out;
}

// --- Ekle (V-49): uzman alanları, alan hatası, başarı ----------------------------------------
async function createScenario() {
  var page = await open({
    "GET /admin/users": [200, PAGE1],
    "POST /admin/users": [
      apiError(400, "VALIDATION_ERROR", "Gönderilen bilgiler geçersiz.", { bio: "Özgeçmiş 50-1000 karakter olmalı" }),
      [201, DETAIL],
    ],
  });
  byId(page, "yeni-hesap").dispatch("click");
  var form = byId(page, "hesap-formu");
  var out = { baslik: byId(page, "hesap-baslik").textContent, bolumGizli: byId(page, "hesap-bolumu").hidden,
    uzmanGizliBaslangic: byId(page, "uzman-alanlari").hidden };
  var values = { role: "COACH", fullName: "Can Koç", email: "can@ornek.com", password: PASSWORD,
    birthDate: "1990-01-01", heightCm: "180", weightKg: "75", specialtyDescription: "Fitness",
    bio: "kısa", monthlyFee: "600" };
  Object.keys(values).forEach(function (name) { form.elements[name].value = values[name]; });
  form.elements.role.dispatch("change");
  form.elements.kvkkConsent.checked = true;
  out.uzmanGizliKocta = byId(page, "uzman-alanlari").hidden;
  form.dispatch("submit");
  await dom.wait(20);
  out.ilkIstek = body(lastCall(page, "POST /admin/users"));
  out.alanHatalari = dom.fieldErrors(form);
  out.bolumAcik = !byId(page, "hesap-bolumu").hidden;
  form.elements.bio.value = "Yeterince uzun bir özgeçmiş metni burada yer alıyor; elli karakteri geçer.";
  form.dispatch("submit");
  await dom.wait(20);
  out.sonra = { bolumGizli: byId(page, "hesap-bolumu").hidden, sonuc: byId(page, "islem-sonuc").textContent,
    listeYenilendi: page.api.calls.filter(function (c) { return c === "GET /admin/users"; }).length };
  return out;
}

// --- Düzenle: rol / şifre / KVKK gönderilmez; 409 e-posta alanın yanında --------------------
async function editScenario() {
  var page = await open({
    "GET /admin/users": [200, PAGE1],
    "GET /admin/users/3": [200, DETAIL],
    "PUT /admin/users/3": apiError(409, "EMAIL_TAKEN", "Bu e-posta zaten kayıtlı", { email: "Bu e-posta zaten kayıtlı" }),
  });
  rowButton(page, 3, "edit").dispatch("click");
  await dom.wait(20);
  var form = byId(page, "hesap-formu");
  var out = { baslik: byId(page, "hesap-baslik").textContent, ucret: form.elements.monthlyFee.value,
    ad: form.elements.fullName.value, uzmanGizli: byId(page, "uzman-alanlari").hidden,
    yalnizEkleGizli: form.querySelectorAll("[data-yalniz-ekle]").map(function (n) { return n.hidden; }) };
  form.elements.email.value = "var@ornek.com";
  form.dispatch("submit");
  await dom.wait(20);
  out.istek = body(lastCall(page, "PUT /admin/users/3"));
  out.alanHatalari = dom.fieldErrors(form);
  return out;
}

// --- Şifre ata (V-50) ve Sil (onay penceresi, 409) ------------------------------------------
async function passwordAndDeleteScenario() {
  var page = await open({
    "GET /admin/users": [200, PAGE1],
    "PUT /admin/users/4/password": [204, null],
    "DELETE /admin/users/3": apiError(409, "ACTIVE_SUBSCRIPTION", "Aktif aboneliği olan hesap silinemez"),
    "DELETE /admin/users/4": [200, user(4, "Ali Veli", "USER", false)],
  });
  rowButton(page, 4, "password").dispatch("click");
  var form = byId(page, "sifre-formu");
  var out = { sifreBaslik: byId(page, "sifre-baslik").textContent };
  form.elements.password.value = PASSWORD;
  form.dispatch("submit");
  await dom.wait(20);
  out.sifreIstegi = lastCall(page, "PUT /admin/users/4/password");
  out.sifreSonrasi = { alan: form.elements.password.value, bolumGizli: byId(page, "sifre-bolumu").hidden,
    sonuc: byId(page, "islem-sonuc").textContent,
    sayfadaSifre: page.document.body.textContent.indexOf(PASSWORD) !== -1 };

  rowButton(page, 3, "delete").dispatch("click");
  out.vazgecSorusu = await dom.answerDialog(page.document, false);
  out.vazgecSonrasiSilme = lastCall(page, "DELETE");
  rowButton(page, 3, "delete").dispatch("click");
  await dom.answerDialog(page.document, true);
  await dom.wait(20);
  out.cakisma = { istek: lastCall(page, "DELETE"), hata: byId(page, "liste-hata").textContent,
    hataGizli: byId(page, "liste-hata").hidden };
  rowButton(page, 4, "delete").dispatch("click");
  await dom.answerDialog(page.document, true);
  await dom.wait(20);
  out.silindi = { sonuc: byId(page, "islem-sonuc").textContent, hataGizli: byId(page, "liste-hata").hidden };
  return out;
}

// --- UI-02: admin dışı rol /yonetim'i açarsa kendi hedef sayfasına gider ---------------------
async function redirectScenario() {
  var out = {};
  var roles = { USER: "/bugun", DIETITIAN: "/danisanlarim", COACH: "/basvuru-durumu" };
  for (var role in roles) {
    var page = await open({}, { role: role, homePath: roles[role] });
    out[role] = page.context.assigned || null;
  }
  return out;
}

(async function main() {
  var out = {
    liste: await listScenario(),
    ekle: await createScenario(),
    duzenle: await editScenario(),
    sifreVeSil: await passwordAndDeleteScenario(),
    yonlendirme: await redirectScenario(),
  };
  process.stdout.write(JSON.stringify(out));
})().catch(function (error) {
  process.stderr.write(String(error && error.stack ? error.stack : error));
  process.exit(1);
});
