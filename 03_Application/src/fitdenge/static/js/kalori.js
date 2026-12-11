/*
 * FitDenge M2 Kalori hesaplama ekranları – FR-03, FR-04, FR-05, BR-08, BR-11, BR-12,
 * UI-01, UI-03, UI-04, NFR-09.
 *
 * - Bugün (/bugun): tarih seçici (bugün..bugün-7, BR-08), günlük toplamlar, öğün listeleri;
 *   kayıtların miktarı düzenlenir veya silinir (FR-05, UC-01 6a).
 * - Besin Ekle (/besin-ekle): arama (en az 2 karakter, AC-02.4) → seç → gram → sunucuda
 *   hesaplanan önizleme (BR-12) → öğün → ekle (FR-03, FR-05).
 * - Fotoğrafı Tara (/fotograf-tara): fotoğraf → adaylar skorlarıyla (BR-11) → seç → gram →
 *   onay; onaylanmadan kayıt oluşmaz (AC-03.2). Aday yoksa veya servis yanıt vermezse
 *   metinle aramaya yönlendirilir (AC-03.3, AC-03.4).
 * Bugün panelinde gün değişince "fitdenge:gun" olayı yayınlanır; M3 kartları (takip.js) dinler.
 * Değerler sunucudan gelir; tarayıcıda kalori hesaplanmaz. Metinler textContent ile yazılır.
 */
