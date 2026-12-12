// Wayback lookups run in a browser tab (December 2026).
//
// Wayback refuses connections from the cloud workspace where Claude works, so
// every lookup since #27 ran in Robin's Chrome, through Claude in Chrome. These
// are the helpers that were pasted into the tab's console. They are kept as a
// record of the method, not as a tool the build runs.
//
// Setup:
// - Open https://web.archive.org/robots.txt. It is a plain page with no
//   scripts of its own. An archived replay page runs the site's old scripts,
//   which can wipe localStorage; that is how the first #27 harvest was lost.
// - Results go to localStorage after every step, so a reload loses nothing.

const sleep = ms => new Promise(r => setTimeout(r, ms));
const log = m => { const el = document.getElementById('log'); el.textContent = new Date().toLocaleTimeString() + ' ' + m + '\n' + el.textContent; };

// fetch with a timeout: Wayback sometimes holds a connection open without answering.
const tfetch = (u, ms = 90000) => { const c = new AbortController(); const t = setTimeout(() => c.abort(), ms); return fetch(u, { signal: c.signal }).finally(() => clearTimeout(t)); };

// One CDX query, with backoff on 503/504 (15 s doubling to 4 min, 6 tries).
async function cdxText(params) {
  let wait = 15000;
  for (let a = 0; a < 6; a++) {
    try {
      const r = await tfetch('https://web.archive.org/cdx/search/cdx?' + new URLSearchParams(params));
      if (!r.ok) throw new Error('HTTP ' + r.status);
      return (await r.text()).trim();
    } catch (e) { log('  cdx retry ' + wait / 1000 + 's ' + e); await sleep(wait); wait = Math.min(wait * 2, 240000); }
  }
  throw new Error('cdx failed');
}

// First capture of one URL in the period (MMWR #28, Federal Register #38, DOL #31, TSA #83).
const firstCapture = url => cdxText([['url', url], ['from', '201912'], ['to', '202305'],
  ['filter', 'statuscode:200'], ['limit', '1'], ['fl', 'timestamp,original,mimetype']]);

// Every file under a prefix, one row per URL (FEMA documents/ #32, Surgeon General #36, Household Pulse #35).
const underPrefix = (prefix, filters = ['statuscode:200']) => cdxText([['url', prefix], ['matchType', 'prefix'],
  ['collapse', 'urlkey'], ['fl', 'timestamp,original,mimetype'], ['from', '2020'], ['to', '202305'],
  ...filters.map(f => ['filter', f])]);

const site = h => h.toLowerCase().split(':')[0].split('.').slice(-2).join('.');

// Hub harvest, the same idea as harvest.py's hub mode (HUD #33, DOT/FAA/TSA #34).
// Reads the hub page at one capture a month, plus each page under it. Collects
// the PDF and Office files those pages linked, on the agency's own sites, with
// their link text. Then looks each file up for its first capture.
async function hubRun(code, hub, sites) {
  const K = 'hub-' + code; const S = JSON.parse(localStorage.getItem(K) || '{}');
  const save = () => localStorage.setItem(K, JSON.stringify(S));
  if (!S.pages) {
    const rows = t => t.split('\n').filter(l => l.includes(' ')).map(l => l.split(' '));
    const monthly = rows(await cdxText([['url', hub], ['from', '201912'], ['to', '202305'], ['filter', 'statuscode:200'], ['collapse', 'timestamp:6'], ['fl', 'timestamp,original']]));
    const under = rows(await cdxText([['url', hub + '/'], ['matchType', 'prefix'], ['from', '201912'], ['to', '202305'], ['filter', 'statuscode:200'], ['filter', 'mimetype:text/html'], ['collapse', 'urlkey'], ['fl', 'timestamp,original']]));
    S.pages = [...monthly, ...under.filter(([, u]) => !u.includes('?')).map(([t, u]) => ['20230511000000', u, t])];
    S.read = {}; S.links = {}; S.docs = {}; save();
  }
  for (const [ts, url, fallback] of S.pages) {
    const id = ts + ' ' + url; if (id in S.read) continue;
    let got = null;
    for (const t of [ts, fallback].filter(Boolean)) {
      try {
        const r = await tfetch(`https://web.archive.org/web/${t}id_/${url}`);
        if (!r.ok) { if (r.status === 404 || r.status === 403) continue; throw new Error('HTTP ' + r.status); }
        const d = new DOMParser().parseFromString(await r.text(), 'text/html'); got = {};
        const allowed = new Set([site(new URL(url).host), ...Object.keys(sites)]);
        for (const a of d.querySelectorAll('a[href]')) {
          let u; try { u = new URL(a.getAttribute('href'), url); u = new URL(u.href.replace(/^https?:\/\/web\.archive\.org\/web\/\d+(id_|im_|if_)?\//, '')); } catch (e) { continue; }
          if (!/^https?:$/.test(u.protocol) || !allowed.has(site(u.host)) || !/\.(pdf|docx?|xlsx?)$/i.test(u.pathname)) continue;
          const key = u.protocol + '//' + u.host + u.pathname; const text = a.textContent.replace(/\s+/g, ' ').trim().slice(0, 300);
          if (!(key in got) || text.length > got[key].length) got[key] = text;
        }
        break;
      } catch (e) { log('  page ' + url + ' ' + e); await sleep(20000); }
    }
    S.read[id] = got ? Object.keys(got).length : -1;
    if (got) for (const [u, t] of Object.entries(got)) if (!(u in S.links) || t.length > S.links[u].length) S.links[u] = t;
    save(); await sleep(1000);
  }
  for (const u of Object.keys(S.links).filter(u => !(u in S.docs))) {
    try { const t = await firstCapture(u); S.docs[u] = t ? t.split(' ') : null; } catch (e) { S.docs[u] = 'err'; }
    save(); await sleep(1200);
  }
  S.done = 1; save(); log(code + ' DONE');
}

// Moving results to GitHub. The tool that runs scripts in the tab returns only
// about 1 KB, and GitHub refuses new-file URLs longer than about 8 KB. So:
// 1. Put a button on this page whose click calls
//    window.GH = window.open('https://github.com/<repo>/new/<branch>/<folder>?filename=<name>').
//    The window handle only comes back from a real click.
// 2. In the GitHub tab, add a 'message' listener. It focuses the editor
//    (.cm-content), selects all, and dispatches a synthetic paste
//    ClipboardEvent carrying e.data.
// 3. Here: GH.postMessage(text, 'https://github.com').
// 4. In the GitHub tab, click "Commit changes", then the dialog's
//    "Commit changes", both from script, because a banner shifts the layout.
