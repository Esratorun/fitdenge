/*
 * FitDenge M1 Hesap ve kimlik ekranları – FR-01, FR-02, UI-02, UI-04, NFR-05.
 *
 * - Kayıt (/kayit) ve giriş (/giris) formları; başarıda role göre hedef sayfaya
 *   (homePath) gidilir (UI-02).
 * - Korumalı sayfalar GET /me ile oturumu denetler; 401'de giriş ekranına gidilir.
 * - Profil (/profil): boy ve kilo güncelleme (FR-01); Kullanıcı rolünde "Verilerimi indir"
 *   bölümü (FR-21, veri-indir.js).
 * - Menü: hedef sayfa, Profil ve Çıkış (FR-02).
 * - M4 (FR-09, V-04): Diyetisyen / Spor Koçu kaydı uzman alanları ve belgelerle
 *   multipart/form-data olarak gönderilir. Rol hedef sayfalarından (UI-02) başka bir role ait
 *   olanı açan kullanıcı kendi hedef sayfasına yönlendirilir (yetki denetimi yine API'dedir).
 * - M7 (V-46): "Topluluk" sekmesi yalnızca danışana ve onaylı uzmana (hedef sayfası Danışanlarım)
 *   görünür; admin ve onay bekleyen / reddedilen uzman sayfayı açarsa hedef sayfasına gider.
 * - Görsel iyileştirme: oturum açıkken menü masaüstünde sol kenar çubuğu, dar ekranda hamburger
 *   paneli olur; kayıtta "Şifre (tekrar)" yalnızca istemci tarafında denetlenir.
 * - Menü öğeleri ikonlu düğme görünümündedir (ikon CSS'te satır içi SVG; data-ikon); "Çıkış" altta
 *   ayrıdır. "Nasıl kullanılır" bağlantısı role göre ayrı sayfayı açar (danışan / uzman / admin).
 * - FR-20: admin menüsünde "Kullanıcı yönetimi" (/yonetim); başka rol açarsa hedef sayfasına gider.
 * Metinler her zaman textContent ile yazılır; HTML işlenmez (NFR-06).
 */
