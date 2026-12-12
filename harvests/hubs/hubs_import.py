"""Hub harvests from Chrome (#33, #34) -> extra-documents rows, via build_site.entry()."""
import json, sys, urllib.parse
sys.path.insert(0, '/home/claude/federal-pandemic-record-covid19/build')
import build_site, harvest

import re
WEAK = re.compile(r'^(\\d|8\\.5x11|11x14|espa|text only|click here|read the letter|view a pdf|attachment|traditional chines|e$)|portrait|landscape|\\.pdf$', re.I)
AGENCY = {'hud': 'HUD', 'dot': 'DOT', 'faa': 'FAA', 'tsa': 'TSA'}
HOSTS = {'transit.dot.gov': 'FTA', 'www.transit.dot.gov': 'FTA', 'www.fmcsa.dot.gov': 'FMCSA', 'fmcsa.dot.gov': 'FMCSA',
         'www.phmsa.dot.gov': 'PHMSA', 'railroads.dot.gov': 'FRA', 'www.fra.dot.gov': 'FRA', 'www.maritime.dot.gov': 'MARAD',
         'www.nhtsa.gov': 'NHTSA', 'www.faa.gov': 'FAA', 'faa.gov': 'FAA', 'www.tsa.gov': 'TSA', 'tsa.gov': 'TSA',
         'www.hudexchange.info': 'HUD', 'files.hudexchange.info': 'HUD', 'www.hud.gov': 'HUD', 'hud.gov': 'HUD',
         'www.transportation.gov': 'DOT', 'transportation.gov': 'DOT', 'cms.dot.gov': 'DOT'}

def rows(state: dict):
    seen, out, stats = {}, [], {'linked': 0, 'never': 0, 'before': 0, 'notfile': 0, 'kept': 0}
    for code, S in state.items():
        for url, text in S['links'].items():
            stats['linked'] += 1
            cap = S['docs'].get(url)
            if not isinstance(cap, list) or len(cap) < 3:
                stats['never'] += 1; continue
            ts, original, mime = cap[:3]
            if ts < harvest.HUB_FLOOR:
                stats['before'] += 1; continue
            host = urllib.parse.urlsplit(url).netloc.lower()
            key = harvest.canonical(original)
            d = {'source': f'{code}-hub', 'key': key, 'agency': HOSTS.get(host, AGENCY[code]), 'languages': [],
                 'link_text': text, 'mimetype': mime, 'timestamp': ts, 'first_ts': ts, 'original': original}
            e = build_site.entry(d, {}, {})
            if e and WEAK.search(text or '') or (e and text and (len(text) < 5 or text[:1].islower() or text.isdigit())):
                e['title'] = build_site.title_from(key)
            if not e:
                stats['notfile'] += 1; continue
            if key in seen and seen[key]['ts'] <= ts:
                continue
            seen[key] = {'ts': ts, 'row': [key, e['agency'], e['type'], e['month'], ts, original, e.get('fmt', ''), e['title'], '']}
    out = [v['row'] for v in sorted(seen.values(), key=lambda v: v['ts'])]
    stats['kept'] = len(out)
    return out, stats

if __name__ == '__main__':
    state = json.load(open(sys.argv[1]))
    r, s = rows(state)
    print(s)
    for x in r: print(x[3], x[1], x[2], x[6], x[7][:90])
