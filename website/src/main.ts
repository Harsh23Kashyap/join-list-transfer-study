import "@fontsource-variable/albert-sans";
import "@fontsource-variable/besley";
import "./base.css";
import "./style.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface Query {
  bench: "job" | "tpch"; query: string; cluster: string;
  probes_hj: number; probes_ttj: number; probes_ttj_no_list: number; list_size: number; root_tuples: number;
  r: number | null; m: number; ms_with_list: number; ms_without_list: number; ms_hj: number;
  helps: boolean; keep: boolean; probe: boolean; tipping: boolean; tipping_rev: boolean;
}
type Bench = "all" | "job" | "tpch";
type RuleKey = "keep" | "probe" | "tipping" | "tipping_rev";
interface Prefs { bench: Bench; selected: string; page: number }

const PREFS_KEY = "treetracker-bench";
const PAGE_SIZE = window.matchMedia("(min-width: 1024px)").matches ? 24 : 8;
const BENCH_NAME = { job: "JOB", tpch: "TPC-H" } as const;
const RULES: { key: RuleKey; name: string; claim: string }[] = [
  { key: "keep", name: "Always keep the list", claim: "C1" },
  { key: "probe", name: "Probe rule (R2)", claim: "C2" },
  { key: "tipping", name: "Tipping point, Section 6.2 reading", claim: "C3" },
  { key: "tipping_rev", name: "Tipping point, other reading", claim: "C15" },
];

const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;
const status = $("#status");
const errorBox = $("#error");
const app = $("#app");
const nf = new Intl.NumberFormat("en-US");
const nf1 = new Intl.NumberFormat("en-US", { maximumFractionDigits: 1, minimumFractionDigits: 1 });
const nf2 = new Intl.NumberFormat("en-US", { maximumFractionDigits: 2, minimumFractionDigits: 2 });

const id = (q: Query) => `${q.bench}:${q.query}`;
const label = (q: Query) => `${BENCH_NAME[q.bench]} ${q.bench === "tpch" ? "Q" + q.query : q.query}`;
const right = (q: Query, k: RuleKey) => q[k] === q.helps;

function cells(host: Element, items: string[]): void {
  host.replaceChildren(...items.map((c) => { const i = document.createElement("i"); i.className = c; return i; }));
}

function drawStatic(qs: Query[]): void {
  // SSB counts are claim C7's display values (6 of 13 faster, 7 slower); the JOB and TPC-H strips are the measured labels.
  cells($("#strip-ssb"), [...Array(6).fill("h"), ...Array(7).fill("s")]);
  for (const bench of ["job", "tpch"] as const) {
    const order = qs.filter((q) => q.bench === bench).sort((a, b) => Number(b.helps) - Number(a.helps));
    cells($(`#strip-${bench}`), order.map((q) => (q.helps ? "h" : "s")));
  }
  const ledger = [...qs].sort((a, b) => (a.bench === b.bench ? a.m - b.m : a.bench === "job" ? -1 : 1));
  document.querySelectorAll<HTMLElement>(".ledger__cells").forEach((row) => {
    const k = row.dataset.row as "truth" | RuleKey;
    cells(row, ledger.map((q) => (k === "truth" ? (q.helps ? "h" : "s") : right(q, k) ? "r" : "w")));
  });
}

