/*
 * Arayüz betikleri için en küçük sahte DOM – UI-04, NFR-10 (BUG-002 regresyon testi).
 *
 * Yalnızca api.js, takip.js, kalori.js, hesap.js, uzman.js ve abonelik.js'in senaryolarda
 * kullandığı DOM özelliklerini taklit eder:
 * öğe ağacı, sınıflar, nitelikler, basit seçiciler (".a", "#a", "[a]", "e[a=b]", virgüllü
 * liste), closest, form.elements, olaylar, template.content ve cloneNode (M5); M6 için
 * hasAttribute, document.hidden / visibilitychange ve sayfa HTML'inden ağaç kurma (parseHtml).
 * Gerçek tarayıcı denemesinin yerine geçmez; davranışı
 * CI'da tekrarlanabilir kılar. Bağımlılık yoktur (yalnızca Node).
 */
"use strict";

// M7: nitelik değeri tırnaklı da olabilir ([data-takip="2"]; gerçek CSS'te sayı tırnak ister).
var SIMPLE = /^([a-z]+)?(?:#([\w-]+))?(?:\.([\w-]+))?(?:\[([\w-]+)(?:="?([\w-]+)"?)?\])?$/;

function matchesSimple(el, selector) {
  var m = SIMPLE.exec(selector.trim());
  if (!m) {
    throw new Error("Desteklenmeyen seçici: " + selector);
  }
  if (m[1] && el.tagName !== m[1].toUpperCase()) return false;
  if (m[2] && el.getAttribute("id") !== m[2]) return false;
  if (m[3] && !el.classList.contains(m[3])) return false;
  if (m[4]) {
    var value = el.getAttribute(m[4]);
    if (value === null) return false;
    if (m[5] !== undefined && value !== m[5]) return false;
  }
  return true;
}

function matches(el, selector) {
  return selector.split(",").some(function (part) {
    return matchesSimple(el, part);
  });
}

function ClassList(el) {
  this.el = el;
}
ClassList.prototype.items = function () {
  return (this.el.getAttribute("class") || "").split(/\s+/).filter(Boolean);
};
ClassList.prototype.contains = function (name) {
  return this.items().indexOf(name) !== -1;
};
ClassList.prototype.add = function (name) {
  if (!this.contains(name)) this.el.setAttribute("class", this.items().concat([name]).join(" "));
};
ClassList.prototype.remove = function (name) {
  this.el.setAttribute("class", this.items().filter(function (n) { return n !== name; }).join(" "));
};

function Element(document, tagName) {
  this.ownerDocument = document;
  this.tagName = tagName.toUpperCase();
  this.attributes = {};
  this.children = [];
  this.parentNode = null;
  this.listeners = {};
  this.classList = new ClassList(this);
  this._text = "";
  this.value = "";
  this.disabled = false;
  this.hidden = false;
}
Element.prototype.getAttribute = function (name) {
  return Object.prototype.hasOwnProperty.call(this.attributes, name) ? this.attributes[name] : null;
};
Element.prototype.setAttribute = function (name, value) {
  this.attributes[name] = String(value);
};
Element.prototype.hasAttribute = function (name) {
  return this.getAttribute(name) !== null;
};
Element.prototype.removeAttribute = function (name) {
  delete this.attributes[name];
};
Object.defineProperty(Element.prototype, "id", {
  get: function () { return this.getAttribute("id") || ""; },
  set: function (v) { this.setAttribute("id", v); },
});
Object.defineProperty(Element.prototype, "className", {
  get: function () { return this.getAttribute("class") || ""; },
  set: function (v) { this.setAttribute("class", v); },
});
// Gerçek DOM'daki gibi hidden özelliği niteliğe yansır (closest("[hidden]") için, M4).
Object.defineProperty(Element.prototype, "hidden", {
  get: function () { return this.getAttribute("hidden") !== null; },
  set: function (v) { if (v) this.setAttribute("hidden", ""); else this.removeAttribute("hidden"); },
});
Object.defineProperty(Element.prototype, "name", {
  get: function () { return this.getAttribute("name") || ""; },
  set: function (v) { this.setAttribute("name", v); },
});
Object.defineProperty(Element.prototype, "type", {
  get: function () { return this.getAttribute("type") || ""; },
  set: function (v) { this.setAttribute("type", v); },
});
Object.defineProperty(Element.prototype, "textContent", {
  get: function () {
    return this._text + this.children.map(function (c) { return c.textContent; }).join("");
  },
  set: function (v) { this.children = []; this._text = String(v); },
});
Object.defineProperty(Element.prototype, "firstChild", {
  get: function () { return this.children[0] || null; },
});
Object.defineProperty(Element.prototype, "firstElementChild", {
  get: function () { return this.children[0] || null; },
});
// <template>: içerik öğenin çocuklarıdır; betik content.firstElementChild'ı kopyalar (M5).
Object.defineProperty(Element.prototype, "content", {
  get: function () { return this; },
});
Element.prototype.cloneNode = function (deep) {
  var copy = new Element(this.ownerDocument, this.tagName);
  Object.assign(copy.attributes, this.attributes);
  copy._text = this._text;
  copy.value = this.value;
  copy.disabled = this.disabled;
  if (deep) {
    this.children.forEach(function (c) { copy.appendChild(c.cloneNode(true)); });
  }
  return copy;
};
Element.prototype.appendChild = function (child) {
  if (child.parentNode) child.remove();
  child.parentNode = this;
  this.children.push(child);
  return child;
};
Element.prototype.append = function () {
  for (var i = 0; i < arguments.length; i += 1) this.appendChild(arguments[i]);
};
Element.prototype.replaceChildren = function () {
  this.children = [];
  this._text = "";
  this.append.apply(this, arguments);
};
Element.prototype.insertBefore = function (child, ref) {
  if (child.parentNode) child.remove();
  child.parentNode = this;
  var index = ref ? this.children.indexOf(ref) : -1;
  if (index === -1) this.children.push(child); else this.children.splice(index, 0, child);
  return child;
};
Element.prototype.insertAdjacentElement = function (where, child) {
  if (where !== "afterend") throw new Error("Desteklenmeyen konum: " + where);
  var parent = this.parentNode;
  var next = parent.children[parent.children.indexOf(this) + 1] || null;
  return parent.insertBefore(child, next);
};
Element.prototype.remove = function () {
  if (this.parentNode) {
    var siblings = this.parentNode.children;
    siblings.splice(siblings.indexOf(this), 1);
    this.parentNode = null;
  }
};
Element.prototype.descendants = function () {
  var out = [];
  this.children.forEach(function (c) { out.push(c); out.push.apply(out, c.descendants()); });
  return out;
};
Element.prototype.querySelectorAll = function (selector) {
  return this.descendants().filter(function (el) { return matches(el, selector); });
};
Element.prototype.querySelector = function (selector) {
  return this.querySelectorAll(selector)[0] || null;
};
Element.prototype.closest = function (selector) {
  for (var el = this; el; el = el.parentNode) {
    if (el.tagName && matches(el, selector)) return el;
  }
  return null;
};
Element.prototype.addEventListener = function (type, fn) {
  (this.listeners[type] = this.listeners[type] || []).push(fn);
};
// Görsel iyileştirme: onay penceresi ve menü için odak ve olay kaldırma (gerçek DOM'daki gibi).
Element.prototype.focus = function () {
  this.ownerDocument.activeElement = this;
};
// FR-20: form.reset() gerçek DOM'daki gibi alanları boşaltır; select ilk seçeneğine döner.
Element.prototype.reset = function () {
  this.querySelectorAll("[name]").forEach(function (field) {
    var first = field.tagName === "SELECT" ? field.children[0] : null;
    field.value = first ? first.getAttribute("value") || "" : "";
    field.checked = false;
  });
};
Element.prototype.removeEventListener = function (type, fn) {
  var list = this.listeners[type] || [];
  var index = list.indexOf(fn);
  if (index !== -1) list.splice(index, 1);
};
Element.prototype.dispatch = function (type, props) {
  var event = Object.assign({ type: type, target: this, defaultPrevented: false }, props || {});
  event.preventDefault = function () { event.defaultPrevented = true; };
  (this.listeners[type] || []).forEach(function (fn) { fn(event); });
  return event;
};
Object.defineProperty(Element.prototype, "elements", {
  get: function () {
    var out = {};
    this.querySelectorAll("[name]").forEach(function (f) { out[f.getAttribute("name")] = f; });
    return out;
  },
});

function Document() {
  this.body = new Element(this, "body");
  this.title = "";
  this.hidden = false; // M6, V-35: sekme görünürlüğü
  this.listeners = {};
}
Document.prototype.addEventListener = Element.prototype.addEventListener;
Document.prototype.removeEventListener = Element.prototype.removeEventListener;
Document.prototype.dispatch = Element.prototype.dispatch;
Document.prototype.createElement = function (tag) {
  return new Element(this, tag);
};
Document.prototype.getElementById = function (id) {
  return this.body.querySelector("#" + id);
};
Document.prototype.querySelectorAll = function (selector) {
  return this.body.querySelectorAll(selector);
};
Document.prototype.querySelector = function (selector) {
  return this.body.querySelector(selector);
};

/** Öğe kur: el(doc, "input", {id: "x", name: "x"}, [çocuklar]). */
function el(document, tag, attrs, children) {
  var node = document.createElement(tag);
  Object.keys(attrs || {}).forEach(function (k) { node.setAttribute(k, attrs[k]); });
  (children || []).forEach(function (c) { node.appendChild(c); });
  return node;
}

module.exports = { Document: Document, el: el };

var VOID = ["input", "meta", "link", "br", "img", "hr"];

/**
 * M6: sayfanın gerçek HTML'inden (ör. oda.html) <body> niteliklerini ve <main> ağacını kurar;
 * senaryo sayfanın kimlikleriyle senkron kalır. Yalnızca projenin düzgün biçimli sayfaları için.
 */
function parseHtml(document, html) {
  var bodyTag = /<body([^>]*)>/.exec(html);
  var start = html.indexOf("<main");
  var end = html.indexOf("</main>") + "</main>".length;
  var source = html.slice(start, end).replace(/<!--[\s\S]*?-->/g, "");
  var attrs = function (node, text) {
    var re = /([\w-]+)(?:="([^"]*)")?/g;
    var m;
    while ((m = re.exec(text))) node.setAttribute(m[1], m[2] === undefined ? "" : m[2]);
  };
  attrs(document.body, bodyTag ? bodyTag[1] : "");
  var stack = [document.body];
  var re = /<(\/?)([a-z0-9]+)([^>]*)>|([^<]+)/g;
  var m;
  while ((m = re.exec(source))) {
    var top = stack[stack.length - 1];
    if (m[4] !== undefined) {
      var text = m[4].replace(/\s+/g, " ").trim();
      if (text) top._text += (top._text ? " " : "") + text;
    } else if (m[1]) {
      stack.pop();
    } else {
      var node = document.createElement(m[2]);
      attrs(node, m[3]);
      top.appendChild(node);
      if (VOID.indexOf(m[2]) === -1) stack.push(node);
    }
  }
}

