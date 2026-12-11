/*
 * M6 özel oda arayüz senaryoları – FR-13, FR-14, FR-15, FR-16, BR-05, BR-08, AC-09.1..AC-09.4,
 * UI-04, NFR-05, NFR-06, V-31, V-35, V-37, V-38, V-40, V-41.
 *
 * Gerçek oda.html'in <main> ağacı sahte DOM'a kurulur (sahte_dom.parseHtml); gerçek api.js,
 * hesap.js ve oda.js çalıştırılır, API sahte fetch ile yanıtlanır, zamanlayıcı sahtedir (V-35
 * yoklaması elle tetiklenir). Sonuçlar JSON olarak yazılır; denetim
 * tests/integration/test_ui_oda_sayfasi.py içindedir. Gerçek tarayıcı denemesinin (360/1280 px)
 * yerine geçmez. Kullanım: node oda_senaryolari.js <static/js klasörü> <oda.html>
 */
"use strict";

var fs = require("fs");
var dom = require("./sahte_dom");

var jsDir = process.argv[2];
var HTML = fs.readFileSync(process.argv[3], "utf8");
var SCRIPTS = ["api.js", "hesap.js", "oda.js"];
var CLIENT_ME = { role: "USER", homePath: "/bugun" };
var EXPERT_ME = { role: "DIETITIAN", homePath: "/danisanlarim" };
var NOTICES = {
  CANCELLED: "Abonelik iptal edildi; oda salt okunur.",
  EXPIRED: "Abonelik sona erdi; oda salt okunur.",
};

var EXPERT = { id: 2, fullName: "Deniz Diyetisyen", role: "DIETITIAN" };
var CLIENT = { id: 1, fullName: "Ali Danışan", role: "USER" };

function room(status, viewerRole) {
  return {
    id: 3,
    subscription: {
      id: 5, expert: EXPERT, client: CLIENT, status: status, startedAt: "2026-12-01T10:00:00+03:00",
      endsAt: "2026-12-31T10:00:00+03:00", monthlyFee: "750.00", cancelledAt: null,
      refundAmount: status === "CANCELLED" ? "0.00" : null, roomId: 3, readOnly: status !== "ACTIVE",
    },
    notice: NOTICES[status] || null,
    viewerRole: viewerRole,
    today: "2026-12-08",
    subscriptionEndDate: "2026-12-31",
  };
}

function item(id, text, status) {
  return { id: id, description: text, status: status, statusUpdatedAt: null };
}

var PROGRAM = {
  program: {
    programType: "DIET", startDate: "2026-12-07", endDate: "2026-12-09", updatedAt: null,
    days: [
      { date: "2026-12-07", items: [item(1, "Kahvaltıda yulaf", "COMPLETED"), item(2, "2 L su", "PENDING")],
        adherencePercent: 50, markable: true },
      { date: "2026-12-08", items: [item(3, "30 dk yürüyüş", "PENDING")], adherencePercent: 0, markable: true },
      { date: "2026-12-09", items: [item(4, "Sebze çorbası", "PENDING")], adherencePercent: 0, markable: false },
    ],
  },
};

function message(id, sender, body, at, cardId) {
  return { id: id, sender: sender, body: body, replyToCardId: cardId || null, createdAt: at };
}

var CARD = {
  id: 5, sender: CLIENT, summaryDate: "2026-12-07", kcalIn: "1850.00", kcalBurned: 300, waterMl: 2000,
  note: "Akşam <i>tatlı</i> yedim", createdAt: "2026-12-07T21:00:00+03:00",
};
var MESSAGES = {
  messages: [
    message(10, CLIENT, "Merhaba <b>uzman</b>", "2026-12-07T09:00:00+03:00"),
    message(11, EXPERT, "Kart için teşekkürler", "2026-12-07T22:00:00+03:00", 5),
    message(12, EXPERT, "Yarın görüşelim", "2026-12-08T08:00:00+03:00"),
  ],
  cards: [CARD],
};

