/*
 * FitDenge API yardımcısı – SRS 5.2, UI-04, NFR-06.
 *
 * - apiRequest: JSON (veya FormData) istek atar; hata yanıtını
 *   {code, message, fieldErrors} biçiminde ApiError olarak fırlatır.
 * - showFieldErrors: fieldErrors'taki Türkçe mesajları ilgili alanın
 *   (name niteliği alan adına eşit olan öğenin) yanında gösterir (UI-04).
 * - confirm: window.confirm yerine sayfa içi onay penceresi (Promise<boolean>); Esc ve
 *   "Vazgeç" false, onay düğmesi true döner; odak pencerede kalır ve kapanınca geri döner.
 * - Oturum denetimi (NFR-05, ortak tek kontrol): korumalı sayfada (body data-page="korumali" veya
 *   "profil") herhangi bir istek 401 dönerse kullanıcı /giris'e yönlendirilir; sayfa betiğine hata
 *   iletilmez (boş sayfa + "giriş yapmalısınız" uyarısı gösterilmez). Oturum ortada sona ererse de geçerli.
 * - Metinler her zaman textContent ile yazılır; HTML işlenmez (NFR-06).
 */
(function (global) {
  "use strict";

  var GENERIC_MESSAGE = "Beklenmeyen bir hata oluştu. Lütfen daha sonra tekrar deneyin.";
  var NETWORK_MESSAGE = "Sunucuya ulaşılamadı. Bağlantınızı kontrol edin.";

  function ApiError(status, body) {
    this.name = "ApiError";
    this.status = status;
    this.code = (body && body.code) || "UNKNOWN_ERROR";
    this.message = (body && body.message) || GENERIC_MESSAGE;
    this.fieldErrors = (body && body.fieldErrors) || {};
  }
  ApiError.prototype = Object.create(Error.prototype);
  ApiError.prototype.constructor = ApiError;

  var PROTECTED_PAGES = ["korumali", "profil"];

  function onProtectedPage() {
    var body = global.document && global.document.body;
    return Boolean(body) && PROTECTED_PAGES.indexOf(body.getAttribute("data-page")) !== -1;
  }

  // NFR-05: korumalı sayfada 401 → giriş ekranı; çağırana dönülmez (bekleyen söz).
  function redirectToLogin() {
    global.location.assign("/giris");
    return new Promise(function () {});
  }

  async function parseJson(response) {
    var text = await response.text();
    if (!text) {
      return null;
    }
    try {
      return JSON.parse(text);
    } catch (err) {
      return null;
    }
  }

  async function apiRequest(method, path, body) {
    var options = { method: method, headers: { Accept: "application/json" }, credentials: "same-origin" };
    if (body instanceof FormData) {
      options.body = body;
    } else if (body !== undefined) {
      options.headers["Content-Type"] = "application/json";
      options.body = JSON.stringify(body);
    }
    var response;
    try {
      response = await fetch(path, options);
    } catch (err) {
      throw new ApiError(0, { code: "NETWORK_ERROR", message: NETWORK_MESSAGE });
    }
    if (response.status === 401 && onProtectedPage()) {
      return redirectToLogin();
    }
    var data = await parseJson(response);
    if (!response.ok) {
      throw new ApiError(response.status, data);
    }
    return data;
  }

  function unmarkField(field) {
    field.classList.remove("is-invalid");
    field.removeAttribute("aria-invalid");
    field.removeAttribute("aria-describedby");
  }

  // names verilirse yalnızca bu adlarla (data-alan) eklenmiş mesajlar silinir; diğer alan
  // hataları ve genel mesaj yerinde kalır (UI-04, BUG-002: egzersiz tahmini ve besin
  // önizlemesi gönderim hatalarını silmez).
  function clearFieldErrors(form, names) {
    if (names) {
      form.querySelectorAll(".field-error, .form-error").forEach(function (node) {
        if (names.indexOf(node.getAttribute("data-alan")) !== -1) {
          node.remove();
        }
      });
      names.forEach(function (name) {
        var field = findField(form, name);
        if (field) {
          unmarkField(field);
        }
      });
      return;
    }
    form.querySelectorAll(".field-error, .form-error").forEach(function (node) {
      node.remove();
    });
    form.querySelectorAll(".is-invalid").forEach(unmarkField);
  }

  function findField(form, name) {
    var fields = form.querySelectorAll("[name]");
    for (var i = 0; i < fields.length; i += 1) {
      if (fields[i].getAttribute("name") === name) {
        return fields[i];
      }
    }
    return null;
  }

  // source verilirse mesaj yalnızca clearFieldErrors(form, [source]) ile silinir (BUG-002).
  function showFormError(form, message, source) {
    var node = document.createElement("p");
    node.className = "form-error";
    node.setAttribute("role", "alert");
    if (source) {
      node.setAttribute("data-alan", source);
    }
    node.textContent = message;
    form.insertBefore(node, form.firstChild);
  }

  // Tek alanın mesajını alanın yanında gösterir; alan formda yoksa false (UI-04).
  function showFieldError(form, name, message) {
    var field = findField(form, name);
    if (!field) {
      return false;
    }
    var node = document.createElement("span");
    node.className = "field-error";
    node.id = "hata-" + name.replace(/[^A-Za-z0-9_-]/g, "_");
    node.setAttribute("data-alan", name);
    node.textContent = message;
    field.classList.add("is-invalid");
    field.setAttribute("aria-invalid", "true");
    field.setAttribute("aria-describedby", node.id);
    // Hata, alanın kapsayıcısının (.form-field) sonuna; yoksa alanın hemen ardına (UI-04).
    var container = field.closest(".form-field");
    if (container) {
      container.appendChild(node);
    } else {
      field.insertAdjacentElement("afterend", node);
    }
    return true;
  }

  function showFieldErrors(form, fieldErrors, message) {
    clearFieldErrors(form);
    var unmatched = [];
    Object.keys(fieldErrors || {}).forEach(function (name) {
      if (!showFieldError(form, name, fieldErrors[name])) {
        unmatched.push(fieldErrors[name]);
      }
    });
    // Genel mesaj bir alan mesajıyla aynıysa (ör. AC-01.2, AC-01.3) iki kez gösterilmez.
    var shown = Object.keys(fieldErrors || {}).map(function (name) {
      return fieldErrors[name];
    });
    var general = shown.indexOf(message) === -1 ? message : null;
    if (general || unmatched.length) {
      showFormError(form, [general].concat(unmatched).filter(Boolean).join(" "));
    }
  }

  function showApiError(form, error) {
    if (error instanceof ApiError) {
      showFieldErrors(form, error.fieldErrors, error.message);
    } else {
      showFieldErrors(form, {}, GENERIC_MESSAGE);
    }
  }

  function modalNode(tag, className, text) {
    var node = document.createElement(tag);
    node.className = className;
    if (text !== undefined) {
      node.textContent = text;
    }
    return node;
  }

  function trapFocus(event, first, last) {
    var active = document.activeElement;
    if (event.shiftKey && active === first) {
      event.preventDefault();
      last.focus();
    } else if (!event.shiftKey && active === last) {
      event.preventDefault();
      first.focus();
    }
  }

  // Sayfa içi onay penceresi (görsel iyileştirme; window.confirm yerine). Soru metni çağıranındır
  // ve textContent ile yazılır (NFR-06). Esc ve arka plana dokunma = Vazgeç.
  function confirmDialog(message, confirmLabel) {
    return new Promise(function (resolve) {
      var previous = document.activeElement;
      var overlay = modalNode("div", "modal");
      var box = modalNode("div", "modal__box");
      box.setAttribute("role", "dialog");
      box.setAttribute("aria-modal", "true");
      box.setAttribute("aria-labelledby", "onay-metni");
      var text = modalNode("p", "modal__text", message);
      text.id = "onay-metni";
      var actions = modalNode("div", "form-actions modal__actions");
      var no = modalNode("button", "button button--secondary", "Vazgeç");
      var yes = modalNode("button", "button button--danger", confirmLabel || "Evet");
      no.type = "button";
      yes.type = "button";
      no.setAttribute("data-onay", "hayir");
      yes.setAttribute("data-onay", "evet");
      function close(result) {
        document.removeEventListener("keydown", onKey);
        overlay.remove();
        if (previous && previous.focus) {
          previous.focus();
        }
        resolve(result);
      }
      function onKey(event) {
        if (event.key === "Escape") {
          close(false);
        } else if (event.key === "Tab") {
          trapFocus(event, no, yes);
        }
      }
      no.addEventListener("click", function () { close(false); });
      yes.addEventListener("click", function () { close(true); });
      overlay.addEventListener("click", function (event) {
        if (event.target === overlay) {
          close(false);
        }
      });
      document.addEventListener("keydown", onKey);
      actions.append(no, yes);
      box.append(text, actions);
      overlay.append(box);
      document.body.append(overlay);
      no.focus(); // Güvenli varsayılan: yanlışlıkla Enter ile silinmez.
    });
  }

  // Avatar için ad ve soyadın baş harfleri (yalnızca görünüm).
  function initials(name) {
    return String(name).trim().split(/\s+/).slice(0, 2).map(function (word) {
      return word.charAt(0).toLocaleUpperCase("tr-TR");
    }).join("");
  }

  global.FitDenge = {
    confirm: confirmDialog,
    initials: initials,
    ApiError: ApiError,
    apiRequest: apiRequest,
    clearFieldErrors: clearFieldErrors,
    showFieldError: showFieldError,
    showFormError: showFormError,
    showFieldErrors: showFieldErrors,
    showApiError: showApiError,
  };
})(window);
