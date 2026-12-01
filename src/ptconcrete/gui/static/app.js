/* ptconcrete user interface - vanilla JavaScript, no external dependencies.
 *
 * The same page runs in the desktop application (native window, pywebview) and in a browser
 * (`ptconcrete gui`). The page keeps the model in a UI-friendly form (`ui`): support CGS
 * heights live in the supports table (one value per support) so adjacent spans can never
 * disagree. uiToModel() converts it to the same dictionary the TOML file uses; all
 * calculations are done by the Python engine through the local API (see gui/server.py).
 *
 * Desktop application: the page is opened as /?desktop=1 and talks to desktop.py through
 * window.pywebview.api (native file dialogs, settings file, title bar). Every user action is
 * a named command (cmd) so toolbar buttons, keyboard shortcuts and the native menu bar all
 * run the same code.
 */
(function () {
"use strict";

const FT = 0.3048;
const $ = (s) => document.querySelector(s);
const DESKTOP = new URLSearchParams(location.search).has("desktop");
const PANE_DEFAULT = 440;

let desk = null;                 // pywebview bridge (desktop application only)
let ui = null;                   // the model being edited
let doc = {path: null, name: null, dirty: false};
let lastReport = null;           // {html, summary, title, time}
let reportStale = false;         // the model changed after lastReport was computed
let editSeq = 0;                 // counts user edits (to detect edits made while an analysis runs)
let running = false;
let theme = null;                // "light", "dark" or null = follow the system
let recent = [];
let exampleNames = [];
let appVersion = "";
let logPath = "";
let previewTimer = null, sessionTimer = null, statusTimer = null, previewSeq = 0;
let modalClose = null;           // closes the open dialog (null = no dialog)
let lastTitle = null;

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
  {p: "section.per_span", label: "Different section per span", type: "checkbox",
   help: "Tick if consecutive spans have different dimensions (for example beams of different depth). The dimensions are then entered per span in the table below. Stiffness, self weight, eccentricity and stresses use the section of each span; at a change of section the shift of the centroid is taken into account."},
  {p: "section.b", label: "Width b", unit: "mm", show: u => u.section.type === "rectangle" && !u.section.per_span, help: "Section width. For a slab strip: the design strip width."},
  {p: "section.h", label: "Depth h", unit: "mm", show: u => !u.section.per_span, help: "Total depth of the section."},
  {p: "section.bf", label: "Flange width bf", unit: "mm", show: u => u.section.type === "T" && !u.section.per_span, help: "Effective flange width."},
  {p: "section.hf", label: "Flange thickness hf", unit: "mm", show: u => u.section.type === "T" && !u.section.per_span, help: "Flange (slab) thickness."},
  {p: "section.bw", label: "Web width bw", unit: "mm", show: u => u.section.type === "T" && !u.section.per_span, help: "Web width below the flange."},
  {p: "section.align", label: "Sections aligned at", type: "select", options: [["top", "Top (tops flush)"], ["bottom", "Bottom (soffits flush)"]],
   show: u => u.section.per_span, help: "How spans of different depth sit against each other. Top: the top surface is continuous and a deeper span hangs lower (usual for floors). Bottom: the soffits are level."},
  {p: "section.cgs_from", label: "CGS measured from", type: "select", options: [["bottom", "Soffit of the span"], ["top", "Top of the span"]],
   help: "Reference of the tendon heights (CGS): above the soffit or below the top of the span they belong to. At a support where the depth changes the height is measured from the face that is flush - see the supports table."},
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
  {p: "strand.bonded", label: "Bonded tendons (grouted ducts)", type: "checkbox",
   help: "Tick for tendons in grouted ducts; leave empty for unbonded tendons (greased and sheathed monostrand). It decides the tendon stress at ultimate (ACI fps of 20.3.2.3.1 or 20.3.2.4.1; EC2 strain compatibility or +100 MPa) and which minimum reinforcement rule applies."},
 ]},
 {title: "Stressing", fields: [
  {p: "stressing.end", label: "Stressing end", type: "select", options: [["left", "Left"], ["right", "Right"], ["both", "Both ends"]],
   help: "Live end(s). With both ends, the envelope of the two friction / anchor-set diagrams is used."},
  {p: "stressing.sigma_jack", label: "Jacking stress", unit: "×fpk / MPa", help: "Values ≤ 1.0 are a ratio of fpk (e.g. 0.80); larger values are a stress in MPa."},
  {p: "stressing.anchor_set", label: "Anchor set (wedge draw-in)", unit: "mm", help: "Typically 6 mm; take from the PT system data."},
  {p: "stressing.groups", label: "Stressing groups", unit: "-", step: 1, help: "Number of tendons/groups stressed one after another; elastic shortening factor (N−1)/2N. 1 = simultaneous."},
  {p: "stressing.end_zone", label: "End zone (simply supported)", unit: "m", show: u => u.project.code === "ACI318-19" && u.spans.length === 1,
   help: "ACI 318-19 allows higher stresses at transfer at the ends of simply supported members (0.70 f'ci compression, 0.50·sqrt(f'ci) tension). The code does not say how long an end is: enter the length from each end where these limits may be used. 0 = general limits everywhere."},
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
 {title: "Reinforcement", note: "Non-prestressed bars and links for the strength checks. Areas are totals for the analysed section (slab strip or beam). 0 = none.", fields: [
  {p: "reinforcement.fy", label: "Bar yield strength fy", unit: "MPa", help: "Yield strength of the longitudinal bars (EC2: fyk), e.g. 420 or 500 MPa."},
  {p: "reinforcement.axis_bottom", label: "Bottom bars from soffit", unit: "mm", help: "Distance from the soffit to the centroid of the bottom bars (cover + link + half a bar)."},
  {p: "reinforcement.axis_top", label: "Top bars from top", unit: "mm", help: "Distance from the top surface to the centroid of the top bars."},
  {p: "reinforcement.fyt", label: "Link yield strength fyt", unit: "MPa", help: "Yield strength of the shear links (EC2: fywk). ACI limits the value used to 420 MPa."},
 ]},
 {title: "Columns", note: "Columns above and below the supports restrain the member (equivalent frame). Leave the heights at 0 for supports that are free to rotate.", fields: [
  {p: "frame.frame", label: "Frame", type: "select", options: [["interior", "Interior (slab on both sides)"], ["edge", "Edge (slab on one side)"]],
   show: u => u.project.member === "two-way slab",
   help: "Interior frame: the strip has slab on both sides of the column line, two torsional members. Edge frame: the strip runs along the slab edge, one torsional member."},
  {p: "frame.torsional_member", label: "Torsional members", type: "select", options: [["auto", "By code (ACI yes, EC2 no)"], ["yes", "Yes"], ["no", "No"]],
   show: u => u.project.member === "two-way slab",
   help: "ACI equivalent frame: the columns of a two-way slab act through the torsional stiffness of the slab strip next to them (equivalent column), which makes the support softer. EN 1992-1-1 Annex I uses the columns directly."},
  {p: "frame.transverse_span", label: "Transverse span l2", unit: "m", show: u => u.project.member === "two-way slab",
   help: "Span across the frame, centre to centre of the column lines. Empty: taken from the strip width (interior frame: the strip width; edge frame: twice the strip width minus the column)."},
  {p: "frame.column_Ec", label: "Column modulus E", unit: "MPa", help: "Modulus of elasticity of the column concrete. Empty: the same as the member."},
  {p: "frame.rigid_joint", label: "Rigid joint zones", type: "checkbox",
   help: "On (equivalent frame method): the column is rigid between the axis of the member and its face, and the member is stiffened between the column centre and the column face. Off: plain 4EI/L or 3EI/L with the clear column length."},
 ]},
];

const HELP_REINF = "Bottom bars: area in each span, used for sagging moments in that span. Top bars: area over each support, used for hogging moments " +
 "in the half spans next to it. Links: area of the legs divided by their spacing, Av/s (for example two legs of 8 mm at 200 mm = 503 mm²/m). " +
 "The program does not check where bars are curtailed or how they are anchored.";

const HELP_COLUMNS = "One row per support. c1 = column dimension in the span direction (the same value as the support width), c2 = dimension across the span. " +
 "Below / above = clear length of the column from the soffit (below) or the top surface (above) of the member to its far end; 0 = no column on that side. " +
 "Far end: fixed (continuous column, foundation) or pinned. A support with a column cannot also have a rotational stiffness in the supports table.";

const HELP_SUPPORTS = "One row per support, left to right. CGS = height of the strand centroid above the soffit at the support. " +
 "Width = support dimension in the span direction (column / wall): over supports with reverse curvature the tendon runs flat " +
 "between the faces. Rot. stiffness = rotational restraint from columns (kN·m/rad, 0 = pin).";
const HELP_SPANS = "Span length centre to centre of supports. CGS low = lowest tendon point (mm above soffit) at 'low at' × L from the left support. " +
 "Inflection distances (× L, measured from the support face) - 0 gives a simple parabola, typical at an exterior anchorage.";

// ------------------------------------------------------------------ model <-> ui
function modelToUi(d) {
  const u = JSON.parse(JSON.stringify(d));
  u.project = Object.assign({title: "Untitled", code: "ACI318-19", member: "two-way slab"}, u.project || {});
  u.section = Object.assign({type: "rectangle", b: 1000, h: 250, bf: 2000, hf: 200, bw: 400, align: "top", cgs_from: "bottom"}, u.section || {});
  if (u.section.type && u.section.type.toLowerCase().startsWith("t")) u.section.type = "T";
  u.section.per_span = (d.spans || []).some(s => DIMS.some(k => s[k] !== undefined));
  u.concrete = Object.assign({fc: 35, fci: 25, density: 25}, u.concrete || {});
  u.stressing = Object.assign({end: "left", sigma_jack: 0.8, anchor_set: 6, groups: 1, end_zone: 0}, u.stressing || {});
  const fr = u.friction || {};
  if (fr.K_per_ft !== undefined) u.friction = {convention: "ACI", mu: fr.mu, wobble: +(fr.K_per_ft / FT).toFixed(6)};
  else u.friction = Object.assign({convention: "EC2", mu: 0.19, wobble: 0.0075}, fr);
  u.long_term = Object.assign({method: "lump_sum", loss: 100, phi: 2.0, eps_cs: 0.0004, rho1000: 2.5, relax_class: 2}, u.long_term || {});
  u.loads = Object.assign({superimposed_dead: 0, live: 0, load_unit: "kN/m2", psi2: 0.3, live_pattern: true}, u.loads || {});
  u.strand = Object.assign({}, u.strand || {}, {bonded: !!(u.strand && u.strand.bonded)});
  const rf = d.reinforcement || {};
  const fy0 = rf.fy ?? defaultFy(u);
  u.reinforcement = {fy: fy0, axis_bottom: rf.axis_bottom ?? 40, axis_top: rf.axis_top ?? 40, fyt: rf.fyt ?? fy0};
  const per = (v, i) => (Array.isArray(v) ? +v[i] : +v) || 0;       // a list or one number for all
  const sp = d.spans || [];
  const sup = d.supports || {};
  const g = u.section.cgs_from;
  // the interface keeps one reference for the low points: convert spans that use the other one
  u.spans = sp.map(s => {
    const sec = {};
    DIMS.forEach(k => { sec[k] = s[k] ?? u.section[k]; });
    const low = (s.cgs_from && s.cgs_from !== g) ? +sec.h - s.cgs_low : s.cgs_low;
    return {length: s.length, cgs_low: low, low_at: s.low_at ?? 0.5,
            infl_left: s.infl_left ?? 0.1, infl_right: s.infl_right ?? 0.1, sec};
  });
  u.spans.forEach((s, i) => { s.as_bottom = per(rf.bottom, i); s.links = per(rf.links, i); });
  u.sup = [];
  for (let i = 0; i <= sp.length; i++) {
    const left = i > 0;                               // take the value given by the span on the left, if any
    const s = left ? sp[i - 1] : sp[0];
    const given = (left ? s.cgs_right_from : s.cgs_left_from) || s.cgs_from || g;
    u.sup.push({cgs: left ? s.cgs_right : s.cgs_left, from: given, as_top: per(rf.top, i),
                width: sup.width ? sup.width[i] : 0, rot: sup.rot_stiffness ? sup.rot_stiffness[i] : 0,
                c2: per(sup.column_c2, i), below: per(sup.column_below, i), above: per(sup.column_above, i),
                far: (Array.isArray(sup.column_far_end) ? sup.column_far_end[i] : sup.column_far_end) === "pinned" ? "pinned" : "fixed"});
  }
  u.frame = {frame: sup.frame === "edge" ? "edge" : "interior", column_Ec: sup.column_Ec ?? null,
             transverse_span: sup.transverse_span ?? null, rigid_joint: sup.rigid_joint !== false,
             torsional_member: sup.torsional_member === true ? "yes" : sup.torsional_member === false ? "no" : "auto"};
  u.sup.forEach((s, i) => { if (s.from === autoRef(u, i)) s.from = ""; });   // "" = follow the default
  delete u.supports;
  return u;
}

const defaultFy = (u) => (u.project && u.project.code === "EC2-2004" ? 500 : 420);

// Models stored by an earlier version have no reinforcement: give them the defaults.
function ensureReinforcement(u) {
  const r = u.reinforcement = u.reinforcement || {};
  if (r.fy == null) r.fy = defaultFy(u);
  if (r.axis_bottom == null) r.axis_bottom = 40;
  if (r.axis_top == null) r.axis_top = 40;
  if (r.fyt == null) r.fyt = r.fy;
  u.strand.bonded = !!u.strand.bonded;
  u.spans.forEach(s => { s.as_bottom = +s.as_bottom || 0; s.links = +s.links || 0; });
  u.sup.forEach(s => { s.as_top = +s.as_top || 0; });
}

// Models stored by an earlier version have no columns: give them the defaults.
function ensureFrame(u) {
  const f = u.frame = u.frame || {};
  if (f.frame !== "edge") f.frame = "interior";
  if (f.rigid_joint == null) f.rigid_joint = true;
  if (!["auto", "yes", "no"].includes(f.torsional_member)) f.torsional_member = "auto";
  u.sup.forEach(s => { s.c2 = +s.c2 || 0; s.below = +s.below || 0; s.above = +s.above || 0; if (s.far !== "pinned") s.far = "fixed"; });
}

function uiToModel(u) {
  const ps = !!u.section.per_span;
  const keys = u.section.type === "T" ? ["bf", "hf", "bw", "h"] : ["b", "h"];
  const base = ps ? u.spans[0].sec : u.section;       // the member section; spans list what differs from it
  const sec = {type: u.section.type === "T" ? "T" : "rectangle"};
  keys.forEach(k => { sec[k] = base[k]; });
  if (ps) sec.align = u.section.align || "top";
  const g = u.section.cgs_from === "top" ? "top" : "bottom";
  if (g === "top") sec.cgs_from = "top";
  const lt = u.long_term.method === "ec2"
    ? {method: "ec2", phi: u.long_term.phi, eps_cs: u.long_term.eps_cs, rho1000: u.long_term.rho1000, relax_class: +u.long_term.relax_class}
    : (u.long_term.method === "none" ? {method: "none"} : {method: "lump_sum", loss: u.long_term.loss});
  ensureReinforcement(u);
  ensureFrame(u);
  const r = u.reinforcement;
  const m = {project: {...u.project}, section: sec, concrete: {...u.concrete}, strand: {...u.strand},
             stressing: {...u.stressing, end_zone: +u.stressing.end_zone || 0}, friction: {...u.friction}, long_term: lt, loads: {...u.loads},
             reinforcement: {fy: +r.fy, axis_bottom: +r.axis_bottom, axis_top: +r.axis_top, bottom: u.spans.map(s => s.as_bottom),
                             top: u.sup.map(s => s.as_top), fyt: +r.fyt, links: u.spans.map(s => s.links)}};
  if (!m.stressing.end_zone) delete m.stressing.end_zone;
  const sup = {};
  if (u.sup.some(s => +s.width > 0)) sup.width = u.sup.map(s => +s.width || 0);
  if (u.sup.some(s => +s.rot > 0)) sup.rot_stiffness = u.sup.map(s => +s.rot || 0);
  if (u.sup.some(s => +s.below > 0 || +s.above > 0)) {
    const f = u.frame;
    sup.width = u.sup.map(s => +s.width || 0);
    sup.column_c2 = u.sup.map(s => +s.c2 || 0);
    sup.column_below = u.sup.map(s => +s.below || 0);
    sup.column_above = u.sup.map(s => +s.above || 0);
    if (u.sup.some(s => s.far === "pinned")) sup.column_far_end = u.sup.map(s => s.far === "pinned" ? "pinned" : "fixed");
    if (+f.column_Ec > 0) sup.column_Ec = +f.column_Ec;
    if (f.rigid_joint === false) sup.rigid_joint = false;
    if (u.project.member === "two-way slab") {
      if (f.frame === "edge") sup.frame = "edge";
      if (+f.transverse_span > 0) sup.transverse_span = +f.transverse_span;
      if (f.torsional_member !== "auto") sup.torsional_member = f.torsional_member === "yes";
    }
  }
  if (Object.keys(sup).length) m.supports = sup;
  m.spans = u.spans.map((s, i) => {
    const o = {length: s.length, cgs_left: u.sup[i].cgs, cgs_low: s.cgs_low,
               cgs_right: u.sup[i + 1].cgs, low_at: s.low_at, infl_left: s.infl_left, infl_right: s.infl_right};
    if (ps) keys.forEach(k => { if (+s.sec[k] !== +base[k]) o[k] = s.sec[k]; });
    const rl = supRef(u, i), rr = supRef(u, i + 1);
    if (rl !== g) o.cgs_left_from = rl;
    if (rr !== g) o.cgs_right_from = rr;
    return o;
  });
  return m;
}

// ---- sections per span and the reference of the support CGS
const DIMS = ["b", "h", "bf", "hf", "bw"];

// the depth changes at support i (between span i-1 and span i)
function stepped(u, i) {
  if (!u.section.per_span || i <= 0 || i >= u.spans.length) return false;
  return +u.spans[i - 1].sec.h !== +u.spans[i].sec.h;
}

// default reference of the CGS at support i: the face that is flush where the depth changes
function autoRef(u, i) {
  if (stepped(u, i)) return u.section.align === "bottom" ? "bottom" : "top";
  return u.section.cgs_from === "top" ? "top" : "bottom";
}

function supRef(u, i) { return u.sup[i].from || autoRef(u, i); }

const spanDepth = (u, s) => +(u.section.per_span && s.sec ? s.sec.h : u.section.h);

// Run an edit that can change where support heights are measured from (a new depth, the alignment,
// the reference itself) and convert the heights concerned, so that the tendon stays where it is:
// height below the top = depth of the span - height above its soffit.
function keepSupports(u, fn) {
  const before = u.sup.map((s, i) => ({ref: supRef(u, i), h: spanDepth(u, u.spans[Math.max(i - 1, 0)])}));
  fn();
  u.sup.forEach((s, i) => {
    if (supRef(u, i) !== before[i].ref && isFinite(before[i].h) && isFinite(+s.cgs)) s.cgs = +(before[i].h - s.cgs).toFixed(3);
  });
}

function ensureSpanSections(u) {
  u.spans.forEach(s => {
    if (!s.sec) s.sec = {};
    DIMS.forEach(k => { if (s.sec[k] === undefined || s.sec[k] === null) s.sec[k] = u.section[k]; });
  });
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
const clone = (o) => JSON.parse(JSON.stringify(o));
const baseName = (p) => String(p).split(/[\\/]/).pop();
const slug = () => (ui.project.title || "model").toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_|_$/g, "") || "model";

function engine(ok) {
  const e = $("#st-engine");
  e.textContent = ok ? "engine ready" : "engine not responding";
  e.classList.toggle("down", !ok);
}

// Local engine (HTTP on 127.0.0.1).
async function api(path, body) {
  let r;
  try {
    r = await fetch(path, body ? {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body)} : {});
  } catch (e) {
    engine(false);
    throw new Error("The ptconcrete engine does not respond. Close the program and start it again.");
  }
  engine(true);
  let j;
  try { j = await r.json(); } catch (e) { throw new Error("Unexpected answer from the engine (" + r.status + ")"); }
  if (!r.ok || j.error) throw new Error(j.error || r.statusText);
  return j;
}

