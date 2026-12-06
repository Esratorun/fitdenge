/*
 * BUG-002 regresyon senaryoları – UI-04, FR-07, FR-03, AC-05.3, AC-02.3 (Issue #8).
 *
 * Egzersiz Ekle (takip.js) ve Besin Ekle (kalori.js) formlarını, sayfalarla aynı alan adlarıyla
 * sahte DOM'da kurar; gerçek api.js ve sayfa betiğini yükler; API'yi sahte fetch ile yanıtlar.
 * Her adımda formdaki alan mesajlarını JSON olarak yazar; denetim
 * tests/integration/test_bug002_form_hatalari.py içindedir.
 * Kullanım: node bug002_senaryolari.js <static/js klasörü>
 */
"use strict";

var dom = require("./sahte_dom");

var jsDir = process.argv[2];
var DURATION_ERROR = "Süre 1-600 dakika arasında olmalı";
var KCAL_ERROR = "Kalori 0-3000 kcal arasında olmalı";
var DATE_ERROR = "En fazla 7 gün öncesine kadar kayıt girilebilir";
var QUANTITY_ERROR = "Miktar 1-2000 g arasında olmalı";

function invalid(fieldErrors) {
  return dom.jsonResponse(400, { code: "VALIDATION_ERROR", message: "Girdi geçersiz", fieldErrors: fieldErrors });
}

function field(document, tag, name) {
  return dom.el(document, "div", { class: "form-field" }, [dom.el(document, tag, { id: name, name: name })]);
}

// --- Egzersiz Ekle: tahmin isteği (takip.js bindEstimate) ---------------------------------
async function workoutScenario() {
  var document = new dom.Document();
  var el = function (tag, attrs, children) { return dom.el(document, tag, attrs, children); };
  document.body.setAttribute("data-takip", "egzersiz");
  var form = el("form", { id: "egzersiz-formu" }, [
    field(document, "select", "workoutType"),
    field(document, "input", "entryDate"),
    field(document, "input", "durationMin"),
    el("p", { class: "hint", id: "oneri" }),
    field(document, "input", "burnedKcal"),
    el("button", { type: "submit" }),
  ]);
  document.body.append(el("main", { id: "app-main" }, [el("h1", { id: "egzersiz-baslik" }), form]));
  form.elements.workoutType.value = "WALKING";

  function fetch(url, options) {
    var method = (options && options.method) || "GET";
    if (method === "GET" && url === "/workouts") {
      return Promise.resolve(dom.jsonResponse(200, { date: "2026-12-08", items: [] }));
    }
    if (method === "GET" && url.indexOf("/workouts/estimate?") === 0) {
      var params = new URLSearchParams(url.split("?")[1]);
      if (params.get("durationMin") === "0") {
        return Promise.resolve(invalid({ durationMin: DURATION_ERROR }));
      }
      return Promise.resolve(dom.jsonResponse(200, {
        estimatedKcal: 274, met: "8.0", weightKg: "68.5", durationMin: Number(params.get("durationMin")),
      }));
    }
    if (method === "POST" && url === "/workouts") {
      return Promise.resolve(invalid({ burnedKcal: KCAL_ERROR }));
    }
    return Promise.reject(new Error("Beklenmeyen istek: " + method + " " + url));
  }

  dom.runScripts(document, fetch, jsDir, ["api.js", "takip.js"]);
  var steps = {};
  var f = form.elements;
  await dom.wait(50); // initWorkout: GET /workouts
  f.durationMin.value = "30";
  f.durationMin.dispatch("input");
  f.burnedKcal.value = "5000";
  f.burnedKcal.dispatch("input");
  await dom.wait(400);
  form.dispatch("submit");
  await dom.wait(50);
  steps.gonderimSonrasi = dom.fieldErrors(form);
  f.workoutType.value = "RUNNING";
  f.workoutType.dispatch("change");
  await dom.wait(400);
  steps.turDegisinceTahminSonrasi = dom.fieldErrors(form);
  steps.oneri = document.getElementById("oneri").textContent;
  f.durationMin.value = "0";
  f.durationMin.dispatch("input");
  await dom.wait(400);
  steps.sureHatasiSonrasi = dom.fieldErrors(form);
  steps.sureAlaniIsaretli = f.durationMin.getAttribute("aria-invalid");
  steps.kaloriAlaniIsaretli = f.burnedKcal.getAttribute("aria-invalid");
  f.durationMin.value = "45";
  f.durationMin.dispatch("input");
  await dom.wait(400);
  steps.sureDuzelinceSonrasi = dom.fieldErrors(form);
  steps.sureAlaniIsaretliSonra = f.durationMin.getAttribute("aria-invalid");
  return steps;
}