var LOGS = {
  date: "2026-12-08", inWindow: true, windowStart: "2026-11-24",
  meals: { date: "2026-12-08", totals: {}, meals: [
    { mealType: "BREAKFAST", label: "Kahvaltı", totals: {},
      items: [{ foodName: "Yulaf", quantityG: 50, kcal: "190.00" }] },
  ] },
  water: { consumedMl: 1500 },
  workouts: { date: "2026-12-08", burnedKcal: 120, items: [{ label: "Yürüyüş", durationMin: 30, burnedKcal: 120 }] },
  energy: { date: "2026-12-08", intakeKcal: "190.00", burnedKcal: 120, netKcal: "70.00" },
  adherencePercent: 0,
};
var LOGS_OUT = {
  date: "2026-11-20", inWindow: false, windowStart: "2026-11-24", meals: null, water: null,
  workouts: null, energy: null, adherencePercent: null,
};

function apiError(status, code, message, fieldErrors) {
  return [status, { code: code, message: message, fieldErrors: fieldErrors || {} }];
}

/** Sahte API: "YÖNTEM yol" → yanıt ya da sırayla tüketilen yanıt listesi (son yanıt tekrarlanır). */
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

/** V-35: sahte zamanlayıcı; kurulan ve iptal edilen yoklamalar kaydedilir. */
function fakeTimers() {
  var timers = { pending: {}, delays: [], cleared: 0, next: 1 };
  timers.setTimeout = function (fn, ms) {
    var id = timers.next++;
    timers.pending[id] = fn;
    timers.delays.push(ms);
    return id;
  };
  timers.clearTimeout = function (id) {
    if (timers.pending[id]) {
      delete timers.pending[id];
      timers.cleared += 1;
    }
  };
  timers.count = function () { return Object.keys(timers.pending).length; };
  timers.fire = async function () {
    var ids = Object.keys(timers.pending);
    ids.forEach(function (id) {
      var fn = timers.pending[id];
      delete timers.pending[id];
      fn();
    });
    await dom.wait(20);
  };
  return timers;
}

async function open(routes, me) {
  var document = new dom.Document();
  dom.parseHtml(document, HTML);
  var api = fakeApi(routes, me);
  var timers = fakeTimers();
  var context = dom.runScripts(document, api.fetch, jsDir, SCRIPTS, {
    pathname: "/oda/3",
    globals: { setTimeout: timers.setTimeout, clearTimeout: timers.clearTimeout },
  });
  await dom.wait(30);
  return { document: document, api: api, timers: timers, context: context };
}

function byId(page, id) {
  return page.document.getElementById(id);
}

function hiddenOf(page, ids) {
  var out = {};
  ids.forEach(function (id) { out[id] = byId(page, id).hidden; });
  return out;
}

var SECTIONS = ["oda-hata", "oda-uyari", "oda-bilgileri", "oda-sekmeler", "kayitlar-baglantisi",
  "sekme-program", "sekme-mesajlar", "sekme-kayitlar", "mesaj-formu", "ozet-formu", "program-duzenle"];

function timeline(page) {
  return byId(page, "mesaj-listesi").children.map(function (node) {
    return node.getAttribute("data-mesaj") ? "m" + node.getAttribute("data-mesaj") : "k" + node.getAttribute("data-kart");
  });
}

function programView(page) {
  return byId(page, "program-gunleri").children.map(function (day) {
    return {
      gun: day.getAttribute("data-gun"),
      baslik: day.querySelector(".program-day__head").textContent,
      maddeler: day.querySelectorAll(".program-item").map(function (row) {
        return {
          metin: row.querySelector(".program-item__text").textContent,
          durum: row.querySelector(".status-badge").textContent,
          dugmeler: row.querySelectorAll("button").map(function (b) {
            return b.getAttribute("data-isaret") + (b.disabled ? ":pasif" : "");
          }),
        };
      }),
    };
  });
}

function formErrors(form) {
  var general = form.querySelector(".form-error");
  return { alan: dom.fieldErrors(form), genel: general ? general.textContent : null };
}

