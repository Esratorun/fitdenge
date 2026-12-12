/*
 * Verilerimi indir – FR-21 (CR-01), NFR-05, NFR-06, UI-04, V-56..V-60.
 *
 * Profil sayfasında yalnızca Kullanıcı (danışan) rolüne gösterilir (hesap.js initProfile çağırır).
 * Tarih aralığı isteğe bağlıdır (V-56). GET /me/data-export?startDate=&endDate= başarılıysa CSV
 * dosyası indirilir; geçersiz tarih / başlangıç > bitiş (400) alanın yanında, kayıt yoksa (404
 * NO_RECORDS, V-60) mesaj düğmenin altında gösterilir ve dosya inmez. 401 → /giris (NFR-05).
 * Metinler textContent ile yazılır (NFR-06).
 */
(function (global) {
  "use strict";

  var FitDenge = global.FitDenge;
  var DONE_MESSAGE = "Verileriniz indirildi.";
  var DEFAULT_NAME = "fitdenge_verilerim.csv";

  function exportUrl(form) {
    var params = new URLSearchParams();
    ["startDate", "endDate"].forEach(function (name) {
      var value = form.elements[name].value;
      if (value) {
        params.set(name, value);
      }
    });
    var query = params.toString();
    return "/me/data-export" + (query ? "?" + query : "");
  }

  function fileName(response) {
    var header = response.headers.get("Content-Disposition") || "";
    var match = /filename="([^"]+)"/.exec(header);
    return match ? match[1] : DEFAULT_NAME;
  }

  async function errorBody(response) {
    try {
      return await response.json();
    } catch (err) {
      return null;
    }
  }

  function saveBlob(blob, name) {
    var url = global.URL.createObjectURL(blob);
    var link = global.document.createElement("a");
    link.href = url;
    link.download = name;
    link.hidden = true;
    global.document.body.appendChild(link);
    link.click();
    link.remove();
    global.setTimeout(function () {
      global.URL.revokeObjectURL(url);
    }, 0);
  }

  async function download(form, result) {
    var response;
    try {
      response = await global.fetch(exportUrl(form), { credentials: "same-origin" });
    } catch (err) {
      throw new FitDenge.ApiError(0, null);
    }
    if (response.status === 401) {
      global.location.assign("/giris");
      return;
    }
    if (!response.ok) {
      var body = await errorBody(response);
      if (response.status === 404 && body && body.code === "NO_RECORDS") {
        result.className = "form-error";
        result.textContent = body.message;
        return;
      }
      throw new FitDenge.ApiError(response.status, body);
    }
    saveBlob(await response.blob(), fileName(response));
    result.className = "form-success";
    result.textContent = DONE_MESSAGE;
  }

  function initDataExport() {
    var section = global.document.getElementById("veri-indir-bolumu");
    var form = global.document.getElementById("veri-indir-formu");
    var result = global.document.getElementById("veri-indir-sonuc");
    section.hidden = false;
    form.addEventListener("submit", async function (event) {
      event.preventDefault();
      var button = form.querySelector("button[type=submit]");
      button.disabled = true;
      FitDenge.clearFieldErrors(form);
      result.textContent = "";
      try {
        await download(form, result);
      } catch (error) {
        FitDenge.showApiError(form, error);
      } finally {
        button.disabled = false;
      }
    });
  }

  FitDenge.initDataExport = initDataExport;
})(window);
