/*
 * M7 topluluk arayüz senaryoları – FR-17, FR-18, FR-19, BR-10, AC-11.1..AC-11.4, UC-06 3a, UI-04,
 * NFR-06, V-43, V-44, V-45, V-46, V-48.
 *
 * Gerçek topluluk.html'in <main> ağacı sahte DOM'a kurulur (sahte_dom.parseHtml); gerçek api.js,
 * hesap.js ve topluluk.js çalıştırılır, API sahte fetch ile yanıtlanır. Sonuçlar JSON olarak
 * yazılır; denetim tests/integration/test_ui_topluluk_sayfasi.py içindedir. Gerçek tarayıcı
 * denemesinin (360/1280 px) yerine geçmez.
 * Kullanım: node topluluk_senaryolari.js <static/js klasörü> <topluluk.html>
 */
"use strict";

var fs = require("fs");
var dom = require("./sahte_dom");

var jsDir = process.argv[2];
var HTML = fs.readFileSync(process.argv[3], "utf8");
var SCRIPTS = ["api.js", "hesap.js", "topluluk.js"];
var ME = { id: 1, role: "USER", homePath: "/bugun" };
var AYSE = { id: 1, fullName: "Ayşe Deneme", role: "USER" };
var BURAK = { id: 2, fullName: "Burak Deneme", role: "USER" };
var XSS = "<script>alert(1)</script>";

function post(id, author, body, extra) {
  return Object.assign({
    id: id, author: author, body: body, imageUrl: null, progressCard: null, likeCount: 0,
    liked: false, comments: [], own: author.id === ME.id, authorFollowed: false,
    createdAt: "2026-12-08T10:0" + (id % 10) + ":00+03:00",
  }, extra || {});
}

var CARD = { date: "2026-12-08", kcalIn: "260.0", kcalBurned: 280, waterMl: 250 };
var FIRST_PAGE = {
  posts: [
    post(30, BURAK, XSS, { imageUrl: "/posts/30/image", progressCard: CARD, likeCount: 2,
      comments: [{ id: 1, author: AYSE, body: '<img src=x onerror="alert(1)">',
        createdAt: "2026-12-08T10:05:00+03:00" }] }),
    post(29, AYSE, "Kendi gönderim"),
    post(28, BURAK, "Burak'ın ikinci gönderisi"),
  ],
  nextBefore: 28,
};
var SECOND_PAGE = { posts: [post(5, BURAK, "Eski gönderi")], nextBefore: null };

/** FormData yerine geçen kayıt: (ad, değer, dosya adı). */
function FakeFormData() {
  this.entries = [];
}
FakeFormData.prototype.append = function (name, value, filename) {
  this.entries.push([name, typeof value === "string" ? value : "<dosya>", filename || null]);
};

/** Sahte API: yol → [durum, gövde] (dizi verilirse sırayla tüketilir); istekler kaydedilir. */
function fakeApi(routes, me, anonymous) {
  var calls = [];
  var unauthorized = { code: "UNAUTHORIZED", message: "Bu işlem için giriş yapmalısınız.", fieldErrors: {} };
  function fetch(url, options) {
    var method = (options && options.method) || "GET";
    if (anonymous) {
      // Oturumsuz: /me dahil her korumalı istek 401 (NFR-05).
      calls.push({ request: method + " " + url, body: null });
      return Promise.resolve(dom.jsonResponse(401, unauthorized));
    }
    if (url === "/me") return Promise.resolve(dom.jsonResponse(200, me || ME));
    var body = options && options.body;
    calls.push({
      request: method + " " + url,
      body: body instanceof FakeFormData ? body.entries : body ? JSON.parse(body) : null,
    });
    var route = routes[method + " " + url] || [404, { code: "NOT_FOUND", message: "Bulunamadı" }];
    if (Array.isArray(route[0])) route = route.length > 1 ? route.shift() : route[0];
    return Promise.resolve(dom.jsonResponse(route[0], route[1]));
  }
  return { fetch: fetch, calls: calls };
}

