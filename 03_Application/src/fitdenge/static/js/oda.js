/*
 * FitDenge M6 Özel oda – FR-13, FR-14, FR-15, FR-16, BR-05, BR-08, BR-13, UC-05, AC-09.1..AC-09.5,
 * UI-01, UI-04, NFR-05, NFR-06, V-31, V-35..V-41.
 *
 * - Oda özeti ve salt okunur uyarısı (V-31, BR-05, V-41: "Abonelik sona erdi; oda salt okunur.").
 * - Program (FR-14, AC-09.1): gün gün maddeler ve günlük uyum yüzdesi (FR-16, V-12). Danışan
 *   BR-08 penceresindeki maddeleri Tamamlandı / Atlandı işaretler; uzman "Program Ata" ile atar
 *   veya günceller (V-36..V-38; bugünden önceki günler değiştirilemez).
 * - Mesajlar (FR-13): zaman sırasıyla; oda açıkken 10 sn'de bir yalnızca yeni mesajlar alınır,
 *   sekme gizliyken yoklama durur (V-35). Günlük özet kartları (FR-15, AC-09.3) ve uzmanın yanıtları.
 *   BUG-008: yoklama listeyi yeniden kurmaz; mesaj ve kart öğeleri kimliğe göre saklanır, yalnızca
 *   eksik olanlar yerine eklenir. Karta yanıt kutusu (taslak, odak, hata) ve açık formlar korunur.
 * - Danışan kayıtları (FR-15, AC-09.2): yalnızca uzmana; seçilen günün kayıtları salt okunur.
 * Kurallar ve mesajlar sunucudadır; metinler textContent ile yazılır, HTML işlenmez (NFR-06).
 */