// --- Danışan, ACTIVE oda (AC-09.1, AC-09.3, FR-13, FR-16, V-35, NFR-06) -----------------------
async function clientActive() {
  var routes = {
    "GET /rooms/3": [200, room("ACTIVE", "CLIENT")],
    "GET /rooms/3/program": [200, PROGRAM],
    "GET /rooms/3/messages?after=0": [200, MESSAGES],
    "PUT /program-items/2/status": [200, { item: item(2, "2 L su", "COMPLETED"), date: "2026-12-07", adherencePercent: 100 }],
    // BUG-005: uzman programı güncelleyip maddeyi kaldırdı; eski sayfadaki düğme 404 alır.
    "PUT /program-items/3/status": apiError(404, "NOT_FOUND", "Program maddesi bulunamadı"),
    "POST /rooms/3/messages": [201, message(13, CLIENT, "Bugün <script>x</script> iyiydim", "2026-12-08T10:00:00+03:00")],
    "GET /rooms/3/messages?after=12": [200, { messages: [message(13, CLIENT, "Bugün <script>x</script> iyiydim", "2026-12-08T10:00:00+03:00")], cards: [CARD] }],
    "GET /rooms/3/messages?after=13": [[200, { messages: [message(14, EXPERT, "Harika", "2026-12-08T10:05:00+03:00")], cards: [CARD] }],
      [200, { messages: [], cards: [CARD] }]],
    "GET /rooms/3/messages?after=14": [200, { messages: [], cards: [CARD] }],
    "POST /rooms/3/daily-summary": apiError(409, "DAILY_SUMMARY_EXISTS", "Bugünün özeti zaten gönderildi"),
  };
  var page = await open(routes, CLIENT_ME);
  var out = { gizli: hiddenOf(page, SECTIONS), uyari: byId(page, "oda-uyari").textContent };
  out.uzman = page.document.querySelector("[data-oda=expert]").textContent;
  out.programOzet = byId(page, "program-ozet").textContent;
  out.program = programView(page);
  out.zamanCizelgesi = timeline(page);
  var first = page.document.querySelector("[data-mesaj=10]");
  out.xss = {
    metin: first.querySelector(".message__body").textContent,
    cocukSayisi: first.querySelector(".message__body").children.length,
    kartNotu: page.document.querySelector("[data-kart=5]").querySelectorAll(".message__body")[0].textContent,
  };
  out.kartYanitlari = page.document.querySelector("[data-kart=5]").querySelectorAll("[data-mesaj]")
    .map(function (n) { return n.getAttribute("data-mesaj"); });
  out.kartYanitFormu = page.document.querySelectorAll(".reply-form").length;
  out.kartDegerleri = page.document.querySelector("[data-kart=5]").querySelector(".summary-card__values").textContent;
  out.ilkYoklama = { bekleyen: page.timers.count(), gecikmeler: page.timers.delays.slice() };

  // FR-16: işaret
  page.document.querySelector("[data-madde=2]").querySelector("button[data-isaret=COMPLETED]").dispatch("click");
  await dom.wait(20);
  out.isaretIstekleri = page.api.calls.filter(function (c) { return c.indexOf("/program-items/") !== -1; });
  out.isaretSonrasiProgramYuklendi = page.api.calls.filter(function (c) { return c === "GET /rooms/3/program"; }).length;
  var stale = page.document.querySelector("[data-madde=3]").querySelector("button[data-isaret=COMPLETED]");
  stale.dispatch("click");
  await dom.wait(20);
  out.silinmisMadde = {
    hata: byId(page, "program-hata").hidden ? null : byId(page, "program-hata").textContent,
    dugmeAcik: !stale.disabled,
    programYuklemesi: page.api.calls.filter(function (c) { return c === "GET /rooms/3/program"; }).length,
  };

  // V-35: gönderilen mesaj hemen eklenir
  byId(page, "mesaj").value = "Bugün <script>x</script> iyiydim";
  byId(page, "mesaj-formu").dispatch("submit");
  await dom.wait(20);
  out.mesajIstegi = page.api.calls.filter(function (c) { return c.indexOf("POST /rooms/3/messages") === 0; });
  out.gonderimSonrasi = { cizelge: timeline(page), alan: byId(page, "mesaj").value };

  // V-35: 10 sn yoklaması yalnızca yeni mesajları ister
  await page.timers.fire();
  out.yoklamaSonrasi = { cizelge: timeline(page), istek: page.api.calls[page.api.calls.length - 1], bekleyen: page.timers.count() };

  // V-35: sekme gizlenince yoklama durur, görünür olunca yenilenir
  page.document.hidden = true;
  page.document.dispatch("visibilitychange");
  out.gizliyken = { bekleyen: page.timers.count(), iptal: page.timers.cleared };
  var before = page.api.calls.length;
  await page.timers.fire();
  out.gizliyken.yeniIstek = page.api.calls.length - before;
  page.document.hidden = false;
  page.document.dispatch("visibilitychange");
  await dom.wait(20);
  out.gorununce = { istek: page.api.calls[page.api.calls.length - 1], bekleyen: page.timers.count() };

  // V-40: aynı gün ikinci özet 409, mesaj formun içinde
  byId(page, "ozet-notu").value = "   ";
  byId(page, "ozet-formu").dispatch("submit");
  await dom.wait(20);
  out.ozetIstegi = page.api.calls.filter(function (c) { return c.indexOf("/daily-summary") !== -1; });
  out.ozetHatasi = formErrors(byId(page, "ozet-formu"));
  return out;
}

