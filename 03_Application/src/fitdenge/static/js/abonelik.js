/*
 * FitDenge M5 Abonelik ekranları – FR-11, FR-12, BR-02, BR-04, BR-05, BR-06, UC-04, UI-04,
 * NFR-06, V-15, V-31, V-33.
 *
 * - Uzmanlar (/uzmanlar): onaylı uzmanlar, uzman türü filtresi (V-15); ad, rozet, tür, uzmanlık,
 *   özgeçmiş, ücret ve kontenjan ("12/20 aktif danışan" / "Kontenjan dolu", V-33).
 * - Uzman profili (/uzmanlar/{id}): "Abone Ol" → simüle ödeme ekranı (tutar onayı); Vazgeç
 *   ödeme ekranını kapatır, istek gönderilmez (UC-04 4a). Kontenjan doluysa "Abone Ol" pasif ve
 *   "Kontenjan dolu" görünür (AC-08.2). Başarıda odaya gidilir (UC-04 adım 7).
 * - Aboneliklerim (/aboneliklerim): durum, başlangıç/bitiş, ödenen ücret, iade; ACTIVE abonelikte
 *   onay sorusuyla "İptal et" (BR-06).
 * - Görünüm (görsel iyileştirme, istemci tarafı): uzman kartında avatar ve kontenjan çubuğu, ücrete
 *   göre sıralama, "Kontenjanı dolu olanları gizle"; Aboneliklerim'de durum rozeti ve "Tümü / Aktif".
 *   İptal onayı sayfa içi pencerededir (FitDenge.confirm).
 * Kurallar ve mesajlar sunucudadır; tarayıcı yalnızca gösterir. Metinler textContent ile (NFR-06).
 */
