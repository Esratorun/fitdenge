/*
 * M5 arayüz senaryoları – UI-02, UI-04, FR-11, FR-12, BR-04, BR-05, BR-06, AC-08.2, AC-08.3,
 * UC-04 4a, UC-04 adım 7, V-31, V-32, V-33, NFR-05.
 *
 * Gerçek api.js, hesap.js ve abonelik.js sahte DOM'da (sahte_dom.js) çalıştırılır; API sahte
 * fetch ile yanıtlanır. Sonuçlar JSON olarak yazılır; denetim
 * tests/integration/test_ui_abonelik_sayfalari.py içindedir. Gerçek tarayıcı denemesinin
 * (360/1280 px) yerine geçmez. Kullanım: node abonelik_senaryolari.js <static/js klasörü>
 */
"use strict";

var dom = require("./sahte_dom");

var jsDir = process.argv[2];
var SCRIPTS = ["api.js", "hesap.js", "abonelik.js"];
var CLIENT = { role: "USER", homePath: "/bugun" };

function page(document, key, children) {
  document.body.setAttribute("data-page", "korumali");
  document.body.setAttribute("data-abonelik", key);
  document.body.append(dom.el(document, "main", { id: "app-main" }, children));
}

/** Sahte API: yol → [durum, gövde]; gönderilen istekler kaydedilir. */
function fakeApi(routes, me) {
  var calls = [];
  function fetch(url, options) {
    var method = (options && options.method) || "GET";
    if (url === "/me") return Promise.resolve(dom.jsonResponse(200, me || CLIENT));
    calls.push(method + " " + url + (options && options.body ? " " + options.body : ""));
    var route = routes[method + " " + url] || [404, { code: "NOT_FOUND", message: "Bulunamadı" }];
    return Promise.resolve(dom.jsonResponse(route[0], route[1]));
  }
  return { fetch: fetch, calls: calls };
}

function expert(id, name, role, active) {
  return {
    id: id, fullName: name, role: role, specialtyDescription: "Klinik beslenme",
    bio: "Özgeçmiş", monthlyFee: "750.00", activeClients: active, capacity: 20,
    isFull: active >= 20, approvedBadge: true,
  };
}

// --- Uzmanlar listesi (FR-11, V-15, V-33) ---------------------------------------------------
async function expertList() {
  var document = new dom.Document();
  var el = function (tag, attrs, children) { return dom.el(document, tag, attrs, children); };
  var template = el("template", { id: "uzman-sablonu" }, [
    el("li", { class: "expert-card" }, ["fullName", "role", "specialtyDescription", "bio",
      "monthlyFee", "capacity", "link"].map(function (k) {
      return el(k === "link" ? "a" : "span", { "data-kart": k });
    })),
  ]);
  var select = el("select", { id: "type", name: "type" });
  page(document, "uzmanlar", [
    select, el("p", { id: "liste-hata", hidden: "" }), el("p", { id: "bos-liste", hidden: "" }),
    el("ul", { id: "uzman-listesi" }), template,
  ]);
  var api = fakeApi({
    "GET /experts": [200, { experts: [expert(1, "Ayla", "DIETITIAN", 12), expert(2, "Berk", "COACH", 20)] }],
    "GET /experts?type=COACH": [200, { experts: [] }],
  });
  dom.runScripts(document, api.fetch, jsDir, SCRIPTS, { pathname: "/uzmanlar" });
  await dom.wait(20);
  var list = document.getElementById("uzman-listesi");
  var cards = list.children.map(function (card) {
    var out = {};
    card.querySelectorAll("[data-kart]").forEach(function (n) { out[n.getAttribute("data-kart")] = n.textContent; });
    out.href = card.querySelector("[data-kart=link]").href;
    return out;
  });
  var bosOnce = document.getElementById("bos-liste").hidden;
  select.value = "COACH";
  select.dispatch("change");
  await dom.wait(20);
  return {
    kartlar: cards, bosListeGizliIlk: bosOnce, filtreSonrasiKart: list.children.length,
    bosListeGizliFiltre: document.getElementById("bos-liste").hidden, istekler: api.calls,
  };
}

