/*
 * FitDenge M3 Su ve egzersiz günlüğü ekranları – FR-06, FR-07, FR-08, BR-08, BR-12, UI-01, UI-03,
 * UI-04, V-12, V-22, V-23, V-24.
 *
 * - Bugün (/bugun): su kartı (hedef, içilen, % ilerleme; tek dokunuşla bir bardak, Geri Al –
 *   AC-04.1, AC-04.2), enerji dengesi (alınan / yakılan / net – AC-05.2) ve egzersiz listesi
 *   (düzenle / sil). Gün, kalori.js'in yayınladığı "fitdenge:gun" olayından gelir (BR-08).
 * - Su Hedefi (/su-hedefi): hedef 500-5000 ml (AC-04.3), bardak 100-1000 ml.
 * - Egzersiz (/egzersiz, düzenleme /egzersiz?id=): tür ve süreye göre önerilen kalori sunucuda
 *   hesaplanır (BR-12, AC-05.1); kullanıcı 0-3000 arasında değiştirebilir (V-14). Düzenlemede öneri
 *   kaydın saklanan kilosuyla hesaplanır (V-24).
 * - Son 7 gün (/son-7-gun): bugün-6 … bugün günlük net kalori listesi (V-23, UC-02 6a).
 * Değerler sunucudan gelir; tarayıcıda kalori veya yüzde hesaplanmaz. Metinler textContent ile.
 */
