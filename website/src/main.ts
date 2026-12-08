import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

interface Case { id: string; setting: string; claim_ids: string[]; facts: [string, string][] }
interface Ruler { margin: string; observed: string; observed_low: string; observed_high: string; control_mean: string; control_sd: string; paper_change: string }

const PREFS_KEY = "team-size-disruption-prefs";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

function el<K extends keyof HTMLElementTagNameMap>(tag: K, attrs: Record<string, string> = {}, text?: string): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (text !== undefined) node.textContent = text;
  return node;
}

function caseCard(c: Case, data: StudyData, role: string): HTMLElement {
  const card = el("article", { class: "case-card", "data-case": c.id });
  card.append(el("p", { class: "muted" }, role), el("h3", {}, c.setting));
  const dl = el("dl", { class: "pair-list" });
  for (const [label, value] of c.facts) dl.append(el("dt", {}, label), el("dd", { class: "fig" }, value));
  card.append(dl);
  for (const id of c.claim_ids) {
    const claim = data.claims.find((x) => x.id === id) as { id: string; text: string; label?: string } | undefined;
    if (claim) card.append(el("p", { class: "claim" }, `${claim.id}: ${claim.text} Evidence: ${claim.label ?? "see claims"}.`));
  }
  return card;
}

const SVG = "http://www.w3.org/2000/svg";
function svgEl(tag: string, attrs: Record<string, string | number>, text?: string): SVGElement {
  const node = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  if (text !== undefined) node.textContent = text;
  return node;
}

function drawRuler(r: Ruler): void {
  const host = document.querySelector<HTMLElement>("#ruler")!;
  const m = Number(r.margin);
  const span = m * 1.25;
  const W = 720, left = 260, right = 24, plotW = W - left - right;
  const x = (v: number) => left + ((v + span) / (2 * span)) * plotW;
  const rows: { label: string; y: number }[] = [
    { label: "Our change, 95% interval", y: 56 },
    { label: "Shuffled team size, mean ± SD", y: 104 },
    { label: "Paper's reported change", y: 152 },
  ];
  const svg = svgEl("svg", { viewBox: `0 0 ${W} 216`, role: "img", "aria-labelledby": "ruler-title" });
  svg.append(svgEl("title", { id: "ruler-title" }, `Change in slope from 1 to 7 years. Ours ${r.observed}, interval ${r.observed_low} to ${r.observed_high}. Shuffled control ${r.control_mean}, SD ${r.control_sd}. Paper ${r.paper_change}. Equivalence margin ${r.margin} either side of 0.`));
  svg.append(svgEl("rect", { x: x(-m), y: 24, width: x(m) - x(-m), height: 152, class: "band" }));
  svg.append(svgEl("line", { x1: x(0), x2: x(0), y1: 20, y2: 180, class: "zero" }));
  for (const row of rows) {
    svg.append(svgEl("text", { x: 0, y: row.y + 5, class: "row-label" }, row.label));
    svg.append(svgEl("line", { x1: left, x2: W - right, y1: row.y, y2: row.y, class: "rule" }));
  }
  const lo = Number(r.observed_low), hi = Number(r.observed_high), ob = Number(r.observed);
  svg.append(svgEl("rect", { x: x(lo), y: rows[0].y - 6, width: x(hi) - x(lo), height: 12, rx: 2, class: "ours" }));
  svg.append(svgEl("circle", { cx: x(ob), cy: rows[0].y, r: 7, class: "ours-dot" }));
  const cm = Number(r.control_mean), cs = Number(r.control_sd);
  svg.append(svgEl("rect", { x: x(cm - cs), y: rows[1].y - 4, width: x(cm + cs) - x(cm - cs), height: 8, rx: 2, class: "neutral" }));
  svg.append(svgEl("circle", { cx: x(cm), cy: rows[1].y, r: 5, class: "neutral-dot" }));
  const pc = Number(r.paper_change);
  svg.append(svgEl("line", { x1: x(pc), x2: x(pc), y1: rows[2].y - 10, y2: rows[2].y + 10, class: "tick" }));
  const axisY = 200;
  for (const [v, t] of [[-m, `-${r.margin}`], [0, "0"], [m, r.margin]] as [number, string][]) {
    svg.append(svgEl("text", { x: x(v), y: axisY, class: "axis", "text-anchor": "middle" }, t));
  }
  host.replaceChildren(svg);
  document.querySelector("#ruler-text")!.textContent =
    `Pale band: the equivalence margin of ${r.margin} either side of 0, which is also our minimum detectable effect. Green bar: our paired change ${r.observed} with its 95% interval ${r.observed_low} to ${r.observed_high}. Grey bar: the shuffled-team-size control, mean ${r.control_mean} plus or minus one SD of ${r.control_sd}. Tick: the paper's reported change ${r.paper_change}, measured across cohorts over a longer span.`;
}

