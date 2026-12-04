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

  function clearFieldErrors(form) {
    form.querySelectorAll(".field-error, .form-error").forEach(function (node) {
      node.remove();
    });
    form.querySelectorAll(".is-invalid").forEach(function (node) {
      node.classList.remove("is-invalid");
      node.removeAttribute("aria-invalid");
      node.removeAttribute("aria-describedby");
    });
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

  function showFormError(form, message) {
    var node = document.createElement("p");
    node.className = "form-error";
    node.setAttribute("role", "alert");
    node.textContent = message;
    form.insertBefore(node, form.firstChild);
  }

  function showFieldErrors(form, fieldErrors, message) {
    clearFieldErrors(form);
    var unmatched = [];
    Object.keys(fieldErrors || {}).forEach(function (name, index) {
      var field = findField(form, name);
      if (!field) {
        unmatched.push(fieldErrors[name]);
        return;
      }
      var node = document.createElement("span");
      node.className = "field-error";
      node.id = "hata-" + index + "-" + name.replace(/[^A-Za-z0-9_-]/g, "_");
      node.textContent = fieldErrors[name];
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
    showFieldErrors: showFieldErrors,
    showApiError: showApiError,
  };
})(window);