// Desktop bridge (native dialogs, settings file, title bar). Errors come back as {error}.
async function call(name, ...args) {
  const r = await desk[name](...args);
  if (r && r.error) throw new Error(r.error);
  return r;
}

function bridgeReady() {
  return new Promise(resolve => {
    const found = () => (window.pywebview && window.pywebview.api && window.pywebview.api.get_state) ? window.pywebview.api : null;
    if (found()) return resolve(found());
    const t = setTimeout(() => resolve(found()), 10000);
    window.addEventListener("pywebviewready", () => { clearTimeout(t); resolve(found()); }, {once: true});
  });
}

function status(text, isError) {
  const m = $("#st-msg");
  clearTimeout(statusTimer);
  m.textContent = text || "";
  m.classList.toggle("err", !!isError);
  if (text && !isError) statusTimer = setTimeout(() => { m.textContent = ""; }, 7000);
}

function message(text, kind) {
  const m = $("#msg");
  if (!text) { m.hidden = true; return; }
  m.hidden = false; m.className = "msg " + (kind || "err"); m.innerHTML = text;
}

// ------------------------------------------------------------------ settings and session
function localState() {
  try { return JSON.parse(localStorage.getItem("ptconcrete-state")) || {}; } catch (e) { return {}; }
}

function persist(patch) {
  if (desk) return call("save_state", patch).catch(() => {});
  try { localStorage.setItem("ptconcrete-state", JSON.stringify(Object.assign(localState(), patch))); } catch (e) { /* storage unavailable */ }
  return Promise.resolve();
}

