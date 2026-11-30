/* AI 비서실 현황판 — data.json 렌더러 (실패 시 내장 데이터로 표시) */
(function () {
  "use strict";

  var $ = function (id) { return document.getElementById(id); };
  var FALLBACK = {};
  try {
    FALLBACK = JSON.parse($("fallback-data").textContent);
  } catch (e) {
    FALLBACK = {};
  }

  var won = function (n) {
    if (typeof n !== "number" || !isFinite(n)) return "-";
    return n.toLocaleString("ko-KR") + "원";
  };
  var num = function (n) {
    return typeof n === "number" && isFinite(n) ? n : null;
  };
  var WEEK = ["일요일", "월요일", "화요일", "수요일", "목요일", "금요일", "토요일"];

  function dateOf(data) {
    var t = Date.parse(data && data.generated_at);
    return isNaN(t) ? new Date() : new Date(t);
  }

  function relTime(from) {
    var diff = Math.round((Date.now() - from.getTime()) / 60000);
    if (diff < 1) return "방금 전";
    if (diff < 60) return diff + "분 전";
    if (diff < 60 * 24) return Math.round(diff / 60) + "시간 전";
    return Math.round(diff / 1440) + "일 전";
  }

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }

  /* ── weather ── */
  function renderWeather(w) {
    if (!w) return;
    $("wNow").textContent = num(w.current) != null ? w.current : "–";
    $("wSummary").textContent = w.summary || "-";
    $("wPlace").textContent = w.place || "";
    $("wHighLow").textContent =
      (num(w.high) != null ? w.high + "°" : "–") + " / " + (num(w.low) != null ? w.low + "°" : "–");
    $("wFeels").textContent = num(w.feels) != null ? w.feels + "°C" : "–";
    $("wRain").textContent = w.rain || "–";
    $("wDust").textContent = w.dust || "–";
    $("wSrc").textContent = w.checked ? "Apple Weather · " + w.checked : "";
  }

  /* ── culture ── */
  function renderCulture(c) {
    if (!c) return;
    $("cName").textContent = c.name || "-";
    $("cArea").textContent = c.area || "";
    $("cExh").textContent = c.exhibition || "";
    $("cOpen").textContent = c.hours || "-";
    $("cMeta").textContent = [c.fee, c.note].filter(Boolean).join(" · ");
    var map = $("cMap");
    if (c.map) {
      map.href = c.map;
      map.hidden = false;
    } else {
      map.hidden = true;
    }
  }

  /* ── price ── */
  function renderPrice(p) {
    if (!p) return;
    $("pItem").textContent = p.item || "-";
    $("pModel").textContent = p.model || "";
    $("pCash").textContent = won(p.cash);
    $("pCard").textContent = won(p.card);
    $("priceChecked").textContent = p.checked_at ? p.checked_at + " 기준" : "";

    var h = Array.isArray(p.history) ? p.history.filter(function (x) { return num(x.cash) != null; }) : [];
    if (h.length >= 2) {
      var a = h[h.length - 2], b = h[h.length - 1];
      setDelta($("pCashDelta"), b.cash, a.cash);
      if (num(a.card) != null && num(b.card) != null) setDelta($("pCardDelta"), b.card, a.card);
    } else {
      $("pCashDelta").textContent = "";
      $("pCardDelta").textContent = "";
    }

    drawSpark(h);
    $("pNote").textContent = p.note || "";
  }

  function setDelta(node, now, prev) {
    var d = now - prev;
    if (!d) {
      node.textContent = "변동 없음";
      node.className = "pdelta";
      return;
    }
    node.textContent = (d > 0 ? "▲ " : "▼ ") + Math.abs(d).toLocaleString("ko-KR") + "원 (직전 점검 대비)";
    node.className = "pdelta " + (d > 0 ? "up" : "down");
  }

  function drawSpark(history) {
    var svg = $("spark");
    var axis = $("sparkAxis");
    svg.textContent = "";
    axis.textContent = "";
    if (!history || history.length < 2) return;

    var W = 300, H = 64, padX = 4, padY = 8;
    var vals = history.map(function (x) { return x.cash; });
    var min = Math.min.apply(null, vals), max = Math.max.apply(null, vals);
    var span = max - min || 1;
    var pts = vals.map(function (v, i) {
      var x = padX + (i * (W - padX * 2)) / (vals.length - 1);
      var y = padY + (1 - (v - min) / span) * (H - padY * 2);
      return [x, y];
    });

    var ns = "http://www.w3.org/2000/svg";
    var defs = document.createElementNS(ns, "defs");
    defs.innerHTML =
      '<linearGradient id="sparkGrad" x1="0" y1="0" x2="0" y2="1">' +
      '<stop offset="0" stop-color="#22d3ee" stop-opacity="0.42"/>' +
      '<stop offset="1" stop-color="#22d3ee" stop-opacity="0"/>' +
      "</linearGradient>" +
      '<linearGradient id="sparkLine" x1="0" y1="0" x2="1" y2="0">' +
      '<stop offset="0" stop-color="#a78bfa"/><stop offset="0.55" stop-color="#60a5fa"/>' +
      '<stop offset="1" stop-color="#22d3ee"/></linearGradient>';
    svg.appendChild(defs);

    var line = pts.map(function (p, i) { return (i ? "L" : "M") + p[0].toFixed(1) + " " + p[1].toFixed(1); }).join(" ");
    var area = document.createElementNS(ns, "path");
    area.setAttribute("d", line + " L" + W + " " + H + " L0 " + H + " Z");
    area.setAttribute("fill", "url(#sparkGrad)");
    svg.appendChild(area);

    var path = document.createElementNS(ns, "path");
    path.setAttribute("d", line);
    path.setAttribute("fill", "none");
    path.setAttribute("stroke", "url(#sparkLine)");
    path.setAttribute("stroke-width", "2");
    path.setAttribute("stroke-linecap", "round");
    path.setAttribute("stroke-linejoin", "round");
    svg.appendChild(path);

    var last = pts[pts.length - 1];
    var dot = document.createElementNS(ns, "circle");
    dot.setAttribute("cx", last[0]);
    dot.setAttribute("cy", last[1]);
    dot.setAttribute("r", "3.2");
    dot.setAttribute("fill", "#22d3ee");
    dot.setAttribute("stroke", "#06070b");
    dot.setAttribute("stroke-width", "1.6");
    svg.appendChild(dot);

    history.forEach(function (x) { axis.appendChild(el("span", null, x.d || "")); });
  }

  /* ── tools ── */
  function renderTools(list) {
    var box = $("toolList");
    box.textContent = "";
    (list || []).forEach(function (t) {
      var a = el("a", "tool");
      a.href = t.path || "#";
      a.setAttribute("aria-label", t.title + " 열기");
      var icon = el("div", "ticon", t.emoji || "🔗");
      icon.setAttribute("aria-hidden", "true");
      var body = el("div", "tbody");
      body.appendChild(el("b", null, t.title || ""));
      if (t.desc) body.appendChild(el("span", null, t.desc));
      var go = el("div", "go", "↗");
      go.setAttribute("aria-hidden", "true");
      a.appendChild(icon);
      a.appendChild(body);
      a.appendChild(go);
      box.appendChild(a);
    });
  }

  /* ── projects ── */
  var STATE_CHIP = {
    waiting: "chip-wait",
    review: "chip-review",
    done: "chip-done",
    active: "chip-go"
  };

  function renderProjects(list) {
    var box = $("projList");
    box.textContent = "";
    var waiting = 0;
    (list || []).forEach(function (p) {
      var row = el("article", "proj");
      var icon = el("div", "picon", p.emoji || "•");
      icon.setAttribute("aria-hidden", "true");
      var body = el("div", "pbody");
      var top = el("div", "ptop");
      top.appendChild(el("b", null, p.title || ""));
      if (p.status) {
        var chip = el("span", "chip " + (STATE_CHIP[p.state] || "chip-ghost"), p.status);
        top.appendChild(chip);
        if (p.state !== "done") waiting++;
      }
      body.appendChild(top);
      if (p.detail) body.appendChild(el("p", "pdetail", p.detail));
      if (p.next) body.appendChild(el("p", "pnext", p.next));
      row.appendChild(icon);
      row.appendChild(body);
      box.appendChild(row);
    });
    var total = (list || []).length;
    $("projCount").textContent = total ? total + "개 · 남은 작업 " + waiting : "";
  }

  /* ── whole page ── */
  function render(data) {
    if (!data || !data.weather) data = FALLBACK;
    var d = dateOf(data);
    $("todayLine").textContent = d.getFullYear() + "년 " + (d.getMonth() + 1) + "월 " + d.getDate() + "일 " + WEEK[d.getDay()];
    $("brandSub").textContent = (data.generated_label || "").replace(/\s*\(.*?\)\s*/, " · ").trim() || "현황판";
    $("heroTitle").textContent = data.greeting || "오늘의 현황판";
    var w = data.weather || {};
    var bits = [];
    if (w.place) bits.push(w.place);
    if (num(w.current) != null) bits.push(w.current + "°C " + (w.summary || ""));
    if (w.dust) bits.push(w.dust);
    $("heroSub").textContent = bits.join(" · ");

    renderWeather(data.weather);
    renderCulture(data.culture);
    renderPrice(data.price);
    renderTools(data.tools);
    renderProjects(data.projects);

    $("footStamp").textContent = "데이터 기준 " + (data.generated_label || "-") + " · " + relTime(d);
    document.title = "AI 비서실 · " + (data.generated_label ? data.generated_label.slice(5, 10) : "현황판");
  }

  /* ── data loading ── */
  var lastGood = null;

  function load(manual) {
    var btn = $("refreshBtn");
    if (manual) btn.classList.add("spin");
    var stop = function () { btn.classList.remove("spin"); };

    if (!window.fetch) {
      render(FALLBACK);
      stop();
      return;
    }
    var ctrl = window.AbortController ? new AbortController() : null;
    var timer = setTimeout(function () { if (ctrl) ctrl.abort(); }, 6000);

    fetch("./data.json?t=" + Date.now(), { cache: "no-store", signal: ctrl ? ctrl.signal : undefined })
      .then(function (r) {
        if (!r.ok) throw new Error("HTTP " + r.status);
        return r.json();
      })
      .then(function (data) {
        clearTimeout(timer);
        if (!data || !data.weather) throw new Error("bad payload");
        lastGood = data;
        render(data);
        if (manual) toast("최신 데이터로 갱신했어요");
      })
      .catch(function () {
        clearTimeout(timer);
        render(lastGood || FALLBACK);
        if (manual) toast("지금은 서버에 닿지 않아 저장된 내용을 보여드려요");
      })
      .then(stop);
  }

  /* ── toast / sheet / install ── */
  var toastTimer = null;
  function toast(msg) {
    var t = $("toast");
    t.textContent = msg;
    t.classList.add("on");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { t.classList.remove("on"); }, 2600);
  }

  var sheet = $("sheet");
  function openSheet() {
    sheet.hidden = false;
    $("sheetClose").focus();
  }
  function closeSheet() { sheet.hidden = true; }
  $("sheetClose").addEventListener("click", closeSheet);
  sheet.addEventListener("click", function (e) { if (e.target === sheet) closeSheet(); });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && !sheet.hidden) closeSheet();
  });

  var deferredPrompt = null;
  var installBtn = $("installBtn");

  function standalone() {
    return (window.matchMedia && window.matchMedia("(display-mode: standalone)").matches) || window.navigator.standalone === true;
  }

  window.addEventListener("beforeinstallprompt", function (e) {
    e.preventDefault();
    deferredPrompt = e;
    installBtn.classList.add("ready");
  });

  installBtn.addEventListener("click", function () {
    if (deferredPrompt) {
      deferredPrompt.prompt();
      deferredPrompt.userChoice.then(function () { deferredPrompt = null; });
    } else {
      openSheet();
    }
  });

  window.addEventListener("appinstalled", function () { deferredPrompt = null; });

  $("refreshBtn").addEventListener("click", function () { load(true); });

  window.addEventListener("online", function () { $("netPill").hidden = true; });
  window.addEventListener("offline", function () { $("netPill").hidden = false; });

  /* ── boot ── */
  render(FALLBACK);
  load(false);

  if (!standalone()) installBtn.hidden = false; else installBtn.hidden = true;

  if ("serviceWorker" in navigator && location.protocol.indexOf("http") === 0) {
    window.addEventListener("load", function () {
      navigator.serviceWorker.register("./sw.js").catch(function () {});
    });
  }
})();