function render(data: StudyData): void {
  const qs = data.queries as Query[];
  drawStatic(qs);
  const byId = new Map(qs.map((q) => [id(q), q]));
  const saved = readPrefs<Prefs>(PREFS_KEY, { bench: "all", selected: "", page: 0 });
  const prefs: Prefs = {
    bench: (["all", "job", "tpch"] as const).includes(saved.bench) ? saved.bench : "all",
    selected: typeof saved.selected === "string" && byId.has(saved.selected) ? saved.selected : id(qs[0]),
    page: Number.isInteger(saved.page) && saved.page >= 0 ? saved.page : 0,
  };
  const list = $("#query-list");
  const detail = $("#detail");
  const prev = $<HTMLButtonElement>("#prev");
  const next = $<HTMLButtonElement>("#next");
  const tabs = [...document.querySelectorAll<HTMLButtonElement>(".seg__tab")];

  const filtered = () => qs.filter((q) => prefs.bench === "all" || q.bench === prefs.bench);
  const pages = () => Math.max(1, Math.ceil(filtered().length / PAGE_SIZE));
  const save = () => writePrefs(PREFS_KEY, prefs);

  function drawList(): void {
    const all = filtered();
    prefs.page = Math.min(prefs.page, pages() - 1);
    const slice = all.slice(prefs.page * PAGE_SIZE, prefs.page * PAGE_SIZE + PAGE_SIZE);
    if (slice.length && !slice.some((q) => id(q) === prefs.selected)) {
      prefs.selected = id(slice[0]);
      save();
      drawDetail();
    }
    if (!slice.length) {
      const p = document.createElement("p");
      p.className = "empty";
      p.textContent = "No held-out query matches this filter. Choose All benchmarks.";
      list.replaceChildren(p);
    } else {
      list.replaceChildren(...slice.map((q) => {
        const b = document.createElement("button");
        b.type = "button";
        b.className = "qrow";
        b.dataset.id = id(q);
        b.setAttribute("aria-pressed", String(prefs.selected === id(q)));
        const marks = RULES.map((r) => `<i class="${right(q, r.key) ? "r" : "w"}"></i>`).join("");
        const verdicts = RULES.map((r) => `${r.name} ${right(q, r.key) ? "right" : "wrong"}`).join(", ");
        b.innerHTML = `<span class="qrow__name">${label(q)}</span><span class="qrow__meta">${q.helps ? "Faster with the list" : "Faster without the list"}</span><span class="qrow__marks" role="img" aria-label="${verdicts}">${marks}</span>`;
        b.addEventListener("click", () => select(id(q)));
        return b;
      }));
    }
    prev.disabled = prefs.page === 0;
    next.disabled = prefs.page >= pages() - 1;
    $("#page-status").textContent = `Page ${prefs.page + 1} of ${pages()}, ${all.length} queries`;
    tabs.forEach((t) => {
      const on = t.dataset.bench === prefs.bench;
      t.setAttribute("aria-selected", String(on));
      t.tabIndex = on ? 0 : -1;
    });
  }

  function drawDetail(): void {
    const q = byId.get(prefs.selected);
    if (!q) {
      detail.innerHTML = `<div class="sheet"><p class="sheet__sub">Choose a query from the list to read its counters, timings and the four rules' choices.</p></div>`;
      return;
    }
    const max = Math.max(q.probes_hj, q.probes_ttj_no_list, q.probes_ttj, 1);
    const bar = (name: string, v: number, cls = "") =>
      `<div class="pbar ${cls}"><span>${name}: ${nf.format(v)}</span><span class="pbar__track"><span class="pbar__fill" style="width:${(100 * v) / max}%"></span></span></div>`;
    const rows = RULES.map((r) => {
      const cond = r.key === "keep" ? "Keep it on every query" : r.key === "probe"
        ? `Keep it when probes saved per root tuple reach ${data.rules.probe_kappa}`
        : r.key === "tipping" ? `Keep it when each element removes at least ${data.rules.tipping_tau} tuples`
        : `Keep it when each element removes fewer than ${data.rules.tipping_tau} tuples`;
      const ok = right(q, r.key);
      return `<tr><th scope="row">${r.name}</th><td>${cond}</td><td>${q[r.key] ? "Keep" : "Drop"}</td><td><span class="verdict ${ok ? "verdict--right" : "verdict--wrong"}">${ok ? "Faster variant" : "Slower variant"}</span></td></tr>`;
    }).join("");
    detail.innerHTML = `
      <article class="sheet" aria-labelledby="sheet-h">
        <div class="sheet__head">
          <h3 id="sheet-h">${label(q)}</h3>
          <p class="sheet__sub">Cluster ${q.cluster.replace("job:", "JOB template ").replace("tpch:", "TPC-H query ")}. ${q.helps ? "The no-good list made TTJ faster on this query." : "The no-good list made TTJ slower on this query."}</p>
        </div>
        <div class="probe-bars" role="img" aria-label="Hash probes: hash join ${nf.format(q.probes_hj)}, TTJ without the list ${nf.format(q.probes_ttj_no_list)}, TTJ ${nf.format(q.probes_ttj)}">
          ${bar("Hash join", q.probes_hj)}${bar("TTJ without the list", q.probes_ttj_no_list)}${bar("TTJ with the list", q.probes_ttj, "pbar--ttj")}
        </div>
        <dl class="ev">
          <dt>No-good list size</dt><dd>${nf.format(q.list_size)}</dd>
          <dt>Root tuples</dt><dd>${nf.format(q.root_tuples)}</dd>
          <dt>Probes saved per root tuple</dt><dd>${nf2.format(q.m)}</dd>
          <dt>Tuples removed per list element</dt><dd>${q.r === null ? "empty list" : nf1.format(q.r)}</dd>
          <dt>Time with the list</dt><dd>${nf1.format(q.ms_with_list)} ms</dd>
          <dt>Time without the list</dt><dd>${nf1.format(q.ms_without_list)} ms</dd>
          <dt>Time for hash join</dt><dd>${nf1.format(q.ms_hj)} ms</dd>
        </dl>
        <div class="scroll-region" role="region" aria-label="The four rules on ${label(q)}" tabindex="0">
          <table class="rules"><caption class="sr-only">What each rule chooses for ${label(q)}</caption>
            <thead><tr><th scope="col">Rule</th><th scope="col">Condition</th><th scope="col">Choice</th><th scope="col">Result</th></tr></thead>
            <tbody>${rows}</tbody></table>
        </div>
        <div class="export">
          <button id="export" class="btn btn--secondary" type="button"><span class="ic" aria-hidden="true"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 15V3"/><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5"/></svg></span>Download the decision record</button>
          <p class="export__status" id="export-status" role="status"></p>
        </div>
        <p class="sheet__sub">Released timings and counters at commit ${data.source.commit.slice(0, 7)}. Evidence: released-output replay.</p>
      </article>`;
    $("#export").addEventListener("click", () => exportRecord(q));
  }

  function exportRecord(q: Query): void {
    const file = `treetracker-decision-${q.bench}-${q.query}.json`;
    const decisions = Object.fromEntries(RULES.map((r) => [r.key, { keep: q[r.key], picked_faster: right(q, r.key) }]));
    const ledger = Object.fromEntries(RULES.map((r) => [r.key, qs.filter((x) => right(x, r.key)).length]));
    downloadJson(file, {
      kind: "treetracker-decision-record",
      source: data.source,
      query: { bench: q.bench, query: q.query, cluster: q.cluster },
      evidence: {
        probes_hj: q.probes_hj, probes_ttj: q.probes_ttj, probes_ttj_no_list: q.probes_ttj_no_list,
        list_size: q.list_size, root_tuples: q.root_tuples, r: q.r, m: q.m,
        ms_with_list: q.ms_with_list, ms_without_list: q.ms_without_list, ms_hj: q.ms_hj,
      },
      faster_variant: q.helps ? "with_list" : "without_list",
      rules: data.rules,
      decisions,
      ledger: { n: qs.length, correct: ledger },
    }, data, ["C1", "C2", "C3", "C15", "C6"]);
    $("#export-status").textContent = `Saved ${file}`;
  }

  function select(key: string, focus = false, fromPlayback = false): void {
    if (!fromPlayback) playback.pause();
    prefs.selected = key;
    const pos = filtered().findIndex((q) => id(q) === key);
    if (pos >= 0) prefs.page = Math.floor(pos / PAGE_SIZE);
    save();
    drawList();
    drawDetail();
    if (focus) list.querySelector<HTMLButtonElement>(`[data-id="${key}"]`)?.focus();
  }

  tabs.forEach((t, i) => {
    t.addEventListener("click", () => { prefs.bench = t.dataset.bench as Bench; prefs.page = 0; save(); playback.reset(); drawList(); });
    t.addEventListener("keydown", (e) => {
      const step = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
      const target = e.key === "Home" ? 0 : e.key === "End" ? tabs.length - 1 : step ? (i + step + tabs.length) % tabs.length : -1;
      if (target < 0) return;
      e.preventDefault();
      tabs[target].focus();
      tabs[target].click();
    });
  });
  prev.addEventListener("click", () => { playback.pause(); prefs.page = Math.max(0, prefs.page - 1); save(); drawList(); });
  next.addEventListener("click", () => { playback.pause(); prefs.page = Math.min(pages() - 1, prefs.page + 1); save(); drawList(); });

  const play = $<HTMLButtonElement>("#play");
  const pause = $<HTMLButtonElement>("#pause");
  const playstate = $("#playstate");
  const playback = new Playback(126, 900, (i) => {
    const all = filtered();
    if (all.length) select(id(all[Math.min(i, all.length - 1)]), false, true);
  }, (s) => {
    playstate.textContent = s;
    play.hidden = s === "playing" || reducedMotion.matches;
    pause.hidden = s !== "playing";
  });
  const syncReduced = () => { play.hidden = reducedMotion.matches || !pause.hidden; };
  reducedMotion.addEventListener("change", syncReduced);
  syncReduced();
  play.addEventListener("click", () => {
    const all = filtered();
    playback.setSteps(all.length);
    const index = all.findIndex((q) => id(q) === prefs.selected);
    playback.jump(playstate.textContent === "done" ? 0 : Math.max(0, index));
    playback.play();
  });
  pause.addEventListener("click", () => playback.pause());
  $("#reset").addEventListener("click", () => playback.reset());

  const selectedIndex = filtered().findIndex((q) => id(q) === prefs.selected);
  prefs.page = Math.max(0, Math.floor(selectedIndex / PAGE_SIZE));
  drawList();
  drawDetail();
}

let rendered = false;

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading the saved results";
  errorBox.hidden = true;
  app.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.queries) || data.queries.length === 0) throw new Error("no queries");
    if (!rendered) render(data);
    rendered = true;
    app.hidden = false;
    app.setAttribute("data-ready", "");
    document.documentElement.dataset.ready = "1";
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