// The model being edited is stored after every change, so a restart continues where the user stopped.
function saveSession(now) {
  clearTimeout(sessionTimer);
  const write = () => persist({session: {ui, path: doc.path, name: doc.name, dirty: doc.dirty}});
  if (now) return write();
  sessionTimer = setTimeout(write, 600);
  return Promise.resolve();
}

function displayName() { return doc.name || (ui && ui.project.title) || "Untitled"; }

function setDoc(patch) {
  Object.assign(doc, patch);
  const title = (doc.dirty ? "● " : "") + displayName() + " - ptconcrete";
  const f = $("#st-file");
  f.textContent = (doc.path || (doc.name ? doc.name + " (not saved to a file)" : "Unsaved model")) + (doc.dirty ? "  ● modified" : "");
  f.title = doc.path || "";
  if (title + doc.dirty === lastTitle) return;
  lastTitle = title + doc.dirty;
  document.title = title;
  if (desk) call("set_document", title + (appVersion ? " " + appVersion : ""), doc.dirty).catch(() => {});
}

// ------------------------------------------------------------------ dialogs and pop-up menu
function dialog({title, html, buttons}) {
  if (modalClose) modalClose(null);
  return new Promise(resolve => {
    const modal = $("#modal");
    $("#dlg-title").textContent = title;
    $("#dlg-body").innerHTML = html;
    const bar = $("#dlg-btns");
    bar.innerHTML = "";
    const cancelValue = (buttons.find(b => b.cancel) || buttons.at(-1)).value;
    const close = (v) => { modal.hidden = true; modalClose = null; modal.onkeydown = null; modal.onmousedown = null; resolve(v === null ? cancelValue : v); };
    for (const b of buttons) {
      const el = document.createElement("button");
      el.type = "button"; el.textContent = b.label;
      if (b.primary) el.className = "primary";
      el.addEventListener("click", () => close(b.value));
      bar.appendChild(el);
    }
    modal.onkeydown = (ev) => {
      ev.stopPropagation();
      if (ev.key === "Escape") { ev.preventDefault(); close(null); }
      if (ev.key === "Tab") {             // keep the focus inside the dialog
        const els = [...bar.querySelectorAll("button")], i = els.indexOf(document.activeElement);
        ev.preventDefault();
        els[(i + (ev.shiftKey ? els.length - 1 : 1)) % els.length].focus();
      }
    };
    modal.onmousedown = (ev) => { if (ev.target === modal) close(null); };
    modalClose = close;
    modal.hidden = false;
    (bar.querySelector(".primary") || bar.lastChild).focus();
  });
}

