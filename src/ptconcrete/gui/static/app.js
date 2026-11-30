/* ptconcrete GUI - vanilla JavaScript, no external dependencies.
 *
 * The page keeps the model in a UI-friendly form (`ui`): support CGS heights live in the
 * supports table (one value per support) so adjacent spans can never disagree. uiToModel()
 * converts it to the same dictionary the TOML file uses; all calculations are done by the
 * Python engine through the local API (see gui/server.py).
 */
(function () {
"use strict";

const FT = 0.3048;
const $ = (s) => document.querySelector(s);
let ui = null;
let lastReport = null;
let previewTimer = null;

// ------------------------------------------------------------------ field definitions
// Every field carries its help text: this is the in-program documentation of the input.
const GROUPS = [
 {title: "Project", note: "General settings of the model and the design code used for the checks.", fields: [
  {p: "project.title", label: "Title", type: "text", help: "Shown at the top of the report."},
  {p: "project.code", label: "Design code", type: "select", options: [["ACI318-19", "ACI 318-19"], ["EC2-2004", "EN 1992-1-1:2004"]],
   help: "Selects stressing limits, concrete stress limits and ULS load factors. The friction convention is set separately under Friction."},
  {p: "project.member", label: "Member type", type: "select", options: [["two-way slab", "Two-way slab (design strip)"], ["beam", "Beam"]],
   help: "Two-way slab enables slab-specific limits (ACI 0.5·sqrt(f'c) tension, minimum average precompression)."},
 ]},
 {title: "Section", note: "Constant gross section along the member. For a slab design strip, b is the strip width.", fields: [
  {p: "section.type", label: "Section type", type: "select", options: [["rectangle", "Rectangle"], ["T", "T-section (flange on top)"]],
   help: "Rectangle for slabs and rectangular beams; T-section for band beams and slab-beam systems."},
  {p: "section.b", label: "Width b", unit: "mm", show: u => u.section.type === "rectangle", help: "Section width. For a slab strip: the design strip width."},
  {p: "section.h", label: "Depth h", unit: "mm", help: "Total depth of the section."},
  {p: "section.bf", label: "Flange width bf", unit: "mm", show: u => u.section.type === "T", help: "Effective flange width."},
  {p: "section.hf", label: "Flange thickness hf", unit: "mm", show: u => u.section.type === "T", help: "Flange (slab) thickness."},
  {p: "section.bw", label: "Web width bw", unit: "mm", show: u => u.section.type === "T", help: "Web width below the flange."},
 ]},
 {title: "Concrete", fields: [
  {p: "concrete.fc", label: "Strength fc", unit: "MPa", help: "28-day strength: EC2 characteristic cylinder strength fck, ACI f'c."},
  {p: "concrete.fci", label: "Strength at stressing fci", unit: "MPa", help: "Strength when the tendons are stressed (transfer checks, Eci)."},
  {p: "concrete.density", label: "Unit weight", unit: "kN/m³", help: "Used for self weight (A × unit weight)."},
 ]},
 {title: "Strand", note: "All strands are treated as one resultant tendon following the CGS profile.", fields: [
  {p: "strand.type", label: "Strand type", type: "select", options: [["Y1860S7-15.7", "Y1860S7 15.7 mm (150 mm²)"],
   ["Y1860S7-15.2", "Y1860S7 15.2 mm (140 mm²)"], ["Y1860S7-12.9", "Y1860S7 12.9 mm (100 mm²)"],
   ["A416-270-0.5", "ASTM A416 Gr.270 0.5 in (98.7 mm²)"], ["A416-270-0.6", "ASTM A416 Gr.270 0.6 in (140 mm²)"]],
   help: "Preset strand data (area, fpk, fp0.1k, Ep). Confirm against the supplier certificate / ETA."},
  {p: "strand.count", label: "Number of strands", unit: "-", step: 1, help: "Strands in the analysed member or slab strip."},
 ]},
 {title: "Stressing", fields: [
  {p: "stressing.end", label: "Stressing end", type: "select", options: [["left", "Left"], ["right", "Right"], ["both", "Both ends"]],
   help: "Live end(s). With both ends, the envelope of the two friction / anchor-set diagrams is used."},
  {p: "stressing.sigma_jack", label: "Jacking stress", unit: "×fpk / MPa", help: "Values ≤ 1.0 are a ratio of fpk (e.g. 0.80); larger values are a stress in MPa."},
  {p: "stressing.anchor_set", label: "Anchor set (wedge draw-in)", unit: "mm", help: "Typically 6 mm; take from the PT system data."},
  {p: "stressing.groups", label: "Stressing groups", unit: "-", step: 1, help: "Number of tendons/groups stressed one after another; elastic shortening factor (N−1)/2N. 1 = simultaneous."},
 ]},
 {title: "Friction", note: "Enter μ and the wobble value in the convention of their source - the program never converts silently.", fields: [
  {p: "friction.convention", label: "Convention", type: "select", options: [["EC2", "EC2: P·e^(−μ(θ + k·x))"], ["ACI", "ACI/AASHTO: P·e^(−(μα + K·x))"]],
   help: "EC2 multiplies the wobble k by μ; ACI/AASHTO K is not multiplied by μ (K = μ·k)."},
  {p: "friction.mu", label: "Curvature friction μ", unit: "1/rad", help: "E.g. 0.19 strand in steel duct (EC2 Table 5.1), 0.05-0.07 greased monostrand. Use the ETA value."},
  {p: "friction.wobble", label: u => u.friction.convention === "EC2" ? "Wobble k" : "Wobble K", unit: "1/m",
   help: "EC2: unintentional angular displacement k (0.005-0.01 rad/m). ACI: wobble K per metre (K per ft ÷ 0.3048)."},
 ]},
 {title: "Long-term losses", fields: [
  {p: "long_term.method", label: "Method", type: "select", options: [["lump_sum", "Lump sum"], ["ec2", "EC2 Eq. 5.46"], ["none", "None"]],
   help: "Lump sum: one value along the tendon. EC2 Eq. 5.46: creep + shrinkage + relaxation with averaged stresses."},
  {p: "long_term.loss", label: "Lump-sum loss", unit: "MPa", show: u => u.long_term.method === "lump_sum", help: "E.g. about 100 MPa for unbonded slab tendons (guidance, verify)."},
  {p: "long_term.phi", label: "Creep coefficient φ", unit: "-", show: u => u.long_term.method === "ec2", help: "φ(t,t0), e.g. from EN 1992-1-1 Annex B."},
  {p: "long_term.eps_cs", label: "Shrinkage strain εcs", unit: "-", show: u => u.long_term.method === "ec2", help: "Total shrinkage strain magnitude, e.g. 0.0004."},
  {p: "long_term.rho1000", label: "Relaxation ρ1000", unit: "%", show: u => u.long_term.method === "ec2", help: "1000-hour relaxation, 2.5 % for low-relaxation strand (Class 2)."},
  {p: "long_term.relax_class", label: "Relaxation class", type: "select", options: [[1, "Class 1"], [2, "Class 2 (low relaxation)"], [3, "Class 3 (bars)"]],
   show: u => u.long_term.method === "ec2", help: "EC2 3.3.2."},
 ]},
 {title: "Loads", note: "Self weight is added automatically.", fields: [
  {p: "loads.load_unit", label: "Load unit", type: "select", options: [["kN/m2", "kN/m² (× section width)"], ["kN/m", "kN/m (line load)"]],
   help: "Area loads are multiplied by the section width (rectangle b or T-section bf)."},
  {p: "loads.superimposed_dead", label: "Superimposed dead", unit: u => u.loads.load_unit, help: "Finishes, partitions, services."},
  {p: "loads.live", label: "Live load", unit: u => u.loads.load_unit, help: "Imposed load."},
  {p: "loads.psi2", label: "Sustained live fraction ψ2", unit: "-", help: "Quasi-permanent part of live load used in the sustained stress check (e.g. 0.3)."},
  {p: "loads.live_pattern", label: "Live load patterning", type: "checkbox", help: "Envelope of live load on every combination of spans."},
 ]},
];

const HELP_SUPPORTS = "One row per support, left to right. CGS = height of the strand centroid above the soffit at the support. " +
 "Width = support dimension in the span direction (column / wall): over supports with reverse curvature the tendon runs flat " +
 "between the faces. Rot. stiffness = rotational restraint from columns (kN·m/rad, 0 = pin).";
const HELP_SPANS = "Span length centre to centre of supports. CGS low = lowest tendon point (mm above soffit) at 'low at' × L from the left support. " +
 "Inflection distances (× L, measured from the support face) - 0 gives a simple parabola, typical at an exterior anchorage.";

// ------------------------------------------------------------------ model <-> ui
function modelToUi(d) {
  const u = JSON.parse(JSON.stringify(d));
  u.project = Object.assign({title: "Untitled", code: "ACI318-19", member: "two-way slab"}, u.project || {});
  u.section = Object.assign({type: "rectangle", b: 1000, h: 250, bf: 2000, hf: 200, bw: 400}, u.section || {});
  if (u.section.type && u.section.type.toLowerCase().startsWith("t")) u.section.type = "T";
  u.concrete = Object.assign({fc: 35, fci: 25, density: 25}, u.concrete || {});
  u.stressing = Object.assign({end: "left", sigma_jack: 0.8, anchor_set: 6, groups: 1}, u.stressing || {});
  const fr = u.friction || {};
  if (fr.K_per_ft !== undefined) u.friction = {convention: "ACI", mu: fr.mu, wobble: +(fr.K_per_ft / FT).toFixed(6)};
  else u.friction = Object.assign({convention: "EC2", mu: 0.19, wobble: 0.0075}, fr);
  u.long_term = Object.assign({method: "lump_sum", loss: 100, phi: 2.0, eps_cs: 0.0004, rho1000: 2.5, relax_class: 2}, u.long_term || {});
  u.loads = Object.assign({superimposed_dead: 0, live: 0, load_unit: "kN/m2", psi2: 0.3, live_pattern: true}, u.loads || {});
  const sp = d.spans || [];
  const sup = d.supports || {};
  u.sup = [];
  for (let i = 0; i <= sp.length; i++) {
    u.sup.push({cgs: i === 0 ? sp[0].cgs_left : sp[i - 1].cgs_right,
                width: sup.width ? sup.width[i] : 0, rot: sup.rot_stiffness ? sup.rot_stiffness[i] : 0});
  }
  u.spans = sp.map(s => ({length: s.length, cgs_low: s.cgs_low, low_at: s.low_at ?? 0.5,
                          infl_left: s.infl_left ?? 0.1, infl_right: s.infl_right ?? 0.1}));
  delete u.supports;
  return u;
}

function uiToModel(u) {
  const sec = u.section.type === "T"
    ? {type: "T", bf: u.section.bf, hf: u.section.hf, bw: u.section.bw, h: u.section.h}
    : {type: "rectangle", b: u.section.b, h: u.section.h};
  const lt = u.long_term.method === "ec2"
    ? {method: "ec2", phi: u.long_term.phi, eps_cs: u.long_term.eps_cs, rho1000: u.long_term.rho1000, relax_class: +u.long_term.relax_class}
    : (u.long_term.method === "none" ? {method: "none"} : {method: "lump_sum", loss: u.long_term.loss});
  const m = {project: {...u.project}, section: sec, concrete: {...u.concrete}, strand: {...u.strand},
             stressing: {...u.stressing}, friction: {...u.friction}, long_term: lt, loads: {...u.loads}};
  const sup = {};
  if (u.sup.some(s => +s.width > 0)) sup.width = u.sup.map(s => +s.width || 0);
  if (u.sup.some(s => +s.rot > 0)) sup.rot_stiffness = u.sup.map(s => +s.rot || 0);
  if (Object.keys(sup).length) m.supports = sup;
  m.spans = u.spans.map((s, i) => ({length: s.length, cgs_left: u.sup[i].cgs, cgs_low: s.cgs_low,
    cgs_right: u.sup[i + 1].cgs, low_at: s.low_at, infl_left: s.infl_left, infl_right: s.infl_right}));
  return m;
}

const TEMPLATE = {
  project: {title: "New model", code: "ACI318-19", member: "two-way slab"},
  section: {type: "rectangle", b: 1000, h: 250}, concrete: {fc: 35, fci: 25, density: 25},
  strand: {type: "A416-270-0.5", count: 3}, stressing: {end: "left", sigma_jack: 0.8, anchor_set: 6, groups: 1},
  friction: {convention: "ACI", mu: 0.07, wobble: 0.0033}, long_term: {method: "lump_sum", loss: 100},
  loads: {superimposed_dead: 1.5, live: 3.0, load_unit: "kN/m2", psi2: 0.3, live_pattern: true},
  spans: [{length: 8, cgs_left: 125, cgs_low: 35, cgs_right: 125, low_at: 0.5, infl_left: 0, infl_right: 0}],
};

// ------------------------------------------------------------------ helpers
const get = (o, p) => p.split(".").reduce((a, k) => (a == null ? a : a[k]), o);
function set(o, p, v) { const ks = p.split("."); let a = o; ks.slice(0, -1).forEach(k => { a = a[k] = a[k] || {}; }); a[ks.at(-1)] = v; }
const val = (x, u) => (typeof x === "function" ? x(u) : x);
const esc = (s) => String(s).replace(/[&<>"]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c]));

async function api(path, body) {
  const r = await fetch(path, body ? {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body)} : {});
  const j = await r.json();
  if (!r.ok || j.error) throw new Error(j.error || r.statusText);
  return j;
}

function save() { try { localStorage.setItem("ptconcrete-ui", JSON.stringify(ui)); } catch (e) { /* storage unavailable */ } }

function message(text, kind) {
  const m = $("#msg");
  if (!text) { m.hidden = true; return; }
  m.hidden = false; m.className = "msg " + (kind || "err"); m.innerHTML = text;
}

// ------------------------------------------------------------------ rendering of the input panel
function render() {
  const root = $("#inputs");
  const open = {};
  root.querySelectorAll("details.grp").forEach(d => { open[d.dataset.k] = d.open; });
  root.innerHTML = "";
  for (const g of GROUPS) root.appendChild(groupEl(g, open[g.title]));
  root.appendChild(supportsEl(open["Supports"]));
  root.appendChild(spansEl(open["Spans"]));
}

function details(key, title, isOpen, note) {
  const d = document.createElement("details");
  d.className = "grp"; d.dataset.k = key; d.open = isOpen !== false;
  d.innerHTML = `<summary>${esc(title)}</summary><div class="grpbody">${note ? `<p class="grpnote">${note}</p>` : ""}</div>`;
  return d;
}

function groupEl(g, isOpen) {
  const d = details(g.title, g.title, isOpen, g.note);
  const body = d.querySelector(".grpbody");
  for (const f of g.fields) {
    if (f.show && !f.show(ui)) continue;
    const row = document.createElement("label");
    row.className = "field";
    const v = get(ui, f.p);
    let input;
    if (f.type === "select") {
      input = `<select data-p="${f.p}">` + f.options.map(([k, t]) =>
        `<option value="${esc(k)}"${String(k) === String(v) ? " selected" : ""}>${esc(t)}</option>`).join("") + "</select>";
    } else if (f.type === "checkbox") {
      input = `<input type="checkbox" data-p="${f.p}"${v ? " checked" : ""}/>`;
    } else if (f.type === "text") {
      input = `<input type="text" data-p="${f.p}" value="${esc(v ?? "")}"/>`;
    } else {
      input = `<input type="number" step="${f.step || "any"}" data-p="${f.p}" value="${v ?? ""}"/>`;
    }
    row.innerHTML = `<span class="lbl">${esc(val(f.label, ui))}<span class="q" title="${esc(f.help || "")}">?</span></span>` +
      input + `<span class="unit">${esc(val(f.unit, ui) || "")}</span>`;
    if (f.type === "text") row.style.gridTemplateColumns = "1fr 196px";
    body.appendChild(row);
  }
  body.addEventListener("change", onFieldChange);
  body.addEventListener("input", onFieldInput);
  return d;
}

function onFieldInput(ev) {
  const el = ev.target;
  if (!el.dataset.p || el.tagName === "SELECT" || el.type === "checkbox") return;
  set(ui, el.dataset.p, el.type === "number" ? (el.value === "" ? null : +el.value) : el.value);
  changed(false);
}

function onFieldChange(ev) {
  const el = ev.target;
  if (!el.dataset.p) return;
  let v = el.type === "checkbox" ? el.checked : el.value;
  if (el.type === "number") v = el.value === "" ? null : +el.value;
  if (el.dataset.p === "long_term.relax_class") v = +v;
  set(ui, el.dataset.p, v);
  changed(el.tagName === "SELECT");   // selects can change which fields are shown
}

function supportsEl(isOpen) {
  const d = details("Supports", "Supports - CGS, width, restraint", isOpen,
    `Tendon height at each support and the support geometry. <span class="q" title="${esc(HELP_SUPPORTS)}">?</span>`);
  const rows = ui.sup.map((s, i) => `<tr><td class="rowh">S${i + 1}</td>
    <td><input type="number" step="any" data-sup="${i}" data-k="cgs" value="${s.cgs}"/></td>
    <td><input type="number" step="any" data-sup="${i}" data-k="width" value="${s.width}"/></td>
    <td><input type="number" step="any" data-sup="${i}" data-k="rot" value="${s.rot}"/></td></tr>`).join("");
  d.querySelector(".grpbody").insertAdjacentHTML("beforeend", `<table class="edit"><thead><tr><th></th>
    <th>CGS [mm]</th><th>Width [mm]</th><th>Rot. stiffness [kN·m/rad]</th></tr></thead><tbody>${rows}</tbody></table>`);
  d.addEventListener("input", ev => {
    const el = ev.target;
    if (el.dataset.sup === undefined) return;
    ui.sup[+el.dataset.sup][el.dataset.k] = el.value === "" ? 0 : +el.value;
    changed(false);
  });
  return d;
}

function spansEl(isOpen) {
  const d = details("Spans", "Spans - tendon profile", isOpen,
    `Profile between supports (reversed parabolas). <span class="q" title="${esc(HELP_SPANS)}">?</span>`);
  const rows = ui.spans.map((s, i) => `<tr><td class="rowh">${i + 1}</td>` +
    ["length", "cgs_low", "low_at", "infl_left", "infl_right"].map(k =>
      `<td><input type="number" step="any" data-span="${i}" data-k="${k}" value="${s[k]}"/></td>`).join("") +
    `<td>${ui.spans.length > 1 ? `<button type="button" class="rm" data-rm="${i}" title="Remove span ${i + 1}">×</button>` : ""}</td></tr>`).join("");
  d.querySelector(".grpbody").insertAdjacentHTML("beforeend", `<table class="edit"><thead><tr><th>Span</th>
    <th>L [m]</th><th>CGS low [mm]</th><th>Low at [×L]</th><th>Infl. left [×L]</th><th>Infl. right [×L]</th><th></th>
    </tr></thead><tbody>${rows}</tbody></table>
    <div class="tblbtns"><button type="button" id="add-span">+ Add span</button></div>`);
  d.addEventListener("input", ev => {
    const el = ev.target;
    if (el.dataset.span === undefined) return;
    ui.spans[+el.dataset.span][el.dataset.k] = el.value === "" ? null : +el.value;
    changed(false);
  });
  d.addEventListener("click", ev => {
    const el = ev.target;
    if (el.id === "add-span") {
      ui.spans.push({...ui.spans.at(-1)});
      ui.sup.push({...ui.sup.at(-1)});
      changed(true);
    } else if (el.dataset.rm !== undefined) {
      const i = +el.dataset.rm;
      ui.spans.splice(i, 1);
      ui.sup.splice(i + 1, 1);
      changed(true);
    }
  });
  return d;
}

function changed(rerender) {
  if (rerender) render();
  save();
  clearTimeout(previewTimer);
  previewTimer = setTimeout(preview, 250);
}

// ------------------------------------------------------------------ preview and hover
async function preview() {
  const box = $("#preview");
  try {
    const r = await api("/api/preview", {model: uiToModel(ui)});
    box.classList.remove("stale");
    box.innerHTML = r.svg;
    attachHover(box.querySelector("figure.chart"));
    const i = r.info;
    $("#pinfo").textContent = `Length ${i.length.toFixed(2)} m · total angular deviation ${i.total_angle.toFixed(3)} rad · ` +
      `centroid ${i.yb_mm.toFixed(0)} mm above soffit · ${i.segments} profile segments` + (i.faces ? ` · ${i.faces} support faces` : "");
    message(i.warnings.length ? i.warnings.map(esc).join("<br>") : "", "warn");
  } catch (e) {
    box.classList.add("stale");
    message("<b>Profile cannot be built:</b> " + esc(e.message), "err");
  }
}

function interp(xs, ys, x) {
  let lo = 0, hi = xs.length - 1;
  if (x <= xs[0]) return ys[0];
  if (x >= xs[hi]) return ys[hi];
  while (hi - lo > 1) { const m = (lo + hi) >> 1; if (xs[m] <= x) lo = m; else hi = m; }
  const d = xs[hi] - xs[lo];
  return d ? ys[lo] + (ys[hi] - ys[lo]) * (x - xs[lo]) / d : ys[hi];
}

function attachHover(fig) {
  if (!fig) return;
  const meta = JSON.parse(fig.querySelector(".chart-data").textContent);
  const svg = fig.querySelector("svg.chart-svg"), hit = svg.querySelector(".hit"),
        xh = svg.querySelector(".xhair"), tip = fig.querySelector(".tip");
  hit.addEventListener("pointermove", ev => {
    const r = svg.getBoundingClientRect();
    const sx = (ev.clientX - r.left) * meta.W / r.width;
    const x = meta.x0 + (sx - meta.pl) / (meta.pr - meta.pl) * (meta.x1 - meta.x0);
    xh.setAttribute("x1", sx); xh.setAttribute("x2", sx); xh.setAttribute("visibility", "visible");
    let h = `<b>x = ${x.toFixed(2)} m</b>`;
    meta.series.forEach(s => { h += `<br><span class="sw" style="background:var(--s${s.slot})"></span>${esc(s.name)}: <b>${interp(s.x, s.y, x).toFixed(0)}</b> ${meta.unit}`; });
    tip.innerHTML = h; tip.hidden = false;
    const fr = fig.getBoundingClientRect();
    let left = ev.clientX - fr.left + 14;
    if (left + tip.offsetWidth > fr.width) left = ev.clientX - fr.left - tip.offsetWidth - 14;
    tip.style.left = Math.max(0, left) + "px"; tip.style.top = (ev.clientY - fr.top + 12) + "px";
  });
  hit.addEventListener("pointerleave", () => { tip.hidden = true; xh.setAttribute("visibility", "hidden"); });
}

// ------------------------------------------------------------------ actions
async function run() {
  const btn = $("#btn-run");
  btn.disabled = true; btn.textContent = "Running…";
  try {
    const r = await api("/api/run", {model: uiToModel(ui)});
    lastReport = r;
    const s = r.summary;
    const badge = s.fail ? `<span class="badge crit">✕ ${s.fail} failing</span>` : `<span class="badge good">✓ all code checks pass</span>`;
    const warn = s.warn ? ` <span class="badge warn">⚠ ${s.warn} advisory</span>` : "";
    $("#summary").innerHTML = `<div class="cards">
      <div class="card"><div class="cl">Checks</div><div class="cv">${s.pass}/${s.n}</div>${badge}${warn}</div>
      <div class="card"><div class="cl">Precompression P/A</div><div class="cv">${s.precompression.toFixed(2)} MPa</div></div>
      <div class="card"><div class="cl">Long-term loss</div><div class="cv">${s.loss_lt.toFixed(0)} MPa</div></div>
      <div class="card"><div class="cl">Balanced load (% of dead)</div><div class="cv">${s.balance.map(b => b.pct_dead.toFixed(0) + "%").join(" / ")}</div></div>
      </div>` + (s.failing.length ? `<div class="small">${s.failing.map(esc).join("<br>")}</div>` : "");
    const fr = $("#report");
    fr.hidden = false; fr.srcdoc = r.html;
    $("#btn-open").disabled = false; $("#btn-dl").disabled = false;
  } catch (e) {
    $("#summary").innerHTML = `<div class="msg err"><b>Analysis failed:</b> ${esc(e.message)}</div>`;
  } finally {
    btn.disabled = false; btn.textContent = "Run analysis";
  }
}

// In the desktop application (pywebview) files are saved through a native "Save as" dialog
// and reports are opened in the system browser; in a normal browser blob URLs are used.
const desktopApi = () => (window.pywebview && window.pywebview.api) || null;

async function download(text, name, type) {
  const d = desktopApi();
  if (d) {
    const path = await d.save_file(name, text);
    if (path) message("Saved to " + esc(path), "warn");
    return;
  }
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([text], {type}));
  a.download = name; a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 2000);
}
const slug = () => (ui.project.title || "model").toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_|_$/g, "") || "model";