// --- Uzman profili: ödeme ekranı, Vazgeç, kontenjan, 409 (UC-04, AC-08.2, AC-08.3) ----------
async function profile(data, postStatus, postBody, actions) {
  var document = new dom.Document();
  var el = function (tag, attrs, children) { return dom.el(document, tag, attrs, children); };
  var form = el("form", { id: "odeme-formu" }, [
    el("button", { type: "submit" }), el("button", { type: "button", id: "vazgec" }),
  ]);
  page(document, "uzman-profili", [
    el("h1", { id: "uzman-adi" }), el("span", { id: "onay-rozeti", hidden: "" }),
    el("p", { id: "profil-hata", hidden: "" }),
    el("dl", { id: "profil-bilgileri", hidden: "" }, ["role", "monthlyFee", "capacity"].map(function (k) {
      return el("dd", { "data-profil": k });
    })),
    el("p", { id: "kontenjan-dolu", hidden: "" }), el("button", { id: "abone-ol", hidden: "" }),
    el("section", { id: "odeme-paneli", hidden: "" }, [
      el("dd", { id: "odeme-uzman" }), el("dd", { id: "odeme-tutari" }), form,
    ]),
  ]);
  var routes = { "GET /experts/7": [200, data], "POST /subscriptions": [postStatus, postBody] };
  var api = fakeApi(routes);
  var context = dom.runScripts(document, api.fetch, jsDir, SCRIPTS, { pathname: "/uzmanlar/7" });
  await dom.wait(20);
  var panel = document.getElementById("odeme-paneli");
  var steps = {};
  for (var i = 0; i < actions.length; i += 1) {
    var action = actions[i];
    if (action === "abone") document.getElementById("abone-ol").dispatch("click");
    if (action === "vazgec") document.getElementById("vazgec").dispatch("click");
    if (action === "onayla") form.dispatch("submit");
    await dom.wait(20);
    steps[action + i] = panel.hidden;
  }
  var errors = form.querySelectorAll(".form-error").map(function (n) { return n.textContent; });
  return {
    baslik: document.getElementById("uzman-adi").textContent,
    rozetGizli: document.getElementById("onay-rozeti").hidden,
    kontenjan: document.querySelector("[data-profil=capacity]").textContent,
    tutar: document.getElementById("odeme-tutari").textContent,
    aboneOlPasif: document.getElementById("abone-ol").disabled,
    kontenjanDoluGizli: document.getElementById("kontenjan-dolu").hidden,
    panelGizli: steps, hatalar: errors, istekler: api.calls, gidilen: context.assigned || null,
  };
}

async function profileScenario() {
  var open = expert(7, "Ayla", "DIETITIAN", 12);
  var full = expert(7, "Ayla", "DIETITIAN", 20);
  var conflict = {
    code: "SAME_ROLE_ACTIVE", message: "Aynı anda tek diyetisyen aboneliğiniz olabilir", fieldErrors: {},
  };
  return {
    vazgec: await profile(open, 201, { roomId: 3 }, ["abone", "vazgec"]),
    onay: await profile(open, 201, { id: 5, roomId: 3 }, ["abone", "onayla"]),
    dolu: await profile(full, 201, { roomId: 3 }, ["abone"]),
    cakisma: await profile(open, 409, conflict, ["abone", "onayla"]),
  };
}

// --- Aboneliklerim: iptal onayı (BR-06) -----------------------------------------------------
function subscription(status, refund) {
  return {
    id: 5, status: status, expert: { id: 7, fullName: "Ayla", role: "DIETITIAN" },
    client: { id: 1, fullName: "Ayşe", role: "USER" }, monthlyFee: "750.00",
    startedAt: "2026-12-08T10:00:00+03:00", endsAt: "2027-01-07T10:00:00+03:00",
    cancelledAt: null, refundAmount: refund, roomId: 3, readOnly: status !== "ACTIVE",
  };
}

async function mySubscriptions(answer) {
  var document = new dom.Document();
  var el = function (tag, attrs, children) { return dom.el(document, tag, attrs, children); };
  var keys = ["expert", "status", "startedAt", "endsAt", "monthlyFee", "refundAmount"];
  var template = el("template", { id: "abonelik-sablonu" }, [
    el("li", {}, keys.map(function (k) { return el("dd", { "data-abonelik-alan": k }); }).concat([
      el("a", { "data-abonelik-alan": "room" }), el("button", { "data-abonelik-alan": "cancel", hidden: "" }),
    ])),
  ]);
  page(document, "aboneliklerim", [
    el("p", { id: "iptal-sonuc" }), el("p", { id: "abonelik-hata", hidden: "" }),
    el("p", { id: "bos-abonelik", hidden: "" }), el("ul", { id: "abonelik-listesi" }), template,
  ]);
  var listed = 0;
  var questions = [];
  var api = fakeApi({ "POST /subscriptions/5/cancel": [200, subscription("CANCELLED", "750.00")] });
  var fetch = function (url, options) {
    if (url === "/me/subscriptions") {
      listed += 1;
      var row = listed === 1 ? subscription("ACTIVE", null) : subscription("CANCELLED", "750.00");
      return Promise.resolve(dom.jsonResponse(200, { subscriptions: [row] }));
    }
    return api.fetch(url, options);
  };
  var confirm = function (q) { questions.push(q); return answer; };
  dom.runScripts(document, fetch, jsDir, SCRIPTS, { pathname: "/aboneliklerim", globals: { confirm: confirm } });
  await dom.wait(20);
  var list = document.getElementById("abonelik-listesi");
  var first = list.children[0];
  var before = {
    durum: first.querySelector("[data-abonelik-alan=status]").textContent,
    baslangic: first.querySelector("[data-abonelik-alan=startedAt]").textContent,
    bitis: first.querySelector("[data-abonelik-alan=endsAt]").textContent,
    iade: first.querySelector("[data-abonelik-alan=refundAmount]").textContent,
    oda: first.querySelector("[data-abonelik-alan=room]").href,
    iptalGizli: first.querySelector("[data-abonelik-alan=cancel]").hidden,
  };
  first.querySelector("[data-abonelik-alan=cancel]").dispatch("click");
  await dom.wait(30);
  var after = list.children[0];
  return {
    once: before, sorular: questions, istekler: api.calls,
    sonuc: document.getElementById("iptal-sonuc").textContent,
    sonraDurum: after.querySelector("[data-abonelik-alan=status]").textContent,
    sonraIptalGizli: after.querySelector("[data-abonelik-alan=cancel]").hidden,
  };
}