const errorDialog = (title, text) => dialog({title, html: `<p>${esc(text)}</p>`, buttons: [{label: "OK", value: true, primary: true}]});

function closeMenu() { $("#menu").hidden = true; }

function openMenu(anchor) {
  const m = $("#menu");
  if (!m.hidden) return closeMenu();
  let h = "";
  if (desk) {
    h += `<div class="mh">Recent files</div>`;
    h += recent.length ? recent.map((p, i) => `<button type="button" role="menuitem" data-cmd="recent:${i}">${esc(baseName(p))}<small>${esc(p)}</small></button>`).join("")
                       : `<div class="none">No recent files yet</div>`;
  }
  h += `<div class="mh">Examples</div>` + exampleNames.map(n =>
    `<button type="button" role="menuitem" data-cmd="example:${esc(n)}">${esc(n.replace(/_/g, " "))}</button>`).join("");
  m.innerHTML = h;
  m.hidden = false;
  const r = anchor.getBoundingClientRect();
  m.style.left = Math.max(6, Math.min(r.left - 60, window.innerWidth - m.offsetWidth - 6)) + "px";
  m.style.top = (r.bottom + 4) + "px";
  const first = m.querySelector("button");
  if (first) first.focus();
}

// ------------------------------------------------------------------ rendering of the input pane
function render() {
  const root = $("#inputs");
  const open = {};
  root.querySelectorAll("details.grp").forEach(d => { open[d.dataset.k] = d.open; });
  const act = document.activeElement, focusP = act && root.contains(act) ? act.dataset.p : null;
  const top = root.scrollTop;
  root.innerHTML = "";
  ensureSpanSections(ui);
  ensureReinforcement(ui);
  ensureFrame(ui);
  let columns = null;
  for (const g of GROUPS) {
    const el = groupEl(g, open[g.title] ?? (g.title === "Columns" ? ui.sup.some(s => +s.below > 0 || +s.above > 0) : undefined));
    if (g.title === "Section" && ui.section.per_span) el.querySelector(".grpbody").appendChild(spanSectionsEl());
    if (g.title === "Reinforcement") el.querySelector(".grpbody").appendChild(reinforcementEl());
    if (g.title === "Columns") {                       // the table first, then the options; shown after the supports
      const body = el.querySelector(".grpbody");
      body.insertBefore(columnsEl(), body.children[1] || null);
      columns = el;
      continue;
    }
    root.appendChild(el);
  }
  root.appendChild(supportsEl(open["Supports"]));
  root.appendChild(columns);
  root.appendChild(spansEl(open["Spans"]));
  root.scrollTop = top;
  if (focusP) { const el = root.querySelector(`[data-p="${focusP}"]`); if (el) el.focus(); }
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
    const wide = f.type === "text" || f.type === "select";      // no unit column: more room for the value
    row.className = "field" + (wide ? " wide" : "");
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
      input + (wide ? "" : `<span class="unit">${esc(val(f.unit, ui) || "")}</span>`);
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
  if (el.tagName !== "SELECT" && el.type !== "checkbox") return;   // text and numbers are handled on input
  let v = el.type === "checkbox" ? el.checked : el.value;
  if (el.dataset.p === "long_term.relax_class") v = +v;
  const p = el.dataset.p;
  keepSupports(ui, () => {
    if (p === "section.cgs_from" && v !== ui.section.cgs_from) {      // low points follow the new reference
      ui.spans.forEach(s => { if (isFinite(+s.cgs_low)) s.cgs_low = +(spanDepth(ui, s) - s.cgs_low).toFixed(3); });
    }
    set(ui, p, v);
    if (p === "section.per_span") {
      if (v) ui.spans.forEach(s => { s.sec = {}; DIMS.forEach(k => { s.sec[k] = ui.section[k]; }); });
      else { DIMS.forEach(k => { ui.section[k] = ui.spans[0].sec[k]; }); ui.sup.forEach(s => { s.from = ""; }); }
    }
  });
  changed(el.tagName === "SELECT" || p === "section.per_span");   // these change which fields are shown
}