(function (FitDenge) {
  "use strict";

  var POLL_MS = 10000; // V-35
  var STATUS_LABELS = { ACTIVE: "Aktif", CANCELLED: "İptal edildi", EXPIRED: "Süresi doldu" };
  var ITEM_LABELS = { PENDING: "Bekliyor", COMPLETED: "Tamamlandı", SKIPPED: "Atlandı" };
  var TYPE_LABELS = { DIET: "Diyet programı", EXERCISE: "Spor programı" };
  var ROLE_LABELS = { DIETITIAN: "Diyetisyen", COACH: "Spor Koçu" };
  var DAY_NAMES = ["Pazar", "Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi"];

  var state = { room: null, messages: [], cards: [], lastId: 0, program: null, timer: null };
  // BUG-008: çizilmiş mesaj ve kart öğeleri (kimliğe göre); yoklamada yeniden oluşturulmaz.
  var drawn = { messages: {}, cards: {} };

  function byId(id) {
    return document.getElementById(id);
  }

  function make(tag, className, text) {
    var node = document.createElement(tag);
    if (className) {
      node.className = className;
    }
    if (text !== undefined) {
      node.textContent = text;
    }
    return node;
  }

  function goLogin(error) {
    if (error instanceof FitDenge.ApiError && error.status === 401) {
      window.location.assign("/giris");
      return true;
    }
    return false;
  }

  function showError(node, error) {
    if (goLogin(error)) {
      return;
    }
    node.textContent = error && error.message ? error.message : "Beklenmeyen bir hata oluştu.";
    node.hidden = false;
  }

  function trDate(value) {
    return value ? value.slice(0, 10).split("-").reverse().join(".") : "–";
  }

  function trDateTime(value) {
    return value ? trDate(value) + " " + value.slice(11, 16) : "–";
  }

  function dayLabel(iso) {
    var parts = iso.split("-").map(Number);
    var weekday = new Date(Date.UTC(parts[0], parts[1] - 1, parts[2])).getUTCDay();
    return trDate(iso) + " " + DAY_NAMES[weekday];
  }

  function addDays(iso, days) {
    var parts = iso.split("-").map(Number);
    var d = new Date(Date.UTC(parts[0], parts[1] - 1, parts[2] + days));
    return d.toISOString().slice(0, 10);
  }

  function percent(value) {
    return value === null || value === undefined ? "–" : "%" + value;
  }

  function isClient() {
    return state.room.viewerRole === "CLIENT";
  }

  function readOnly() {
    return state.room.subscription.readOnly;
  }

  function roomPath(suffix) {
    return "/rooms/" + state.room.id + suffix;
  }

  // ------------------------------------------------------------------ Oda özeti (V-31)
  function fillSummary(room) {
    var s = room.subscription;
    var values = {
      expert: s.expert.fullName + " – " + (ROLE_LABELS[s.expert.role] || s.expert.role),
      client: s.client.fullName,
      status: STATUS_LABELS[s.status] || s.status,
      startedAt: trDateTime(s.startedAt),
      endsAt: trDateTime(s.endsAt),
      monthlyFee: s.monthlyFee + " TL",
      refundAmount: s.refundAmount === null ? "–" : s.refundAmount + " TL",
    };
    byId("oda-bilgileri").querySelectorAll("[data-oda]").forEach(function (node) {
      node.textContent = values[node.getAttribute("data-oda")];
    });
    byId("oda-bilgileri").hidden = false;
    var warning = byId("oda-uyari");
    warning.textContent = room.notice || ""; // BR-05, V-41, AC-09.4
    warning.hidden = !s.readOnly;
  }

  // ------------------------------------------------------------------ Program (FR-14, FR-16)
  function markButton(item, day, status) {
    var button = make("button", "button button--small", ITEM_LABELS[status]);
    button.type = "button";
    button.setAttribute("data-isaret", status);
    button.disabled = item.status === status;
    button.addEventListener("click", function () {
      markItem(item, status, button);
    });
    return button;
  }

  function itemRow(item, day) {
    var row = make("li", "program-item");
    row.setAttribute("data-madde", String(item.id));
    row.append(make("span", "program-item__text", item.description));
    row.append(make("span", "status-badge status-badge--" + item.status.toLowerCase(),
      ITEM_LABELS[item.status]));
    // FR-16: yalnızca danışan, BR-08 penceresinde ve ACTIVE odada işaretler.
    if (isClient() && day.markable && !readOnly()) {
      var actions = make("span", "program-item__actions");
      actions.append(markButton(item, day, "COMPLETED"), markButton(item, day, "SKIPPED"));
      row.append(actions);
    }
    return row;
  }

  function dayRow(day) {
    var li = make("li", "program-day");
    li.setAttribute("data-gun", day.date);
    var head = make("p", "program-day__head");
    head.append(make("strong", null, dayLabel(day.date)));
    head.append(make("span", "program-day__percent", " · Uyum " + percent(day.adherencePercent)));
    var items = make("ul", "program-items");
    day.items.forEach(function (item) {
      items.append(itemRow(item, day));
    });
    li.append(head, items);
    return li;
  }

  function renderProgram() {
    var program = state.program;
    var list = byId("program-gunleri");
    byId("bos-program").hidden = Boolean(program);
    byId("program-ozet").textContent = program
      ? TYPE_LABELS[program.programType] + ": " + trDate(program.startDate) + " – " + trDate(program.endDate)
      : "";
    list.replaceChildren.apply(list, program ? program.days.map(dayRow) : []);
    var edit = byId("program-duzenle");
    edit.textContent = program ? "Programı güncelle" : "Program Ata";
    edit.hidden = isClient() || readOnly(); // FR-14: yalnızca uzman; salt okunur odada yok (V-41)
  }

  async function loadProgram() {
    try {
      var data = await FitDenge.apiRequest("GET", roomPath("/program"));
      state.program = data.program;
      byId("program-hata").hidden = true;
      renderProgram();
    } catch (error) {
      showError(byId("program-hata"), error);
    }
  }

  // BUG-005: uzman programı güncelleyip maddeyi kaldırdıysa eski sayfadaki işaret 404 alır.
  var STALE_PROGRAM = "Program güncellendi, sayfayı yenileyin";

  async function markItem(item, status, button) {
    button.disabled = true;
    try {
      await FitDenge.apiRequest("PUT", "/program-items/" + item.id + "/status", { status: status });
      await loadProgram();
    } catch (error) {
      var stale = error instanceof FitDenge.ApiError && error.status === 404;
      showError(byId("program-hata"), stale ? { message: STALE_PROGRAM } : error);
      button.disabled = false;
    }
  }

  // Program formu: her gün bir metin alanı, her satır bir madde (V-37).
  function existingItems(iso) {
    var days = state.program ? state.program.days : [];
    for (var i = 0; i < days.length; i += 1) {
      if (days[i].date === iso) {
        return days[i].items.map(function (item) { return item.description; });
      }
    }
    return [];
  }

  function currentTexts() {
    var texts = {};
    byId("gun-alanlari").querySelectorAll("textarea").forEach(function (area) {
      texts[area.getAttribute("data-gun")] = area.value;
    });
    return texts;
  }

  function buildDayFields() {
    var start = byId("startDate").value;
    var end = byId("endDate").value;
    var container = byId("gun-alanlari");
    var texts = currentTexts();
    var fields = [];
    for (var iso = start, i = 0; start && end && iso <= end && i < 62; iso = addDays(iso, 1), i += 1) {
      var field = make("div", "form-field");
      var label = make("label", null, dayLabel(iso));
      var area = make("textarea");
      area.id = "gun-" + iso;
      label.setAttribute("for", area.id);
      area.setAttribute("name", "days." + i + ".items");
      area.setAttribute("data-gun", iso);
      area.setAttribute("rows", "3");
      area.value = texts[iso] !== undefined ? texts[iso] : existingItems(iso).join("\n");
      // V-38: bugünden önceki günler değiştirilemez.
      if (iso < state.room.today) {
        area.setAttribute("readonly", "");
      }
      field.append(label, area);
      fields.push(field);
    }
    container.replaceChildren.apply(container, fields);
  }

  function openProgramForm() {
    var program = state.program;
    var today = state.room.today;
    var last = state.room.subscriptionEndDate;
    var week = addDays(today, 6) < last ? addDays(today, 6) : last;
    // V-38 (BUG-004): istek bugün ve sonrasını tanımlar; geçmiş günler ve aradaki boş günler
    // sunucuda olduğu gibi korunur. Bitmiş programda form yeni program gibi bugünden açılır.
    byId("startDate").value = program && program.startDate > today ? program.startDate : today;
    byId("endDate").value = program && program.endDate >= today ? program.endDate : week;
    byId("startDate").setAttribute("min", today);
    byId("endDate").setAttribute("max", last);
    byId("gun-alanlari").replaceChildren();
    buildDayFields();
    FitDenge.clearFieldErrors(byId("program-formu"));
    byId("program-formu").hidden = false;
    byId("program-duzenle").hidden = true;
  }

  function closeProgramForm() {
    byId("program-formu").hidden = true;
    renderProgram();
  }

  function programBody() {
    var days = [];
    byId("gun-alanlari").querySelectorAll("textarea").forEach(function (area) {
      var items = area.value.split("\n").map(function (line) { return line.trim(); })
        .filter(function (line) { return line !== ""; });
      days.push({ date: area.getAttribute("data-gun"), items: items });
    });
    return { startDate: byId("startDate").value, endDate: byId("endDate").value, days: days };
  }

  // "days.3.items.1" gibi madde hataları günün metin alanının yanında gösterilir (UI-04).
  function dayFieldErrors(fieldErrors) {
    var out = {};
    Object.keys(fieldErrors || {}).forEach(function (key) {
      var match = /^(days\.\d+\.items)(\.\d+)?$/.exec(key);
      var name = match ? match[1] : key;
      if (out[name] === undefined) {
        out[name] = fieldErrors[key];
      }
    });
    return out;
  }

  function bindProgramForm() {
    var form = byId("program-formu");
    byId("program-duzenle").addEventListener("click", openProgramForm);
    byId("program-vazgec").addEventListener("click", closeProgramForm);
    byId("gunleri-olustur").addEventListener("click", buildDayFields);
    form.addEventListener("submit", async function (event) {
      event.preventDefault();
      var button = form.querySelector("button[type=submit]");
      button.disabled = true;
      FitDenge.clearFieldErrors(form);
      try {
        var data = await FitDenge.apiRequest("PUT", roomPath("/program"), programBody());
        state.program = data.program;
        closeProgramForm();
      } catch (error) {
        if (!goLogin(error)) {
          FitDenge.showFieldErrors(form, dayFieldErrors(error.fieldErrors), error.message);
        }
      } finally {
        button.disabled = false;
      }
    });
  }

  // ------------------------------------------------------------------ Mesajlar (FR-13, FR-15)
  function senderLine(entry) {
    return entry.sender.fullName + " · " + trDateTime(entry.createdAt);
  }

  function messageRow(message) {
    var fromClient = message.sender.role === "USER";
    // Görünüm: kendi mesajı sağda, karşı tarafınki solda (balon düzeni; işlev değişmez).
    var own = fromClient === isClient();
    var li = make("li", "message" + (fromClient ? " message--client" : " message--expert") +
      (own ? " message--own" : " message--other"));
    li.setAttribute("data-mesaj", String(message.id));
    li.append(make("p", "message__meta", senderLine(message)));
    li.append(make("p", "message__body", message.body)); // NFR-06: textContent
    return li;
  }

  function replyForm(card) {
    var form = make("form", "reply-form");
    form.setAttribute("novalidate", "");
    var field = make("div", "form-field");
    var area = make("textarea");
    area.setAttribute("name", "body");
    area.setAttribute("rows", "2");
    area.setAttribute("maxlength", "1000");
    area.setAttribute("aria-label", "Karta yanıt");
    field.append(area);
    var button = make("button", "button button--small", "Yanıtla");
    button.type = "submit";
    form.append(field, button);
    form.addEventListener("submit", async function (event) {
      event.preventDefault();
      FitDenge.clearFieldErrors(form);
      button.disabled = true;
      try {
        var created = await FitDenge.apiRequest("POST", roomPath("/messages"), {
          body: area.value, replyToCardId: card.id,
        });
        area.value = "";
        await afterSend(created); // BUG-006: karta yanıt da aynı yoldan
      } catch (error) {
        if (!goLogin(error)) {
          FitDenge.showApiError(form, error);
        }
      } finally {
        button.disabled = false;
      }
    });
    return form;
  }

  function cardRow(card) {
    var li = make("li", "summary-card");
    li.setAttribute("data-kart", String(card.id));
    li.append(make("p", "summary-card__title", "Günlük özet – " + trDate(card.summaryDate)));
    li.append(make("p", "message__meta", senderLine(card)));
    li.append(make("p", "summary-card__values",
      "Alınan: " + card.kcalIn + " kcal · Yakılan: " + card.kcalBurned + " kcal · Su: " + card.waterMl + " ml"));
    if (card.note) {
      li.append(make("p", "message__body", card.note));
    }
    li.append(make("ol", "summary-card__replies")); // yanıtlar renderMessages'ta yerleştirilir
    if (!isClient() && !readOnly()) {
      li.append(replyForm(card)); // AC-09.3: uzman karta yanıt yazar
    }
    return li;
  }

  function messageNode(message) {
    return drawn.messages[message.id] || (drawn.messages[message.id] = messageRow(message));
  }

  function cardNode(card) {
    return drawn.cards[card.id] || (drawn.cards[card.id] = cardRow(card));
  }

  // BUG-008: öğeler istenen sıraya getirilir; zaten yerinde olan öğeye dokunulmaz (taşınan öğe
  // tarayıcıda odağını kaybeder). Fazla öğe kalmaz.
  function placeInOrder(parent, nodes) {
    nodes.forEach(function (node, index) {
      if (parent.children[index] !== node) {
        parent.insertBefore(node, parent.children[index] || null);
      }
    });
    while (parent.children.length > nodes.length) {
      parent.children[nodes.length].remove();
    }
  }

  function placeReplies(card) {
    var replies = state.messages.filter(function (m) { return m.replyToCardId === card.id; });
    placeInOrder(cardNode(card).querySelector(".summary-card__replies"), replies.map(messageNode));
  }

  function renderMessages() {
    var entries = state.messages.filter(function (m) { return m.replyToCardId === null; })
      .map(function (m) { return { at: m.createdAt, kind: 1, id: m.id, node: messageNode(m) }; })
      .concat(state.cards.map(function (c) { return { at: c.createdAt, kind: 0, id: c.id, node: cardNode(c) }; }));
    entries.sort(function (a, b) {
      return a.at < b.at ? -1 : a.at > b.at ? 1 : a.kind - b.kind || a.id - b.id;
    });
    state.cards.forEach(placeReplies);
    placeInOrder(byId("mesaj-listesi"), entries.map(function (e) { return e.node; }));
    byId("bos-mesaj").hidden = entries.length > 0;
  }

  // BUG-006: mesajlar kimliğe göre tekrarsız eklenir; lastId yalnızca yoklamayla alınan
  // mesajlarla ilerler (advance), gönderilen mesaj lastId'yi ileri atlatmaz.
  function addMessages(messages, advance) {
    messages.forEach(function (m) {
      var known = state.messages.some(function (x) { return x.id === m.id; });
      if (!known) {
        state.messages.push(m);
      }
      if (advance && m.id > state.lastId) {
        state.lastId = m.id;
      }
    });
    renderMessages();
  }

  async function fetchMessages() {
    var data = await FitDenge.apiRequest("GET", roomPath("/messages?after=" + state.lastId));
    state.cards = data.cards;
    addMessages(data.messages, true);
  }

  // V-35, BUG-006: gönderilen mesaj hemen eklenir; ardından after=<son görülen id> ile alınır ki
  // gönderimden önce yazılmış ama henüz yoklanmamış karşı taraf mesajı atlanmasın.
  async function afterSend(created) {
    addMessages([created], false);
    await loadMessages();
  }

  async function loadMessages() {
    try {
      await fetchMessages();
      byId("mesaj-hata").hidden = true;
    } catch (error) {
      showError(byId("mesaj-hata"), error);
    }
  }

  // V-35: oda açıkken 10 sn'de bir yalnızca yeni mesajlar; sekme gizliyken yoklama durur.
  function schedulePoll() {
    if (state.timer !== null || readOnly() || document.hidden) {
      return;
    }
    state.timer = setTimeout(async function () {
      state.timer = null;
      await loadMessages();
      schedulePoll();
    }, POLL_MS);
  }

  function onVisibility() {
    if (document.hidden) {
      if (state.timer !== null) {
        clearTimeout(state.timer);
        state.timer = null;
      }
      return;
    }
    loadMessages().then(schedulePoll);
  }

  function bindMessageForms() {
    var form = byId("mesaj-formu");
    form.addEventListener("submit", async function (event) {
      event.preventDefault();
      var button = form.querySelector("button[type=submit]");
      button.disabled = true;
      FitDenge.clearFieldErrors(form);
      try {
        var created = await FitDenge.apiRequest("POST", roomPath("/messages"), { body: byId("mesaj").value });
        byId("mesaj").value = "";
        await afterSend(created); // V-35, BUG-006
      } catch (error) {
        if (!goLogin(error)) {
          FitDenge.showApiError(form, error);
        }
      } finally {
        button.disabled = false;
      }
    });
    var summary = byId("ozet-formu");
    summary.addEventListener("submit", async function (event) {
      event.preventDefault();
      var button = summary.querySelector("button[type=submit]");
      button.disabled = true;
      FitDenge.clearFieldErrors(summary);
      try {
        var note = byId("ozet-notu").value;
        await FitDenge.apiRequest("POST", roomPath("/daily-summary"), note.trim() ? { note: note } : {});
        byId("ozet-notu").value = "";
        await fetchMessages();
      } catch (error) {
        if (!goLogin(error)) {
          FitDenge.showApiError(summary, error); // V-40: "Bugünün özeti zaten gönderildi"
        }
      } finally {
        button.disabled = false;
      }
    });
  }

  // ------------------------------------------------------------------ Danışan kayıtları (FR-15)
  function listRows(node, rows) {
    node.replaceChildren.apply(node, rows.map(function (text) { return make("li", null, text); }));
  }

  function renderLogs(data) {
    var inWindow = data.inWindow;
    var notice = byId("kayit-pencere");
    notice.textContent = inWindow ? "" : "Bu tarih için kayıt gösterilmez (abonelik başlangıcından en fazla 7 gün önce: " +
      trDate(data.windowStart) + ").";
    notice.hidden = inWindow;
    byId("kayit-ozet").hidden = !inWindow;
    byId("kayit-ogun-baslik").hidden = !inWindow;
    byId("kayit-egzersiz-baslik").hidden = !inWindow;
    if (!inWindow) {
      listRows(byId("kayit-ogunler"), []);
      listRows(byId("kayit-egzersizler"), []);
      return;
    }
    var values = {
      intake: data.energy.intakeKcal + " kcal",
      burned: data.energy.burnedKcal + " kcal",
      net: data.energy.netKcal + " kcal",
      water: data.water.consumedMl + " ml",
      adherence: percent(data.adherencePercent),
    };
    byId("kayit-ozet").querySelectorAll("[data-kayit]").forEach(function (node) {
      node.textContent = values[node.getAttribute("data-kayit")];
    });
    var meals = [];
    data.meals.meals.forEach(function (group) {
      group.items.forEach(function (item) {
        meals.push(group.label + ": " + item.foodName + " " + item.quantityG + " g · " + item.kcal + " kcal");
      });
    });
    listRows(byId("kayit-ogunler"), meals.length ? meals : ["Kayıt yok"]);
    var workouts = data.workouts.items.map(function (w) {
      return w.label + " " + w.durationMin + " dk · " + w.burnedKcal + " kcal";
    });
    listRows(byId("kayit-egzersizler"), workouts.length ? workouts : ["Kayıt yok"]);
  }

  async function loadLogs() {
    var day = byId("kayit-tarihi").value;
    byId("kayit-hata").hidden = true;
    try {
      renderLogs(await FitDenge.apiRequest("GET", roomPath("/client-logs" + (day ? "?date=" + day : ""))));
    } catch (error) {
      byId("kayit-ozet").hidden = true;
      showError(byId("kayit-hata"), error); // AC-09.4: süresi dolan abonelikte 403
    }
  }

  function bindLogs() {
    byId("kayit-tarihi").value = state.room.today;
    byId("kayit-formu").addEventListener("submit", function (event) {
      event.preventDefault();
      loadLogs();
    });
    return loadLogs();
  }

  // ------------------------------------------------------------------ Başlangıç
  // Görünüm: "Mesajlar" / "Program" / "Danışan kayıtları" sekmeleri; yalnızca bir bölüm görünür.
  var TABS = [
    ["mesajlar", "sekme-mesajlar", "sekme-dugme-mesajlar"],
    ["program", "sekme-program", "sekme-dugme-program"],
    ["kayitlar", "sekme-kayitlar", "kayitlar-baglantisi"],
  ];

  function showTab(name) {
    TABS.forEach(function (tab) {
      var link = byId(tab[2]);
      var active = tab[0] === name;
      if (link) {
        link.setAttribute("aria-current", active ? "true" : "false");
      }
      if (active) {
        byId(tab[1]).classList.remove("is-tab-off");
      } else {
        byId(tab[1]).classList.add("is-tab-off");
      }
    });
  }

  function bindTabs() {
    TABS.forEach(function (tab) {
      var link = byId(tab[2]);
      link.addEventListener("click", function (event) {
        if (event && event.preventDefault) {
          event.preventDefault();
        }
        showTab(tab[0]);
      });
    });
    showTab("mesajlar");
  }

  async function initRoom() {
    var parts = window.location.pathname.split("/");
    try {
      state.room = await FitDenge.apiRequest("GET", "/rooms/" + encodeURIComponent(parts[parts.length - 1]));
    } catch (error) {
      showError(byId("oda-hata"), error); // 403 / 404: oda içeriği gösterilmez (NFR-05)
      return;
    }
    fillSummary(state.room);
    var client = isClient();
    byId("oda-sekmeler").hidden = false;
    byId("sekme-program").hidden = false;
    byId("sekme-mesajlar").hidden = false;
    byId("mesaj-formu").hidden = readOnly(); // V-41
    byId("ozet-formu").hidden = readOnly() || !client; // AC-09.3: danışan gönderir
    byId("sekme-kayitlar").hidden = client; // AC-09.2: yalnızca uzman
    byId("kayitlar-baglantisi").hidden = client;
    bindTabs();
    bindProgramForm();
    bindMessageForms();
    var loads = [loadProgram(), loadMessages()];
    if (!client) {
      loads.push(bindLogs());
    }
    await Promise.all(loads);
    if (document.addEventListener) {
      document.addEventListener("visibilitychange", onVisibility);
    }
    schedulePoll();
  }

  if (document.body.hasAttribute("data-oda-sayfasi")) {
    Promise.resolve().then(initRoom);
  }
})(window.FitDenge);