// --- Besin Ekle: önizleme isteği (kalori.js bindPreview) ----------------------------------
async function addFoodScenario() {
  var document = new dom.Document();
  var el = function (tag, attrs, children) { return dom.el(document, tag, attrs, children); };
  document.body.setAttribute("data-kalori", "besin-ekle");
  var form = el("form", { id: "ekle-formu" }, [
    el("p", { id: "secilen-besin" }),
    el("input", { type: "hidden", name: "foodId" }),
    field(document, "input", "quantityG"),
    el("dl", { id: "onizleme" }, [el("dd", { "data-onizleme": "kcal" })]),
    field(document, "select", "mealType"),
    field(document, "input", "entryDate"),
    el("button", { type: "submit" }),
  ]);
  document.body.append(el("main", { id: "app-main" }, [
    el("form", { id: "arama-formu" }, [field(document, "input", "q")]),
    el("span", { id: "arama-ipucu" }),
    el("ul", { id: "arama-sonuclari" }),
    form,
  ]));
  form.elements.mealType.value = "LUNCH";

  function fetch(url, options) {
    var method = (options && options.method) || "GET";
    if (method === "GET" && url === "/meal-items") {
      return Promise.resolve(dom.jsonResponse(200, { date: "2026-12-08", meals: [] }));
    }
    if (method === "GET" && url.indexOf("/foods/7/nutrition?") === 0) {
      var quantity = new URLSearchParams(url.split("?")[1]).get("quantityG");
      if (quantity === "0") {
        return Promise.resolve(invalid({ quantityG: QUANTITY_ERROR }));
      }
      return Promise.resolve(dom.jsonResponse(200, { kcal: "52.0", proteinG: "0.3", carbG: "14.0", fatG: "0.2" }));
    }
    if (method === "GET" && url.indexOf("/foods/8/nutrition?") === 0) {
      return Promise.resolve(dom.jsonResponse(404, { code: "NOT_FOUND", message: "Besin bulunamadı" }));
    }
    if (method === "POST" && url === "/meal-items") {
      return Promise.resolve(invalid({ entryDate: DATE_ERROR }));
    }
    return Promise.reject(new Error("Beklenmeyen istek: " + method + " " + url));
  }

  dom.runScripts(document, fetch, jsDir, ["api.js", "kalori.js"]);
  var steps = {};
  var f = form.elements;
  await dom.wait(50); // initAddFood: GET /meal-items
  f.foodId.value = "7";
  f.quantityG.value = "150";
  f.entryDate.value = "2020-01-01";
  form.dispatch("submit");
  await dom.wait(50);
  steps.gonderimSonrasi = dom.fieldErrors(form);
  f.quantityG.value = "200";
  f.quantityG.dispatch("input");
  await dom.wait(400);
  steps.miktarDegisinceOnizlemeSonrasi = dom.fieldErrors(form);
  f.quantityG.value = "0";
  f.quantityG.dispatch("input");
  await dom.wait(400);
  steps.miktarHatasiSonrasi = dom.fieldErrors(form);
  f.foodId.value = "8";
  f.quantityG.value = "100";
  f.quantityG.dispatch("input");
  await dom.wait(400);
  steps.genelOnizlemeHatasi = form.querySelectorAll(".form-error").map(function (n) { return n.textContent; });
  steps.genelHataSonrasiAlanlar = dom.fieldErrors(form);
  f.foodId.value = "7";
  f.quantityG.dispatch("input");
  await dom.wait(400);
  steps.onizlemeDuzelinceGenel = form.querySelectorAll(".form-error").map(function (n) { return n.textContent; });
  steps.onizlemeDuzelinceAlanlar = dom.fieldErrors(form);
  return steps;
}

async function main() {
  var result = { egzersiz: await workoutScenario(), besinEkle: await addFoodScenario() };
  process.stdout.write(JSON.stringify(result));
}

main().catch(function (error) {
  process.stderr.write(String(error && error.stack));
  process.exit(1);
});
