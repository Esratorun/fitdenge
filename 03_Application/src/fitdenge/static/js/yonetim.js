/*
 * FitDenge admin kullanıcı yönetimi (/yonetim) – FR-20, UI-01, UI-04, NFR-05, NFR-06, V-49, V-50.
 *
 * - Liste: GET /admin/users?q=&role=&status=&before=; en yeni üstte 20'şer, "Daha fazla göster"
 *   (V-43 kalıbı). Satır: ad, e-posta, rol, durum (uzmanda başvuru durumu), kayıt tarihi.
 * - Ekle (V-49): kayıtla aynı alanlar; uzmanda FR-09 alanları, belge yok; KVKK beyan kutusu.
 * - Düzenle: rol ve şifre dışındaki alanlar (PUT /admin/users/{id}); hatalar alanın yanında.
 * - Şifre ata (V-50): yalnızca yeni şifre; mevcut şifre hiçbir yerde gösterilmez.
 * - Sil (V-50): sayfa içi onay penceresi, ardından DELETE (pasife alma); 409 mesajı listede.
 * Metinler textContent ile yazılır; HTML işlenmez (NFR-06).
 */
(function (FitDenge) {
  "use strict";

  var ROLE_LABELS = { USER: "Danışan", DIETITIAN: "Diyetisyen", COACH: "Spor Koçu" };
  var APPLICATION_LABELS = { PENDING: "başvuru bekliyor", APPROVED: "onaylı uzman", REJECTED: "başvuru reddedildi" };
  var EXPERT_ROLES = ["DIETITIAN", "COACH"];
  var MESSAGES = {
    created: "Hesap eklendi.",
    updated: "Hesap güncellendi.",
    password: "Yeni şifre atandı.",
    deleted: "Hesap silindi (pasife alındı).",
  };

  var state = { nextBefore: null, editing: null, passwordFor: null };

  function byId(id) {
    return document.getElementById(id);
  }

  function trDate(iso) {
    return iso ? iso.slice(0, 10).split("-").reverse().join(".") : "–";
  }

  function statusText(user) {
    var text = user.active ? "Aktif" : "Pasif";
    if (user.applicationStatus) {
      text += " · " + APPLICATION_LABELS[user.applicationStatus];
    }
    return text;
  }

  function showListError(error) {
    var node = byId("liste-hata");
    node.textContent = error && error.message ? error.message : "Beklenmeyen bir hata oluştu.";
    node.hidden = false;
  }

  function announce(key) {
    byId("liste-hata").hidden = true;
    byId("islem-sonuc").textContent = MESSAGES[key];
  }

  // ------------------------------------------------------------------ Liste
  function query(reset) {
    var form = byId("filtre-formu");
    var params = [];
    ["q", "role", "status"].forEach(function (name) {
      var value = form.elements[name].value.trim();
      if (value !== "") {
        params.push(name + "=" + encodeURIComponent(value));
      }
    });
    if (!reset && state.nextBefore !== null) {
      params.push("before=" + state.nextBefore);
    }
    return "/admin/users" + (params.length ? "?" + params.join("&") : "");
  }

  function userRow(user) {
    var row = byId("kullanici-sablonu").content.firstElementChild.cloneNode(true);
    row.setAttribute("data-kullanici-id", String(user.id));
    var values = {
      fullName: user.fullName,
      email: user.email,
      role: ROLE_LABELS[user.role] || user.role,
      status: statusText(user),
      createdAt: trDate(user.createdAt),
    };
    row.querySelectorAll("[data-kullanici]").forEach(function (node) {
      var name = node.getAttribute("data-kullanici");
      if (name === "actions") {
        node.hidden = !user.active; // V-50: pasif hesapta işlem yok (geri alma kapsam dışı)
      } else {
        node.textContent = values[name];
      }
    });
    bindRowActions(row, user);
    return row;
  }

  async function loadUsers(reset) {
    var list = byId("kullanici-listesi");
    try {
      var page = await FitDenge.apiRequest("GET", query(reset));
      if (reset) {
        list.replaceChildren();
      }
      page.users.forEach(function (user) { list.append(userRow(user)); });
      state.nextBefore = page.nextBefore;
      byId("daha-fazla").hidden = page.nextBefore === null;
      byId("bos-liste").hidden = list.children.length > 0;
    } catch (error) {
      showListError(error);
    }
  }

  // ------------------------------------------------------------------ Ekle / Düzenle
  function setExpertFields(visible) {
    byId("uzman-alanlari").hidden = !visible;
  }

  function setCreateOnly(visible) {
    byId("hesap-formu").querySelectorAll("[data-yalniz-ekle]").forEach(function (node) {
      node.hidden = !visible;
    });
  }

  function fillForm(detail) {
    var form = byId("hesap-formu");
    var profile = detail.profile || {};
    var values = {
      fullName: detail.fullName, email: detail.email, birthDate: detail.birthDate,
      heightCm: detail.heightCm, weightKg: detail.weightKg,
      specialtyDescription: profile.specialtyDescription, bio: profile.bio, monthlyFee: profile.monthlyFee,
    };
    Object.keys(values).forEach(function (name) {
      var value = values[name];
      form.elements[name].value = value === null || value === undefined ? "" : String(value);
    });
  }

  function openForm(detail) {
    var form = byId("hesap-formu");
    form.reset();
    FitDenge.clearFieldErrors(form);
    state.editing = detail;
    byId("sifre-bolumu").hidden = true;
    byId("hesap-baslik").textContent = detail ? "Hesabı düzenle – " + detail.fullName : "Yeni hesap";
    setCreateOnly(!detail);
    setExpertFields(detail ? EXPERT_ROLES.indexOf(detail.role) !== -1 : false);
    if (detail) {
      fillForm(detail);
    }
    byId("hesap-bolumu").hidden = false;
    form.elements.fullName.focus();
  }

  function closeForm() {
    byId("hesap-bolumu").hidden = true;
    state.editing = null;
  }

  // Gizli kapsayıcıdaki alanlar gönderilmez (düzenlemede rol/şifre/KVKK; danışanda uzman alanları).
  function formBody(form) {
    var body = {};
    form.querySelectorAll("input[name], select[name], textarea[name]").forEach(function (field) {
      if (field.closest("[hidden]")) {
        return;
      }
      if (field.type === "checkbox") {
        body[field.name] = field.checked;
      } else if (field.value.trim() !== "") {
        body[field.name] = field.value;
      }
    });
    return body;
  }

  async function saveForm(form) {
    var body = formBody(form);
    if (state.editing) {
      await FitDenge.apiRequest("PUT", "/admin/users/" + state.editing.id, body);
      return "updated";
    }
    await FitDenge.apiRequest("POST", "/admin/users", body);
    return "created";
  }

  function bindAccountForm() {
    var form = byId("hesap-formu");
    form.elements.role.addEventListener("change", function () {
      setExpertFields(EXPERT_ROLES.indexOf(form.elements.role.value) !== -1);
    });
    form.addEventListener("submit", async function (event) {
      event.preventDefault();
      var button = form.querySelector("button[type=submit]");
      button.disabled = true;
      FitDenge.clearFieldErrors(form);
      try {
        var key = await saveForm(form);
        closeForm();
        announce(key);
        await loadUsers(true);
      } catch (error) {
        FitDenge.showApiError(form, error);
      } finally {
        button.disabled = false;
      }
    });
    byId("hesap-vazgec").addEventListener("click", closeForm);
  }

  // ------------------------------------------------------------------ Şifre ata (V-50)
  function openPassword(user) {
    var form = byId("sifre-formu");
    form.reset();
    FitDenge.clearFieldErrors(form);
    closeForm();
    state.passwordFor = user;
    byId("sifre-baslik").textContent = "Yeni şifre ata – " + user.fullName;
    byId("sifre-bolumu").hidden = false;
    form.elements.password.focus();
  }

  function bindPasswordForm() {
    var form = byId("sifre-formu");
    form.addEventListener("submit", async function (event) {
      event.preventDefault();
      var button = form.querySelector("button[type=submit]");
      button.disabled = true;
      FitDenge.clearFieldErrors(form);
      try {
        await FitDenge.apiRequest("PUT", "/admin/users/" + state.passwordFor.id + "/password",
          { password: form.elements.password.value });
        form.reset(); // Şifre ekranda veya bellekte tutulmaz.
        byId("sifre-bolumu").hidden = true;
        announce("password");
      } catch (error) {
        FitDenge.showApiError(form, error);
      } finally {
        button.disabled = false;
      }
    });
    byId("sifre-vazgec").addEventListener("click", function () {
      form.reset();
      byId("sifre-bolumu").hidden = true;
    });
  }

  // ------------------------------------------------------------------ Satır işlemleri
  async function editUser(user) {
    try {
      openForm(await FitDenge.apiRequest("GET", "/admin/users/" + user.id));
    } catch (error) {
      showListError(error);
    }
  }

  async function deleteUser(user) {
    var question = "\"" + user.fullName + "\" hesabı silinecek (pasife alınacak). Hesap giriş yapamaz; " +
      "geçmiş kayıtlar korunur. Devam edilsin mi?";
    if (!(await FitDenge.confirm(question, "Sil"))) {
      return;
    }
    try {
      await FitDenge.apiRequest("DELETE", "/admin/users/" + user.id);
      announce("deleted");
      await loadUsers(true);
    } catch (error) {
      byId("islem-sonuc").textContent = "";
      showListError(error); // ör. 409 "Aktif aboneliği olan hesap silinemez"
    }
  }

  var ACTIONS = { edit: editUser, password: openPassword, delete: deleteUser };

  function bindRowActions(row, user) {
    row.querySelectorAll("[data-islem]").forEach(function (button) {
      button.addEventListener("click", function () {
        ACTIONS[button.getAttribute("data-islem")](user);
      });
    });
  }

  function init() {
    byId("filtre-formu").addEventListener("submit", function (event) {
      event.preventDefault();
      byId("liste-hata").hidden = true;
      loadUsers(true);
    });
    byId("daha-fazla").addEventListener("click", function () { loadUsers(false); });
    byId("yeni-hesap").addEventListener("click", function () { openForm(null); });
    bindAccountForm();
    bindPasswordForm();
    return loadUsers(true);
  }

  if (document.body.getAttribute("data-yonetim") === "kullanicilar") {
    init();
  }
})(window.FitDenge);
