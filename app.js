// The explorer's code, kept out of index.html so the page's Content
// Security Policy can allow scripts from this site only.
(() => {
const M = window.CORPUS, D = M.docs;
const MONTHS = []; for (let y = 2019, m = 12; y < 2023 || (y === 2023 && m <= 5); m++) { if (m > 12) { m = 1; y++ } if (y === 2023 && m > 5) break; MONTHS.push(`${y}-${String(m).padStart(2, "0")}`) }
const LANGS = [...new Set(D.flatMap(d => d.langs))].sort();
const MN = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
const fmtM = m => `${MN[+m.slice(5) - 1]} ${m.slice(0, 4)}`;
const fmtN = n => n.toLocaleString("en-US");
// Month on the chart, label, checked date, agency, and the archived federal page that
// states the date (issue #35).
const EVENTS = [
  ["2020-01", "Health emergency declared", "2020-01-31", "HHS", "https://web.archive.org/web/20200201011714/https://www.phe.gov/emergency/news/healthactions/phe/Pages/2019-nCoV.aspx"],
  ["2020-03", "National emergency", "2020-03-13", "White House", "https://web.archive.org/web/20200313234554/https://www.whitehouse.gov/presidential-actions/proclamation-declaring-national-emergency-concerning-novel-coronavirus-disease-covid-19-outbreak/"],
  ["2020-03", "CARES Act", "2020-03-27", "White House", "https://web.archive.org/web/20200327223027/https://www.whitehouse.gov/briefings-statements/remarks-president-trump-signing-h-r-748-cares-act/"],
  ["2020-04", "Cloth face coverings", "2020-04-03", "CDC", "https://web.archive.org/web/20200403221424/https://www.cdc.gov/coronavirus/2019-ncov/prevent-getting-sick/cloth-face-cover.html"],
  ["2020-12", "First vaccine approved", "2020-12-11", "FDA", "https://web.archive.org/web/20201212024036/https://www.fda.gov/news-events/press-announcements/fda-takes-key-action-fight-against-covid-19-issuing-emergency-use-authorization-first-covid-19"],
  ["2021-01", "Biden COVID plan", "2021-01-21", "White House", "https://web.archive.org/web/20210121195701/https://www.whitehouse.gov/wp-content/uploads/2021/01/National-Strategy-for-the-COVID-19-Response-and-Pandemic-Preparedness.pdf"],
  ["2021-03", "American Rescue Plan", "2021-03-11", "White House", "https://web.archive.org/web/20210311200044/https://www.whitehouse.gov/briefing-room/legislation/2021/03/11/bill-signing-h-r-1319/"],
  ["2021-05", "Masks off if vaccinated", "2021-05-13", "CDC", "https://web.archive.org/web/20210514142355/https://www.cdc.gov/coronavirus/2019-ncov/vaccines/fully-vaccinated-guidance.html"],
  ["2021-07", "Masks back indoors", "2021-07-27", "CDC", "https://web.archive.org/web/20210727195203/https://www.cdc.gov/coronavirus/2019-ncov/vaccines/fully-vaccinated-guidance.html"],
  ["2021-12", "Isolation shortened", "2021-12-27", "CDC", "https://web.archive.org/web/20211227214551/https://www.cdc.gov/media/releases/2021/s1227-isolation-quarantine-guidance.html"],
  ["2022-01", "COVIDtests.gov opens", "2022-01-18", "White House", "https://web.archive.org/web/20220119041020/https://www.covidtests.gov/"],
  ["2022-08", "New CDC advice", "2022-08-11", "CDC", "https://web.archive.org/web/20220811200901/https://www.cdc.gov/media/releases/2022/p0811-covid-guidance.html"],
  ["2023-04", "National emergency ends", "2023-04-10", "White House", "https://web.archive.org/web/20230410221548/https://www.whitehouse.gov/briefing-room/legislation/2023/04/10/bill-signed-h-j-res-7/"],
  ["2023-05", "Health emergency ends", "2023-05-11", "HHS", "https://web.archive.org/web/20230510005337/https://www.hhs.gov/about/news/2023/05/09/fact-sheet-end-of-the-covid-19-public-health-emergency.html"]];
const COMPARE = "https://wayback-labs.sf.archive.org/wayback-changes/compare/";
const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);

/* ---- documents ---- */
const st = { agency: new Set(), type: new Set(), topic: new Set(), translated: false, lang: "", month: null, q: "", sort: "", shown: 60 };
// The data comes oldest first (month, agency, title). Each other order is sorted once, when first asked for.
// Titles sort by their first letter or digit, so "¿Se siente enfermo?" files under S.
const coll = new Intl.Collator("en", { sensitivity: "base", numeric: true });
const tkey = d => d._t ??= d.title.replace(/^[^\p{L}\p{N}]+/u, "");
const byTitle = (a, b) => coll.compare(tkey(a), tkey(b));
const SORTS = { "": null,
  newest: (a, b) => (b.day || b.month).localeCompare(a.day || a.month) || byTitle(a, b),
  title: (a, b) => byTitle(a, b) || a.month.localeCompare(b.month),
  agency: (a, b) => a.agency.localeCompare(b.agency) || a.month.localeCompare(b.month) || byTitle(a, b) };
const sorted = {};
const ordered = () => st.sort ? (sorted[st.sort] ??= [...D].sort(SORTS[st.sort])) : D;
const typeOf = d => d.type;
function match(d, skip) {
  if (skip !== "agency" && st.agency.size && !st.agency.has(d.agency)) return false;
  if (skip !== "type" && st.type.size && !st.type.has(typeOf(d))) return false;
  // A document can have several topics; any one ticked is enough.
  if (skip !== "topic" && st.topic.size && !(d.topics || []).some(t => st.topic.has(t))) return false;
  if (skip !== "translated" && st.translated && !d.langs.length) return false;
  if (skip !== "lang" && st.lang && !d.langs.includes(st.lang)) return false;
  if (skip !== "month" && st.month && d.month !== st.month) return false;
  if (st.q) { const t = (d.title + " " + d.langs.join(" ")).toLowerCase(); if (!st.q.split(/\s+/).every(w => t.includes(w))) return false }
  return true;
}
// values(d) gives one value, or a list of them (topics).
function facet(title, key, values) {
  const each = d => [].concat(values(d) ?? []);
  const counts = {}; D.forEach(d => { if (match(d, key)) each(d).forEach(v => counts[v] = (counts[v] || 0) + 1) });
  // "Other document" is what no rule could name (#41), so it goes last whatever its count.
  const last = v => v === "Other document";
  const all = [...new Set(D.flatMap(each))].sort((a, b) => last(a) - last(b) || (counts[b] || 0) - (counts[a] || 0));
  return `<div class="facet"><h2>${title}</h2>${all.map(v => `<label><span><input type="checkbox" id="f-${key}-${esc(v).replace(/\W/g, "")}" data-k="${key}" value="${esc(v)}" ${st[key].has(v) ? "checked" : ""}> ${esc(v)}</span><span>${fmtN(counts[v] || 0)}</span></label>`).join("")}</div>`;
}
// One language at a time, from a menu: CDC published in 42, too many for checkboxes.
// Counts follow the other filters; the chosen language stays listed even at 0.
function langPick() {
  const counts = {}; D.forEach(d => { if (match(d, "lang")) d.langs.forEach(l => counts[l] = (counts[l] || 0) + 1) });
  const ls = LANGS.filter(l => counts[l] || l === st.lang).sort((a, b) => (counts[b] || 0) - (counts[a] || 0) || a.localeCompare(b));
  return `<div class="lang-pick"><label for="f-lang">Published in</label><select id="f-lang" data-k="lang"><option value="">Any language</option>${ls.map(l => `<option value="${esc(l)}"${l === st.lang ? " selected" : ""}>${esc(l)} (${fmtN(counts[l] || 0)})</option>`).join("")}</select></div>`;
}
function renderFacets() {
  const tr = D.filter(d => match(d, "translated") && d.langs.length).length;
  const agency = facet("Agency", "agency", d => d.agency), type = facet("Document type", "type", typeOf),
    topic = facet("Topic", "topic", d => d.topics),
    langs = `<div class="facet"><h2>Languages</h2><label><span><input type="checkbox" id="f-tr" data-k="translated" ${st.translated ? "checked" : ""}> Has translations</span><span>${fmtN(tr)}</span></label>${langPick()}</div>`;
  // The Overview leaves out Document type; the list has every filter. Ids differ so each copy can take focus back.
  document.getElementById("facets").innerHTML = agency + topic + langs;
  document.getElementById("facets-b").innerHTML = (agency + topic + type + langs).replace(/(id|for)="f-/g, '$1="b-f-');
}
// Rows of event labels above the bars. Five: the events from Dec 2020 to Jul 2021
// are close enough that each label needs its own row to keep the marker lines clear.
const EV_ROWS = 5;
const labelWidth = (() => { const c = document.createElement("canvas").getContext("2d");
  return t => { c.font = `600 10px ${getComputedStyle(document.body).fontFamily}`; return c.measureText(t).width } })();
function renderHist() {
  // Federal Register notices ("nc") are listed but not counted in the chart (#38).
  const counts = MONTHS.map(m => D.filter(d => d.month === m && !d.nc && match(d, "month")).length);
  const max = Math.max(1, ...counts), W = 1000, L = 40, R = 10, T = 14 + EV_ROWS * 13, B = T + 146, bw = (W - L - R) / MONTHS.length;
  const nice = max > 200 ? 100 : max > 50 ? 25 : max > 20 ? 10 : 5, top = Math.ceil(max / nice) * nice, y = v => B - (v / top) * (B - T);
  let s = "";
  for (let v = 0; v <= top; v += nice) s += `<line class="grid" x1="${L}" x2="${W - R}" y1="${y(v)}" y2="${y(v)}"/><text class="axis" x="${L - 6}" y="${y(v) + 4}" text-anchor="end">${v}</text>`;
  counts.forEach((c, i) => {
    const m = MONTHS[i], x = L + i * bw + 1;
    s += `<rect class="bar${st.month === m ? " sel" : ""}" data-m="${m}" x="${x}" y="${y(c)}" width="${bw - 2}" height="${B - y(c)}"><title>${fmtM(m)}: ${c}</title></rect>`;
    // Years at each January only. Dec 2019 had a "Dec" label, which read as "Dec 2020" beside the 2020.
    if (m.endsWith("-01")) s += `<text class="axis" x="${x}" y="${B + 16}">${m.slice(0, 4)}</text>`;
  });
  // Each event label takes the first row, and side of its marker, where its text
  // clears the other labels and no event's marker line runs through it. Widths
  // are measured in the label font.
  const placed = [];
  EVENTS.forEach(([m, label]) => {
    const i = MONTHS.indexOf(m); if (i < 0) return;
    const x = L + i * bw + bw / 2, w = labelWidth(label);
    const clashes = (r, a, b) => placed.filter(p => p.r === r ? p.a < b + 6 && a < p.b + 6
      : p.r < r ? p.x > a - 4 && p.x < b + 4 : x > p.a - 4 && x < p.b + 4).length;
    const options = [];
    for (let r = 0; r < EV_ROWS; r++) for (const left of [false, true]) {
      const a = left ? x - 5 - w : x + 5, b = left ? x - 5 : x + 5 + w;
      if (a >= 0 && b <= W) options.push({ r, left, a, b, n: clashes(r, a, b) });
    }
    const o = options.find(o => !o.n) || options.reduce((p, q) => q.n < p.n ? q : p);
    placed.push({ r: o.r, a: o.a, b: o.b, x });
    const ly = 12 + o.r * 13;
    s += `<g class="ev"><line x1="${x}" x2="${x}" y1="${ly + 3}" y2="${B}"/><circle cx="${x}" cy="${ly}" r="3"/><text x="${o.left ? x - 5 : x + 5}" y="${ly + 3.5}"${o.left ? ` text-anchor="end"` : ""}>${esc(label)}</text></g>`;
  });
  const svg = document.getElementById("hist"); svg.innerHTML = s;
  svg.querySelectorAll(".bar").forEach(b => b.onclick = () => { st.month = st.month === b.dataset.m ? null : b.dataset.m; st.shown = 60; render() });
  document.getElementById("h-total").textContent = fmtN(counts.reduce((a, b) => a + b, 0));
  // The same filter as the bars, for the keyboard and as the chart's data in text.
  const pick = document.getElementById("month");
  pick.innerHTML = `<option value="">All months</option>` + MONTHS.map((m, i) => `<option value="${m}">${fmtM(m)} (${fmtN(counts[i])})</option>`).join("");
  pick.value = st.month || "";
}
// With a month picked, the chart becomes that month: its documents by topic,
// across the full width, each topic a button that filters by it (#69).
function renderMonth() {
  const svg = document.getElementById("hist"), mv = document.getElementById("mview");
  // An <svg> ignores the hidden attribute, so the chart is hidden by its style.
  svg.style.display = st.month ? "none" : ""; mv.hidden = !st.month;
  if (!st.month) return;
  const inMonth = D.filter(d => d.month === st.month && !d.nc && match(d, "topic"));
  const counts = {}; let none = 0;
  inMonth.forEach(d => (d.topics && d.topics.length) ? d.topics.forEach(t => counts[t] = (counts[t] || 0) + 1) : none++);
  const topics = [...TOPICS].sort((a, b) => (counts[b] || 0) - (counts[a] || 0) || a.localeCompare(b));
  const max = Math.max(1, none, ...Object.values(counts));
  const i = MONTHS.indexOf(st.month), shown = D.filter(d => d.month === st.month && !d.nc && match(d)).length;
  const evs = EVENTS.filter(([m]) => m === st.month).map(([, label]) => label);
  const row = (name, n, pressed, cls = "") => `<li${cls ? ` class="${cls}"` : ""}><button type="button"${cls ? " disabled" : ` data-topic="${esc(name)}" aria-pressed="${pressed}"`}>`
    + `<span class="tname">${esc(name)}</span><span class="tbar" style="width:${(n / max * 100).toFixed(1)}%"></span><span class="tnum">${fmtN(n)}</span></button></li>`;
  mv.innerHTML = `<div class="mhead"><button type="button" class="back" id="m-back">← All months</button>`
    + `<h2>${fmtM(st.month)}</h2><span class="sub">${fmtN(inMonth.length)} documents first saved this month${st.topic.size ? ` · ${fmtN(shown)} with the ticked topics` : ""}. A document can have several topics; click one to filter by it.</span>`
    + `<span class="mnav"><button type="button" id="m-prev" title="Previous month"${i <= 0 ? " disabled" : ""}>‹ ${i > 0 ? fmtM(MONTHS[i - 1]) : ""}</button>`
    + `<button type="button" id="m-next" title="Next month"${i >= MONTHS.length - 1 ? " disabled" : ""}>${i < MONTHS.length - 1 ? fmtM(MONTHS[i + 1]) : ""} ›</button></span></div>`
    + `<ul>${topics.filter(t => counts[t] || st.topic.has(t)).map(t => row(t, counts[t] || 0, st.topic.has(t))).join("")}${none ? row("No topic", none, false, "none") : ""}</ul>`
    + (evs.length ? `<p class="mev">◆ This month: ${evs.map(esc).join("; ")}</p>` : "");
  mv.querySelectorAll("button[data-topic]").forEach(b => b.onclick = () => {
    const t = b.dataset.topic; st.topic.has(t) ? st.topic.delete(t) : st.topic.add(t); st.shown = 60; render();
    document.querySelector(`#mview button[data-topic="${CSS.escape(t)}"]`)?.focus();
  });
  const go2 = m => { st.month = m; st.shown = 60; render(); };
  document.getElementById("m-back").onclick = () => { go2(null); document.getElementById("month").focus(); };
  document.getElementById("m-prev").onclick = () => { if (i > 0) { go2(MONTHS[i - 1]); document.getElementById("m-prev").focus(); } };
  document.getElementById("m-next").onclick = () => { if (i < MONTHS.length - 1) { go2(MONTHS[i + 1]); document.getElementById("m-next").focus(); } };
}
function renderDocs() {
  const rows = ordered().filter(d => match(d));
  const filt = st.agency.size || st.type.size || st.topic.size || st.translated || st.lang || st.month || st.q;
  const count = `${fmtN(rows.length)} of ${fmtN(D.length)} documents${st.month ? ` · ${fmtM(st.month)}` : ""}`;
  ["count", "count-b"].forEach(id => document.getElementById(id).textContent = count);
  ["clear", "clear-b"].forEach(id => document.getElementById(id).hidden = !filt);
  document.getElementById("browse").textContent = filt ? `Browse these ${fmtN(rows.length)} documents` : `Browse all ${fmtN(rows.length)} documents`;
  document.getElementById("docs").innerHTML = rows.slice(0, st.shown).map(d => {
    const when = d.day ? new Date(d.day + "T12:00").toLocaleDateString("en-US", { day: "numeric", month: "short", year: "numeric" }) : `by ${fmtM(d.month)}`;
    const langs = d.langs.length ? `<span class="langs" title="${esc(d.langs.join(", "))}">+${d.langs.length} language${d.langs.length > 1 ? "s" : ""}</span>` : "";
    // With a language picked, the row also links that language's own file, where the build gave its address.
    const inLang = st.lang && d.tr?.[st.lang] ? `·<a class="tr" href="${esc(d.tr[st.lang])}" target="_blank" rel="noopener">${esc(st.lang)} version</a>` : "";
    // The same document posted elsewhere too, such as a presidential document in the Federal Register (#38).
    const also = d.also ? `·<span class="also">Also posted at ${d.also.map(a => `<a href="${esc(a.url)}" target="_blank" rel="noopener">${esc(a.name)}</a>`).join(", ")}</span>` : "";
    return `<li><span class="when">${when}</span><span class="ttl"><a href="${esc(d.url)}" target="_blank" rel="noopener">${esc(d.title)}</a></span><span class="ag" data-ag="${esc(d.agency)}">${esc(d.agency)}</span><span class="meta"><span>${esc(d.type)}</span>${d.fmt ? `·<span>${esc(d.fmt)}</span>` : ""}${langs ? "·" + langs : ""}${inLang}${also}${d.fn ? '·<span class="fn" title="No title was found in the document, so this is its file name">file name</span>' : ""}</span></li>`;
  }).join("");
  const more = document.getElementById("more"); more.hidden = rows.length <= st.shown;
  more.textContent = `Show more (${fmtN(rows.length - st.shown)} left)`;
}
function render() { renderFacets(); renderHist(); renderMonth(); renderDocs(); writeURL() }
const onFacet = e => {
  const k = e.target.dataset.k; if (!k) return;
  if (k === "translated") st.translated = e.target.checked; else if (k === "lang") st.lang = e.target.value; else e.target.checked ? st[k].add(e.target.value) : st[k].delete(e.target.value);
  // render() rebuilds the facets, so put focus back on the same checkbox.
  const id = e.target.id; st.shown = 60; render(); document.getElementById(id)?.focus();
};
["facets", "facets-b"].forEach(id => document.getElementById(id).addEventListener("change", onFacet));
document.getElementById("month").addEventListener("change", e => { st.month = e.target.value || null; st.shown = 60; render() });
// Two search boxes, one query: typing in either updates the other.
const QS = ["q", "q-b"].map(id => document.getElementById(id));
QS.forEach(q => q.addEventListener("input", e => { st.q = e.target.value.trim().toLowerCase(); QS.forEach(o => { if (o !== e.target) o.value = e.target.value }); st.shown = 60; render() }));
document.getElementById("sort").addEventListener("change", e => { st.sort = Object.hasOwn(SORTS, e.target.value) ? e.target.value : ""; st.shown = 60; renderDocs(); writeURL() });
/* ---- download what the list shows ---- */
// Every matching document in the list's order, not only the rows shown so far.
// Built here from corpus.js, so it works on GitHub Pages with no server.
const FIELDS = [["title", d => d.title], ["agency", d => d.agency], ["type", d => d.type], ["format", d => d.fmt || ""], ["topics", d => (d.topics || []).join("; ")],
  ["date", d => d.day || d.month], ["date_is", d => d.day ? "day" : "first saved by this month"],
  ["languages", d => d.langs.join("; ")], ["title_from_file_name", d => d.fn ? "yes" : "no"],
  ["wayback_url", d => d.url], ["also_posted_at", d => (d.also || []).map(a => `${a.name}: ${a.url}`).join("; ")]];
// A cell that a spreadsheet would read as a formula gets a leading apostrophe.
const cell = v => { v = String(v); if (/^[=+\-@\t\r]/.test(v)) v = "'" + v; return /[",\r\n]/.test(v) ? `"${v.replace(/"/g, '""')}"` : v };
function save(name, type, text) {
  const a = document.createElement("a"), url = URL.createObjectURL(new Blob([text], { type }));
  a.href = url; a.download = name; document.body.append(a); a.click(); a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
const fileBase = n => `federal-pandemic-record-${n}-documents`;
document.getElementById("dl-csv").onclick = () => {
  const rows = ordered().filter(d => match(d));
  // With a language picked, a column for that language's own file.
  const fields = st.lang ? [...FIELDS, ["language_version_url", d => d.tr?.[st.lang] || ""]] : FIELDS;
  // The byte-order mark lets Excel read accented and non-Latin titles as UTF-8.
  save(fileBase(rows.length) + ".csv", "text/csv;charset=utf-8",
    "\ufeff" + [fields.map(f => f[0]).join(","), ...rows.map(d => fields.map(f => cell(f[1](d))).join(","))].join("\r\n") + "\r\n");
};
document.getElementById("dl-json").onclick = () => {
  const rows = ordered().filter(d => match(d));
  save(fileBase(rows.length) + ".json", "application/json", JSON.stringify({
    source: "The Federal Pandemic Record, Democracy's Library, Internet Archive",
    view: location.href, built: M.stats.built, wayback_searched: M.stats.harvested, count: rows.length,
    documents: rows.map(d => Object.assign(Object.fromEntries(FIELDS.map(([k, f]) => [k, f(d)])),
      { languages: d.langs, topics: d.topics || [], title_from_file_name: !!d.fn }, d.tr ? { language_links: d.tr } : {})) }, null, 1));
};
document.getElementById("more").onclick = () => { st.shown += 100; renderDocs() };
["clear", "clear-b"].forEach((id, i) => document.getElementById(id).onclick = () => { st.agency.clear(); st.type.clear(); st.topic.clear(); st.translated = false; st.lang = ""; st.month = null; st.q = ""; QS.forEach(q => q.value = ""); QS[i].focus(); render() });

// The events as a list: their dates and sources, and the chart's events in text.
const evList = document.getElementById("events");
EVENTS.forEach(([, label, day, agency, src]) => {
  const li = document.createElement("li"), when = document.createElement("time"), a = document.createElement("a");
  when.dateTime = day;
  when.textContent = new Date(day + "T12:00").toLocaleDateString("en-US", { month: "long", day: "numeric", year: "numeric" });
  a.href = src; a.textContent = label;
  li.append(when, " ", a, ` (${agency})`); evList.append(li);
});

/* ---- pages over time ---- */
const NAMES = { cdc_home: "CDC COVID-19 home", cdc_masks: "Cloth face coverings", cdc_masks2: "About face coverings", cdc_spread: "How COVID spreads",
  cdc_quarantine: "Quarantine", cdc_quarantine2: "Quarantine and isolation", cdc_symptoms: "Symptoms", cdc_cases: "Cases in the U.S.",
  cdc_uptodate: "Stay up to date with vaccines", cdc_schools0: "Schools: operational strategy", cdc_schools: "K-12 guidance", cdc_travel: "Travelers",
  cdc_risk: "People at increased risk", coronavirus_gov: "coronavirus.gov", covid_gov: "covid.gov", covidtests_gov: "covidtests.gov",
  vaccines_gov: "vaccines.gov", phe_decl: "PHE declaration", cisa_covid: "CISA coronavirus", fema_covid: "FEMA coronavirus",
  wh_trump_opening: "Opening Up America Again", wh_biden_covid: "White House COVID-19 plan", state_travel: "State Department travel information",
  osha_covid: "OSHA coronavirus", hhs_covid: "HHS coronavirus", nih_covid: "NIH coronavirus", fda_covid: "FDA coronavirus",
  cdc_tracker: "CDC COVID Data Tracker", cdc_vaccines: "CDC COVID-19 vaccines", cdc_espanol: "CDC COVID-19 home in Spanish",
  irs_eip: "IRS Economic Impact Payments", sba_ppp: "SBA Paycheck Protection Program (2020)", sba_ppp2: "SBA Paycheck Protection Program (2021 on)",
  hhs_ows: "Operation Warp Speed", nih_activ: "NIH ACTIV trials", covid19_nih: "covid19.nih.gov", combatcovid: "combatcovid.hhs.gov",
  sfw: "Safer Federal Workforce" };
function spark(p) {
  const W = 260, H = 44, bw = W / MONTHS.length, byM = Object.fromEntries(p.months.map(x => [x.m, x]));
  const vmax = Math.max(...p.months.map(x => x.v)), kmax = p.peak || 1; let s = "", pts = [];
  MONTHS.forEach((m, i) => { const x = byM[m]; if (!x) return;
    if (x.ph) s += `<rect class="ph" x="${i * bw}" y="0" width="${bw}" height="${H}"/>`;
    const h = Math.max(1, (x.v / vmax) * (H - 6)); s += `<rect class="v" x="${i * bw + .5}" y="${H - h}" width="${Math.max(1, bw - 1)}" height="${h}"/>`;
    if (x.kb != null) pts.push(`${(i + .5) * bw},${H - 2 - (x.kb / kmax) * (H - 8)}`) });
  return `<svg class="spark" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" aria-hidden="true">${s}<polyline class="kb" points="${pts.join(" ")}"/></svg>`;
}
document.getElementById("pages").innerHTML = M.pages.map(p => {
  const ph = p.months.filter(x => x.ph); const name = NAMES[p.key] || p.url.split("/").filter(Boolean).pop().replace(/\.html?$/, "").replace(/-/g, " ");
  const flag = ph.length ? `<span class="flag">moved in ${fmtM(ph[0].m)}</span>` : "";
  const url = esc("https://" + p.url);
  const rows = p.months.map((x, i) => { const prev = p.months[i - 1];
    // Wayback's diff compares the pages' code; the compare tool lines up their text
    // paragraph by paragraph, so a change in wording shows apart from markup churn (#51).
    const cmp = prev ? COMPARE + "?a=" + encodeURIComponent(`${prev.ts}/https://${p.url}`) + "&b=" + encodeURIComponent(`${x.ts}/https://${p.url}`) : "";
    const diff = prev ? ` · <a href="https://web.archive.org/web/diff/${esc(prev.ts)}/${esc(x.ts)}/${url}" target="_blank" rel="noopener">diff</a>`
      + ` · <a href="${esc(cmp)}" target="_blank" rel="noopener" title="Compare the words of this month's capture with last month's">compare text</a>` : "";
    return `<div class="${x.ph ? "isph" : ""}"><a href="https://web.archive.org/web/${esc(x.ts)}/${url}" target="_blank" rel="noopener">${fmtM(x.m)}</a><span>${x.v} changes · ${x.kb ?? "–"} KB${x.ph ? " · moved" : ""}${diff}</span></div>` }).join("");
  return `<details class="prow"><summary><span style="min-width:0"><div class="pname">${esc(name)} ${flag}</div><div class="purl">${esc(p.url)}</div></span>${spark(p)}<span class="pstat">${fmtN(p.versions)} changes<br>largest ${p.peak} KB</span></summary><div class="months">${rows}</div></details>`;
}).join("");

/* ---- Democracy's Library and archive.org ---- */
// Searches use the same keywords as the counts on the cards.
const COVID_Q = '(covid OR "covid-19" OR covid19 OR coronavirus OR "sars-cov-2")';
const search = q => "https://archive.org/search?query=" + encodeURIComponent(q);
const DL_CARDS = [
  ["U.S. Agency for Global Media: COVID-19 reports", "usagm", "Videos from Voice of America and Radio Free Asia, such as reports on COVID protests in China.", 228, `collection:usagm AND collection:democracys-library AND ${COVID_Q}`],
  ["US Government Documents: COVID-19", "USGovernmentDocuments", "Almost all are federal court records, such as court orders about working during COVID-19 and cases about fake test kits.", 99, `collection:USGovernmentDocuments AND ${COVID_Q}`],
  ["FEDLINK: COVID-19", "fedlink", "Research papers from the Naval Postgraduate School, on topics like supplies of masks and gloves. Some only mention the pandemic.", 6, `collection:fedlink AND ${COVID_Q}`]];
const CARDS = [
  ["Coronavirus (COVID-19)", "ArchiveIt-Collection-13721", "Government COVID-19 websites saved by the Federal Depository Library Program."],
  ["COVID.gov", "ArchiveIt-Collection-19129", "The COVID.gov website, saved by the Federal Depository Library Program."],
  ["COVIDtests.gov", "ArchiveIt-Collection-18608", "The website for ordering free COVID-19 tests."],
  ["David J. Sencer CDC Museum COVID-19 Collection Web Archive", "ArchiveIt-Collection-16018", "Websites saved by the CDC's own museum."],
  ["David J. Sencer CDC Museum COVID-19 Timeline Links", "ArchiveIt-Collection-20471", "The CDC museum's timeline of the pandemic."],
  ["White House Coronavirus Task Force briefings", "TV-CSPAN", "C-SPAN recordings of the White House task force briefings.", 145],
  ["CDC YouTube channel", "cdc-youtube-channel", "All of the CDC's videos, not only the COVID-19 ones.", 6664],
  ["COVID-19 Apps", "COVID-19_Apps", "Saved phone apps, including the CDC's own.", 257],
  ["State Executive Actions Related to the COVID-19 Pandemic", "ArchiveIt-Collection-15784", "What U.S. states did about COVID-19. Not part of this site's federal documents."]];
const card = ([t, id, note, n, q]) => `<div class="card">${n ? `<div class="big">${fmtN(n)}<span class="num"> items</span></div>` : ""}<h3><a href="${q ? search(q) : `https://archive.org/details/${id}`}" target="_blank" rel="noopener">${esc(t)}</a></h3><div class="id">${id}</div><p>${note}</p></div>`;
document.getElementById("cards-dl").innerHTML = DL_CARDS.map(card).join("");
document.getElementById("cards").innerHTML = CARDS.map(card).join("");
document.getElementById("stamp").textContent = `${fmtN(D.length)} documents · Wayback Machine searched ${M.stats.harvested}`;

/* ---- views ---- */
const VIEWS = ["overview", "documents", "pages", "archive", "about"];
function show(v) { if (!VIEWS.includes(v)) v = "overview";
  VIEWS.forEach(x => document.getElementById("v-" + x).hidden = x !== v);
  document.querySelectorAll("nav.tabs a").forEach(a => a.dataset.v === v ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current")) }
const go = v => { cur = VIEWS.includes(v) ? v : "overview"; show(cur); writeURL() };

/* ---- the URL holds the state ---- */
// #documents?agency=CDC&agency=FDA&type=PDF&topic=Masks&translated=1&lang=Spanish&month=2020-03&q=masks&sort=newest
// Only the hash changes, so GitHub Pages serves the same page and older #view links still work.
let cur = "overview", ready = false;
function stateHash() {
  const p = new URLSearchParams();
  [...st.agency].sort().forEach(a => p.append("agency", a));
  [...st.type].sort().forEach(t => p.append("type", t));
  [...st.topic].sort().forEach(t => p.append("topic", t));
  if (st.translated) p.set("translated", "1");
  if (st.lang) p.set("lang", st.lang);
  if (st.month) p.set("month", st.month);
  if (QS[0].value.trim()) p.set("q", QS[0].value.trim());
  if (st.sort) p.set("sort", st.sort);
  const q = p.toString();
  return "#" + cur + (q ? "?" + q : "");
}
function writeURL() {
  if (!ready) return;
  const h = stateHash();
  if (h === "#overview" && !location.hash) return;  // a plain visit keeps its plain address
  if (h !== location.hash) try { history.replaceState(null, "", h) } catch (_) {}
}
// Reads the hash into the state. Values the data doesn't have are dropped, so a
// stale or hand-edited link still opens.
const AGENCIES = new Set(D.map(d => d.agency)), TYPES = new Set(D.map(typeOf)), TOPICS = new Set(D.flatMap(d => d.topics || []));
function readURL() {
  const h = location.hash.slice(1), i = h.indexOf("?");
  const v = i < 0 ? h : h.slice(0, i), p = new URLSearchParams(i < 0 ? "" : h.slice(i + 1));
  st.agency = new Set(p.getAll("agency").filter(a => AGENCIES.has(a)));
  st.type = new Set(p.getAll("type").filter(t => TYPES.has(t)));
  st.topic = new Set(p.getAll("topic").filter(t => TOPICS.has(t)));
  st.translated = p.get("translated") === "1";
  st.lang = LANGS.includes(p.get("lang")) ? p.get("lang") : "";
  st.month = MONTHS.includes(p.get("month")) ? p.get("month") : null;
  const q = p.get("q") || "";
  QS.forEach(o => o.value = q); st.q = q.trim().toLowerCase();
  st.sort = Object.hasOwn(SORTS, p.get("sort") || "") ? p.get("sort") || "" : ""; document.getElementById("sort").value = st.sort;
  st.shown = 60; cur = VIEWS.includes(v) ? v : "overview";
}
// Back and forward, or a link pasted into the same tab.
addEventListener("hashchange", () => { if (location.hash === stateHash()) return; readURL(); render(); show(cur) });
document.querySelectorAll("nav.tabs a").forEach(a => a.onclick = e => { e.preventDefault(); go(a.dataset.v) });
// "How to cite" from the list: the About tab, at its citing section.
document.getElementById("cite-link").onclick = e => { e.preventDefault(); go("about");
  const h = document.getElementById("cite"); h.scrollIntoView(); h.focus({ preventScroll: true }) };
// The example citation carries this build's date and today's.
// stats.harvested reads "6 November 2026"; the citation uses "November 6, 2026", as the page does.
const usDate = s => { const [d, m, y] = String(s).split(" "); return y ? `${m} ${d}, ${y}` : s };
document.querySelectorAll(".cite-built").forEach(el => el.textContent = usDate(M.stats.harvested));
document.querySelectorAll(".cite-today").forEach(el => el.textContent = new Date().toLocaleDateString("en-US", { day: "numeric", month: "long", year: "numeric" }));
document.getElementById("browse").onclick = e => { e.preventDefault(); go("documents"); document.getElementById("q-b").focus() };
readURL(); ready = true; render(); show(cur);
document.fonts?.ready.then(renderHist);  // label widths change once Public Sans loads
})();