(function (FitDenge) {
  "use strict";

  var ROLE_LABELS = { DIETITIAN: "Diyetisyen", COACH: "Spor Koçu" };
  var STATUS_LABELS = { ACTIVE: "Aktif", CANCELLED: "İptal edildi", EXPIRED: "Süresi doldu" };
  var CAPACITY_FULL = "Kontenjan dolu"; // AC-08.2
  var CANCEL_QUESTION =
    "Aboneliği iptal etmek istediğinize emin misiniz? İlk 72 saat içinde %100, sonrasında %0 iade yapılır.";

  function byId(id) {
    return document.getElementById(id);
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

  // "2026-12-08T10:00:00+03:00" → "08.12.2026 10:00" (sunucu saati Europe/Istanbul).
  function trDateTime(value) {
    if (!value) {
      return "–";
    }
    return value.slice(0, 10).split("-").reverse().join(".") + " " + value.slice(11, 16);
  }

  function money(value) {
    return value === null || value === undefined ? "–" : value + " TL";
  }

  function capacityText(expert) {
    return expert.isFull
      ? CAPACITY_FULL
      : expert.activeClients + "/" + expert.capacity + " aktif danışan";
  }

  // Kontenjan çubuğu doluluk yüzdesi (yalnızca görünüm; kural sunucudadır, BR-04).
  function capacityPercent(expert) {
    if (!expert.capacity) {
      return 0;
    }
    return Math.min(100, Math.round((expert.activeClients * 100) / expert.capacity));
  }

  function expertValues(expert) {
    return {
      avatar: FitDenge.initials(expert.fullName),
      fullName: expert.fullName,
      role: ROLE_LABELS[expert.role] || expert.role,
      specialtyDescription: expert.specialtyDescription,
      bio: expert.bio,
      monthlyFee: money(expert.monthlyFee),
      capacity: capacityText(expert),
    };
  }

  function fill(root, attr, values) {
    root.querySelectorAll("[" + attr + "]").forEach(function (node) {
      var value = values[node.getAttribute(attr)];
      if (value !== undefined) {
        node.textContent = value === null || value === "" ? "–" : value;
      }
    });
  }

  function lastSegment() {
    var parts = window.location.pathname.split("/");
    return parts[parts.length - 1];
  }

  // ---------------------------------------------------------------- Uzmanlar (FR-11)
  function expertCard(expert) {
    var card = byId("uzman-sablonu").content.firstElementChild.cloneNode(true);
    fill(card, "data-kart", expertValues(expert));
    var link = card.querySelector("[data-kart=link]");
    link.textContent = "Profili gör";
    link.href = "/uzmanlar/" + expert.id;
    var bar = card.querySelector("[data-kart=bar]");
    if (bar) {
      bar.setAttribute("style", "width: " + capacityPercent(expert) + "%");
    }
    if (expert.isFull) {
      card.classList.add("expert-card--full");
    }
    return card;
  }

  // Görünüm: ücrete göre sıralama ve kontenjanı dolu uzmanları gizleme yalnızca istemcidedir.
  var experts = [];

  function visibleExperts() {
    var list = experts.slice();
    if (byId("dolu-gizle").checked) {
      list = list.filter(function (expert) {
        return !expert.isFull;
      });
    }
    var order = byId("siralama").value;
    if (order) {
      var sign = order === "azalan" ? -1 : 1;
      list.sort(function (a, b) {
        return sign * (Number(a.monthlyFee) - Number(b.monthlyFee));
      });
    }
    return list;
  }

  function renderExperts() {
    var list = byId("uzman-listesi");
    var shown = visibleExperts();
    list.replaceChildren.apply(list, shown.map(expertCard));
    byId("bos-liste").hidden = shown.length > 0;
  }

  async function loadExperts() {
    var type = byId("type").value;
    byId("liste-hata").hidden = true;
    try {
      var data = await FitDenge.apiRequest("GET", "/experts" + (type ? "?type=" + type : ""));
      experts = data.experts;
      renderExperts();
    } catch (error) {
      showError(byId("liste-hata"), error);
    }
  }

  function initExperts() {
    byId("type").addEventListener("change", loadExperts);
    byId("siralama").addEventListener("change", renderExperts);
    byId("dolu-gizle").addEventListener("change", renderExperts);
    return loadExperts();
  }

  // ---------------------------------------------------------------- Uzman profili (UC-04)
  function bindPayment(expert) {
    var panel = byId("odeme-paneli");
    var form = byId("odeme-formu");
    byId("abone-ol").addEventListener("click", function () {
      if (expert.isFull) {
        return; // AC-08.2: pasif düğme; ödeme ekranı açılmaz.
      }
      FitDenge.clearFieldErrors(form);
      panel.hidden = false;
    });
    byId("vazgec").addEventListener("click", function () {
      FitDenge.clearFieldErrors(form);
      panel.hidden = true; // UC-04 4a: abonelik oluşmaz, profil ekranına dönülür.
    });
    form.addEventListener("submit", async function (event) {
      event.preventDefault();
      var button = form.querySelector("button[type=submit]");
      button.disabled = true;
      FitDenge.clearFieldErrors(form);
      try {
        var created = await FitDenge.apiRequest("POST", "/subscriptions", { expertId: expert.id });
        window.location.assign("/oda/" + created.roomId); // UC-04 adım 7
      } catch (error) {
        if (!goLogin(error)) {
          FitDenge.showApiError(form, error); // 409 nedeni (AC-08.3) ödeme ekranında
        }
      } finally {
        button.disabled = false;
      }
    });
  }

  async function initExpertProfile() {
    var expert;
    try {
      expert = await FitDenge.apiRequest("GET", "/experts/" + encodeURIComponent(lastSegment()));
    } catch (error) {
      showError(byId("profil-hata"), error);
      return;
    }
    byId("uzman-adi").textContent = expert.fullName;
    byId("onay-rozeti").hidden = !expert.approvedBadge;
    fill(byId("profil-bilgileri"), "data-profil", expertValues(expert));
    byId("profil-bilgileri").hidden = false;
    var subscribe = byId("abone-ol");
    subscribe.hidden = false;
    subscribe.disabled = expert.isFull;
    byId("kontenjan-dolu").hidden = !expert.isFull;
    byId("odeme-uzman").textContent = expert.fullName;
    byId("odeme-tutari").textContent = money(expert.monthlyFee);
    bindPayment(expert);
  }

  // ---------------------------------------------------------------- Aboneliklerim (FR-12, BR-06)
  function subscriptionValues(s) {
    return {
      expert: s.expert.fullName + " – " + (ROLE_LABELS[s.expert.role] || s.expert.role),
      client: s.client.fullName,
      status: STATUS_LABELS[s.status] || s.status,
      startedAt: trDateTime(s.startedAt),
      endsAt: trDateTime(s.endsAt),
      monthlyFee: money(s.monthlyFee),
      refundAmount: money(s.refundAmount),
    };
  }

  function subscriptionCard(s) {
    var card = byId("abonelik-sablonu").content.firstElementChild.cloneNode(true);
    fill(card, "data-abonelik-alan", subscriptionValues(s));
    card.querySelector("[data-abonelik-alan=status]").className = "badge badge--" + String(s.status).toLowerCase();
    var room = card.querySelector("[data-abonelik-alan=room]");
    room.textContent = "Odaya git";
    room.hidden = s.roomId === null;
    room.href = "/oda/" + s.roomId;
    var cancel = card.querySelector("[data-abonelik-alan=cancel]");
    cancel.textContent = "İptal et";
    cancel.hidden = s.status !== "ACTIVE";
    cancel.addEventListener("click", function () {
      cancelSubscription(s, cancel);
    });
    return card;
  }

  async function cancelSubscription(s, button) {
    if (!(await FitDenge.confirm(CANCEL_QUESTION, "Aboneliği iptal et"))) {
      return; // Onay verilmezse istek gönderilmez.
    }
    button.disabled = true;
    try {
      var result = await FitDenge.apiRequest("POST", "/subscriptions/" + s.id + "/cancel");
      byId("iptal-sonuc").textContent =
        "Abonelik iptal edildi. İade tutarı: " + money(result.refundAmount);
      await loadSubscriptions();
    } catch (error) {
      showError(byId("abonelik-hata"), error);
      button.disabled = false;
    }
  }

  // Görünüm: "Tümü" / "Aktif" filtresi yalnızca istemcidedir.
  var subscriptions = [];
  var subscriptionFilter = "all";

  function renderSubscriptions() {
    var list = byId("abonelik-listesi");
    var shown = subscriptions.filter(function (s) {
      return subscriptionFilter === "all" || s.status === "ACTIVE";
    });
    list.replaceChildren.apply(list, shown.map(subscriptionCard));
    byId("bos-abonelik").hidden = subscriptions.length > 0;
    byId("bos-aktif").hidden = subscriptions.length === 0 || shown.length > 0;
  }

  function setSubscriptionFilter(filter) {
    subscriptionFilter = filter;
    byId("abonelik-filtre-tumu").setAttribute("aria-pressed", filter === "all" ? "true" : "false");
    byId("abonelik-filtre-aktif").setAttribute("aria-pressed", filter === "active" ? "true" : "false");
    renderSubscriptions();
  }

  async function loadSubscriptions() {
    try {
      var data = await FitDenge.apiRequest("GET", "/me/subscriptions");
      subscriptions = data.subscriptions;
      renderSubscriptions();
    } catch (error) {
      showError(byId("abonelik-hata"), error);
    }
  }

  function initSubscriptions() {
    byId("abonelik-filtre-tumu").addEventListener("click", function () {
      setSubscriptionFilter("all");
    });
    byId("abonelik-filtre-aktif").addEventListener("click", function () {
      setSubscriptionFilter("active");
    });
    return loadSubscriptions();
  }

  var PAGES = {
    uzmanlar: initExperts,
    "uzman-profili": initExpertProfile,
    aboneliklerim: initSubscriptions,
  };
  var init = PAGES[document.body.getAttribute("data-abonelik")];
  if (init) {
    Promise.resolve().then(init);
  }
})(window.FitDenge);
