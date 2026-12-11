/*
 * FitDenge M7 Topluluk ekranı – FR-17, FR-18, FR-19, BR-10, UC-06, AC-11.1..AC-11.4, UI-04,
 * NFR-06, V-43, V-44, V-45, V-47, V-48.
 *
 * - Paylaş: metin + isteğe bağlı tek görsel + günlük ilerleme kartı (multipart, POST /posts);
 *   hatalar alanın yanında (UI-04; AC-11.2 "En fazla 500 karakter").
 * - Akış: GET /posts?filter=all|following&before=<id>, en yeni üstte 20'şer; "Daha fazla göster"
 *   imleçle devam eder (V-43); "Tümü" / "Takip Ettiklerim" (AC-11.4).
 * - Beğeni: beğenilmemişse POST, beğenilmişse DELETE /posts/{id}/like (AC-11.3, V-45); sayı
 *   sunucudan gelen değerle yazılır.
 * - Yorum (FR-19, 1-300), takip / takipten çık (FR-18), kendi gönderisini silme (onayla, V-48).
 * Kullanıcı metinleri her zaman textContent ile yazılır; HTML işlenmez (NFR-06).
 */
(function (FitDenge) {
  "use strict";

  var ROLE_LABELS = { USER: "Kullanıcı", DIETITIAN: "Diyetisyen", COACH: "Spor Koçu" };
  var state = { filter: "all", nextBefore: null };

  function byId(id) {
    return document.getElementById(id);
  }

  function node(tag, className, text) {
    var element = document.createElement(tag);
    if (className) {
      element.className = className;
    }
    if (text !== undefined) {
      element.textContent = text;
    }
    return element;
  }

  // "2026-12-08T10:00:00+03:00" → "08.12.2026 10:00" (sunucu İstanbul saatiyle döner, V-08).
  function formatTime(value) {
    var date = value.slice(0, 10).split("-").reverse().join(".");
    return date + " " + value.slice(11, 16);
  }

  function showError(error) {
    var box = byId("akis-hata");
    box.textContent = error instanceof FitDenge.ApiError ? error.message : "Beklenmeyen bir hata oluştu.";
    box.hidden = false;
  }

  // --- AC-11.1, V-47: günlük ilerleme kartı -------------------------------------------------
  function progressCard(card) {
    var box = node("dl", "progress-card");
    box.append(
      node("dt", "", "Tarih"), node("dd", "", card.date.split("-").reverse().join(".")),
      node("dt", "", "Alınan"), node("dd", "", card.kcalIn + " kcal"),
      node("dt", "", "Yakılan (egzersiz)"), node("dd", "", card.kcalBurned + " kcal"),
      node("dt", "", "Su"), node("dd", "", card.waterMl + " ml")
    );
    return box;
  }

  // --- FR-19, AC-11.3, V-45: beğeni -------------------------------------------------------------
  function likeLabel(button, liked, count) {
    button.textContent = (liked ? "Beğenildi" : "Beğen") + " (" + count + ")";
    button.setAttribute("aria-pressed", liked ? "true" : "false");
  }

  function likeButton(post) {
    var button = node("button", "button button--secondary button--small");
    button.type = "button";
    button.setAttribute("data-begeni", String(post.id));
    var liked = post.liked;
    likeLabel(button, liked, post.likeCount);
    button.addEventListener("click", async function () {
      button.disabled = true;
      try {
        var result = await FitDenge.apiRequest(liked ? "DELETE" : "POST", "/posts/" + post.id + "/like");
        liked = result.liked;
        likeLabel(button, result.liked, result.likeCount);
      } catch (error) {
        showError(error);
      } finally {
        button.disabled = false;
      }
    });
    return button;
  }

  // --- FR-18, V-44: takip -------------------------------------------------------------------
  function followLabel(button, following) {
    button.textContent = following ? "Takipten çık" : "Takip et";
    button.setAttribute("aria-pressed", following ? "true" : "false");
  }

  function followButton(post) {
    var button = node("button", "button button--secondary button--small");
    button.type = "button";
    button.setAttribute("data-takip", String(post.author.id));
    followLabel(button, post.authorFollowed);
    button.addEventListener("click", async function () {
      var following = button.getAttribute("aria-pressed") === "true";
      button.disabled = true;
      try {
        var result = await FitDenge.apiRequest(following ? "DELETE" : "POST", "/users/" + post.author.id + "/follow");
        // Aynı yazarın sayfadaki tüm gönderilerinde düğme güncellenir.
        document.querySelectorAll('[data-takip="' + post.author.id + '"]').forEach(function (other) {
          followLabel(other, result.following);
        });
      } catch (error) {
        showError(error);
      } finally {
        button.disabled = false;
      }
    });
    return button;
  }

  // --- UC-06 3a, V-48: kendi gönderisini silme ---------------------------------------------------
  function deleteButton(post, item) {
    var button = node("button", "button button--danger button--small", "Sil");
    button.type = "button";
    button.setAttribute("data-sil", String(post.id));
    button.addEventListener("click", async function () {
      if (!(await FitDenge.confirm("Gönderi silinsin mi? Beğeniler ve yorumlar da silinir.", "Sil"))) {
        return;
      }
      button.disabled = true;
      try {
        await FitDenge.apiRequest("DELETE", "/posts/" + post.id);
        item.remove();
        byId("bos-akis").hidden = byId("akis").children.length > 0;
      } catch (error) {
        button.disabled = false;
        showError(error);
      }
    });
    return button;
  }

  // --- FR-19, BR-10: yorumlar ---------------------------------------------------------------
  function commentItem(comment) {
    var item = node("li", "comment");
    item.append(
      node("p", "message__meta", comment.author.fullName + " · " + formatTime(comment.createdAt)),
      node("p", "message__body", comment.body)
    );
    return item;
  }

  function commentForm(post, list, count) {
    var form = node("form", "comment-form");
    form.setAttribute("novalidate", "");
    var field = node("div", "form-field");
    var label = node("label", "", "Yorum");
    var input = node("textarea");
    input.name = "body";
    input.setAttribute("rows", "2");
    input.id = "yorum-" + post.id;
    label.setAttribute("for", input.id);
    field.append(label, input);
    var submit = node("button", "button button--secondary button--small", "Yorum yap");
    submit.type = "submit";
    form.append(field, submit);
    form.addEventListener("submit", async function (event) {
      event.preventDefault();
      FitDenge.clearFieldErrors(form);
      submit.disabled = true;
      try {
        var comment = await FitDenge.apiRequest("POST", "/posts/" + post.id + "/comments", { body: input.value });
        list.append(commentItem(comment));
        count.textContent = String(list.children.length);
        input.value = "";
      } catch (error) {
        FitDenge.showApiError(form, error);
      } finally {
        submit.disabled = false;
      }
    });
    return form;
  }

  // --- Gönderi kartı ------------------------------------------------------------------------
  function postItem(post) {
    var item = node("li", "post");
    item.setAttribute("data-gonderi", String(post.id));
    var meta = node("p", "message__meta",
      post.author.fullName + " (" + (ROLE_LABELS[post.author.role] || post.author.role) + ") · " +
      formatTime(post.createdAt));
    // X benzeri görünüm: avatar + ad/zaman başlığı (yalnızca görünüm).
    var head = node("div", "post__head");
    var avatar = node("span", "avatar", FitDenge.initials(post.author.fullName));
    avatar.setAttribute("aria-hidden", "true");
    head.append(avatar, meta);
    item.append(head, node("p", "message__body", post.body));
    if (post.imageUrl) {
      var image = node("img", "post__image");
      image.setAttribute("src", post.imageUrl);
      image.setAttribute("alt", "Gönderi görseli");
      image.setAttribute("loading", "lazy");
      item.append(image);
    }
    if (post.progressCard) {
      item.append(progressCard(post.progressCard));
    }
    var actions = node("div", "form-actions");
    var count = node("span", "post__comments", String(post.comments.length));
    count.setAttribute("title", "Yorum sayısı");
    actions.append(likeButton(post), count);
    actions.append(post.own ? deleteButton(post, item) : followButton(post));
    var comments = node("ol", "plain-list comment-list");
    post.comments.forEach(function (comment) {
      comments.append(commentItem(comment));
    });
    item.append(actions, comments, commentForm(post, comments, count));
    return item;
  }

  // --- V-43 akış ------------------------------------------------------------------------------
  async function loadPage(reset) {
    var list = byId("akis");
    var more = byId("daha-fazla");
    var params = "filter=" + state.filter + (reset || state.nextBefore === null ? "" : "&before=" + state.nextBefore);
    byId("akis-hata").hidden = true;
    more.disabled = true;
    try {
      var page = await FitDenge.apiRequest("GET", "/posts?" + params);
      if (reset) {
        list.replaceChildren();
      }
      page.posts.forEach(function (post) {
        list.append(postItem(post));
      });
      state.nextBefore = page.nextBefore;
      more.hidden = page.nextBefore === null;
      byId("bos-akis").hidden = list.children.length > 0;
    } catch (error) {
      showError(error);
    } finally {
      more.disabled = false;
    }
  }

  function setFilter(filter) {
    state.filter = filter;
    state.nextBefore = null;
    byId("filtre-tumu").setAttribute("aria-pressed", filter === "all" ? "true" : "false");
    byId("filtre-takip").setAttribute("aria-pressed", filter === "following" ? "true" : "false");
    return loadPage(true);
  }

  // --- FR-17 paylaşım -------------------------------------------------------------------------
  function shareBody(form) {
    var body = new FormData();
    body.append("body", form.elements.body.value);
    body.append("progressCard", form.elements.progressCard.checked ? "true" : "false");
    var files = form.elements.image.files;
    if (files && files.length) {
      body.append("image", files[0], files[0].name);
    }
    return body;
  }

  function initShare() {
    var form = byId("paylas-formu");
    form.addEventListener("submit", async function (event) {
      event.preventDefault();
      var button = form.querySelector("button[type=submit]");
      button.disabled = true;
      FitDenge.clearFieldErrors(form);
      try {
        await FitDenge.apiRequest("POST", "/posts", shareBody(form));
        form.elements.body.value = "";
        form.elements.image.value = "";
        form.elements.progressCard.checked = false;
        // UC-06 3: yeni gönderi akışın en üstünde. Kişinin kendi gönderisi "Takip Ettiklerim"de
        // yer almadığı için (AC-11.4) paylaşımdan sonra her zaman "Tümü" yüklenir (BUG-007).
        await setFilter("all");
      } catch (error) {
        FitDenge.showApiError(form, error);
      } finally {
        button.disabled = false;
      }
    });
  }

  function init() {
    initShare();
    byId("filtre-tumu").addEventListener("click", function () {
      setFilter("all");
    });
    byId("filtre-takip").addEventListener("click", function () {
      setFilter("following");
    });
    byId("daha-fazla").addEventListener("click", function () {
      loadPage(false);
    });
    return setFilter("all");
  }

  FitDenge.topluluk = { ready: init() };
})(window.FitDenge);
