"""#31-#34 rows for build/extra-documents.tsv."""
import json, re, sys, datetime
sys.path.insert(0, '/home/claude/federal-pandemic-record-covid19/build'); sys.path.insert(0, '/home/claude/scripts')
import build_site, harvest, hubs_import
D = json.load(open('/home/claude/ht/harvests/hubs/hubs-fema-dol-20261212.json'))
corpus = open('/home/claude/federal-pandemic-record-covid19/corpus.js').read()
have = {harvest.canonical(k) for k in re.findall(r'web\.archive\.org/web/\d+/([^"]+)', corpus)}

def fema():
    out = []
    for ts, orig, mime in D['fema']:
        key = harvest.canonical(orig)
        if key in have: continue
        d = {'source': 'fema-docs', 'key': key, 'agency': 'FEMA', 'languages': [], 'mimetype': mime,
             'timestamp': ts, 'first_ts': ts, 'original': orig}
        e = build_site.entry(d, {}, {})
        if not e: continue
        t = re.sub(r'^Fema\b', 'FEMA', e['title'])
        t = re.sub(r'\bcovid 19\b', 'COVID-19', t, flags=re.I)
        out.append([key, 'FEMA', e['type'], e['month'], ts, orig, e.get('fmt', ''), t, ''])
    return out

def dol():
    wdr = {}
    for tok in open('/tmp/wdr.txt').read().split():
        k, ts, f = tok.split('@'); wdr[k] = (ts, 'https://wdr.doleta.gov/directives/attach/UIPL/' + f)
    out = []
    for id_, v in D['adv'].items():
        r = v['read']; subj = r['subj'].split('Purpose')[0].strip().rstrip(' -–')
        try: day = datetime.datetime.strptime(r['date'], '%B %d, %Y').date().isoformat()
        except Exception: day = None
        if not day or day > '2023-05-11' or day < '2020-01-01': continue
        short = id_.replace('UIPL ', '').replace(' Change ', 'c')
        if id_.startswith('UIPL') and short in wdr:
            ts, orig = wdr[short]; fmt = 'PDF'
        elif isinstance(v['pdf'], list):
            ts, orig = v['pdf']; fmt = 'PDF'
        else:
            ts, orig = v['page']; fmt = ''
        kind = 'Guidance' if id_.startswith('UIPL') else 'Memo or bulletin'
        out.append([harvest.canonical(orig), 'DOL', kind, day, ts, orig, fmt, f"{id_}: {subj}", ''])
    return out

def hubs():
    rows, stats = hubs_import.rows(D['hubs'])
    return [r for r in rows if r[0] not in have], stats

if __name__ == '__main__':
    f, d = fema(), dol(); h, s = hubs()
    print(len(f), len(d), len(h), s)
