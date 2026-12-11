/*
 * Görsel iyileştirme (v1.0 öncesi) arayüz senaryoları: sayfa içi onay penceresi, kayıtta şifre tekrarı,
 * uzman listesinde sıralama / "dolu olanları gizle", Aboneliklerim "Tümü / Aktif" filtresi, Su Hedefi
 * yönlendirmesi ve Bugün bildirimi, yönetici sayıları. UI-01, UI-04, NFR-06; FR-06, FR-10, FR-11, BR-06.
 * Gerçek api.js, hesap.js, abonelik.js, takip.js ve uzman.js sahte DOM'da çalışır.
 * Kullanım: node gorsel_senaryolari.js <static/js klasörü>
 */
"use strict";

var dom = require("./sahte_dom");

var jsDir = process.argv[2];
var CLIENT = { role: "USER", homePath: "/bugun" };

function el(document, tag, attrs, children) {
  return dom.el(document, tag, attrs, children);
}

function fetchWith(routes, me, calls) {
  return function (url, options) {
    var method = (options && options.method) || "GET";
    if (url === "/me") return Promise.resolve(dom.jsonResponse(me ? 200 : 401, me || { code: "UNAUTHORIZED", message: "x" }));
    calls.push(method + " " + url);
    var route = routes[method + " " + url] || [404, { code: "NOT_FOUND", message: "Yok" }];
    return Promise.resolve(dom.jsonResponse(route[0], route[1]));
  };
}

// --- Onay penceresi: Esc = vazgeç, odak geri döner, soru metni textContent ile ----------------
async function dialog() {
  var document = new dom.Document();
  var context = dom.runScripts(document, function () {}, jsDir, ["api.js"], {});
  var opener = el(document, "button", { id: "ac" });
  document.body.append(opener);
  opener.focus();
  var out = {};
  var answer = null;
  context.FitDenge.confirm("Silinsin mi? <b>x</b>", "Sil").then(function (v) { answer = v; });
  out.soru = document.querySelector(".modal__text").textContent;
  out.varsayilanOdak = document.activeElement.getAttribute("data-onay");
  out.rol = document.querySelector(".modal__box").getAttribute("role");
  document.dispatch("keydown", { key: "Escape" });
  await dom.wait(5);
  out.escSonucu = answer;
  out.pencereKapandi = document.querySelector(".modal") === null;
  out.odakGeriDondu = document.activeElement === opener;
  context.FitDenge.confirm("Tekrar?").then(function (v) { answer = v; });
  document.querySelector("[data-onay=evet]").dispatch("click");
  await dom.wait(5);
  out.evetSonucu = answer;
  context.FitDenge.confirm("Tekrar?").then(function (v) { answer = v; });
  document.querySelector(".modal").dispatch("click"); // arka plana dokunma = vazgeç
  await dom.wait(5);
  out.arkaPlanSonucu = answer;
  return out;
}

// --- Kayıt: Şifre (tekrar) eşleşmezse mesaj alanın yanında, istek gitmez -----------------------
async function register() {
  var document = new dom.Document();
  document.body.setAttribute("data-page", "kayit");
  var password = el(document, "input", { id: "password", name: "password", type: "password" });
  var confirm = el(document, "input", { id: "passwordConfirm", type: "password" });
  var form = el(document, "form", { id: "kayit-formu" }, [
    el(document, "div", { class: "form-field" }, [password]),
    el(document, "div", { class: "form-field" }, [confirm]),
    el(document, "button", { type: "submit" }),
  ]);
  document.body.append(el(document, "main", { id: "app-main" }, [form]));
  var calls = [];
  var base = fetchWith({ "POST /auth/register": [201, { homePath: "/bugun" }] }, null, calls);
  var context = dom.runScripts(document, base, jsDir, ["api.js", "hesap.js"], { pathname: "/kayit" });
  await dom.wait(20);
  password.value = "Abcdefg1";
  confirm.value = "Abcdefg2";
  form.dispatch("submit");
  await dom.wait(20);
  var node = document.getElementById("hata-passwordConfirm");
  var out = {
    mesaj: node && node.textContent,
    alanYaninda: node && node.closest(".form-field").querySelector("#passwordConfirm") === confirm,
    istekMismatch: calls.slice(),
  };
  confirm.value = "Abcdefg1";
  confirm.dispatch("input");
  out.eslesinceTemiz = document.getElementById("hata-passwordConfirm") === null;
  form.dispatch("submit");
  await dom.wait(20);
  out.istekEslesince = calls.slice();
  out.gidilen = context.assigned || null;
  return out;
}

// --- Uzmanlar: ücrete göre sıralama ve "dolu olanları gizle" (istemci tarafı) ----------------
function expert(id, name, fee, active) {
  return { id: id, fullName: name, role: "COACH", specialtyDescription: "x", bio: "b", monthlyFee: fee,
    activeClients: active, capacity: 20, isFull: active >= 20, approvedBadge: true };
}

