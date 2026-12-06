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
 * - Oda (/oda/{id}): oda özeti (V-31); ACTIVE değilse salt okunur uyarısı (BR-05).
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

  function expertValues(expert) {
    return {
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
    return card;
  }

  async function loadExperts() {
    var list = byId("uzman-listesi");
    var type = byId("type").value;
    byId("liste-hata").hidden = true;
    try {
      var data = await FitDenge.apiRequest("GET", "/experts" + (type ? "?type=" + type : ""));
      list.replaceChildren.apply(list, data.experts.map(expertCard));
      byId("bos-liste").hidden = data.experts.length > 0;
    } catch (error) {
      showError(byId("liste-hata"), error);
    }
  }

  function initExperts() {
    byId("type").addEventListener("change", loadExperts);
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
    if (!window.confirm(CANCEL_QUESTION)) {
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

  async function loadSubscriptions() {
    var list = byId("abonelik-listesi");
    try {
      var data = await FitDenge.apiRequest("GET", "/me/subscriptions");
      list.replaceChildren.apply(list, data.subscriptions.map(subscriptionCard));
      byId("bos-abonelik").hidden = data.subscriptions.length > 0;
    } catch (error) {
      showError(byId("abonelik-hata"), error);
    }
  }

  // ---------------------------------------------------------------- Oda özeti (V-31)
  async function initRoom() {
    try {
      var room = await FitDenge.apiRequest("GET", "/rooms/" + encodeURIComponent(lastSegment()));
      var s = room.subscription;
      fill(byId("oda-bilgileri"), "data-oda", subscriptionValues(s));
      byId("oda-bilgileri").hidden = false;
      var warning = byId("oda-uyari");
      warning.textContent = s.readOnly ? room.notice : "";
      warning.hidden = !s.readOnly; // BR-05: ACTIVE değilse durum açıkça gösterilir.
      byId("oda-not").textContent = s.readOnly ? "" : room.notice;
    } catch (error) {
      showError(byId("oda-hata"), error);
    }
  }

  var PAGES = {
    uzmanlar: initExperts,
    "uzman-profili": initExpertProfile,
    aboneliklerim: loadSubscriptions,
    oda: initRoom,
  };
  var init = PAGES[document.body.getAttribute("data-abonelik")];
  if (init) {
    Promise.resolve().then(init);
  }
})(window.FitDenge);