function render(data: StudyData): void {
  const cases = data.cases as Case[];
  const ruler = data.ruler as Ruler;
  const ids = cases.map((c) => c.id);
  const prefs = readPrefs(PREFS_KEY, { selected: "paired-1y", compare: "paired-7y" });
  let selected = ids.includes(prefs.selected) ? prefs.selected : "paired-1y";
  let compare = ids.includes(prefs.compare) ? prefs.compare : "paired-7y";

  const list = document.querySelector<HTMLElement>("#case-list")!;
  const select = document.querySelector<HTMLSelectElement>("#compare-with")!;
  const detail = document.querySelector<HTMLElement>("#case-detail")!;
  list.replaceChildren();
  select.replaceChildren();
  for (const c of cases) {
    const b = el("button", { type: "button", "data-case": c.id, "aria-pressed": "false" }, c.setting);
    b.addEventListener("click", () => { selected = c.id; update(); });
    list.append(b);
    select.append(el("option", { value: c.id }, c.setting));
  }
  select.addEventListener("change", () => { compare = select.value; update(); });

  function update(): void {
    const a = cases.find((c) => c.id === selected)!;
    const b = cases.find((c) => c.id === compare)!;
    list.querySelectorAll("button").forEach((btn) => btn.setAttribute("aria-pressed", String(btn.dataset.case === selected)));
    select.value = compare;
    detail.replaceChildren(caseCard(a, data, "Selected setting"), caseCard(b, data, "Compared with"));
    writePrefs(PREFS_KEY, { selected, compare });
  }
  update();

  const first = cases[0], second = cases[1];
  document.querySelector("#saved-example")!.textContent =
    `Saved example: ${first.setting}, slope ${first.facts[1][1]}; ${second.setting}, slope ${second.facts[1][1]}.`;

  const playstate = document.querySelector<HTMLElement>("#playstate")!;
  const playBtn = document.querySelector<HTMLButtonElement>("#play")!;
  const pauseBtn = document.querySelector<HTMLButtonElement>("#pause")!;
  const resetBtn = document.querySelector<HTMLButtonElement>("#reset")!;
  const playback = new Playback(cases.length, 1200, (i) => { selected = cases[i].id; update(); }, (s) => { playstate.textContent = s; });
  const syncMotion = () => { playBtn.hidden = reducedMotion.matches; pauseBtn.hidden = reducedMotion.matches; };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  playBtn.addEventListener("click", () => playback.play());
  pauseBtn.addEventListener("click", () => playback.pause());
  resetBtn.addEventListener("click", () => playback.reset());

  document.querySelector("#export")!.addEventListener("click", () => {
    const a = cases.find((c) => c.id === selected)!;
    const b = cases.find((c) => c.id === compare)!;
    const claimIds = [...new Set([...a.claim_ids, ...b.claim_ids])];
    downloadJson(`team-size-disruption-comparison-${a.id}-vs-${b.id}.json`, { kind: "setting comparison", selected: a, compared_with: b }, data, claimIds);
  });

  const claimsList = document.querySelector<HTMLElement>("#claims-list")!;
  const ul = el("ul");
  for (const c of data.claims as { id: string; text: string; label?: string }[]) ul.append(el("li", {}, `${c.id} (${c.label}): ${c.text}`));
  claimsList.replaceChildren(ul);

  drawRuler(ruler);
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.cases) || typeof data.ruler !== "object") throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