// --- Oda özeti (V-31, BR-05) ----------------------------------------------------------------
async function room(status, response) {
  var document = new dom.Document();
  var el = function (tag, attrs, children) { return dom.el(document, tag, attrs, children); };
  page(document, "oda", [
    el("p", { id: "oda-hata", hidden: "" }), el("p", { id: "oda-uyari", hidden: "" }),
    el("dl", { id: "oda-bilgileri", hidden: "" }, [el("dd", { "data-oda": "status" })]),
    el("p", { id: "oda-not" }),
  ]);
  var body = response || {
    id: 3, subscription: subscription(status, status === "ACTIVE" ? null : "0.00"),
    notice: status === "ACTIVE" ? "Mesajlaşma ve program bir sonraki sürümde eklenecek."
      : "Abonelik iptal edildi; oda salt okunur.",
  };
  var api = fakeApi({ "GET /rooms/3": response ? [403, body] : [200, body] }, { role: "DIETITIAN", homePath: "/danisanlarim" });
  dom.runScripts(document, api.fetch, jsDir, SCRIPTS, { pathname: "/oda/3" });
  await dom.wait(20);
  return {
    bilgilerGizli: document.getElementById("oda-bilgileri").hidden,
    durum: document.querySelector("[data-oda=status]").textContent,
    uyariGizli: document.getElementById("oda-uyari").hidden,
    uyari: document.getElementById("oda-uyari").textContent,
    not: document.getElementById("oda-not").textContent,
    hata: document.getElementById("oda-hata").hidden ? null : document.getElementById("oda-hata").textContent,
  };
}

// --- Rol yönlendirmesi (V-31, V-32, UI-02) --------------------------------------------------
async function redirect(me, pathname) {
  var document = new dom.Document();
  document.body.setAttribute("data-page", "korumali");
  document.body.append(dom.el(document, "main", { id: "app-main" }, []));
  var api = fakeApi({}, me);
  var context = dom.runScripts(document, api.fetch, jsDir, ["api.js", "hesap.js"], { pathname: pathname });
  await dom.wait(20);
  return context.assigned || null;
}

async function redirectScenario() {
  var expertMe = { role: "COACH", homePath: "/danisanlarim" };
  var admin = { role: "ADMIN", homePath: "/bekleyen-basvurular" };
  return {
    kullaniciUzmanlar: await redirect(CLIENT, "/uzmanlar"),
    kullaniciProfil: await redirect(CLIENT, "/uzmanlar/7"),
    kullaniciAboneliklerim: await redirect(CLIENT, "/aboneliklerim"),
    kullaniciOda: await redirect(CLIENT, "/oda/3"),
    uzmanUzmanlar: await redirect(expertMe, "/uzmanlar"),
    uzmanProfil: await redirect(expertMe, "/uzmanlar/7"),
    uzmanAboneliklerim: await redirect(expertMe, "/aboneliklerim"),
    uzmanOda: await redirect(expertMe, "/oda/3"),
    adminUzmanlar: await redirect(admin, "/uzmanlar"),
    adminOda: await redirect(admin, "/oda/3"),
  };
}

(async function main() {
  var forbidden = { code: "FORBIDDEN", message: "Bu işlem için yetkiniz yok.", fieldErrors: {} };
  var out = {
    liste: await expertList(),
    profil: await profileScenario(),
    iptalVazgec: await mySubscriptions(false),
    iptalOnay: await mySubscriptions(true),
    odaAktif: await room("ACTIVE"),
    odaIptal: await room("CANCELLED"),
    odaYasak: await room("ACTIVE", forbidden),
    yonlendirme: await redirectScenario(),
  };
  process.stdout.write(JSON.stringify(out));
})().catch(function (error) {
  process.stderr.write(String(error && error.stack ? error.stack : error));
  process.exit(1);
});
