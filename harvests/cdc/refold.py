"""Apply languages.py's cross-source CDC fold to the committed corpus.js (no data/ here)."""
import json, sys, collections, re
sys.path.insert(0, 'build'); import languages as L, harvest, classify
s = open('corpus.js').read(); prefix = s[:s.index('=') + 1]; d = json.loads(s[s.index('=') + 1:].rstrip().rstrip(';'))
def key(u): return harvest.canonical(u.split('/', 5)[-1])
def ts(u): return u.split('/', 5)[4]
def own_langs(k): return L.split_languages(L.tokens(k.rsplit('/', 1)[1]))[0] - {L.ENGLISH}
groups = collections.defaultdict(list); order = []
for i, x in enumerate(d['docs']):
    if x['agency'] == 'CDC' and x['type'] not in ('Briefing room',):
        k = key(x['url']); dn, _, fn = k.rpartition('/')
        g = (dn, " ".join(L.split_languages(L.tokens(fn))[1]))
    else:
        g = ('#', i)
    if g not in groups: order.append(g)
    groups[g].append(x)
out = []; merged = 0
for g in order:
    xs = groups[g]
    if len(xs) == 1: out.append(xs[0]); continue
    merged += len(xs) - 1
    xs.sort(key=lambda x: (bool(own_langs(key(x['url']))), ts(x['url']), key(x['url'])))
    rep = dict(xs[0]); tr = {}
    for x in sorted(xs, key=lambda x: (ts(x['url']), key(x['url']))):
        for lang in sorted(own_langs(key(x['url']))):
            tr.setdefault(lang, x['url'])
        for lang, u in (x.get('tr') or {}).items():
            tr.setdefault(lang, u)
    langs = sorted(set(tr) | {l for x in xs for l in x['langs']} - {L.ENGLISH})
    rep['langs'] = langs
    rep['month'] = min(x['month'] for x in xs)
    if tr: rep['tr'] = {l: tr[l] for l in langs if l in tr}
    out.append(rep)
out.sort(key=lambda x: (x['month'], x['agency'], x['title']))
d['docs'] = out
d['stats']['by_agency'] = dict(collections.Counter(x['agency'] for x in out))
d['stats']['cdc_docs'] = sum(1 for x in out if x['agency'] == 'CDC' and '/2019-ncov/downloads/' in x['url'])
open('corpus.js', 'w').write(prefix + json.dumps(d, separators=(',', ':'), ensure_ascii=False) + ';\n')
print('folded away', merged, '->', len(out), 'docs; CDC', d['stats']['by_agency']['CDC'],
      'with languages', sum(1 for x in out if x['langs']), 'tr', sum(1 for x in out if x.get('tr')))