// Dimensions of every span (shown in the Section group when "Different section per span" is ticked).
function spanSectionsEl() {
  const cols = ui.section.type === "T" ? [["bf", "bf"], ["hf", "hf"], ["bw", "bw"], ["h", "h"]] : [["b", "b"], ["h", "h"]];
  const box = document.createElement("div");
  box.innerHTML = `<table class="edit"><thead><tr><th>Span</th>${cols.map(c => `<th>${c[1]} [mm]</th>`).join("")}</tr></thead><tbody>` +
    ui.spans.map((s, i) => `<tr><td class="rowh">${i + 1}</td>` + cols.map(c =>
      `<td><input type="number" step="any" data-ssec="${i}" data-k="${c[0]}" value="${s.sec[c[0]] ?? ""}"/></td>`).join("") + "</tr>").join("") +
    `</tbody></table>`;
  box.addEventListener("input", ev => {
    const el = ev.target;
    if (el.dataset.ssec === undefined) return;
    if (el.value === "") return;                    // wait for a number
    keepSupports(ui, () => { ui.spans[+el.dataset.ssec].sec[el.dataset.k] = +el.value; });
    changed(false);
  });
  // a new depth can change where the support heights are measured from: redraw the tables when the edit is done
  box.addEventListener("change", ev => { if (ev.target.dataset.ssec !== undefined) render(); });
  return box;
}

// Bars per span / support and links per span (Reinforcement group).
function reinforcementEl() {
  const box = document.createElement("div");
  const cell = (kind, i, k, v) => `<td><input type="number" step="any" min="0" data-rf="${kind}" data-i="${i}" data-k="${k}" value="${v ?? 0}"/></td>`;
  box.innerHTML = `<p class="grpnote">Bars and links by region. <span class="q" title="${esc(HELP_REINF)}">?</span></p>
    <table class="edit"><thead><tr><th>Span</th><th>Bottom bars [mm²]</th><th>Links A<sub>v</sub>/s [mm²/m]</th></tr></thead><tbody>` +
    ui.spans.map((s, i) => `<tr><td class="rowh">${i + 1}</td>${cell("span", i, "as_bottom", s.as_bottom)}${cell("span", i, "links", s.links)}</tr>`).join("") +
    `</tbody></table><table class="edit"><thead><tr><th>Support</th><th>Top bars [mm²]</th></tr></thead><tbody>` +
    ui.sup.map((s, i) => `<tr><td class="rowh">S${i + 1}</td>${cell("sup", i, "as_top", s.as_top)}</tr>`).join("") + `</tbody></table>`;
  box.addEventListener("input", ev => {
    const el = ev.target;
    if (el.dataset.rf === undefined) return;
    (el.dataset.rf === "span" ? ui.spans : ui.sup)[+el.dataset.i][el.dataset.k] = el.value === "" ? 0 : Math.max(0, +el.value);
    changed(false);
  });
  return box;
}

// Column geometry per support (in the Columns group). c1 is the support width of the supports table.
function columnsEl() {
  const box = document.createElement("div");
  const num = (i, k, v, step) => `<td><input type="number" step="${step || "any"}" min="0" data-col="${i}" data-k="${k}" value="${v ?? 0}"/></td>`;
  box.innerHTML = `<p class="grpnote">Column at each support. <span class="q" title="${esc(HELP_COLUMNS)}">?</span></p>
    <table class="edit"><thead><tr><th></th><th>c<sub>1</sub> [mm]</th><th>c<sub>2</sub> [mm]</th><th>Below [m]</th><th>Above [m]</th><th>Far end</th></tr></thead><tbody>` +
    ui.sup.map((s, i) => `<tr><td class="rowh">S${i + 1}</td>${num(i, "width", s.width)}${num(i, "c2", s.c2)}${num(i, "below", s.below)}${num(i, "above", s.above)}
      <td><select data-colfar="${i}"><option value="fixed"${s.far !== "pinned" ? " selected" : ""}>fixed</option><option value="pinned"${s.far === "pinned" ? " selected" : ""}>pinned</option></select></td></tr>`).join("") +
    `</tbody></table>`;
  box.addEventListener("input", ev => {
    const el = ev.target;
    if (el.dataset.col === undefined) return;
    ui.sup[+el.dataset.col][el.dataset.k] = el.value === "" ? 0 : Math.max(0, +el.value);
    if (el.dataset.k === "width") {                    // the same number is shown in the supports table
      const twin = document.querySelector(`#inputs input[data-sup="${el.dataset.col}"][data-k="width"]`);
      if (twin) twin.value = el.value;
    }
    changed(false);
  });
  box.addEventListener("change", ev => {
    const el = ev.target;
    if (el.dataset.colfar === undefined) return;
    ui.sup[+el.dataset.colfar].far = el.value;
    changed(false);
  });
  return box;
}

function supportsEl(isOpen) {
  const d = details("Supports", "Supports - CGS, width, restraint", isOpen,
    `Tendon height at each support and the support geometry. <span class="q" title="${esc(HELP_SUPPORTS)}">?</span>`);
  const refCol = ui.section.per_span || ui.sup.some(s => s.from);
  const rows = ui.sup.map((s, i) => {
    const ref = supRef(ui, i), step = stepped(ui, i);
    const sel = refCol ? `<td><select data-supref="${i}" title="${step ? "The depth changes at this support: measure the height from the face that is flush." : "Reference of this height"}">
      <option value="bottom"${ref === "bottom" ? " selected" : ""}>soffit</option><option value="top"${ref === "top" ? " selected" : ""}>top</option></select></td>` : "";
    return `<tr><td class="rowh">S${i + 1}${step ? " ⇅" : ""}</td>
    <td><input type="number" step="any" data-sup="${i}" data-k="cgs" value="${s.cgs}"/></td>${sel}
    <td><input type="number" step="any" data-sup="${i}" data-k="width" value="${s.width}"/></td>
    <td><input type="number" step="any" data-sup="${i}" data-k="rot" value="${s.rot}"/></td></tr>`; }).join("");
  d.querySelector(".grpbody").insertAdjacentHTML("beforeend", `<table class="edit"><thead><tr><th></th>
    <th>CGS [mm]</th>${refCol ? "<th>from</th>" : ""}<th>Width [mm]</th><th>Rot. stiffness [kN·m/rad]</th></tr></thead><tbody>${rows}</tbody></table>` +
    (ui.sup.some((s, i) => stepped(ui, i)) ? `<p class="grpnote">⇅ = the depth changes at this support; its CGS is measured from the ${ui.section.align === "bottom" ? "soffit" : "top"}, which is flush, unless you choose otherwise.</p>` : ""));
  d.addEventListener("input", ev => {
    const el = ev.target;
    if (el.dataset.sup === undefined) return;
    ui.sup[+el.dataset.sup][el.dataset.k] = el.value === "" ? 0 : +el.value;
    if (el.dataset.k === "width") {                    // the same number is c1 in the columns table
      const twin = document.querySelector(`#inputs input[data-col="${el.dataset.sup}"][data-k="width"]`);
      if (twin) twin.value = el.value;
    }
    changed(false);
  });
  d.addEventListener("change", ev => {
    const el = ev.target;
    if (el.dataset.supref === undefined) return;
    const i = +el.dataset.supref;
    keepSupports(ui, () => { ui.sup[i].from = el.value === autoRef(ui, i) ? "" : el.value; });
    changed(true);
  });
  return d;
}