// --- Uzman, ACTIVE oda (FR-14, FR-15, AC-09.2, AC-09.3, V-37, V-38, UI-04) --------------------
async function expertActive() {
  var saved = JSON.parse(JSON.stringify(PROGRAM));
  var routes = {
    "GET /rooms/3": [200, room("ACTIVE", "EXPERT")],
    "GET /rooms/3/program": [200, PROGRAM],
    "GET /rooms/3/messages?after=0": [200, MESSAGES],
    "GET /rooms/3/client-logs?date=2026-12-08": [200, LOGS],
    "GET /rooms/3/client-logs?date=2026-11-20": [200, LOGS_OUT],
    "PUT /rooms/3/program": [
      apiError(400, "VALIDATION_ERROR", "Gönderilen bilgiler geçersiz.", { "days.1.items.0": "Madde 1-200 karakter olmalı" }),
      [200, saved],
    ],
    "POST /rooms/3/messages": [201, message(13, EXPERT, "Devam", "2026-12-08T10:00:00+03:00", 5)],
    // BUG-006: karta yanıttan sonra after=<son görülen id> ile alınır
    "GET /rooms/3/messages?after=12": [200, { messages: [message(13, EXPERT, "Devam", "2026-12-08T10:00:00+03:00", 5)], cards: [CARD] }],
  };
  var page = await open(routes, EXPERT_ME);
  var out = { gizli: hiddenOf(page, SECTIONS), duzenleMetni: byId(page, "program-duzenle").textContent };
  out.program = programView(page);
  out.kartYanitFormu = page.document.querySelectorAll(".reply-form").length;
  out.kayitlar = {
    ozet: page.document.querySelectorAll("[data-kayit]").map(function (n) { return n.textContent; }),
    ogunler: byId(page, "kayit-ogunler").children.map(function (n) { return n.textContent; }),
    egzersizler: byId(page, "kayit-egzersizler").children.map(function (n) { return n.textContent; }),
    pencereGizli: byId(page, "kayit-pencere").hidden,
  };

  // BR-13: pencere dışı tarih (UC-05 6b)
  byId(page, "kayit-tarihi").value = "2026-11-20";
  byId(page, "kayit-formu").dispatch("submit");
  await dom.wait(20);
  out.pencereDisi = {
    pencere: byId(page, "kayit-pencere").textContent, pencereGizli: byId(page, "kayit-pencere").hidden,
    ozetGizli: byId(page, "kayit-ozet").hidden, ogunler: byId(page, "kayit-ogunler").children.length,
  };

  // FR-14 / V-38: program formu
  byId(page, "program-duzenle").dispatch("click");
  var areas = byId(page, "gun-alanlari").querySelectorAll("textarea");
  out.form = {
    gizli: byId(page, "program-formu").hidden, baslangic: byId(page, "startDate").value,
    bitis: byId(page, "endDate").value, min: byId(page, "startDate").getAttribute("min"),
    max: byId(page, "endDate").getAttribute("max"),
    gunler: areas.map(function (a) {
      return { ad: a.getAttribute("name"), gun: a.getAttribute("data-gun"), deger: a.value, salt: a.hasAttribute("readonly") };
    }),
  };
  areas[1].value = "  30 dk yürüyüş \n\n   \nEsneme";
  byId(page, "program-formu").dispatch("submit");
  await dom.wait(20);
  out.ilkKayit = {
    istek: page.api.calls.filter(function (c) { return c.indexOf("PUT /rooms/3/program") === 0; })[0],
    hatalar: formErrors(byId(page, "program-formu")),
    formGizli: byId(page, "program-formu").hidden,
  };
  byId(page, "program-formu").dispatch("submit");
  await dom.wait(20);
  out.ikinciKayit = { formGizli: byId(page, "program-formu").hidden, duzenleGizli: byId(page, "program-duzenle").hidden,
    hatalar: formErrors(byId(page, "program-formu")) };

  // Vazgeç ve gün alanlarını yeniden oluşturma (aralık değişince girilen metin korunur)
  byId(page, "program-duzenle").dispatch("click");
  byId(page, "gun-alanlari").querySelectorAll("textarea")[1].value = "Yeni madde";
  byId(page, "endDate").value = "2026-12-10";
  byId(page, "gunleri-olustur").dispatch("click");
  out.yenidenOlustur = byId(page, "gun-alanlari").querySelectorAll("textarea").map(function (a) {
    return a.getAttribute("data-gun") + "=" + a.value;
  });
  byId(page, "program-vazgec").dispatch("click");
  out.vazgec = { formGizli: byId(page, "program-formu").hidden, duzenleGizli: byId(page, "program-duzenle").hidden };

  // AC-09.3: uzman karta yanıt yazar
  var reply = page.document.querySelector(".reply-form");
  reply.querySelector("textarea").value = "Devam";
  reply.dispatch("submit");
  await dom.wait(20);
  out.yanit = {
    hata: byId(page, "mesaj-hata").hidden ? null : byId(page, "mesaj-hata").textContent,
    istek: page.api.calls.filter(function (c) { return c.indexOf("POST /rooms/3/messages") === 0; }),
    kartYanitlari: page.document.querySelector("[data-kart=5]").querySelectorAll("[data-mesaj]")
      .map(function (n) { return n.getAttribute("data-mesaj"); }),
  };
  return out;
}