function load(model) { ui = modelToUi(model); render(); changed(false); }

async function init() {
  const ex = await api("/api/examples");
  $("#ver").textContent = ex.version ? "v" + ex.version : "";
  for (const n of ex.examples) $("#example").insertAdjacentHTML("beforeend", `<option value="${esc(n)}">${esc(n)}</option>`);
  let stored = null;
  try { stored = JSON.parse(localStorage.getItem("ptconcrete-ui")); } catch (e) { stored = null; }
  if (stored && stored.sup && stored.spans) { ui = stored; render(); changed(false); }
  else load((await api("/api/example?name=" + encodeURIComponent(ex.examples[0]))).model);

  $("#example").addEventListener("change", async ev => {
    if (!ev.target.value) return;
    load((await api("/api/example?name=" + encodeURIComponent(ev.target.value))).model);
    ev.target.value = "";
  });
  $("#btn-new").addEventListener("click", () => load(JSON.parse(JSON.stringify(TEMPLATE))));
  $("#file").addEventListener("change", async ev => {
    const f = ev.target.files[0];
    if (!f) return;
    try { load((await api("/api/parse_toml", {text: await f.text()})).model); }
    catch (e) { message("<b>Cannot open file:</b> " + esc(e.message), "err"); }
    ev.target.value = "";
  });
  $("#btn-save").addEventListener("click", async () => {
    try { download((await api("/api/to_toml", {model: uiToModel(ui)})).text, slug() + ".toml", "text/plain"); }
    catch (e) { message("<b>Cannot save:</b> " + esc(e.message), "err"); }
  });
  $("#btn-run").addEventListener("click", run);
  $("#btn-open").addEventListener("click", () => {
    if (!lastReport) return;
    const d = desktopApi();
    if (d) d.open_in_browser(lastReport.html);
    else window.open(URL.createObjectURL(new Blob([lastReport.html], {type: "text/html"})), "_blank");
  });
  $("#btn-dl").addEventListener("click", () => { if (lastReport) download(lastReport.html, slug() + ".html", "text/html"); });
  $("#btn-theme").addEventListener("click", () => {
    const r = document.documentElement;
    const dark = r.dataset.theme ? r.dataset.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
    r.dataset.theme = dark ? "light" : "dark";
  });
}

init().catch(e => message("<b>Cannot reach the ptconcrete engine:</b> " + esc(e.message) +
  ". Start it with <code>ptconcrete gui</code>.", "err"));
})();