(function (FitDenge) {
  "use strict";

  var SEARCH_HINT = "En az 2 karakter girin"; // AC-02.4
  var SCANNING = "Fotoğraf taranıyor…";
  var PICK_FIRST = "Önce bir besin seçin";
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

  function debounce(fn) {
    var timer = null;
    return function () {
      var args = arguments;
      window.clearTimeout(timer);
      timer = window.setTimeout(function () {
        fn.apply(null, args);
      }, DEBOUNCE_MS);
    };
  }

  // --- Tarih (BR-08, V-08): bugün sunucudan (Europe/Istanbul) gelir. ----------------------
  function shiftDate(isoDate, days) {
    var parts = isoDate.split("-").map(Number);
    var value = new Date(Date.UTC(parts[0], parts[1] - 1, parts[2] + days));
    return value.toISOString().slice(0, 10);
  }

  function requestedDate() {
    var value = new URLSearchParams(window.location.search).get("tarih");
    return /^\d{4}-\d{2}-\d{2}$/.test(value || "") ? value : null;
  }

  async function serverToday() {
    var day = await FitDenge.apiRequest("GET", "/meal-items");
    return day.date;
  }

  function setupDateInput(input, today, selected) {
    input.max = today;
    input.min = shiftDate(today, -7);
    var inRange = selected && selected >= input.min && selected <= input.max;
    input.value = inRange ? selected : today;
  }

  // --- Ortak gösterim --------------------------------------------------------------------
  function fill(container, attribute, values) {
    container.querySelectorAll("[" + attribute + "]").forEach(function (node) {
      var key = node.getAttribute(attribute);
      node.textContent = values[key] + (key === "kcal" ? " kcal" : " g");
    });
  }

  function itemSummary(item) {
    return item.quantityG + " g · " + item.kcal + " kcal (P " + item.proteinG + " g · K " +
      item.carbG + " g · Y " + item.fatG + " g)";
  }

  // --- Önizleme (FR-03, BR-12): sunucuda hesaplanır, kaydetmeden önce gösterilir. ----------
  // Önizleme isteği yalnızca miktar alanının ve kendi genel mesajının ("onizleme") hatalarını
  // yönetir; gönderimden gelen tarih/öğün hataları alanlarının yanında kalır (BUG-002, UI-04).
  var PREVIEW_FIELDS = ["quantityG", "onizleme"];

  function bindPreview(form) {
    var preview = form.querySelector("#onizleme");
    var update = debounce(async function () {
      var foodId = form.elements.foodId.value;
      var quantity = form.elements.quantityG.value.trim();
      FitDenge.clearFieldErrors(form, PREVIEW_FIELDS);
      preview.hidden = true;
      if (!foodId || quantity === "") {
        return;
      }
      try {
        var path = "/foods/" + encodeURIComponent(foodId) + "/nutrition?quantityG=" +
          encodeURIComponent(quantity);
        fill(preview, "data-onizleme", await FitDenge.apiRequest("GET", path));
        preview.hidden = false;
      } catch (error) {
        if (goLogin(error)) {
          return;
        }
        var fields = error instanceof FitDenge.ApiError ? error.fieldErrors : {};
        // UC-01 4a: hesap yapılmaz; yalnızca miktar alanının yanında mesaj (AC-02.3, UI-04).
        var shown = fields.quantityG && FitDenge.showFieldError(form, "quantityG", fields.quantityG);
        if (!shown) {
          var message = error instanceof FitDenge.ApiError ? error.message : null;
          FitDenge.showFormError(form, message || "Beklenmeyen bir hata oluştu.", "onizleme");
        }
      }
    });
    form.elements.quantityG.addEventListener("input", update);
    return update;
  }

  function bindAdd(form) {
    form.addEventListener("submit", async function (event) {
      event.preventDefault();
      var button = form.querySelector("button[type=submit]");
      FitDenge.clearFieldErrors(form);
      if (!form.elements.foodId.value) {
        // BR-11: aday (veya besin) seçilmeden kayıt istenmez. Mesaj tek bir radyo düğmesine
        // değil, formun en üstündeki genel uyarı alanına, aday listesinin üstüne yazılır (UI-04).
        FitDenge.showFieldErrors(form, {}, PICK_FIRST);
        return;
      }
      button.disabled = true;
      try {
        var created = await FitDenge.apiRequest("POST", "/meal-items", {
          foodId: Number(form.elements.foodId.value),
          quantityG: form.elements.quantityG.value.trim(),
          mealType: form.elements.mealType.value,
          entryDate: form.elements.entryDate.value,
        });
        window.location.assign("/bugun?tarih=" + created.entryDate);
      } catch (error) {
        if (!goLogin(error)) {
          FitDenge.showApiError(form, error);
        }
        button.disabled = false;
      }
    });
  }

  // --- Bugün paneli (FR-05) --------------------------------------------------------------
  function mealItemNode(item, reload) {
    var li = document.createElement("li");
    li.className = "meal-item";
    var title = document.createElement("p");
    title.className = "meal-item__name";
    title.textContent = item.foodName;
    var detail = document.createElement("p");
    detail.className = "meal-item__detail";
    detail.textContent = itemSummary(item);

    var form = document.createElement("form");
    form.className = "meal-item__form";
    form.noValidate = true;
    var field = document.createElement("div");
    field.className = "form-field";
    var label = document.createElement("label");
    label.htmlFor = "miktar-" + item.id;
    label.textContent = "Miktar (g)";
    var input = document.createElement("input");
    input.id = "miktar-" + item.id;
    input.name = "quantityG";
    input.type = "number";
    input.inputMode = "numeric";
    input.min = "1";
    input.max = "2000";
    input.step = "1";
    input.value = item.quantityG;
    field.append(label, input);
    var save = document.createElement("button");
    save.type = "submit";
    save.className = "button button--secondary";
    save.textContent = "Güncelle";
    var remove = document.createElement("button");
    remove.type = "button";
    remove.className = "button button--danger";
    remove.textContent = "Sil";
    var actions = document.createElement("div");
    actions.className = "meal-item__actions";
    actions.append(save, remove);
    form.append(field, actions);

    form.addEventListener("submit", async function (event) {
      event.preventDefault();
      FitDenge.clearFieldErrors(form);
      try {
        await FitDenge.apiRequest("PUT", "/meal-items/" + item.id, { quantityG: input.value.trim() });
        await reload();
      } catch (error) {
        if (!goLogin(error)) {
          FitDenge.showApiError(form, error);
        }
      }
    });
    remove.addEventListener("click", async function () {
      FitDenge.clearFieldErrors(form);
      try {
        await FitDenge.apiRequest("DELETE", "/meal-items/" + item.id);
        await reload();
      } catch (error) {
        if (!goLogin(error)) {
          FitDenge.showApiError(form, error);
        }
      }
    });
    li.append(title, detail, form);
    return li;
  }

  function mealNode(meal, reload) {
    var section = document.createElement("section");
    section.className = "card meal";
    section.setAttribute("data-ogun", meal.mealType);
    var header = document.createElement("div");
    header.className = "meal__header";
    var heading = document.createElement("h2");
    heading.textContent = meal.label;
    var sum = document.createElement("span");
    sum.className = "meal__total";
    sum.textContent = meal.totals.kcal + " kcal";
    header.append(heading, sum);
    section.append(header);
    if (!meal.items.length) {
      var empty = document.createElement("p");
      empty.className = "hint";
      empty.textContent = "Kayıt yok";
      section.append(empty);
      return section;
    }
    var macros = document.createElement("p");
    macros.className = "hint";
    macros.textContent = "P " + meal.totals.proteinG + " g · K " + meal.totals.carbG + " g · Y " +
      meal.totals.fatG + " g";
    var list = document.createElement("ul");
    list.className = "meal__items";
    meal.items.forEach(function (item) {
      list.append(mealItemNode(item, reload));
    });
    section.append(macros, list);
    return section;
  }

  function linkWithDate(id, path, date) {
    byId(id).href = path + "?tarih=" + date;
  }

  async function initToday() {
    var input = byId("gun");
    var errorNode = byId("gun-hata");
    var today = await serverToday();
    setupDateInput(input, today, requestedDate());

    async function reload() {
      var date = input.value || today;
      errorNode.hidden = true;
      try {
        var day = await FitDenge.apiRequest("GET", "/meal-items?date=" + encodeURIComponent(date));
        fill(byId("gunluk-toplam"), "data-toplam", day.totals);
        var meals = byId("ogunler");
        meals.replaceChildren.apply(meals, day.meals.map(function (meal) {
          return mealNode(meal, reload);
        }));
        document.querySelector(".day-header h1").textContent =
          date === today ? "Bugün" : date.split("-").reverse().join(".");
        linkWithDate("besin-ekle", "/besin-ekle", date);
        linkWithDate("fotografi-tara", "/fotograf-tara", date);
        window.history.replaceState(null, "", date === today ? "/bugun" : "/bugun?tarih=" + date);
        // M3 (takip.js): su, egzersiz ve enerji dengesi aynı günü gösterir.
        document.dispatchEvent(new CustomEvent("fitdenge:gun", { detail: { date: date, today: today } }));
      } catch (error) {
        if (!goLogin(error)) {
          errorNode.textContent = error.message;
          errorNode.hidden = false;
        }
      }
    }

    input.addEventListener("change", reload);
    await reload();
  }

  // --- Besin Ekle (FR-03) ----------------------------------------------------------------
  function selectFood(form, food) {
    byId("miktar-alani").hidden = false; // Form görünür kalır; yalnızca miktar bölümü açılır.
    form.elements.foodId.value = food.id;
    byId("secilen-besin").textContent = food.name + " – 100 g: " + food.kcalPer100g + " kcal";
    form.elements.quantityG.focus();
  }

  function renderResults(list, body, onSelect) {
    list.replaceChildren();
    if (!body.items.length) {
      var empty = document.createElement("li");
      empty.className = "hint";
      empty.textContent = body.message; // "Sonuç bulunamadı" (UC-01 2a)
      list.append(empty);
      return;
    }
    body.items.forEach(function (food) {
      var li = document.createElement("li");
      var button = document.createElement("button");
      button.type = "button";
      button.className = "result-list__item";
      button.textContent = food.name + " (" + food.kcalPer100g + " kcal / 100 g)";
      button.addEventListener("click", function () {
        onSelect(food);
      });
      li.append(button);
      list.append(li);
    });
  }

  async function initAddFood() {
    var searchForm = byId("arama-formu");
    var hint = byId("arama-ipucu");
    var list = byId("arama-sonuclari");
    var addForm = byId("ekle-formu");
    setupDateInput(addForm.elements.entryDate, await serverToday(), requestedDate());
    var preview = bindPreview(addForm);
    bindAdd(addForm);

    var search = debounce(async function (text) {
      FitDenge.clearFieldErrors(searchForm);
      if (text.length < 2) {
        list.replaceChildren();
        hint.textContent = text.length ? SEARCH_HINT : ""; // Arama yapılmaz (AC-02.4).
        return;
      }
      hint.textContent = "";
      try {
        var body = await FitDenge.apiRequest("GET", "/foods?q=" + encodeURIComponent(text));
        renderResults(list, body, function (food) {
          selectFood(addForm, food);
          preview();
        });
      } catch (error) {
        if (!goLogin(error)) {
          FitDenge.showApiError(searchForm, error);
        }
      }
    });
    searchForm.elements.q.addEventListener("input", function () {
      search(searchForm.elements.q.value.trim());
    });
    searchForm.addEventListener("submit", function (event) {
      event.preventDefault();
      search(searchForm.elements.q.value.trim());
    });
  }

  // --- Fotoğrafı Tara (FR-04, BR-11) -----------------------------------------------------
  function showTextSearch(message) {
    byId("metinle-ara-mesaj").textContent = message;
    byId("metinle-ara").hidden = false;
  }

  function renderCandidates(form, candidates, preview) {
    var container = byId("adaylar");
    container.replaceChildren();
    candidates.forEach(function (candidate, index) {
      var row = document.createElement("div");
      row.className = "check-row";
      var radio = document.createElement("input");
      radio.type = "radio";
      radio.name = "aday";
      radio.id = "aday-" + index;
      radio.value = candidate.foodId;
      var label = document.createElement("label");
      label.htmlFor = radio.id;
      label.textContent = candidate.name + " – skor " + candidate.score;
      radio.addEventListener("change", function () {
        form.elements.foodId.value = candidate.foodId;
        preview();
      });
      row.append(radio, label);
      container.append(row);
    });
    form.hidden = false;
  }

  async function initScan() {
    var scanForm = byId("tara-formu");
    var status = byId("tara-durum");
    var confirmForm = byId("onay-formu");
    setupDateInput(confirmForm.elements.entryDate, await serverToday(), requestedDate());
    var preview = bindPreview(confirmForm);
    bindAdd(confirmForm);

    scanForm.elements.photo.addEventListener("change", async function () {
      var file = scanForm.elements.photo.files[0];
      FitDenge.clearFieldErrors(scanForm);
      confirmForm.hidden = true;
      confirmForm.elements.foodId.value = "";
      byId("metinle-ara").hidden = true;
      if (!file) {
        return;
      }
      var data = new FormData();
      data.append("photo", file);
      status.textContent = SCANNING;
      try {
        var result = await FitDenge.apiRequest("POST", "/food-recognition", data);
        status.textContent = "";
        if (!result.candidates.length) {
          showTextSearch(result.message); // "Besin tanınamadı" (AC-03.3)
          return;
        }
        renderCandidates(confirmForm, result.candidates, preview);
      } catch (error) {
        status.textContent = "";
        if (goLogin(error)) {
          return;
        }
        if (error instanceof FitDenge.ApiError && (error.status === 503 || error.status === 504)) {
          showTextSearch(error.message); // Zaman aşımı / servis hatası (AC-03.4, V-05)
        } else {
          FitDenge.showApiError(scanForm, error);
        }
      }
    });
  }

  var PAGES = { bugun: initToday, "besin-ekle": initAddFood, "fotograf-tara": initScan };
  var init = PAGES[document.body.getAttribute("data-kalori")];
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