// --- Salt okunur oda (BR-05, AC-09.4, V-41) ---------------------------------------------------
async function readOnlyRoom(status, me, viewerRole) {
  var routes = {
    "GET /rooms/3": [200, room(status, viewerRole)],
    "GET /rooms/3/program": [200, PROGRAM],
    "GET /rooms/3/messages?after=0": [200, MESSAGES],
    "GET /rooms/3/client-logs?date=2026-12-08": apiError(403, "FORBIDDEN", "Abonelik aktif değil; danışan kayıtları görüntülenemez"),
  };
  var page = await open(routes, me);
  return {
    gizli: hiddenOf(page, SECTIONS),
    uyari: byId(page, "oda-uyari").textContent,
    durum: page.document.querySelector("[data-oda=status]").textContent,
    iade: page.document.querySelector("[data-oda=refundAmount]").textContent,
    isaretDugmesi: page.document.querySelectorAll("[data-isaret]").length,
    kartYanitFormu: page.document.querySelectorAll(".reply-form").length,
    cizelge: timeline(page),
    gunSayisi: byId(page, "program-gunleri").children.length,
    yoklama: page.timers.delays.length,
    kayitHata: byId(page, "kayit-hata").hidden ? null : byId(page, "kayit-hata").textContent,
    kayitOzetGizli: byId(page, "kayit-ozet").hidden,
  };
}