async function experts() {
  var document = new dom.Document();
  document.body.setAttribute("data-abonelik", "uzmanlar");
  var template = el(document, "template", { id: "uzman-sablonu" }, [
    el(document, "li", { class: "expert-card" }, ["avatar", "fullName", "role", "specialtyDescription", "bio",
      "monthlyFee", "bar", "capacity", "link"].map(function (k) {
      return el(document, k === "link" ? "a" : "span", { "data-kart": k });
    })),
  ]);
  var order = el(document, "select", { id: "siralama" });
  var hideFull = el(document, "input", { id: "dolu-gizle", type: "checkbox" });
  document.body.append(el(document, "main", { id: "app-main" }, [
    el(document, "select", { id: "type", name: "type" }), order, hideFull,
    el(document, "p", { id: "liste-hata", hidden: "" }), el(document, "p", { id: "bos-liste", hidden: "" }),
    el(document, "ul", { id: "uzman-listesi" }), template,
  ]));
  var calls = [];
  var api = fetchWith({ "GET /experts": [200, { experts: [
    expert(1, "Orta Uzman", "750.00", 5), expert(2, "Ucuz Uzman", "600.00", 20), expert(3, "Pahalı Uzman", "900.00", 3),
  ] }] }, CLIENT, calls);
  dom.runScripts(document, api, jsDir, ["api.js", "hesap.js", "abonelik.js"], { pathname: "/uzmanlar" });
  await dom.wait(20);
  var list = document.getElementById("uzman-listesi");
  function names() {
    return list.children.map(function (c) { return c.querySelector("[data-kart=fullName]").textContent; });
  }
  var out = { varsayilan: names(), avatar: list.children[0].querySelector("[data-kart=avatar]").textContent };
  order.value = "artan";
  order.dispatch("change");
  out.artan = names();
  order.value = "azalan";
  order.dispatch("change");
  out.azalan = names();
  hideFull.checked = true;
  hideFull.dispatch("change");
  out.doluGizli = names();
  out.istekSayisi = calls.length; // Sıralama ve gizleme yeni istek göndermez
  return out;
}

// --- Aboneliklerim: durum rozeti ve "Tümü / Aktif" filtresi ----------------------------------
function subscription(id, status) {
  return { id: id, status: status, roomId: id, startedAt: "2026-12-01T10:00:00+03:00",
    endsAt: "2027-01-01T10:00:00+03:00", monthlyFee: "600.00", refundAmount: null,
    expert: { fullName: "Uzman " + id, role: "COACH" }, client: { fullName: "Danışan" } };
}

async function subscriptions() {
  var document = new dom.Document();
  document.body.setAttribute("data-abonelik", "aboneliklerim");
  var keys = ["expert", "status", "startedAt", "endsAt", "monthlyFee", "refundAmount"];
  var template = el(document, "template", { id: "abonelik-sablonu" }, [
    el(document, "li", {}, keys.map(function (k) { return el(document, "dd", { "data-abonelik-alan": k }); }).concat([
      el(document, "a", { "data-abonelik-alan": "room" }), el(document, "button", { "data-abonelik-alan": "cancel", hidden: "" }),
    ])),
  ]);
  var all = el(document, "button", { id: "abonelik-filtre-tumu" });
  var active = el(document, "button", { id: "abonelik-filtre-aktif" });
  document.body.append(el(document, "main", { id: "app-main" }, [
    el(document, "p", { id: "iptal-sonuc" }), el(document, "p", { id: "abonelik-hata", hidden: "" }), all, active,
    el(document, "p", { id: "bos-abonelik", hidden: "" }), el(document, "p", { id: "bos-aktif", hidden: "" }),
    el(document, "ul", { id: "abonelik-listesi" }), template,
  ]));
  var api = fetchWith({ "GET /me/subscriptions": [200, { subscriptions: [
    subscription(1, "ACTIVE"), subscription(2, "CANCELLED"),
  ] }] }, CLIENT, []);
  dom.runScripts(document, api, jsDir, ["api.js", "hesap.js", "abonelik.js"], { pathname: "/aboneliklerim" });
  await dom.wait(20);
  var list = document.getElementById("abonelik-listesi");
  var out = { tumu: list.children.length,
    rozet: list.children[0].querySelector("[data-abonelik-alan=status]").className };
  active.dispatch("click");
  out.aktif = list.children.length;
  out.basili = [all.getAttribute("aria-pressed"), active.getAttribute("aria-pressed")];
  all.dispatch("click");
  out.tumuTekrar = list.children.length;
  return out;
}

