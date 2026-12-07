/* StockAdvisor web cadangan.
 * File ini TIDAK menghitung keputusan. Semua angka datang dari /api/recommend
 * (pipeline.recommend di Python). Di sini hanya: baca isian, kirim, tampilkan.
 * Bahasa: Indonesia (id) dan Inggris (en); kamus ada di i18n.js.
 */
(() => {
  "use strict";

  const WEEKS = 9;
  const I18N = window.SA_I18N;
  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

  const state = {
    lang: localStorage.getItem("sa-lang") === "en" ? "en" : "id",
    products: [],
    defaults: null,
    assumptions: { id: [], en: [] },
    productId: null,
    unitRaw: "unit",
    result: null,
    autoUpdate: false,
    timer: null,
    requestId: 0,
  };

  /* ---------- bahasa ---------- */
  const T = () => I18N.TEXT[state.lang];
  const unit = () => (state.lang === "en" ? I18N.UNITS_EN[state.unitRaw] || state.unitRaw : state.unitRaw);
  const unitOne = () => (state.lang === "en" ? I18N.UNIT_ONE_EN[state.unitRaw] || state.unitRaw : state.unitRaw);
  function updateUnits() {
    $$("[data-unit]").forEach((el) => (el.textContent = unit()));
    $$("[data-unit-one]").forEach((el) => (el.textContent = unitOne()));
  }

  function captureStatic() {
    I18N.STATIC.forEach(([sel]) => $$(sel).forEach((el) => {
      if (el.dataset.i18nId === undefined) el.dataset.i18nId = el.innerHTML;
    }));
    I18N.ATTRS.forEach(([sel, attr]) => $$(sel).forEach((el) => {
      const key = "i18nAttr" + attr.replace(/[^a-z]/gi, "");
      if (el.dataset[key] === undefined) el.dataset[key] = el.getAttribute(attr) || "";
    }));
  }

  function applyStatic() {
    const en = state.lang === "en";
    I18N.STATIC.forEach(([sel, html]) => $$(sel).forEach((el) => { el.innerHTML = en ? html : el.dataset.i18nId; }));
    I18N.ATTRS.forEach(([sel, attr, text]) => $$(sel).forEach((el) => {
      const key = "i18nAttr" + attr.replace(/[^a-z]/gi, "");
      el.setAttribute(attr, en ? text : el.dataset[key]);
    }));
    document.documentElement.lang = state.lang;
    document.title = T().title;
    $$(".lang__btn").forEach((b) => b.setAttribute("aria-pressed", b.dataset.lang === state.lang ? "true" : "false"));
  }

  function setLang(lang) {
    if (lang === state.lang) return;
    state.lang = lang;
    localStorage.setItem("sa-lang", lang);
    applyStatic();
    relabelWeeks();
    updateUnits();
    $$("[data-money]").forEach((el) => setMoneyInput(el, digits(el.value)));
    renderAssumptions();
    renderChips();
    $$("#chips .chip").forEach((b) => b.setAttribute("aria-pressed", b.dataset.id === state.productId ? "true" : "false"));
    if (state.result) render(state.result);
    clearErrors();
  }

  /* ---------- format ---------- */
  const rupiah = (n) => "Rp" + Math.round(Number(n) || 0).toLocaleString(T().locale);
  const angka = (n, d = 0) =>
    Number(n).toLocaleString(T().locale, { minimumFractionDigits: d, maximumFractionDigits: d });
  const median = (m) => angka(m, m % 1 ? 1 : 0);
  const persen = (p) => Math.round(p * 100) + "%";
  const digits = (s) => String(s || "").replace(/[^\d]/g, "");
  const esc = (s) =>
    String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

  /* ---------- form ---------- */
  const field = {
    name: () => $("#f-name"),
    stock: () => $("#f-stock"),
    price: () => $("#f-price"),
    budget: () => $("#f-budget"),
    pack: () => $("#f-pack"),
  };

  function buildWeekCells() {
    const wrap = $("#weeks");
    wrap.innerHTML = "";
    for (let i = 0; i < WEEKS; i++) {
      const last = i === WEEKS - 1;
      const id = "w" + i;
      const cell = document.createElement("div");
      cell.className = "week" + (last ? " week--last" : "");
      cell.innerHTML =
        `<label for="${id}"></label>` +
        `<input id="${id}" inputmode="numeric" autocomplete="off" aria-describedby="err-weekly_sales">` +
        `<span class="week__bar" aria-hidden="true"></span>`;
      wrap.appendChild(cell);
    }
    relabelWeeks();
  }

  function relabelWeeks() {
    $$("#weeks .week").forEach((cell, i) => {
      const last = i === WEEKS - 1;
      $("label", cell).textContent = last ? T().weekLast : String(i + 1);
      $("input", cell).setAttribute("aria-label", last ? T().weekAriaLast : T().weekAria(i + 1));
    });
  }

  function setMoneyInput(el, value) {
    el.value = value === "" || value == null ? "" : Number(value).toLocaleString(T().locale);
  }

  function fillForm(inp) {
    field.name().value = inp.product_name || "";
    field.stock().value = inp.current_stock ?? "";
    setMoneyInput(field.price(), inp.unit_price ?? "");
    setMoneyInput(field.budget(), inp.budget ?? "");
    field.pack().value = inp.pack_size ?? state.defaults.pack_size;
    const sales = inp.weekly_sales || [];
    const offset = WEEKS - sales.length;
    $$("#weeks input").forEach((el, i) => {
      const v = sales[i - offset];
      el.value = v == null ? "" : v;
    });
    updateWeekBars();
    clearErrors();
  }

  function readForm() {
    const sales = [];
    $$("#weeks input").forEach((el) => {
      const raw = el.value.trim();
      if (raw === "") return;
      sales.push(/^\d+$/.test(raw) ? Number(raw) : raw);
    });
    const stockRaw = field.stock().value.trim();
    return {
      product_name: field.name().value.trim(),
      weekly_sales: sales,
      current_stock: /^-?\d+$/.test(stockRaw) ? Number(stockRaw) : stockRaw,
      unit_price: Number(digits(field.price().value)) || 0,
      budget: digits(field.budget().value) === "" ? -1 : Number(digits(field.budget().value)),
      pack_size: Number(field.pack().value) || 0,
    };
  }

  function updateWeekBars() {
    const vals = $$("#weeks input").map((el) => Number(el.value) || 0);
    const max = Math.max(1, ...vals);
    $$("#weeks .week").forEach((cell, i) => {
      cell.style.setProperty("--level", (vals[i] / max).toFixed(3));
    });
  }

  /* ---------- errors ---------- */
  function clearErrors() {
    $$("[data-error]").forEach((el) => { el.textContent = ""; el.hidden = true; });
    $$("[aria-invalid]").forEach((el) => el.removeAttribute("aria-invalid"));
    const box = $("#form-error");
    box.hidden = true; box.textContent = "";
  }

  const FIELD_INPUT = {
    product_name: "#f-name", current_stock: "#f-stock", unit_price: "#f-price",
    budget: "#f-budget", pack_size: "#f-pack", weekly_sales: "#weeks input",
  };

  function showErrors(errors) {
    clearErrors();
    let firstInput = null;
    const general = [];
    errors.forEach((e) => {
      const slot = e.field && $(`[data-error="${e.field}"]`);
      const inputEl = FIELD_INPUT[e.field] && e.field !== "weekly_sales" ? $(FIELD_INPUT[e.field]) : null;
      const base = state.lang === "en" && e.text_en ? e.text_en : e.text;
      const text = inputEl && inputEl.value.trim() === "" && T().empty[e.field] ? T().empty[e.field] : base;
      if (slot) {
        slot.textContent = text; slot.hidden = false;
        const sel = FIELD_INPUT[e.field];
        if (sel) $$(sel).forEach((el) => { el.setAttribute("aria-invalid", "true"); firstInput = firstInput || el; });
      } else {
        general.push(text);
      }
    });
    if (general.length) {
      const box = $("#form-error");
      box.textContent = general.join(" ");
      box.hidden = false;
    }
    return firstInput;
  }

  /* ---------- params ---------- */
  function readParams() {
    return {
      prior_high: Number($("#p-prior").value) / 100,
      weights: {
        shortage: Number($("#p-w-shortage").value),
        excess: Number($("#p-w-excess").value),
        cost: Number($("#p-w-cost").value),
      },
    };
  }

  function updateParamLabels() {
    const p = readParams();
    $("#p-prior-out").textContent = persen(p.prior_high);
    const total = p.weights.shortage + p.weights.excess + p.weights.cost;
    ["shortage", "excess", "cost"].forEach((k) => {
      $(`#p-w-${k}-out`).textContent = total > 0 ? persen(p.weights[k] / total) : "–";
    });
  }

  function resetParams() {
    $("#p-prior").value = Math.round(state.defaults.prior_high * 100);
    $("#p-w-shortage").value = Math.round(state.defaults.weights.shortage * 100);
    $("#p-w-excess").value = Math.round(state.defaults.weights.excess * 100);
    $("#p-w-cost").value = Math.round(state.defaults.weights.cost * 100);
    updateParamLabels();
  }

  /* ---------- request ---------- */
  async function calculate({ focusResult = false } = {}) {
    const id = ++state.requestId;
    const body = { product_input: readForm(), params: readParams() };
    setBusy(true);
    let res, data;
    try {
      res = await fetch("/api/recommend", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      data = await res.json();
    } catch (err) {
      if (id !== state.requestId) return;
      setBusy(false);
      showErrors([{ field: null, text: T().serverDown }]);
      return;
    }
    if (id !== state.requestId) return; // ada permintaan yang lebih baru
    setBusy(false);
    if (!res.ok) {
      const first = showErrors(data.errors || [{ field: null, text: T().cannotCalc }]);
      setResultStale(true);
      if (first && !state.autoUpdate) first.focus();
      return;
    }
    clearErrors();
    state.result = data;
    state.autoUpdate = true;
    render(data);
    if (focusResult) {
      const head = $("#result-title");
      requestAnimationFrame(() => {
        $("#hasil").scrollIntoView({ behavior: prefersReducedMotion() ? "auto" : "smooth", block: "start" });
        head.focus({ preventScroll: true });
      });
    }
  }

  function scheduleUpdate() {
    updateWeekBars();
    if (!state.autoUpdate) return;
    clearTimeout(state.timer);
    state.timer = setTimeout(() => calculate(), 350);
  }

  function setBusy(busy) {
    $("#btn-calc").setAttribute("aria-busy", busy ? "true" : "false");
    $("#btn-calc").disabled = busy;
    document.body.classList.toggle("is-busy", busy);
  }

  function setResultStale(stale) {
    $("#hasil").classList.toggle("is-stale", stale && !!state.result);
  }

  const prefersReducedMotion = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- alasan (hanya format angka hasil) ---------- */
  function reasons(r) {
    const ev = r.evidence, row = r.recommended_row, u = unit(), t = T();
    const out = [];
    if (ev.ratio == null) out.push(t.noHistory);
    else out.push(t.r1(angka(ev.latest), u, t.cmp[ev.class], median(ev.baseline_median)));
    out.push(t.r2(persen(r.bayes.posterior), persen(r.bayes.prior)));
    if (r.recommended_q === 0) out.push(t.r3zero(angka(row.position), u));
    else out.push(t.r3(angka(r.recommended_q), angka(row.position), u, angka(row.exp_shortage, 1), angka(row.exp_excess, 1)));
    return out;
  }

  function warningText(w) {
    if (state.lang === "en") return w.text_en || w.text;
    return w.text.replace(/ unit\.$/, ` ${unit()}.`);
  }

  /* ---------- render ---------- */
  function render(r) {
    setResultStale(false);
    const row = r.recommended_row;
    const inp = readForm();
    $("#hasil").dataset.empty = "false";
    $("#hitungan").hidden = false;
    stickLabel();
    $("#live").textContent = T().live(r.recommended_q, unit(), r.product_name, rupiah(row.cost));
    $("#r-q").textContent = angka(r.recommended_q);
    $("#r-unit").textContent = unit();
    $("#r-product").textContent = r.product_name;
    $("#r-cost").textContent = rupiah(row.cost);
    $("#r-budget").textContent = rupiah(inp.budget);
    $("#r-left").textContent = rupiah(Math.max(0, inp.budget - row.cost));
    $("#r-reasons").innerHTML = reasons(r).map((t) => `<li>${esc(t)}</li>`).join("");
    const warn = $("#r-warnings");
    warn.innerHTML = r.warnings.map((w) => `<p class="warn">${icon("alert")}<span>${esc(warningText(w))}</span></p>`).join("");
    warn.hidden = r.warnings.length === 0;

    renderDetails(r);
    renderHowItWorks(r);
  }

  let lastStuck = null;
  function stickLabel() {
    const el = $("#price-label");
    const key = `${state.result.product_name}|${state.result.recommended_q}`;
    if (key === lastStuck) return;
    lastStuck = key;
    el.classList.remove("is-stuck");
    void el.offsetWidth; // mulai ulang animasi
    el.classList.add("is-stuck");
  }

  function renderDetails(r) {
    const ev = r.evidence, b = r.bayes, d = r.demand, c = r.columns, u = unit(), t = T();
    $("#d-evidence").innerHTML = dl([
      [t.ev[0], median(ev.baseline_median)],
      [t.ev[1], angka(ev.latest)],
      [t.ev[2], ev.ratio == null ? "–" : angka(ev.ratio, 3)],
      [t.ev[3], t.evClass[ev.class]],
    ]);
    $("#d-bayes").innerHTML =
      `<p class="formula">${esc(t.formula)}</p>` +
      `<p class="formula formula--num">= ${angka(b.lik_high, 2)} × ${angka(b.prior, 2)} ÷ (${angka(b.lik_high, 2)} × ${angka(b.prior, 2)} + ${angka(b.lik_low, 2)} × ${angka(1 - b.prior, 2)}) = <strong>${angka(b.posterior, 4)}</strong></p>`;
    $("#d-demand").innerHTML = dl([
      [t.dem[0], `${angka(d.d_low)} ${u}`],
      [t.dem[1], `${angka(d.d_high)} ${u}`],
      [t.dem[2], persen(d.p_low)],
      [t.dem[3], persen(d.p_high)],
    ]);

    const rows = r.table.map((x) => {
      const ok = x[c.feasible];
      const best = x[c.q] === r.recommended_q;
      return `<tr class="${ok ? "" : "is-off"} ${best ? "is-best" : ""}">` +
        `<td class="num">${angka(x[c.q])}</td><td class="num">${angka(x[c.position])}</td>` +
        `<td class="num">${rupiah(x[c.cost])}</td><td class="num">${angka(x[c.shortage], 1)}</td>` +
        `<td class="num">${angka(x[c.excess], 1)}</td>` +
        `<td class="mark-cell"><span class="mark ${ok ? "mark--ok" : "mark--no"}" aria-hidden="true"></span><span class="sr">${ok ? t.ok : t.off}</span>${ok ? "" : `<span class="tag-off">${t.offTag}</span>`}</td>` +
        `<td class="num">${x[c.score] == null ? "–" : angka(x[c.score], 4)}</td>` +
        `<td class="num">${x[c.rank] == null ? "–" : angka(x[c.rank])}</td></tr>`;
    }).join("");
    $("#d-table tbody").innerHTML = rows;
    $("#d-saw").innerHTML = sawChart(r);
  }

  function dl(pairs) {
    return pairs.map(([k, v]) => `<div><dt>${esc(k)}</dt><dd>${esc(v)}</dd></div>`).join("");
  }

  function sawChart(r) {
    const c = r.columns, t = T();
    const rows = r.table;
    const box = $("#d-saw");
    const W = Math.round(Math.min(720, Math.max(300, (box && box.clientWidth ? box.clientWidth - 16 : 640)))), H = 220, padL = 40, padB = 36, padT = 20, padR = 6;
    const n = rows.length;
    const slot = (W - padL - padR) / n;
    const bw = Math.min(40, slot * 0.62);
    const y = (v) => padT + (1 - v) * (H - padT - padB);
    let g = "";
    [0, 0.25, 0.5, 0.75, 1].forEach((v) => {
      g += `<line x1="${padL}" x2="${W - padR}" y1="${y(v)}" y2="${y(v)}" class="grid"/>` +
        `<text x="${padL - 8}" y="${y(v) + 4}" class="axis" text-anchor="end">${angka(v, 2)}</text>`;
    });
    rows.forEach((x, i) => {
      const left = padL + i * slot + (slot - bw) / 2;
      const q = x[c.q];
      const best = q === r.recommended_q;
      if (x[c.score] == null) {
        g += `<rect x="${left}" y="${y(0) - 3}" width="${bw}" height="3" class="bar bar--off"/>`;
      } else {
        g += `<rect x="${left}" y="${y(x[c.score])}" width="${bw}" height="${y(0) - y(x[c.score])}" class="bar ${best ? "bar--best" : ""}"><title>q ${q}: ${t.score} ${angka(x[c.score], 4)}</title></rect>`;
        if (best) g += `<text x="${left + bw / 2}" y="${y(x[c.score]) - 6}" class="axis axis--best" text-anchor="middle">${angka(x[c.score], 3)}</text>`;
      }
      g += `<text x="${left + bw / 2}" y="${H - padB + 18}" class="axis" text-anchor="middle">${q}</text>`;
    });
    g += `<text x="${padL + (W - padL - padR) / 2}" y="${H - 2}" class="axis" text-anchor="middle">${esc(t.axis)}</text>`;
    return `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(t.chartAria(r.recommended_q))}">${g}</svg>`;
  }

  /* ---------- cara kerja ---------- */
  function renderHowItWorks(r) {
    const ev = r.evidence, b = r.bayes, d = r.demand, row = r.recommended_row, u = unit(), t = T();
    const w = r.params_used.weights;
    const n = (r.table || []).length;
    const set = (id, html) => { const el = $(id); if (el) el.innerHTML = html; };
    set("#how-1-live", ev.ratio == null ? t.h1none
      : t.h1(esc(r.product_name), median(ev.baseline_median), u, angka(ev.latest), angka(ev.ratio, 2), t.h1cls[ev.class]));
    set("#how-2-live", t.h2(persen(b.prior), persen(b.posterior)));
    set("#how-3-live", t.h3(angka(d.d_low), angka(d.d_high), u, n));
    set("#how-4-live", t.h4(persen(w.shortage), persen(w.excess), persen(w.cost), angka(r.recommended_q), u, angka(row.score, 4)));
  }

  function renderAssumptions() {
    const list = state.assumptions[state.lang] && state.assumptions[state.lang].length ? state.assumptions[state.lang] : state.assumptions.id;
    $("#assumptions").innerHTML = list.map((a) => `<li>${esc(a)}</li>`).join("");
  }

  function setupTabs() {
    const tabs = $$('[role="tab"]');
    const select = (tab) => {
      tabs.forEach((t) => {
        const on = t === tab;
        t.setAttribute("aria-selected", on ? "true" : "false");
        t.tabIndex = on ? 0 : -1;
        $("#" + t.getAttribute("aria-controls")).hidden = !on;
      });
    };
    tabs.forEach((t, i) => {
      t.addEventListener("click", () => select(t));
      t.addEventListener("keydown", (e) => {
        const k = e.key;
        let j = null;
        if (k === "ArrowRight") j = (i + 1) % tabs.length;
        if (k === "ArrowLeft") j = (i - 1 + tabs.length) % tabs.length;
        if (k === "Home") j = 0;
        if (k === "End") j = tabs.length - 1;
        if (j != null) { e.preventDefault(); tabs[j].focus(); select(tabs[j]); }
      });
    });
  }

  /* ---------- actions ---------- */
  function shoppingText() {
    const r = state.result;
    if (!r) return "";
    const inp = readForm();
    const row = r.recommended_row;
    return [
      T().listTitle,
      `${r.product_name}: ${r.recommended_q} ${unit()}`,
      T().listCost(rupiah(row.cost), rupiah(inp.budget)),
      ...reasons(r).map((t) => "- " + t),
    ].join("\n");
  }

  async function copyList() {
    const btn = $("#btn-copy");
    const text = shoppingText();
    try {
      await navigator.clipboard.writeText(text);
    } catch {
      const ta = document.createElement("textarea");
      ta.value = text; document.body.appendChild(ta); ta.select();
      document.execCommand("copy"); ta.remove();
    }
    const label = $(".btn__label", btn);
    const old = label.textContent;
    label.textContent = T().copied;
    $("#live").textContent = T().copiedToast;
    toast(T().copiedToast);
    setTimeout(() => { label.textContent = old; }, 1800);
  }

  let toastTimer;
  function toast(text) {
    const el = $("#toast");
    $("#toast-text").textContent = text;
    el.classList.add("is-on");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove("is-on"), 1800);
  }

  function downloadCsv() {
    const r = state.result;
    if (!r) return;
    const c = r.columns;
    const keys = [c.q, c.position, c.cost, c.shortage, c.excess, c.feasible, "r_shortage", "r_excess", "r_cost", c.score, c.rank];
    const lines = [keys.join(",")].concat(r.table.map((x) => keys.map((k) => (x[k] == null ? "" : x[k])).join(",")));
    const blob = new Blob([lines.join("\n")], { type: "text/csv" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `stockadvisor_${(r.product_name || T().csvName).replace(/\s+/g, "_").toLowerCase()}.csv`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  }

  /* ---------- icons (SVG, satu ketebalan garis) ---------- */
  function icon(name) {
    const p = {
      alert: '<path d="M12 4 2.8 19.5h18.4L12 4Z"/><path d="M12 10v4.5"/><circle cx="12" cy="17" r=".6" fill="currentColor"/>',
    }[name] || "";
    return `<svg class="icon" viewBox="0 0 24 24" aria-hidden="true">${p}</svg>`;
  }

  /* ---------- products ---------- */
  function renderChips() {
    const wrap = $("#chips");
    const items = state.products.map((p) =>
      `<button type="button" class="chip" data-id="${p.id}" aria-pressed="false">${esc(p.input.product_name)}</button>`);
    items.push(`<button type="button" class="chip chip--new" data-id="new" aria-pressed="false">${esc(T().newProduct)}</button>`);
    wrap.innerHTML = items.join("");
    $$(".chip", wrap).forEach((b) => b.addEventListener("click", () => selectProduct(b.dataset.id, true)));
  }

  function selectProduct(id, recalc) {
    state.productId = id;
    $$("#chips .chip").forEach((b) => b.setAttribute("aria-pressed", b.dataset.id === id ? "true" : "false"));
    if (id === "new") {
      state.unitRaw = "unit";
      updateUnits();
      fillForm({ product_name: "", weekly_sales: [], current_stock: "", unit_price: "", budget: "", pack_size: state.defaults.pack_size });
      state.autoUpdate = false;
      state.result = null;
      $("#hasil").dataset.empty = "true";
      $("#hitungan").hidden = true;
      field.name().focus();
      return;
    }
    const p = state.products.find((x) => x.id === id);
    state.unitRaw = p.unit;
    updateUnits();
    fillForm(p.input);
    if (recalc) calculate();
  }

  /* ---------- wiring ---------- */
  function wire() {
    $("#form").addEventListener("submit", (e) => { e.preventDefault(); calculate({ focusResult: true }); });
    $("#form").addEventListener("input", (e) => {
      if (e.target.matches("[data-money]")) {
        const pos = e.target.value.length - e.target.selectionStart;
        const d = digits(e.target.value);
        e.target.value = d === "" ? "" : Number(d).toLocaleString(T().locale);
        const p = Math.max(0, e.target.value.length - pos);
        e.target.setSelectionRange(p, p);
      }
      scheduleUpdate();
    });
    $$("[data-step]").forEach((b) => b.addEventListener("click", () => {
      const el = $(b.dataset.target);
      const v = (Number(el.value) || 0) + Number(b.dataset.step);
      el.value = Math.max(Number(el.min || 0), v);
      scheduleUpdate();
    }));
    $$("#params input[type=range]").forEach((el) => el.addEventListener("input", () => { updateParamLabels(); scheduleUpdate(); }));
    $("#btn-reset-params").addEventListener("click", () => { resetParams(); scheduleUpdate(); });
    $("#btn-copy").addEventListener("click", copyList);
    $("#btn-print").addEventListener("click", () => window.print());
    $("#btn-csv").addEventListener("click", downloadCsv);
    $("#btn-math").addEventListener("click", () => {
      const d = $("#math");
      d.open = true;
      requestAnimationFrame(() => d.scrollIntoView({ behavior: prefersReducedMotion() ? "auto" : "smooth", block: "start" }));
    });
    $$("[data-demo]").forEach((b) => b.addEventListener("click", () => {
      selectProduct(state.products[0].id, false);
      calculate({ focusResult: true });
    }));
    $$(".lang__btn").forEach((b) => b.addEventListener("click", () => setLang(b.dataset.lang)));
    setupTabs();
    // Efek tepi gulir: bayangan header hanya muncul saat konten lewat di bawahnya
    const rail = $(".rail");
    const onScroll = () => rail.classList.toggle("is-scrolled", window.scrollY > 4);
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
    const redrawChart = () => { if (state.result && $(".fold--math").open) $("#d-saw").innerHTML = sawChart(state.result); };
    $(".fold--math").addEventListener("toggle", redrawChart);
    let rz; window.addEventListener("resize", () => { clearTimeout(rz); rz = setTimeout(redrawChart, 150); });
  }

  async function init() {
    captureStatic();
    if (state.lang !== "id") applyStatic();
    buildWeekCells();
    wire();
    try {
      const res = await fetch("/api/products");
      const data = await res.json();
      state.products = data.products;
      state.defaults = data.defaults;
      state.assumptions = { id: data.assumptions, en: data.assumptions_en || [] };
      renderAssumptions();
      resetParams();
      renderChips();
      selectProduct(state.products[0].id, false);
    } catch {
      showErrors([{ field: null, text: T().serverOff }]);
    }
  }

  document.addEventListener("DOMContentLoaded", init);
})();