// --- Başka kullanıcının odası (NFR-05, V-31) ---------------------------------------------------
async function forbidden() {
  var page = await open({ "GET /rooms/3": apiError(403, "FORBIDDEN", "Bu işlem için yetkiniz yok.") }, CLIENT_ME);
  return {
    gizli: hiddenOf(page, SECTIONS),
    hata: byId(page, "oda-hata").textContent,
    istekler: page.api.calls,
    yoklama: page.timers.delays.length,
  };
}

// --- Boş oda: program yok, mesaj yok (AC-09.1) -------------------------------------------------
async function emptyRoom() {
  var page = await open({
    "GET /rooms/3": [200, room("ACTIVE", "EXPERT")],
    "GET /rooms/3/program": [200, { program: null }],
    "GET /rooms/3/messages?after=0": [200, { messages: [], cards: [] }],
    "GET /rooms/3/client-logs?date=2026-12-08": [200, LOGS],
  }, EXPERT_ME);
  byId(page, "program-duzenle").dispatch("click");
  return {
    bosProgramGizli: byId(page, "bos-program").hidden,
    bosMesajGizli: byId(page, "bos-mesaj").hidden,
    formBaslangic: byId(page, "startDate").value,
    formBitis: byId(page, "endDate").value,
    gunSayisi: byId(page, "gun-alanlari").querySelectorAll("textarea").length,
  };
}

// --- BUG-004: program bitti, arada boş gün var; form bugünden yeni program gibi açılır ---------
async function endedProgram() {
  var ended = { program: {
    programType: "DIET", startDate: "2026-12-01", endDate: "2026-12-03", updatedAt: null,
    days: [{ date: "2026-12-01", items: [item(1, "Eski madde", "COMPLETED")], adherencePercent: 100, markable: false },
      { date: "2026-12-02", items: [item(2, "Eski madde", "SKIPPED")], adherencePercent: 0, markable: true },
      { date: "2026-12-03", items: [item(3, "Eski madde", "PENDING")], adherencePercent: 0, markable: true }],
  } };
  var page = await open({
    "GET /rooms/3": [200, room("ACTIVE", "EXPERT")],
    "GET /rooms/3/program": [200, ended],
    "GET /rooms/3/messages?after=0": [200, { messages: [], cards: [] }],
    "GET /rooms/3/client-logs?date=2026-12-08": [200, LOGS],
    "PUT /rooms/3/program": [200, ended],
  }, EXPERT_ME);
  byId(page, "program-duzenle").dispatch("click");
  var areas = byId(page, "gun-alanlari").querySelectorAll("textarea");
  areas.forEach(function (a) { a.value = "Yeni madde"; });
  var out = {
    formBaslangic: byId(page, "startDate").value,
    formBitis: byId(page, "endDate").value,
    gunler: areas.map(function (a) { return a.getAttribute("data-gun"); }),
    saltOkunur: areas.filter(function (a) { return a.hasAttribute("readonly"); }).length,
  };
  byId(page, "program-formu").dispatch("submit");
  await dom.wait(20);
  var put = page.api.calls.filter(function (c) { return c.indexOf("PUT /rooms/3/program") === 0; })[0];
  out.istek = JSON.parse(put.split(" ").slice(2).join(" "));
  out.formGizli = byId(page, "program-formu").hidden;
  return out;
}