async function open(routes, options) {
  options = options || {};
  var document = new dom.Document();
  dom.parseHtml(document, HTML);
  var nav = document.createElement("nav");
  nav.id = "app-nav";
  document.body.append(nav);
  var api = fakeApi(routes, options.me, options.anonymous);
  var answers = options.confirm || [];
  var context = dom.runScripts(document, api.fetch, jsDir, SCRIPTS, {
    pathname: "/topluluk",
    globals: {
      FormData: FakeFormData,
      confirm: function () { return answers.length ? answers.shift() : false; },
    },
  });
  await dom.wait(20);
  return { document: document, api: api, context: context };
}

function byId(page, id) {
  return page.document.getElementById(id);
}

function requests(page) {
  return page.api.calls.map(function (c) { return c.request; });
}

function postIds(page) {
  return page.document.querySelectorAll("[data-gonderi]").map(function (n) {
    return Number(n.getAttribute("data-gonderi"));
  });
}

function item(page, id) {
  return page.document.querySelector('[data-gonderi="' + id + '"]');
}

function tags(element) {
  return element.descendants().map(function (n) { return n.tagName; });
}

// --- AC-11.1, V-43, NFR-06: akış, kart, görsel, Daha fazla göster -----------------------------
async function feedScenario() {
  var page = await open({
    "GET /posts?filter=all": [200, FIRST_PAGE],
    "GET /posts?filter=all&before=28": [200, SECOND_PAGE],
  });
  var first = item(page, 30);
  var image = first.querySelector("img");
  var out = {
    ilkIstekler: requests(page),
    kimlikler: postIds(page),
    dahaFazlaGizli: byId(page, "daha-fazla").hidden,
    metin: first.querySelector(".message__body").textContent,
    yorum: first.querySelector(".comment").querySelector(".message__body").textContent,
    etiketler: tags(first),
    gorsel: [image.getAttribute("src"), image.getAttribute("alt")],
    kart: first.querySelector(".progress-card").textContent,
    ust: first.querySelector(".message__meta").textContent,
    begeni: first.querySelector("[data-begeni]").textContent,
    kendiSil: item(page, 29).querySelector("[data-sil]") !== null,
    kendiTakip: item(page, 29).querySelector("[data-takip]") !== null,
    baskaTakip: first.querySelector("[data-takip]").textContent,
    menu: page.document.getElementById("app-nav").querySelectorAll("a").map(function (a) {
      return a.textContent;
    }),
  };
  byId(page, "daha-fazla").dispatch("click");
  await dom.wait(20);
  out.ikinciIstek = requests(page).slice(-1)[0];
  out.tumKimlikler = postIds(page);
  out.sonrakiGizli = byId(page, "daha-fazla").hidden;
  return out;
}

// --- AC-11.3, V-45: ilk tıklama +1, ikinci geri alır ------------------------------------------
async function likeScenario() {
  var page = await open({
    "GET /posts?filter=all": [200, { posts: [post(30, BURAK, "Beğen beni")], nextBefore: null }],
    "POST /posts/30/like": [200, { liked: true, likeCount: 1 }],
    "DELETE /posts/30/like": [200, { liked: false, likeCount: 0 }],
  });
  var button = page.document.querySelector("[data-begeni]");
  var out = { once: button.textContent };
  button.dispatch("click");
  await dom.wait(20);
  out.birinci = [button.textContent, button.getAttribute("aria-pressed")];
  button.dispatch("click");
  await dom.wait(20);
  out.ikinci = [button.textContent, button.getAttribute("aria-pressed")];
  out.istekler = requests(page).slice(1);
  return out;
}