(function (FitDenge) {
  "use strict";

  var NO_GOAL = "Su hedefinizi belirleyin"; // V-22: hedef yoksa yüzde gösterilmez
  var SAVED = "Kaydedildi";
  var DEBOUNCE_MS = 300;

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

  function trDate(isoDate) {
    return isoDate.split("-").reverse().join(".");
  }

  function shiftDate(isoDate, days) {
    var parts = isoDate.split("-").map(Number);
    var value = new Date(Date.UTC(parts[0], parts[1] - 1, parts[2] + days));
    return value.toISOString().slice(0, 10);
  }

  function intOrNull(value) {
    var text = String(value).trim();
    return text === "" ? null : text; // Sunucu doğrular (V-14); boşsa önerilen değer kaydedilir.
  }

  // --- Bugün: su kartı (FR-06) -------------------------------------------------------------
  function renderWater(day) {
    byId("su-icilen").textContent = day.consumedMl + " ml";
    byId("su-hedef").textContent = day.dailyGoalMl === null ? "–" : day.dailyGoalMl + " ml";
    byId("su-ekle").textContent = "+ Su (" + day.glassSizeMl + " ml)";
    var hasGoal = day.progressPercent !== null;
    byId("su-yuzde").textContent = hasGoal ? "%" + day.progressPercent : "";
    byId("su-cubuk").style.width = (hasGoal ? day.progressPercent : 0) + "%";
    byId("su-ipucu").textContent = hasGoal ? "" : NO_GOAL;
    var undo = byId("su-geri-al");
    var last = day.logs.length ? day.logs[day.logs.length - 1] : null;
    undo.disabled = last === null;
    undo.setAttribute("data-son-kayit", last === null ? "" : String(last.id));
  }

  // --- Bugün: enerji dengesi (FR-08) ------------------------------------------------------
  function renderEnergy(balance) {
    byId("enerji-dengesi").querySelectorAll("[data-enerji]").forEach(function (node) {
      node.textContent = balance[node.getAttribute("data-enerji")] + " kcal";
    });
  }

  // --- Bugün: egzersiz listesi (FR-07) ----------------------------------------------------
  function workoutNode(item, reload, errorNode) {
    var li = document.createElement("li");
    li.className = "meal-item";
    li.setAttribute("data-egzersiz", String(item.id));
    var title = document.createElement("p");
    title.className = "meal-item__name";
    title.textContent = item.label + " · " + item.durationMin + " dk";
    var detail = document.createElement("p");
    detail.className = "meal-item__detail";
    detail.textContent = item.burnedKcal + " kcal (önerilen " + item.estimatedKcal + " kcal; kilo " +
      item.weightKgAtEntry + " kg, MET " + item.metAtEntry + ")";
    var actions = document.createElement("div");
    actions.className = "meal-item__actions";
    var edit = document.createElement("a");
    edit.className = "button button--secondary";
    edit.href = "/egzersiz?id=" + encodeURIComponent(item.id);
    edit.textContent = "Düzenle";
    var remove = document.createElement("button");
    remove.type = "button";
    remove.className = "button button--danger";
    remove.textContent = "Sil";
    remove.addEventListener("click", async function () {
      errorNode.hidden = true;
      try {
        await FitDenge.apiRequest("DELETE", "/workouts/" + item.id);
        await reload();
      } catch (error) {
        showError(errorNode, error);
      }
    });
    actions.append(edit, remove);
    li.append(title, detail, actions);
    return li;
  }

  function renderWorkouts(day, reload, errorNode) {
    var list = byId("egzersizler");
    if (!day.items.length) {
      var empty = document.createElement("li");
      empty.className = "hint";
      empty.textContent = "Kayıt yok";
      list.replaceChildren(empty);
      return;
    }
    list.replaceChildren.apply(list, day.items.map(function (item) {
      return workoutNode(item, reload, errorNode);
    }));
  }

  // Bugün'e dönüşte kısa başarı bildirimi (yalnızca bilinen anahtarlar, sabit metin).
  var NOTICES = { "su-hedefi": "Su hedefi kaydedildi." };

  function showNotice() {
    var key = new URLSearchParams(window.location.search).get("bildirim");
    var node = byId("bildirim");
    if (node && Object.prototype.hasOwnProperty.call(NOTICES, key)) {
      node.textContent = NOTICES[key];
      node.hidden = false;
    }
  }

  function initToday() {
    showNotice();
    var state = { date: null };
    var errorNode = byId("takip-hata");
    var waterForm = byId("su-formu");
    var query = function (path) {
      return path + "?date=" + encodeURIComponent(state.date);
    };

    async function reloadWater() {
      renderWater(await FitDenge.apiRequest("GET", query("/water-logs")));
    }

    async function reloadEnergy() {
      renderEnergy(await FitDenge.apiRequest("GET", query("/energy-balance")));
    }

    async function reloadAll() {
      errorNode.hidden = true;
      try {
        var day = await FitDenge.apiRequest("GET", query("/workouts"));
        renderWorkouts(day, reloadAll, errorNode);
        await Promise.all([reloadWater(), reloadEnergy()]);
      } catch (error) {
        showError(errorNode, error);
      }
    }

    document.addEventListener("fitdenge:gun", function (event) {
      state.date = event.detail.date;
      byId("egzersiz-ekle").href = "/egzersiz?tarih=" + state.date;
      reloadAll();
    });

    // AC-04.1: tek dokunuş = bir bardak (seçili güne).
    byId("su-ekle").addEventListener("click", async function () {
      if (!state.date) {
        return;
      }
      FitDenge.clearFieldErrors(waterForm);
      try {
        await FitDenge.apiRequest("POST", "/water-logs", { entryDate: state.date });
        await reloadWater();
      } catch (error) {
        if (!goLogin(error)) {
          FitDenge.showApiError(waterForm, error);
        }
      }
    });

    // AC-04.2: Geri Al – günün son su kaydı silinir.
    byId("su-geri-al").addEventListener("click", async function () {
      var lastId = this.getAttribute("data-son-kayit");
      if (!lastId) {
        return;
      }
      FitDenge.clearFieldErrors(waterForm);
      try {
        await FitDenge.apiRequest("DELETE", "/water-logs/" + encodeURIComponent(lastId));
        await reloadWater();
      } catch (error) {
        if (!goLogin(error)) {
          FitDenge.showApiError(waterForm, error);
        }
      }
    });
  }

  // --- Su Hedefi (FR-06, AC-04.3) ---------------------------------------------------------
  async function initWaterGoal() {
    var form = byId("su-hedefi-formu");
    var status = byId("su-hedefi-durum");
    var goal = await FitDenge.apiRequest("GET", "/water-goal");
    form.elements.dailyGoalMl.value = goal.dailyGoalMl === null ? "" : goal.dailyGoalMl;
    form.elements.glassSizeMl.value = goal.glassSizeMl;
    form.addEventListener("submit", async function (event) {
      event.preventDefault();
      FitDenge.clearFieldErrors(form);
      status.textContent = "";
      try {
        await FitDenge.apiRequest("PUT", "/water-goal", {
          dailyGoalMl: form.elements.dailyGoalMl.value.trim(),
          glassSizeMl: form.elements.glassSizeMl.value.trim(),
        });
        status.textContent = SAVED;
        // Görünüm: başarı mesajıyla Bugün'e dönülür (mesaj sabit metindir, kullanıcı girdisi değil).
        window.location.assign("/bugun?bildirim=su-hedefi");
      } catch (error) {
        if (!goLogin(error)) {
          FitDenge.showApiError(form, error); // Kaydedilmez; mesaj alanın yanında (UI-04).
        }
      }
    });
  }

  // --- Egzersiz Ekle / Düzenle (FR-07, BR-12, V-24) ---------------------------------------
  function debounce(fn) {
    var timer = null;
    return function () {
      window.clearTimeout(timer);
      timer = window.setTimeout(fn, DEBOUNCE_MS);
    };
  }

  // Tahmin isteği yalnızca bu alanların mesajlarını yönetir (BUG-002).
  var ESTIMATE_FIELDS = ["workoutType", "durationMin"];

  function showEstimateError(form, hint, error) {
    var fieldErrors = (error && error.fieldErrors) || {};
    var shown = ESTIMATE_FIELDS.filter(function (name) {
      return fieldErrors[name] && FitDenge.showFieldError(form, name, fieldErrors[name]);
    });
    if (!shown.length) {
      // Alan dışı hata (ör. ağ) formun genel mesajına değil öneri satırına yazılır.
      hint.textContent = error && error.message ? error.message : "Beklenmeyen bir hata oluştu.";
    }
  }

  function bindEstimate(form, editingId) {
    var hint = byId("oneri");
    var kcal = form.elements.burnedKcal;
    // Kullanıcı kaloriyi kendisi değiştirdiyse öneri alanın üzerine yazmaz (UC-02 adım 5).
    kcal.addEventListener("input", function () {
      kcal.setAttribute("data-degisti", "1");
    });
    var update = debounce(async function () {
      var duration = form.elements.durationMin.value.trim();
      // BUG-002 (UI-04): yalnızca tahminin kendi alanları temizlenir; gönderimden gelen kalori
      // ve tarih hataları alanlarının yanında kalır.
      FitDenge.clearFieldErrors(form, ESTIMATE_FIELDS);
      hint.textContent = "";
      if (duration === "") {
        return;
      }
      var path = "/workouts/estimate?workoutType=" + encodeURIComponent(form.elements.workoutType.value) +
        "&durationMin=" + encodeURIComponent(duration) +
        (editingId ? "&workoutId=" + encodeURIComponent(editingId) : "");
      try {
        var result = await FitDenge.apiRequest("GET", path);
        hint.textContent = "Önerilen: " + result.estimatedKcal + " kcal (MET " + result.met + " × " +
          result.weightKg + " kg × " + result.durationMin + " dk / 60)";
        if (!kcal.getAttribute("data-degisti")) {
          kcal.value = result.estimatedKcal;
        }
      } catch (error) {
        if (!goLogin(error)) {
          showEstimateError(form, hint, error); // AC-05.3: süre hatası alanın yanında.
        }
      }
    });
    form.elements.durationMin.addEventListener("input", update);
    form.elements.workoutType.addEventListener("change", update);
    return update;
  }

  function setupDateInput(input, today, selected) {
    input.max = today;
    input.min = shiftDate(today, -7); // BR-08 (V-08)
    var inRange = selected && selected >= input.min && selected <= input.max;
    input.value = inRange ? selected : today;
  }

  async function initWorkout() {
    var form = byId("egzersiz-formu");
    var params = new URLSearchParams(window.location.search);
    var editingId = params.get("id");
    var today = (await FitDenge.apiRequest("GET", "/workouts")).date;
    setupDateInput(form.elements.entryDate, today, params.get("tarih"));
    if (editingId) {
      var item = await FitDenge.apiRequest("GET", "/workouts/" + encodeURIComponent(editingId));
      byId("egzersiz-baslik").textContent = "Egzersizi Düzenle";
      document.title = "Egzersizi Düzenle – FitDenge";
      form.elements.workoutType.value = item.workoutType;
      form.elements.entryDate.value = item.entryDate;
      form.elements.durationMin.value = item.durationMin;
      form.elements.burnedKcal.value = item.burnedKcal;
      if (item.burnedKcal !== item.estimatedKcal) {
        form.elements.burnedKcal.setAttribute("data-degisti", "1");
      }
    }
    var update = bindEstimate(form, editingId);
    if (editingId) {
      update();
    }
    form.addEventListener("submit", async function (event) {
      event.preventDefault();
      FitDenge.clearFieldErrors(form);
      var button = form.querySelector("button[type=submit]");
      button.disabled = true;
      var body = {
        entryDate: form.elements.entryDate.value,
        workoutType: form.elements.workoutType.value,
        durationMin: form.elements.durationMin.value.trim(),
        burnedKcal: intOrNull(form.elements.burnedKcal.value),
      };
      try {
        var saved = editingId
          ? await FitDenge.apiRequest("PUT", "/workouts/" + encodeURIComponent(editingId), body)
          : await FitDenge.apiRequest("POST", "/workouts", body);
        window.location.assign("/bugun?tarih=" + saved.entryDate);
      } catch (error) {
        if (!goLogin(error)) {
          FitDenge.showApiError(form, error);
        }
        button.disabled = false;
      }
    });
  }

  // --- Son 7 gün (FR-08, V-23) ------------------------------------------------------------
  async function initLastDays() {
    var errorNode = byId("son-gunler-hata");
    try {
      var balance = await FitDenge.apiRequest("GET", "/energy-balance");
      var body = byId("son-gunler");
      body.replaceChildren.apply(body, balance.lastDays.map(function (day) {
        var row = document.createElement("tr");
        row.setAttribute("data-gun", day.date);
        [trDate(day.date), day.intakeKcal, String(day.burnedKcal), day.netKcal].forEach(function (text, i) {
          var cell = document.createElement(i === 0 ? "th" : "td");
          if (i === 0) {
            cell.scope = "row";
          }
          cell.textContent = text;
          row.append(cell);
        });
        return row;
      }));
    } catch (error) {
      showError(errorNode, error);
    }
  }

  var PAGES = { "su-hedefi": initWaterGoal, egzersiz: initWorkout, "son-7-gun": initLastDays };
  if (document.body.getAttribute("data-kalori") === "bugun") {
    initToday();
  }
  var init = PAGES[document.body.getAttribute("data-takip")];
  if (init) {
    init().catch(function (error) {
      if (goLogin(error)) {
        return;
      }
      var main = byId("app-main");
      var node = document.createElement("p");
      node.className = "form-error";
      node.setAttribute("role", "alert");
      node.textContent = error && error.message ? error.message : "Beklenmeyen bir hata oluştu.";
      main.insertBefore(node, main.firstChild);
    });
  }
})(window.FitDenge);