// --- Su hedefi kaydedilince Bugün'e yönlendirme; Bugün'de sabit bildirim ---------------------
async function waterGoal() {
  var document = new dom.Document();
  document.body.setAttribute("data-takip", "su-hedefi");
  document.body.setAttribute("data-page", "korumali");
  var form = el(document, "form", { id: "su-hedefi-formu" }, [
    el(document, "input", { name: "dailyGoalMl" }), el(document, "input", { name: "glassSizeMl" }),
    el(document, "button", { type: "submit" }),
  ]);
  document.body.append(el(document, "main", { id: "app-main" }, [form, el(document, "p", { id: "su-hedefi-durum" })]));
  var calls = [];
  var api = fetchWith({
    "GET /water-goal": [200, { dailyGoalMl: null, glassSizeMl: 250 }],
    "PUT /water-goal": [200, { dailyGoalMl: 2000, glassSizeMl: 250 }],
  }, CLIENT, calls);
  var context = dom.runScripts(document, api, jsDir, ["api.js", "hesap.js", "takip.js"], { pathname: "/su-hedefi" });
  await dom.wait(20);
  form.elements.dailyGoalMl.value = "2000";
  form.elements.glassSizeMl.value = "250"; // Gerçek DOM değeri metne çevirir; sahte DOM çevirmez.
  form.dispatch("submit");
  await dom.wait(20);
  return { gidilen: context.assigned || null, istekler: calls };
}

// --- Yönetici özeti: yalnızca bekleyen başvuru sayısı (listeden) ------------------------------
async function adminCounts() {
  var document = new dom.Document();
  document.body.setAttribute("data-uzman", "bekleyen-basvurular");
  var template = el(document, "template", { id: "basvuru-sablonu" }, [
    el(document, "li", {}, [
      el(document, "label", {}),
      el(document, "form", {}, [el(document, "textarea", { name: "reason" }),
        el(document, "button", { "data-karar": "approve", type: "button" }),
        el(document, "button", { "data-karar": "reject", type: "button" })]),
    ]),
  ]);
  document.body.append(el(document, "main", { id: "app-main" }, [
    el(document, "p", { id: "liste-hata", hidden: "" }), el(document, "p", { id: "karar-sonuc" }),
    el(document, "p", { id: "bos-liste", hidden: "" }),
    el(document, "dd", { id: "sayi-bekleyen" }), el(document, "ul", { id: "basvuru-listesi" }), template,
  ]));
  function application(id) {
    return { id: id, applicant: { fullName: "A" + id, role: "COACH", email: "a@x" }, submittedAt: "2026-12-08",
      profile: { specialtyDescription: "s", monthlyFee: "600", bio: "b" }, documents: [] };
  }
  var api = fetchWith({
    "GET /admin/applications": [200, { applications: [application(1), application(2), application(3)] }],
    "POST /admin/applications/1/approve": [200, {}],
    "POST /admin/applications/2/reject": [200, {}],
  }, { role: "ADMIN", homePath: "/bekleyen-basvurular" }, []);
  dom.runScripts(document, api, jsDir, ["api.js", "hesap.js", "uzman.js"], { pathname: "/bekleyen-basvurular" });
  await dom.wait(20);
  function counts() {
    return document.getElementById("sayi-bekleyen").textContent;
  }
  var out = { ilk: counts() };
  var cards = document.getElementById("basvuru-listesi").children;
  cards[0].querySelector("[data-karar=approve]").dispatch("click");
  await dom.wait(20);
  cards = document.getElementById("basvuru-listesi").children;
  cards[0].querySelector("[data-karar=reject]").dispatch("click");
  await dom.wait(20);
  out.sonra = counts();
  return out;
}

// --- Menü: role göre "Nasıl kullanılır" bağlantısı, ikonlar, Çıkış en altta -------------------
async function menuFor(me, page, pathname) {
  var document = new dom.Document();
  document.body.setAttribute("data-page", page);
  document.body.append(el(document, "nav", { id: "app-nav" }), el(document, "main", { id: "app-main" }));
  dom.runScripts(document, fetchWith({}, me, []), jsDir, ["api.js", "hesap.js"], { pathname: pathname });
  await dom.wait(20);
  var items = document.getElementById("app-nav").children;
  var help = items.filter(function (n) { return n.textContent === "Nasıl kullanılır"; })[0];
  return {
    yardim: help ? help.href : null,
    ikonlar: items.map(function (n) { return n.getAttribute("data-ikon"); }),
    son: items.length ? items[items.length - 1].getAttribute("data-ikon") : null,
  };
}

async function menuRoles() {
  var out = {};
  var roles = { USER: "/bugun", DIETITIAN: "/danisanlarim", COACH: "/basvuru-durumu",
    ADMIN: "/bekleyen-basvurular" };
  for (var role in roles) {
    out[role] = await menuFor({ role: role, homePath: roles[role] }, "nasil-kullanilir", "/nasil-kullanilir");
  }
  out.oturumsuz = await menuFor(null, "nasil-kullanilir", "/nasil-kullanilir");
  return out;
}

(async function main() {
  var out = {
    onayPenceresi: await dialog(),
    kayitSifreTekrar: await register(),
    uzmanSiralama: await experts(),
    abonelikFiltre: await subscriptions(),
    suHedefi: await waterGoal(),
    yoneticiSayilari: await adminCounts(),
    menuRoller: await menuRoles(),
  };
  process.stdout.write(JSON.stringify(out));
})().catch(function (error) {
  process.stderr.write(String(error && error.stack ? error.stack : error));
  process.exit(1);
});