// --- AC-11.4, V-44: takip ve filtre -----------------------------------------------------------
async function followScenario() {
  var page = await open({
    "GET /posts?filter=all": [200, FIRST_PAGE],
    "POST /users/2/follow": [200, { userId: 2, following: true }],
    "GET /posts?filter=following": [200, { posts: [post(30, BURAK, "x", { authorFollowed: true })],
      nextBefore: null }],
  });
  item(page, 30).querySelector("[data-takip]").dispatch("click");
  await dom.wait(20);
  var out = {
    takipDugmeleri: page.document.querySelectorAll('[data-takip="2"]').map(function (b) {
      return b.textContent;
    }),
  };
  byId(page, "filtre-takip").dispatch("click");
  await dom.wait(20);
  out.filtreIstegi = requests(page).slice(-1)[0];
  out.basili = [byId(page, "filtre-tumu").getAttribute("aria-pressed"),
    byId(page, "filtre-takip").getAttribute("aria-pressed")];
  out.kimlikler = postIds(page);
  out.dahaFazlaGizli = byId(page, "daha-fazla").hidden;
  return out;
}

// --- AC-11.2, UI-04: 501 karakter; başarılı paylaşımda akış yenilenir ------------------------
async function shareScenario() {
  var page = await open({
    "GET /posts?filter=all": [[200, { posts: [], nextBefore: null }],
      [200, { posts: [post(31, AYSE, "Yeni")], nextBefore: null }]],
    "POST /posts": [[400, { code: "VALIDATION_ERROR", message: "Gönderilen bilgiler geçersiz.",
      fieldErrors: { body: "En fazla 500 karakter", image: "Görsel JPG veya PNG olmalı" } }],
    [201, post(31, AYSE, "Yeni")]],
  });
  var form = byId(page, "paylas-formu");
  var out = { bosAkis: !byId(page, "bos-akis").hidden };
  form.elements.body.value = "x".repeat(501);
  form.dispatch("submit");
  await dom.wait(20);
  out.hatalar = dom.fieldErrors(form);
  form.elements.body.value = "Yeni";
  form.elements.progressCard.checked = true;
  form.elements.image.files = [{ name: "ogun.jpg" }];
  form.dispatch("submit");
  await dom.wait(20);
  var posts = page.api.calls.filter(function (c) { return c.request === "POST /posts"; });
  out.govde = posts[1].body;
  out.hatalarSonra = dom.fieldErrors(form);
  out.formTemiz = [form.elements.body.value, form.elements.progressCard.checked];
  out.kimlikler = postIds(page);
  out.bosAkisSonra = !byId(page, "bos-akis").hidden;
  return out;
}

// --- BUG-007 (UC-06 3, AC-11.4): "Takip Ettiklerim"deyken paylaşım → "Tümü", gönderi en üstte --
async function shareWhileFollowingScenario() {
  var page = await open({
    "GET /posts?filter=all": [[200, FIRST_PAGE],
      [200, { posts: [post(31, AYSE, "Takipteyken paylaştım")].concat(FIRST_PAGE.posts),
        nextBefore: 28 }]],
    "GET /posts?filter=following": [200, { posts: [post(30, BURAK, "x", { authorFollowed: true })],
      nextBefore: null }],
    "POST /posts": [201, post(31, AYSE, "Takipteyken paylaştım")],
  });
  byId(page, "filtre-takip").dispatch("click");
  await dom.wait(20);
  var form = byId(page, "paylas-formu");
  form.elements.body.value = "Takipteyken paylaştım";
  form.dispatch("submit");
  await dom.wait(20);
  return {
    istekler: requests(page).slice(-2),
    ilk: postIds(page)[0],
    basili: [byId(page, "filtre-tumu").getAttribute("aria-pressed"),
      byId(page, "filtre-takip").getAttribute("aria-pressed")],
    dahaFazlaGizli: byId(page, "daha-fazla").hidden,
  };
}

// --- UC-06 3a, V-48: kendi gönderisini silme (onay sorusuyla) ---------------------------------
async function deleteScenario() {
  var page = await open({
    "GET /posts?filter=all": [200, { posts: [post(29, AYSE, "Silinecek")], nextBefore: null }],
    "DELETE /posts/29": [204, null],
  });
  var button = page.document.querySelector("[data-sil]");
  button.dispatch("click");
  var soru = await dom.answerDialog(page.document, false);
  await dom.wait(20);
  var out = { hayir: [requests(page).length, postIds(page)], soru: soru };
  button.dispatch("click");
  await dom.answerDialog(page.document, true);
  await dom.wait(20);
  out.evet = [requests(page).slice(-1)[0], postIds(page), !byId(page, "bos-akis").hidden];
  return out;
}