function spansEl(isOpen) {
  const d = details("Spans", "Spans - tendon profile", isOpen,
    `Profile between supports (reversed parabolas). <span class="q" title="${esc(HELP_SPANS)}">?</span>`);
  const rows = ui.spans.map((s, i) => `<tr><td class="rowh">${i + 1}</td>` +
    ["length", "cgs_low", "low_at", "infl_left", "infl_right"].map(k =>
      `<td><input type="number" step="any" data-span="${i}" data-k="${k}" value="${s[k] ?? ""}"/></td>`).join("") +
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
      ui.spans.push(clone(ui.spans.at(-1)));
      ui.sup.push({...ui.sup.at(-1), from: ""});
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

// Called after every edit. `user` = false for programmatic refreshes (loading a model).
function changed(rerender, user = true) {
  if (rerender) render();
  if (user) {
    editSeq++;
    if (lastReport && !reportStale) { reportStale = true; updateReportUi(); }
    setDoc({dirty: true});
  }
  saveSession();
  clearTimeout(previewTimer);
  previewTimer = setTimeout(preview, 250);
}

// ------------------------------------------------------------------ preview and hover
async function preview() {
  const box = $("#preview");
  const seq = ++previewSeq;
  try {
    const r = await api("/api/preview", {model: uiToModel(ui)});
    if (seq !== previewSeq) return;          // a newer preview is on its way
    box.classList.remove("stale");
    box.innerHTML = r.svg;
    attachHover(box.querySelector("figure.chart"));
    const i = r.info;
    $("#pinfo").textContent = `Length ${i.length.toFixed(2)} m · total angular deviation ${i.total_angle.toFixed(3)} rad · ` +
      (i.prismatic === false
        ? `depths ${i.depths_mm.map(v => v.toFixed(0)).join(" / ")} mm, ${i.align === "bottom" ? "soffits" : "tops"} flush` +
          (i.steps_mm.length ? ` · centroid shift ${i.steps_mm.map(s => "S" + s[0] + ": " + (s[1] > 0 ? "+" : "") + s[1].toFixed(0) + " mm").join(", ")}` : "")
        : `centroid ${i.yb_mm.toFixed(0)} mm above soffit`) +
      ` · ${i.segments} profile segments` + (i.faces ? ` · ${i.faces} support faces` : "");
    message(i.warnings.length ? i.warnings.map(esc).join("<br>") : "", "warn");
  } catch (e) {
    if (seq !== previewSeq) return;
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

// ------------------------------------------------------------------ views, theme, report state
function showView(name) {
  const view = $("#view-" + name);
  if (!view) return;
  document.querySelectorAll(".view").forEach(v => { v.hidden = v !== view; });
  document.querySelectorAll(".tabbtn").forEach(b => {
    b.classList.toggle("on", b.dataset.view === name);
    b.setAttribute("aria-selected", b.dataset.view === name);
  });
  const fr = view.querySelector("iframe[data-src]");
  if (fr && !fr.getAttribute("src")) fr.src = fr.dataset.src;    // manuals are loaded on first use
}

// Reports and manuals are separate documents in frames: give them the theme and the shortcuts.
function adoptFrame(fr) {
  try {
    const d = fr.contentDocument;
    if (!d || !d.documentElement) return;
    if (theme) d.documentElement.dataset.theme = theme; else delete d.documentElement.dataset.theme;
    if (!d.__ptKeys) { d.addEventListener("keydown", onKey); d.__ptKeys = true; }
  } catch (e) { /* frame not ready */ }
}

function applyTheme() {
  const r = document.documentElement;
  if (theme) r.dataset.theme = theme; else delete r.dataset.theme;
  document.querySelectorAll("iframe").forEach(adoptFrame);
}

function updateReportUi() {
  const has = !!lastReport;
  document.querySelectorAll(".needs-report").forEach(b => { b.disabled = !has; });
  $("#report").hidden = !has;
  $("#report-empty").hidden = has;
  $("#btn-toreport").hidden = !has;
  $("#btn-rerun").hidden = !(has && reportStale);
  $("#report-state").parentElement.classList.toggle("stale", has && reportStale);
  $("#summary").classList.toggle("stale", has && reportStale);
  const flag = $("#report-flag");
  flag.hidden = !has;
  if (!has) { $("#report-state").textContent = "No report yet."; return; }
  const s = lastReport.summary;
  flag.className = "flag " + (reportStale ? "stale" : (s.fail ? "fail" : "fresh"));
  flag.title = reportStale ? "The model changed after this report was computed" : (s.fail ? s.fail + " failing checks" : "All code checks pass");
  $("#report-state").textContent = reportStale
    ? "⚠ The model has changed since this report was computed - the results below are out of date."
    : `Report of "${lastReport.title}" · computed ${lastReport.time}`;
  const note = $("#stale-note");
  if (note) note.hidden = !reportStale;
}

function renderSummary() {
  const s = lastReport.summary;
  const badge = s.fail ? `<span class="badge crit">✕ ${s.fail} failing</span>` : `<span class="badge good">✓ all code checks pass</span>`;
  const warn = s.warn ? ` <span class="badge warn">⚠ ${s.warn} advisory</span>` : "";
  $("#summary").classList.remove("muted");
  $("#summary").innerHTML = `<div id="stale-note" class="msg warn" hidden>The model has changed since these results were computed.
      Press <b>Run analysis</b> (F5) to update them.</div>
    <div class="cards">
    <div class="card"><div class="cl">Checks</div><div class="cv">${s.pass}/${s.n}</div>${badge}${warn}</div>
    <div class="card"><div class="cl">Precompression P/A</div><div class="cv">${s.precompression.toFixed(2)} MPa</div></div>
    <div class="card"><div class="cl">Long-term loss</div><div class="cv">${s.loss_lt.toFixed(0)} MPa</div></div>
    <div class="card"><div class="cl">Balanced load (% of dead)</div><div class="cv">${s.balance.map(b => b.pct_dead.toFixed(0) + "%").join(" / ")}</div></div>
    </div>` + (s.failing.length ? `<div class="small"><b>Not satisfied:</b><ul>${s.failing.map(f => `<li>${esc(f)}</li>`).join("")}</ul></div>` : "");
}

function clearResults() {
  lastReport = null; reportStale = false;
  $("#summary").classList.add("muted");
  $("#summary").innerHTML = "Press <b>Run analysis</b> (F5) to compute losses, moments, stresses and code checks.";
  $("#report").removeAttribute("srcdoc");
  updateReportUi();
}

// ------------------------------------------------------------------ commands
async function run() {
  if (running) return;
  running = true;
  const seq = editSeq;
  const btns = document.querySelectorAll('[data-cmd="run"]');
  btns.forEach(b => { b.disabled = true; });
  status("Running the analysis…");
  const t0 = performance.now();
  try {
    const r = await api("/api/run", {model: uiToModel(ui)});
    lastReport = {html: r.html, summary: r.summary, title: r.summary.title,
                  time: new Date().toLocaleTimeString([], {hour: "2-digit", minute: "2-digit"})};
    reportStale = seq !== editSeq;
    renderSummary();
    $("#report").srcdoc = r.html;
    updateReportUi();
    showView("report");
    const s = r.summary;
    status(`Analysis finished in ${((performance.now() - t0) / 1000).toFixed(1)} s - ${s.pass}/${s.n} checks pass` +
           (s.fail ? `, ${s.fail} failing` : ""), false);
  } catch (e) {
    showView("model");
    $("#summary").classList.remove("muted");
    $("#summary").innerHTML = `<div class="msg err"><b>Analysis failed:</b> ${esc(e.message)}</div>`;
    status("Analysis failed: " + e.message, true);
  } finally {
    running = false;
    btns.forEach(b => { b.disabled = false; });
  }
}

function download(text, name, type) {
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([text], {type}));
  a.download = name; a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 2000);
}

// Show a model in the interface. `info` = file the model came from (path and name may be null).
function load(model, info) {
  ui = modelToUi(model);
  lastTitle = null;
  setDoc({path: (info && info.path) || null, name: (info && info.name) || null, dirty: false});
  clearResults();
  render();
  $("#inputs").scrollTop = 0;
  showView("model");
  changed(false, false);
}

async function loadText(text, info) {
  load((await api("/api/parse_toml", {text})).model, info);
  if (info && info.recent) recent = info.recent;
  status("Opened " + ((info && (info.path || info.name)) || "model"));
}

async function save(saveAs) {
  const text = (await api("/api/to_toml", {model: uiToModel(ui)})).text;
  const suggested = doc.name || slug() + ".toml";
  if (desk) {
    const r = (!saveAs && doc.path) ? await call("write_model", doc.path, text) : await call("save_model_as", suggested, text);
    if (!r) return false;                 // dialog cancelled
    recent = r.recent || recent;
    setDoc({path: r.path, name: r.name, dirty: false});
    await saveSession(true);
    status("Saved " + r.path);
    return true;
  }
  download(text, suggested, "text/plain");
  setDoc({name: suggested, dirty: false});
  saveSession(true);
  status("Model downloaded as " + suggested);
  return true;
}

// Ask what to do with unsaved changes. Returns true if the caller may replace the model.
async function guardUnsaved() {
  if (!doc.dirty) return true;
  const choice = await dialog({title: "Unsaved changes", html: `<p>Save the changes to <b>${esc(displayName())}</b>?</p>`,
    buttons: [{label: "Save", value: "save", primary: true}, {label: "Don't save", value: "discard"}, {label: "Cancel", value: "cancel", cancel: true}]});
  if (choice === "cancel") return false;
  if (choice === "save") return await save(false);
  return true;
}

async function openFile() {
  if (!(await guardUnsaved())) return;
  if (!desk) { $("#file").click(); return; }
  const r = await call("open_model");
  if (r) await loadText(r.text, r);
}

async function openRecent(i) {
  const path = recent[i];
  if (!path || !(await guardUnsaved())) return;
  const r = await call("read_model", path);
  await loadText(r.text, r);
}

async function openExample(name) {
  if (!(await guardUnsaved())) return;
  load((await api("/api/example?name=" + encodeURIComponent(name))).model, null);
  status("Example " + name + " loaded");
}

async function closeApp(fromWindow) {
  let choice = "discard";
  if (doc.dirty) {
    choice = await dialog({title: "Unsaved changes", html: `<p>Save the changes to <b>${esc(displayName())}</b> before closing?</p>`,
      buttons: [{label: "Save", value: "save", primary: true}, {label: "Don't save", value: "discard"}, {label: "Cancel", value: "cancel", cancel: true}]});
  }
  let ok = choice !== "cancel";
  if (choice === "save") { try { ok = await save(false); } catch (e) { ok = false; errorDialog("Cannot save", e.message); } }
  if (!ok) { if (desk) call("close_cancelled").catch(() => {}); return; }
  clearTimeout(sessionTimer);
  if (doc.dirty) await persist({session: doc.path ? {path: doc.path} : null});    // changes discarded
  else await saveSession(true);
  if (desk) await call("close_window"); else window.close();
}

const SHORTCUTS = [["F5", "Run the analysis"], ["Ctrl+N", "New model"], ["Ctrl+O", "Open a model file"], ["Ctrl+S", "Save"],
  ["Ctrl+Shift+S", "Save as"], ["Ctrl+E", "Export the report (HTML)"], ["Ctrl+P", "Print the report / save as PDF"],
  ["Ctrl+1 … Ctrl+5", "Model · Report · User manual · Theory · Verification"], ["F1", "User manual"],
  ["Ctrl + mouse wheel", "Zoom"], ["Esc", "Close a dialog or menu"]];

const COMMANDS = {
  "new": async () => { if (await guardUnsaved()) { load(clone(TEMPLATE), null); status("New model"); } },
  "open": openFile,
  "save": () => save(false),
  "save-as": () => save(true),
  "run": run,
  "export-report": async () => {
    if (!lastReport) return status("Run the analysis first - there is no report yet.", true);
    const name = slug() + ".html";
    if (!desk) return download(lastReport.html, name, "text/html");
    const r = await call("export_report", name, lastReport.html);
    if (r) status("Report saved to " + r.path);
  },
  "print-report": () => {
    if (!lastReport) return status("Run the analysis first - there is no report yet.", true);
    showView("report");
    const w = $("#report").contentWindow;
    w.focus(); w.print();
  },
  "open-report": async () => {
    if (!lastReport) return status("Run the analysis first - there is no report yet.", true);
    if (desk) { await call("open_in_browser", lastReport.html); status("Report opened in the web browser"); }
    else window.open(URL.createObjectURL(new Blob([lastReport.html], {type: "text/html"})), "_blank");
  },
  "theme": () => {
    const dark = theme ? theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
    theme = dark ? "light" : "dark";
    applyTheme();
    persist({theme});
  },
  "shortcuts": () => dialog({title: "Keyboard shortcuts",
    html: "<table>" + SHORTCUTS.map(([k, t]) => `<tr><td><kbd>${esc(k)}</kbd></td><td>${esc(t)}</td></tr>`).join("") + "</table>",
    buttons: [{label: "Close", value: true, primary: true}]}),
  "about": () => dialog({title: "ptconcrete " + appVersion,
    html: `<p>Post-tensioned concrete design: tendon profiles by CGS heights, prestress losses, secondary moments,
      service stress checks to ACI 318-19 and EN 1992-1-1:2004, with a built-in verification suite.</p>
      <p><b>Development preview.</b> The ACI 318-19 and EN 1992-1-1:2004 values have been checked against the code
      texts; the few exceptions are flagged "unverified" (see User manual, Code value register). EN 1992-1-1 values are
      the recommended ones - check the National Annex. Results must be reviewed by a qualified engineer.</p>` +
      (logPath ? `<p class="muted small">Log file: ${esc(logPath)}</p>` : ""),
    buttons: [{label: "Close", value: true, primary: true}]}),
  "exit": () => closeApp(false),
  "confirm-close": () => closeApp(true),
};

// Single entry point for toolbar buttons, keyboard shortcuts and the native menu bar.
async function cmd(name) {
  closeMenu();
  if (modalClose) {                       // a dialog is open: only closing the window may interrupt it
    if (name !== "confirm-close") return;
    modalClose(null);
    await new Promise(r => setTimeout(r, 0));
  }
  try {
    if (name.startsWith("view:")) return showView(name.slice(5));
    if (name.startsWith("example:")) return await openExample(name.slice(8));
    if (name.startsWith("recent:")) return await openRecent(+name.slice(7));
    if (COMMANDS[name]) await COMMANDS[name]();
  } catch (e) {
    status(e.message, true);
    errorDialog("ptconcrete", e.message);
  }
}

const VIEW_KEYS = {"1": "model", "2": "report", "3": "user", "4": "theory", "5": "verification"};

function onKey(ev) {
  const k = (ev.key || "").toLowerCase(), mod = ev.ctrlKey || ev.metaKey;
  let c = null;
  if (ev.key === "F5" || (mod && k === "enter")) c = "run";
  else if (ev.key === "F1") c = "view:user";
  else if (ev.key === "Escape") { closeMenu(); return; }
  else if (mod && !ev.altKey) {
    if (k === "s") c = ev.shiftKey ? "save-as" : "save";
    else if (k === "o") c = "open";
    else if (k === "n") c = "new";
    else if (k === "e") c = "export-report";
    else if (k === "p") c = "print-report";
    else if (k === "r" && DESKTOP) c = "";                 // no page reload in the application window
    else if (VIEW_KEYS[k]) c = "view:" + VIEW_KEYS[k];
  }
  if (c === null) return;
  ev.preventDefault();
  if (c) cmd(c);
}

// ------------------------------------------------------------------ pane width
let paneWanted = PANE_DEFAULT;   // width chosen by the user; the shown width also respects the window size

function setPane(w) {
  paneWanted = Math.round(Math.max(360, Math.min(820, w)));
  fitPane();
  return paneWanted;
}

function fitPane() {
  const max = Math.max(360, window.innerWidth - 460);
  $("#work").style.setProperty("--pane", Math.min(paneWanted, max) + "px");
}

function wireSplitter() {
  const sp = $("#splitter");
  let width = null;
  sp.addEventListener("pointerdown", ev => {
    ev.preventDefault();
    sp.setPointerCapture(ev.pointerId);
    sp.classList.add("drag"); document.body.classList.add("resizing");
    const left = $("#work").getBoundingClientRect().left;
    const move = e => { width = setPane(e.clientX - left - 3); };
    const up = () => {
      sp.classList.remove("drag"); document.body.classList.remove("resizing");
      sp.removeEventListener("pointermove", move);
      if (width) persist({pane_width: width});
    };
    sp.addEventListener("pointermove", move);
    sp.addEventListener("pointerup", up, {once: true});
    sp.addEventListener("pointercancel", up, {once: true});
  });
  sp.addEventListener("dblclick", () => persist({pane_width: setPane(PANE_DEFAULT)}));
  window.addEventListener("resize", fitPane);
}

// ------------------------------------------------------------------ start-up
function wire() {
  document.addEventListener("click", ev => {
    const el = ev.target.closest("[data-cmd]");
    if (el && !el.disabled) { cmd(el.dataset.cmd); return; }
    if (ev.target.closest("#btn-openmenu")) { openMenu($("#btn-openmenu")); return; }
    const tab = ev.target.closest(".tabbtn");
    if (tab) { showView(tab.dataset.view); return; }
    if (!ev.target.closest("#menu")) closeMenu();
  });
  window.addEventListener("blur", closeMenu);
  document.addEventListener("keydown", onKey);
  document.querySelectorAll("iframe").forEach(fr => fr.addEventListener("load", () => adoptFrame(fr)));
  wireSplitter();

  // model file chosen in the browser (the desktop application uses a native dialog instead)
  $("#file").addEventListener("change", async ev => {
    const f = ev.target.files[0];
    ev.target.value = "";
    if (!f) return;
    try { await loadText(await f.text(), {name: f.name}); }
    catch (e) { errorDialog("Cannot open " + f.name, e.message); }
  });

  // a .toml file dragged onto the window
  let depth = 0;
  const hasFiles = ev => ev.dataTransfer && [...ev.dataTransfer.types].includes("Files");
  window.addEventListener("dragenter", ev => { if (hasFiles(ev)) { depth++; $("#drop").hidden = false; } });
  window.addEventListener("dragleave", ev => { if (hasFiles(ev) && --depth <= 0) { depth = 0; $("#drop").hidden = true; } });
  window.addEventListener("dragover", ev => { if (hasFiles(ev)) ev.preventDefault(); });
  window.addEventListener("drop", async ev => {
    if (!hasFiles(ev)) return;
    ev.preventDefault();
    depth = 0; $("#drop").hidden = true;
    const f = ev.dataTransfer.files[0];
    if (!f || modalClose || !(await guardUnsaved())) return;
    try { await loadText(await f.text(), {name: f.name}); }
    catch (e) { errorDialog("Cannot open " + f.name, e.message); }
  });

  window.addEventListener("beforeunload", ev => {      // browser tab only; the application window asks itself
    if (!DESKTOP && doc.dirty) { ev.preventDefault(); ev.returnValue = ""; }
  });
}

async function init() {
  wire();
  if (DESKTOP) {
    desk = await bridgeReady();
    if (!desk) status("The connection to the program window did not start - files are saved as downloads.", true);
  }
  const ex = await api("/api/examples");
  exampleNames = ex.examples;
  appVersion = ex.version ? "v" + ex.version : "";
  $("#ver").textContent = appVersion;

  const state = desk ? await call("get_state") : {settings: localState(), startup: null};
  const s = state.settings || {};
  logPath = state.log || "";
  theme = s.theme === "light" || s.theme === "dark" ? s.theme : null;
  applyTheme();
  setPane(s.pane_width || PANE_DEFAULT);
  recent = s.recent || [];

  let loaded = false;
  if (state.startup) {                                   // model file given on the command line
    try {
      if (state.startup.error) throw new Error(state.startup.error);
      await loadText(state.startup.text, state.startup);
      loaded = true;
    } catch (e) { errorDialog("Cannot open the model file", e.message); }
  }
  const ses = s.session;
  if (!loaded && ses && ses.ui && ses.ui.sup && ses.ui.spans) {      // continue the last session
    try {
      load(uiToModel(ses.ui), {path: ses.path, name: ses.name});
      if (ses.dirty) { setDoc({dirty: true}); status("Unsaved changes from the last session were restored"); }
      loaded = true;
    } catch (e) { loaded = false; }
  }
  if (!loaded && ses && ses.path && desk) {
    try { const r = await call("read_model", ses.path); await loadText(r.text, r); loaded = true; } catch (e) { loaded = false; }
  }
  if (!loaded) load((await api("/api/example?name=" + encodeURIComponent(exampleNames[0]))).model, null);
  window.ptApp = {cmd, selfCheck};
}

// Exercises the window from the inside (ptconcrete.exe --window-test): bridge, an input change
// through a select box, live preview and a full analysis. The result is read by desktop.py.
async function selfCheck() {
  const out = {ok: false, desktop: DESKTOP, bridge: !!desk, steps: []};
  try {
    if (DESKTOP && !desk) throw new Error("the desktop bridge is missing");
    if (desk) {
      await call("save_state", {pane_width: 456});
      if ((await call("get_state")).settings.pane_width !== 456) throw new Error("settings round trip failed");
      out.steps.push("settings");
    }
    const sel = document.querySelector('select[data-p="project.code"]');
    sel.value = sel.value === "EC2-2004" ? "ACI318-19" : "EC2-2004";
    sel.dispatchEvent(new Event("change", {bubbles: true}));
    if (!doc.dirty) throw new Error("an edit did not mark the model as modified");
    await preview();
    if ($("#preview").classList.contains("stale") || !$("#preview svg")) throw new Error("the preview was not drawn");
    out.steps.push("select + preview");
    await run();
    if (!lastReport) throw new Error("the analysis produced no report");
    out.checks = lastReport.summary.n;
    out.steps.push("analysis");
    out.ok = true;
  } catch (e) { out.error = e.message; }
  window.__ptSelfCheck = JSON.stringify(out);
}

init().catch(e => {
  message("<b>ptconcrete could not start:</b> " + esc(e.message), "err");
  status("ptconcrete could not start: " + e.message, true);
});
})();