module.exports.parseHtml = parseHtml;

/** API yanıtı: fetch'in döndürdüğü nesnenin api.js'in kullandığı kısmı. */
function jsonResponse(status, body) {
  return {
    ok: status >= 200 && status < 300,
    status: status,
    text: function () { return Promise.resolve(JSON.stringify(body)); },
  };
}

/**
 * Betikleri (ör. api.js, takip.js) sahte pencere bağlamında sırayla çalıştırır.
 * options.pathname: sayfa adresi (varsayılan "/"); options.globals: ek/değiştirilen globaller.
 */
function runScripts(document, fetch, jsDir, names, options) {
  options = options || {};
  var fs = require("fs");
  var path = require("path");
  var vm = require("vm");
  var context = {
    document: document,
    fetch: fetch,
    URLSearchParams: URLSearchParams,
    FormData: function FormData() {},
    setTimeout: setTimeout,
    clearTimeout: clearTimeout,
    console: console,
    location: {
      search: "",
      pathname: options.pathname || "/",
      assign: function (to) { context.assigned = to; },
    },
  };
  Object.assign(context, options.globals || {});
  context.window = context;
  vm.createContext(context);
  names.forEach(function (name) {
    vm.runInContext(fs.readFileSync(path.join(jsDir, name), "utf8"), context, { filename: name });
  });
  return context;
}

/** Sayfa içi onay penceresini yanıtlar (yes: "Evet" / "Vazgeç"); sorulan metni döndürür, pencere yoksa null. */
async function answerDialog(document, yes) {
  await wait(5);
  var text = document.querySelector(".modal__text");
  if (!text) return null;
  var question = text.textContent;
  document.querySelector(yes ? "[data-onay=evet]" : "[data-onay=hayir]").dispatch("click");
  await wait(5);
  return question;
}

function wait(ms) {
  return new Promise(function (resolve) { setTimeout(resolve, ms); });
}

/** Formdaki alan mesajları: kapsayıcısındaki (.form-field) alanın adı → metin (UI-04). */
function fieldErrors(form) {
  var out = {};
  form.querySelectorAll(".field-error").forEach(function (node) {
    var field = node.closest(".form-field").querySelector("[name]");
    out[field.getAttribute("name")] = node.textContent;
  });
  return out;
}

module.exports.jsonResponse = jsonResponse;
module.exports.runScripts = runScripts;
module.exports.wait = wait;
module.exports.answerDialog = answerDialog;
module.exports.fieldErrors = fieldErrors;