// --- 403 (UC-06 3c) hata kutusunda --------------------------------------------------------------
async function forbiddenDelete() {
  var page = await open({
    "GET /posts?filter=all": [200, { posts: [post(29, AYSE, "Benim")], nextBefore: null }],
    "DELETE /posts/29": [403, { code: "FORBIDDEN", message: "Yalnızca kendi gönderinizi silebilirsiniz",
      fieldErrors: {} }],
  });
  page.document.querySelector("[data-sil]").dispatch("click");
  await dom.answerDialog(page.document, true);
  await dom.wait(20);
  return { hata: byId(page, "akis-hata").textContent, gizli: byId(page, "akis-hata").hidden,
    kimlikler: postIds(page) };
}

// --- FR-19, BR-10, UI-04: yorum 301 karakter → alan hatası; başarılı yorum eklenir ------------
async function commentScenario() {
  var page = await open({
    "GET /posts?filter=all": [200, { posts: [post(30, BURAK, "Yorumla")], nextBefore: null }],
    "POST /posts/30/comments": [[400, { code: "VALIDATION_ERROR", message: "Gönderilen bilgiler geçersiz.",
      fieldErrors: { body: "Yorum 1-300 karakter olmalı" } }],
    [201, { id: 9, author: AYSE, body: "Harika", createdAt: "2026-12-08T11:00:00+03:00" }]],
  });
  var form = page.document.querySelector(".comment-form");
  form.elements.body.value = "y".repeat(301);
  form.dispatch("submit");
  await dom.wait(20);
  var out = { hata: dom.fieldErrors(form) };
  form.elements.body.value = "Harika";
  form.dispatch("submit");
  await dom.wait(20);
  out.istek = page.api.calls.slice(-1)[0];
  out.yorumlar = item(page, 30).querySelectorAll(".comment").map(function (n) { return n.textContent; });
  out.alan = form.elements.body.value;
  out.hataSonra = dom.fieldErrors(form);
  return out;
}

// --- V-46: menü ve yönlendirme -----------------------------------------------------------------
async function roleScenario(me) {
  var page = await open({ "GET /posts?filter=all": [403, { code: "FORBIDDEN",
    message: "Bu işlem için yetkiniz yok.", fieldErrors: {} }] }, { me: me });
  return {
    yonlendirme: page.context.assigned || null,
    menu: page.document.getElementById("app-nav").querySelectorAll("a").map(function (a) {
      return a.textContent;
    }),
  };
}

// --- NFR-05, görsel iyileştirme: oturumsuz kullanıcı uyarı yerine giriş ekranına gider --------------
async function anonymousScenario() {
  var page = await open({}, { anonymous: true });
  var error = byId(page, "akis-hata");
  return { yonlendirme: page.context.assigned || null, uyariGizli: error.hidden, uyari: error.textContent };
}

(async function main() {
  var out = {
    akis: await feedScenario(),
    begeni: await likeScenario(),
    takip: await followScenario(),
    paylas: await shareScenario(),
    paylasTakipteyken: await shareWhileFollowingScenario(),
    sil: await deleteScenario(),
    silYasak: await forbiddenDelete(),
    yorum: await commentScenario(),
    onayliUzman: await roleScenario({ id: 5, role: "DIETITIAN", homePath: "/danisanlarim" }),
    bekleyenUzman: await roleScenario({ id: 6, role: "COACH", homePath: "/basvuru-durumu" }),
    admin: await roleScenario({ id: 7, role: "ADMIN", homePath: "/bekleyen-basvurular" }),
    oturumsuz: await anonymousScenario(),
  };
  process.stdout.write(JSON.stringify(out));
})().catch(function (error) {
  process.stderr.write(String(error && error.stack ? error.stack : error));
  process.exit(1);
});