(function (FitDenge) {
  "use strict";

  var HOME_LABELS = {
    "/bugun": "Bugün",
    "/danisanlarim": "Danışanlarım",
    "/basvuru-durumu": "Başvuru durumu",
    "/bekleyen-basvurular": "Bekleyen Başvurular",
  };
  var EXPERT_ROLES = ["DIETITIAN", "COACH"];
  // Menü ikonları (data-ikon → CSS'teki satır içi SVG).
  var ICONS = {
    "/bugun": "ev",
    "/danisanlarim": "kisiler",
    "/basvuru-durumu": "belge",
    "/bekleyen-basvurular": "gelen",
    "/egzersiz": "egzersiz",
    "/uzmanlar": "uzman",
    "/aboneliklerim": "kart",
    "/topluluk": "sohbet",
    "/yonetim": "kisiler",
    "/profil": "kisi",
    "/giris": "giris",
    "/kayit": "kayit",
  };
  // Role göre "Nasıl kullanılır" sayfası; oturum yoksa genel sayfa.
  var HELP_PATHS = { USER: "/nasil-kullanilir/danisan", DIETITIAN: "/nasil-kullanilir/uzman",
    COACH: "/nasil-kullanilir/uzman", ADMIN: "/nasil-kullanilir/admin" };
  var ROLE_LABELS = { USER: "Kullanıcı", DIETITIAN: "Diyetisyen", COACH: "Spor Koçu", ADMIN: "Admin" };

  // V-46: topluluk danışan ve APPROVED uzman içindir (onaylı uzmanın hedef sayfası Danışanlarım).
  function communityMember(me) {
    return me.role === "USER" || me.homePath === "/danisanlarim";
  }

  function go(path) {
    window.location.assign(path);
  }

  function formValues(form) {
    // Boş alanlar gönderilmez; sunucu "Bu alan zorunludur." der (UI-04).
    var values = {};
    form.querySelectorAll("input[name], select[name], textarea[name]").forEach(function (field) {
      if (field.type === "file" || field.closest("[hidden]")) {
        return; // Dosyalar FormData ile; gizli (seçilmemiş role ait) alanlar gönderilmez.
      }
      if (field.type === "checkbox") {
        values[field.name] = field.checked;
      } else if (field.value.trim() !== "") {
        values[field.name] = field.value;
      }
    });
    return values;
  }

  // Kayıtta "Şifre (tekrar)": eşleşmezse alan yanında mesaj; form gönderilmez (yalnızca istemci).
  var MISMATCH = "Şifreler eşleşmiyor";

  function checkPasswordConfirm(form) {
    var confirm = document.getElementById("passwordConfirm");
    if (!confirm) {
      return true;
    }
    var old = document.getElementById("hata-passwordConfirm");
    if (old) {
      old.remove();
    }
    confirm.classList.remove("is-invalid");
    if (confirm.value === form.elements.password.value) {
      return true;
    }
    var node = document.createElement("span");
    node.className = "field-error";
    node.id = "hata-passwordConfirm";
    node.textContent = MISMATCH;
    confirm.classList.add("is-invalid");
    confirm.setAttribute("aria-describedby", node.id);
    confirm.closest(".form-field").appendChild(node);
    return false;
  }

  function bindForm(form, submit, validate) {
    form.addEventListener("submit", async function (event) {
      event.preventDefault();
      var button = form.querySelector("button[type=submit]");
      button.disabled = true;
      FitDenge.clearFieldErrors(form);
      try {
        if (validate && !validate(form)) {
          return;
        }
        await submit(formValues(form));
      } catch (error) {
        FitDenge.showApiError(form, error);
      } finally {
        button.disabled = false;
      }
    });
  }

  async function loadMe() {
    try {
      return await FitDenge.apiRequest("GET", "/me");
    } catch (error) {
      if (error instanceof FitDenge.ApiError && error.status === 401) {
        return null;
      }
      throw error;
    }
  }

  function helpPath(me) {
    return (me && HELP_PATHS[me.role]) || "/nasil-kullanilir";
  }

  function navLink(href, text) {
    var link = document.createElement("a");
    link.href = href;
    link.className = "nav-item";
    link.setAttribute("data-ikon", ICONS[href] || (href.indexOf("/nasil-kullanilir") === 0 ? "yardim" : "ev"));
    link.textContent = text;
    if (window.location.pathname === href) {
      link.setAttribute("aria-current", "page");
    }
    return link;
  }

  // Dar ekranda hamburger düğmesi menü panelini açar / kapatır; Esc kapatır.
  function bindMenuToggle(nav) {
    var toggle = document.getElementById("menu-dugmesi");
    if (!toggle) {
      return;
    }
    function setOpen(open) {
      if (open) {
        nav.classList.add("is-open");
      } else {
        nav.classList.remove("is-open");
      }
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    }
    toggle.addEventListener("click", function () {
      setOpen(!nav.classList.contains("is-open"));
    });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape") {
        setOpen(false);
      }
    });
  }

  function renderNav(me) {
    var nav = document.getElementById("app-nav");
    if (!nav) {
      return;
    }
    nav.replaceChildren();
    if (!me) {
      nav.append(navLink("/giris", "Giriş yap"), navLink("/kayit", "Kayıt ol"),
        navLink(helpPath(null), "Nasıl kullanılır"));
      return;
    }
    document.body.classList.add("has-sidebar"); // Masaüstünde sol menü, dar ekranda hamburger.
    bindMenuToggle(nav);
    var logout = document.createElement("button");
    logout.type = "button";
    logout.className = "link-button nav-item nav-item--logout";
    logout.setAttribute("data-ikon", "cikis");
    logout.textContent = "Çıkış";
    logout.addEventListener("click", async function () {
      try {
        await FitDenge.apiRequest("POST", "/auth/logout");
      } finally {
        go("/giris");
      }
    });
    nav.append(navLink(me.homePath, HOME_LABELS[me.homePath] || "Ana sayfa"));
    if (me.role === "USER") {
      // M5 (FR-11, FR-12; V-32): uzman listesi ve abonelikler yalnızca danışana.
      nav.append(navLink("/egzersiz", "Egzersiz"), navLink("/uzmanlar", "Uzmanlar"),
        navLink("/aboneliklerim", "Aboneliklerim"));
    }
    if (communityMember(me)) {
      nav.append(navLink("/topluluk", "Topluluk")); // M7, V-46
    }
    if (me.role === "ADMIN") {
      nav.append(navLink("/yonetim", "Kullanıcı yönetimi")); // FR-20
    }
    if (me.role !== "ADMIN") {
      nav.append(navLink("/profil", "Profil"));
    }
    nav.append(navLink(helpPath(me), "Nasıl kullanılır"), logout);
  }

  function fillProfile(me) {
    var shown = {
      fullName: me.fullName,
      email: me.email,
      role: ROLE_LABELS[me.role] || me.role,
      birthDate: me.birthDate ? me.birthDate.split("-").reverse().join(".") : "–",
    };
    // Yalnızca profil listesi: form hata öğeleri de data-alan taşır (UI-04).
    document.getElementById("profil-bilgileri").querySelectorAll("[data-alan]").forEach(function (node) {
      node.textContent = shown[node.getAttribute("data-alan")];
    });
    var form = document.getElementById("profil-formu");
    form.elements.heightCm.value = me.heightCm === null ? "" : me.heightCm;
    form.elements.weightKg.value = me.weightKg === null ? "" : me.weightKg;
  }

  // FR-09: uzman kaydı alanlar + 1-3 belge (BR-09) ile multipart olarak gönderilir.
  function expertBody(form, values) {
    var body = new FormData();
    Object.keys(values).forEach(function (name) {
      body.append(name, String(values[name]));
    });
    Array.prototype.forEach.call(form.elements.documents.files, function (file) {
      body.append("documents", file, file.name);
    });
    return body;
  }

  function initRegister() {
    var form = document.getElementById("kayit-formu");
    bindForm(form, async function (values) {
      var expert = EXPERT_ROLES.indexOf(values.role) !== -1;
      var body = expert ? expertBody(form, values) : values;
      var me = await FitDenge.apiRequest("POST", "/auth/register", body);
      go(me.homePath);
    }, checkPasswordConfirm);
    var confirm = document.getElementById("passwordConfirm");
    if (confirm) {
      confirm.addEventListener("input", function () {
        checkPasswordConfirm(form);
      });
    }
  }

  function initLogin() {
    bindForm(document.getElementById("giris-formu"), async function (values) {
      var me = await FitDenge.apiRequest("POST", "/auth/login", values);
      go(me.homePath);
    });
  }

  function initProfile(me) {
    fillProfile(me);
    if (me.role === "USER" && FitDenge.initDataExport) {
      FitDenge.initDataExport(); // FR-21 (CR-01): yalnızca Kullanıcı kendi verisini indirir.
    }
    var result = document.getElementById("profil-sonuc");
    bindForm(document.getElementById("profil-formu"), async function (values) {
      result.textContent = "";
      var updated = await FitDenge.apiRequest("PUT", "/me", {
        heightCm: values.heightCm,
        weightKg: values.weightKg,
      });
      fillProfile(updated);
      result.textContent = "Profil güncellendi.";
    });
  }

  // Rol hedef sayfası (UI-02) yalnızca kendi rolüne; yeniden başvuru (V-25) yalnızca uzmana;
  // uzman listesi, profil ve Aboneliklerim yalnızca danışana (V-32); oda danışan ve uzmana (V-31).
  function allowedFor(me, path) {
    if (HOME_LABELS[path]) {
      return path === me.homePath;
    }
    if (path === "/uzmanlar" || path.indexOf("/uzmanlar/") === 0 || path === "/aboneliklerim") {
      return me.role === "USER";
    }
    if (path === "/topluluk") {
      return communityMember(me); // V-46
    }
    if (path.indexOf("/oda/") === 0) {
      return me.role !== "ADMIN";
    }
    if (path === "/yonetim") {
      return me.role === "ADMIN"; // FR-20
    }
    return path !== "/yeniden-basvuru" || EXPERT_ROLES.indexOf(me.role) !== -1;
  }

  async function init() {
    var page = document.body.getAttribute("data-page");
    var me = await loadMe();
    if (page === "kvkk-aydinlatma" || page === "nasil-kullanilir") {
      renderNav(me); // V-18: aydınlatma metni ve kullanım rehberi oturum açık da kapalı da okunur.
      return;
    }
    var publicPage = page === "index" || page === "kayit" || page === "giris";
    if (me && publicPage) {
      go(me.homePath); // Oturum açıkken giriş/kayıt yerine hedef sayfa (UI-02).
      return;
    }
    if (!me && !publicPage) {
      go("/giris"); // Oturumsuz kullanıcı korumalı sayfayı göremez (NFR-05).
      return;
    }
    if (me && !allowedFor(me, window.location.pathname)) {
      go(me.homePath); // V-04, UI-02: başka role ait sayfa yerine kendi hedef sayfası.
      return;
    }
    renderNav(me);
    if (page === "kayit") {
      initRegister();
    } else if (page === "giris") {
      initLogin();
    } else if (page === "profil") {
      initProfile(me);
    }
  }

  init().catch(function () {
    var main = document.getElementById("app-main");
    var form = main && main.querySelector("form");
    if (form) {
      FitDenge.showApiError(form, null);
    }
  });
})(window.FitDenge);