// --- BUG-006: gönderimden önce gelmiş ama yoklanmamış karşı taraf mesajı kaybolmamalı ----------
// A (karşı taraf) 11 numaralı mesajı yazdı; B yoklama gelmeden gönderir (12). B'nin ekranında 11
// görünmeli; mesajlar sırayla ve tekrarsız durmalı; sonraki yoklama after=12 istemeli.
async function race(me, viewerRole, reply) {
  var card = { id: 5, sender: CLIENT, summaryDate: "2026-12-08", kcalIn: "1500.00", kcalBurned: 0,
    waterMl: 1000, note: null, createdAt: "2026-12-08T09:00:00+03:00" };
  var other = viewerRole === "CLIENT" ? EXPERT : CLIENT;
  var self = viewerRole === "CLIENT" ? CLIENT : EXPERT;
  var first = message(10, other, "İlk", "2026-12-08T09:30:00+03:00");
  var raced = message(11, other, "Yarış A", "2026-12-08T10:00:00+03:00");
  var mine = message(12, self, "Yarış B", "2026-12-08T10:00:01+03:00", reply ? 5 : null);
  var page = await open({
    "GET /rooms/3": [200, room("ACTIVE", viewerRole)],
    "GET /rooms/3/program": [200, { program: null }],
    "GET /rooms/3/messages?after=0": [200, { messages: [first], cards: [card] }],
    "POST /rooms/3/messages": [201, mine],
    "GET /rooms/3/messages?after=10": [200, { messages: [raced, mine], cards: [card] }],
    "GET /rooms/3/messages?after=12": [200, { messages: [], cards: [card] }],
    "GET /rooms/3/client-logs?date=2026-12-08": [200, LOGS],
  }, me);
  if (reply) {
    var form = page.document.querySelector(".reply-form");
    form.querySelector("textarea").value = "Yarış B";
    form.dispatch("submit");
  } else {
    byId(page, "mesaj").value = "Yarış B";
    byId(page, "mesaj-formu").dispatch("submit");
  }
  await dom.wait(30);
  await page.timers.fire(); // sonraki 10 sn yoklaması
  var ids = [];
  page.document.querySelectorAll("[data-mesaj]").forEach(function (n) { ids.push(n.getAttribute("data-mesaj")); });
  return {
    cizelge: timeline(page),
    kartYanitlari: page.document.querySelector("[data-kart=5]").querySelectorAll("[data-mesaj]")
      .map(function (n) { return n.getAttribute("data-mesaj"); }),
    mesajKimlikleri: ids,
    yoklamalar: page.api.calls.filter(function (c) { return c.indexOf("GET /rooms/3/messages") === 0; }),
    hata: byId(page, "mesaj-hata").hidden ? null : byId(page, "mesaj-hata").textContent,
  };
}

