/*
 * FitDenge API yardımcısı – SRS 5.2, UI-04, NFR-06.
 *
 * - apiRequest: JSON (veya FormData) istek atar; hata yanıtını
 *   {code, message, fieldErrors} biçiminde ApiError olarak fırlatır.
 * - showFieldErrors: fieldErrors'taki Türkçe mesajları ilgili alanın
 *   (name niteliği alan adına eşit olan öğenin) yanında gösterir (UI-04).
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

  global.FitDenge = {
    ApiError: ApiError,
    apiRequest: apiRequest,
    clearFieldErrors: clearFieldErrors,
    showFieldError: showFieldError,
    showFormError: showFormError,
    showFieldErrors: showFieldErrors,
    showApiError: showApiError,
  };
})(window);
