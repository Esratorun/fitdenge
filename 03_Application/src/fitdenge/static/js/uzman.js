/*
 * FitDenge M4 Uzman doğrulama ekranları – FR-09, FR-10, BR-02, BR-07, BR-09, UC-03, UI-02, UI-04,
 * NFR-05, NFR-06, V-04, V-25, V-26, V-28, V-29.
 *
 * - Kayıt (/kayit): rol Diyetisyen / Spor Koçu seçilince uzman alanları ve belge seçimi görünür
 *   (FR-09); gönderimi hesap.js yapar.
 * - Başvuru durumu (/basvuru-durumu): "Başvurunuz incelemede" (AC-06.1), ret gerekçesi ve yeniden
 *   başvuru tarihi (UC-03 4a), BR-07 engeli (AC-06.3) veya "Yeniden başvur" bağlantısı (V-25).
 * - Yeniden başvuru (/yeniden-basvuru): önceki değerlerle dolu form, 1-3 yeni belge (V-25, BR-09);
 *   BR-07 engeli varsa form gösterilmez, Başvuru durumu ekranına gidilir (PR #9 notu 4).
 * - Bekleyen Başvurular (/bekleyen-basvurular): belgeler yeni sekmede; Onayla / Reddet (FR-10).
 * - Danışanlarım (/danisanlarim): "Onaylı Uzman" rozeti ve ACTIVE abonelikler, odaya bağlantı
 *   (V-04, V-31; M5).
 * - Profil (/profil): uzman bilgileri, rozet ve aylık ücret değişikliği (V-26, V-28).
 * Kurallar ve mesajlar sunucudadır; tarayıcı yalnızca gösterir. Metinler textContent ile (NFR-06).
 */