// --- BUG-008: 10 sn yoklaması yazılmakta olan karta yanıtı ve açık formları silmemeli ----------
// Uzman karta yanıt yazarken (odak kutuda) iki yoklama gelir: ilki yeni bir danışan mesajı,
// ikincisi karta başka sekmeden gelen yanıt ve yeni bir günlük özet kartı getirir. Yarım taslak,
// odak, mesaj kutusu, özet notu ve açık program formu korunmalı; yeni girdiler yine görünmeli.
async function draftsSurvivePoll(me, viewerRole) {
  var card6 = { id: 6, sender: CLIENT, summaryDate: "2026-12-08", kcalIn: "1500.00", kcalBurned: 0,
    waterMl: 1000, note: null, createdAt: "2026-12-08T09:30:00+03:00" };
  var page = await open({
    "GET /rooms/3": [200, room("ACTIVE", viewerRole)],
    "GET /rooms/3/program": [200, PROGRAM],
    "GET /rooms/3/messages?after=0": [200, MESSAGES],
    "GET /rooms/3/messages?after=12": [200, {
      messages: [message(13, CLIENT, "Yeni soru", "2026-12-08T09:00:00+03:00")], cards: [CARD] }],
    "GET /rooms/3/messages?after=13": [200, {
      messages: [message(14, EXPERT, "Başka sekmeden yanıt", "2026-12-08T09:45:00+03:00", 5)],
      cards: [CARD, card6] }],
    "GET /rooms/3/client-logs?date=2026-12-08": [200, LOGS],
  }, me);
  var expert = viewerRole === "EXPERT";
  byId(page, "mesaj").value = "Yarım mesaj";
  byId(page, "ozet-notu").value = "Yarım not";
  var draft = null;
  if (expert) {
    byId(page, "program-duzenle").dispatch("click");
    byId(page, "gun-alanlari").querySelectorAll("textarea")[1].value = "Taslak madde";
    draft = page.document.querySelector("[data-kart=5]").querySelector(".reply-form").querySelector("textarea");
    draft.value = "Yarım yanıt";
    draft.focus();
  }
  await page.timers.fire();
  await page.timers.fire();
  var inDocument = draft !== null && page.document.querySelectorAll("textarea").indexOf(draft) !== -1;
  var card5 = page.document.querySelector("[data-kart=5]");
  var card6Node = page.document.querySelector("[data-kart=6]");
  return {
    cizelge: timeline(page),
    yoklamalar: page.api.calls.filter(function (c) { return c.indexOf("GET /rooms/3/messages") === 0; }),
    kart5Yanitlari: card5.querySelectorAll("[data-mesaj]").map(function (n) { return n.getAttribute("data-mesaj"); }),
    kart6YanitFormu: card6Node ? card6Node.querySelectorAll(".reply-form").length : null,
    yanitKutusuAyni: inDocument,
    yanitTaslagi: expert ? card5.querySelector(".reply-form").querySelector("textarea").value : null,
    odakTaslakta: expert ? inDocument && page.document.activeElement === draft : null,
    mesajKutusu: byId(page, "mesaj").value,
    ozetNotu: byId(page, "ozet-notu").value,
    programFormuAcik: expert ? !byId(page, "program-formu").hidden : null,
    programTaslagi: expert ? byId(page, "gun-alanlari").querySelectorAll("textarea")[1].value : null,
  };
}

// --- Görsel iyileştirme: "Mesajlar" / "Program" sekmeleri ve sohbet balonları -------------------
async function tabsAndBubbles() {
  var page = await open({
    "GET /rooms/3": [200, room("ACTIVE", "CLIENT")],
    "GET /rooms/3/program": [200, PROGRAM],
    "GET /rooms/3/messages?after=0": [200, MESSAGES],
  }, CLIENT_ME);
  function off(id) { return byId(page, id).classList.contains("is-tab-off"); }
  var once = { mesajlar: off("sekme-mesajlar"), program: off("sekme-program") };
  byId(page, "sekme-dugme-program").dispatch("click");
  var sonra = { mesajlar: off("sekme-mesajlar"), program: off("sekme-program") };
  var balonlar = {};
  page.document.querySelectorAll("[data-mesaj]").forEach(function (n) {
    balonlar[n.getAttribute("data-mesaj")] = n.classList.contains("message--own") ? "sag" : "sol";
  });
  return { once: once, sonra: sonra, balonlar: balonlar };
}

(async function main() {
  var out = {
    bitmisProgram: await endedProgram(),
    yarisDanisan: await race(CLIENT_ME, "CLIENT", false),
    yarisUzmanKartYaniti: await race(EXPERT_ME, "EXPERT", true),
    danisanAktif: await clientActive(),
    uzmanAktif: await expertActive(),
    danisanSuresiDoldu: await readOnlyRoom("EXPIRED", CLIENT_ME, "CLIENT"),
    uzmanIptal: await readOnlyRoom("CANCELLED", EXPERT_ME, "EXPERT"),
    yasak: await forbidden(),
    bosOda: await emptyRoom(),
    sekmeler: await tabsAndBubbles(),
    bug008Diyetisyen: await draftsSurvivePoll(EXPERT_ME, "EXPERT"),
    bug008Koc: await draftsSurvivePoll({ role: "COACH", homePath: "/danisanlarim" }, "EXPERT"),
    bug008Danisan: await draftsSurvivePoll(CLIENT_ME, "CLIENT"),
  };
  process.stdout.write(JSON.stringify(out));
})().catch(function (error) {
  process.stderr.write(String(error && error.stack ? error.stack : error));
  process.exit(1);
});