(function (FitDenge) {
  "use strict";

  var EXPERT_ROLES = ["DIETITIAN", "COACH"];
  var STATUS_LABELS = { PENDING: "İncelemede", APPROVED: "Onaylandı", REJECTED: "Reddedildi" };
  var ROLE_LABELS = { DIETITIAN: "Diyetisyen", COACH: "Spor Koçu" };
  var APPROVED_MESSAGE = "Başvuru onaylandı.";
  var REJECTED_MESSAGE = "Başvuru reddedildi.";
  var FEE_SAVED = "Aylık ücret güncellendi.";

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

  // "2026-12-08" veya "2026-12-08T10:00:00+03:00" → "08.12.2026" (sunucu saati Europe/Istanbul).
  function trDate(value) {
    return value ? value.slice(0, 10).split("-").reverse().join(".") : "–";
  }

  function fee(value) {
    return value === null || value === undefined ? "–" : value + " TL";
  }

  function fill(selector, attr, values) {
    document.querySelectorAll(selector).forEach(function (node) {
      var value = values[node.getAttribute(attr)];
      node.textContent = value === null || value === undefined || value === "" ? "–" : value;
    });
  }

  // Ortak form gönderimi: düğme kilitlenir, alan hataları alanın yanında (UI-04).
  function bindSubmit(form, submit) {
    form.addEventListener("submit", async function (event) {
      event.preventDefault();
      var button = form.querySelector("button[type=submit]");
      button.disabled = true;
      FitDenge.clearFieldErrors(form);
      try {
        await submit();
      } catch (error) {
        if (!goLogin(error)) {
          FitDenge.showApiError(form, error);
        }
      } finally {
        button.disabled = false;
      }
    });
  }

  // ---------------------------------------------------------------- Kayıt (FR-09)
  function initRegister() {
    var role = byId("role");
    var fields = byId("uzman-alanlari");
    function toggle() {
      fields.hidden = EXPERT_ROLES.indexOf(role.value) === -1;
    }
    role.addEventListener("change", toggle);
    toggle();
  }

  // ---------------------------------------------------------------- Başvuru durumu (V-04)
  function renderStatus(data) {
    byId("durum-mesaji").textContent = data.message || "";
    byId("durum-bilgileri").hidden = data.status === null;
    var rejected = data.status === "REJECTED";
    fill("[data-durum]", "data-durum", {
      status: STATUS_LABELS[data.status],
      submittedAt: trDate(data.submittedAt),
      decidedAt: data.decidedAt ? trDate(data.decidedAt) : "–",
      rejectionReason: data.rejectionReason,
      reapplyDate: rejected ? trDate(data.reapplyDate) : "–",
      applicationCount: data.applicationCount + " / " + data.maxApplications,
    });
    var block = byId("yeniden-engel");
    block.textContent = rejected && data.reapplyBlock ? data.reapplyBlock : "";
    block.hidden = !block.textContent;
    byId("yeniden-baglanti").hidden = !rejected || Boolean(data.reapplyBlock);
  }

  async function initStatus() {
    try {
      renderStatus(await FitDenge.apiRequest("GET", "/me/application"));
    } catch (error) {
      showError(byId("durum-hata"), error);
    }
  }

  // ---------------------------------------------------------------- Yeniden başvuru (V-25)
  function applicationBody(form) {
    var body = new FormData();
    ["specialtyDescription", "bio", "monthlyFee"].forEach(function (name) {
      var value = form.elements[name].value;
      if (value.trim() !== "") {
        body.append(name, value);
      }
    });
    Array.prototype.forEach.call(form.elements.documents.files, function (file) {
      body.append("documents", file, file.name);
    });
    return body;
  }

  async function initReapply() {
    var form = byId("yeniden-basvuru-formu");
    var data = await FitDenge.apiRequest("GET", "/me/application");
    if (data.reapplyBlock) {
      // PR #9 notu 4, BR-07, SRS 6.3: PENDING varken, APPROVED sonrası veya BR-07 koşulu
      // sağlanmıyorsa form gösterilmez; neden Başvuru durumu ekranında görünür (API de 409).
      window.location.assign("/basvuru-durumu");
      return;
    }
    form.hidden = false;
    if (data.profile) {
      form.elements.specialtyDescription.value = data.profile.specialtyDescription;
      form.elements.bio.value = data.profile.bio;
      form.elements.monthlyFee.value = data.profile.monthlyFee;
    }
    bindSubmit(form, async function () {
      await FitDenge.apiRequest("POST", "/expert-applications", applicationBody(form));
      window.location.assign("/basvuru-durumu");
    });
  }

  // ---------------------------------------------------------------- Bekleyen Başvurular (FR-10)
  function documentLink(document_) {
    var item = document.createElement("li");
    var link = document.createElement("a");
    link.href = document_.url;
    link.target = "_blank";
    link.rel = "noopener";
    link.textContent = document_.filename;
    item.append(link);
    return item;
  }

  function applicationCard(application) {
    var card = byId("basvuru-sablonu").content.firstElementChild.cloneNode(true);
    var profile = application.profile || {};
    var values = {
      fullName: application.applicant.fullName,
      role: ROLE_LABELS[application.applicant.role] || application.applicant.role,
      email: application.applicant.email,
      submittedAt: trDate(application.submittedAt),
      specialtyDescription: profile.specialtyDescription,
      monthlyFee: fee(profile.monthlyFee),
      bio: profile.bio,
    };
    card.querySelectorAll("[data-basvuru]").forEach(function (node) {
      var name = node.getAttribute("data-basvuru");
      if (name === "documents") {
        application.documents.forEach(function (d) {
          node.append(documentLink(d));
        });
      } else {
        node.textContent = values[name] || "–";
      }
    });
    var reason = card.querySelector("textarea[name=reason]");
    reason.id = "gerekce-" + application.id;
    card.querySelector("label").htmlFor = reason.id;
    bindDecisions(card, application.id);
    return card;
  }

  function bindDecisions(card, id) {
    var form = card.querySelector("form");
    card.querySelectorAll("[data-karar]").forEach(function (button) {
      button.addEventListener("click", async function () {
        var action = button.getAttribute("data-karar");
        var body = action === "reject" ? { reason: form.elements.reason.value } : undefined;
        FitDenge.clearFieldErrors(form);
        button.disabled = true;
        try {
          await FitDenge.apiRequest("POST", "/admin/applications/" + id + "/" + action, body);
          card.remove();
          decided[action] += 1;
          updateCounts();
          byId("karar-sonuc").textContent = action === "reject" ? REJECTED_MESSAGE : APPROVED_MESSAGE;
          byId("bos-liste").hidden = byId("basvuru-listesi").children.length > 0;
        } catch (error) {
          if (!goLogin(error)) {
            FitDenge.showApiError(form, error);
          }
        } finally {
          button.disabled = false;
        }
      });
    });
  }

  // Görünüm: üstteki sayılar. Bekleyen = listedeki başvuru sayısı; onay/ret sayıları bu oturumda
  // verilen kararlardır (mevcut uç noktalar yalnızca bekleyenleri döndürür; yeni veri alanı yok).
  var decided = { approve: 0, reject: 0 };

  function updateCounts() {
    byId("sayi-bekleyen").textContent = String(byId("basvuru-listesi").children.length);
    byId("sayi-onayli").textContent = String(decided.approve);
    byId("sayi-reddedilen").textContent = String(decided.reject);
  }

  async function initPending() {
    var list = byId("basvuru-listesi");
    try {
      var data = await FitDenge.apiRequest("GET", "/admin/applications");
      list.replaceChildren.apply(list, data.applications.map(applicationCard));
      byId("bos-liste").hidden = data.applications.length > 0;
      updateCounts();
    } catch (error) {
      showError(byId("liste-hata"), error);
    }
  }

  // ---------------------------------------------------------------- Danışanlarım (V-04, M5)
  // ACTIVE abonelikler: ad, başlangıç/bitiş ve odaya bağlantı (UC-04 adım 7, V-31).
  function clientItem(client) {
    var item = document.createElement("li");
    item.className = "result-list__item";
    item.textContent =
      client.fullName + " – " + trDate(client.startedAt) + " / " + trDate(client.endsAt) + " ";
    if (client.roomId !== null && client.roomId !== undefined) {
      var link = document.createElement("a");
      link.href = "/oda/" + client.roomId;
      link.textContent = "Odaya git";
      item.appendChild(link);
    }
    return item;
  }

  async function initClients() {
    var list = byId("danisan-listesi");
    try {
      var data = await FitDenge.apiRequest("GET", "/experts/me/clients");
      byId("onay-rozeti").hidden = false; // Yalnızca onaylı uzman bu listeyi alır (BR-02).
      list.replaceChildren.apply(list, data.clients.map(clientItem));
      byId("bos-danisan").hidden = data.clients.length > 0;
    } catch (error) {
      showError(byId("danisan-hata"), error);
    }
  }

  // ---------------------------------------------------------------- Profil (V-26)
  function fillExpert(profile) {
    fill("[data-uzman-alan]", "data-uzman-alan", {
      specialtyDescription: profile.specialtyDescription,
      bio: profile.bio,
      monthlyFee: fee(profile.monthlyFee),
    });
  }

  async function initProfile() {
    var me = await FitDenge.apiRequest("GET", "/me");
    if (EXPERT_ROLES.indexOf(me.role) === -1) {
      return;
    }
    var data = await FitDenge.apiRequest("GET", "/me/application");
    if (!data.profile) {
      return;
    }
    byId("uzman-bolumu").hidden = false;
    byId("onay-rozeti").hidden = !data.approvedExpert;
    fillExpert(data.profile);
    var form = byId("ucret-formu");
    var result = byId("ucret-sonuc");
    form.elements.monthlyFee.value = data.profile.monthlyFee;
    bindSubmit(form, async function () {
      result.textContent = "";
      var value = form.elements.monthlyFee.value;
      var body = value.trim() === "" ? {} : { monthlyFee: value };
      var updated = await FitDenge.apiRequest("PUT", "/me/monthly-fee", body);
      data.profile.monthlyFee = updated.monthlyFee;
      fillExpert(data.profile);
      result.textContent = FEE_SAVED;
    });
  }

  var PAGES = {
    kayit: initRegister,
    "basvuru-durumu": initStatus,
    "yeniden-basvuru": initReapply,
    "bekleyen-basvurular": initPending,
    danisanlarim: initClients,
    profil: initProfile,
  };
  var init = PAGES[document.body.getAttribute("data-uzman")];
  if (init) {
    Promise.resolve()
      .then(init)
      .catch(function (error) {
        if (!goLogin(error)) {
          var form = document.querySelector("#app-main form");
          if (form) {
            FitDenge.showApiError(form, error);
          }
        }
      });
  }
})(window.FitDenge);
