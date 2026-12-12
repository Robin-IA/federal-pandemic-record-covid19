"""Household Pulse Survey (#35): docs + pages from the CDX list -> extra-documents rows."""
import re, sys, urllib.parse, datetime
rows = [l.split() for l in open('/home/claude/ht/harvests/sg-hhp/cdx-20261212.txt') if l.startswith(('hhp-docs', 'hhp-pages'))]
MON = ['January','February','March','April','May','June','July','August','September','October','November','December']

def date6(s):  # 050521 / 05052021 / 11_4_20 / 02.25.21
    s = re.sub(r'[._]', '-', s)
    m = re.fullmatch(r'(\d{1,2})-(\d{1,2})-(\d{2,4})', s)
    if m: mo, d, y = m.groups()
    elif re.fullmatch(r'\d{8}', s): mo, d, y = s[:2], s[2:4], s[4:]
    elif re.fullmatch(r'\d{6}', s): mo, d, y = s[:2], s[2:4], s[4:]
    else: return None
    y = int(y) + (2000 if len(y) == 2 else 0)
    try: return datetime.date(y, int(mo), int(d))
    except ValueError: return None

def fmt_d(d): return f"{MON[d.month-1]} {d.day}, {d.year}"

def phase(name):
    m = re.search(r'Phase[ _]?(\d)(?:[-.](\d{1,2})(?!\d)|_(\d)(?=_\D)|(\d)(?=_))?', name, re.I)
    if not m: return ''
    a, *rest = m.groups()
    b = next((x for x in rest if x), None)
    return f"Phase {a}.{b}" if b else f"Phase {a}"

def title(name):
    n = urllib.parse.unquote(name)
    base = re.sub(r'\.(pdf|xlsx)$', '', n, flags=re.I)
    ph = phase(base)
    wk = re.search(r'Week[ _-]*(\d+)', base, re.I)
    lang = 'Spanish' if re.search(r'spanish|encuesta', base, re.I) else ''
    dm = re.search(r'(\d{1,2}[._]\d{1,2}[._]\d{2,4}|\d{6,8})(?!.*\d{6})', base)
    d = date6(dm.group(1)) if dm else None
    p = f" {ph}" if ph else ''
    if re.search(r'user[_ ]notes', base, re.I):
        return f"Household Pulse Survey{p} user notes" + (f", {fmt_d(d)}" if d else ''), 'Guidance', lang
    if re.search(r'source[_ ]and[_ ]accuracy', base, re.I):
        return f"Household Pulse Survey{p} source and accuracy statement, week {int(wk.group(1))}", 'Report', lang
    if re.search(r'quality[_ -]measures', base, re.I):
        return f"Household Pulse Survey state-level quality measures" + (f", week {int(wk.group(1))}" if wk else ''), 'Data', lang
    if re.search(r'sourcing[_ ]specs', base, re.I):
        return f"Household Pulse Survey{p} static tables sourcing specifications" + (f", {fmt_d(d)}" if d else ''), 'Data', lang
    if re.search(r'questionnaire|household[_ ]pulse[_ ]survey[_ -](final|english|spanish)|survey-week|encuesta|_HPS_Questionnaire', base, re.I):
        extra = f", {fmt_d(d)}" if d else (f", week {int(wk.group(1))}" if wk else '')
        if 'week1-5' in base.lower(): extra = ', weeks 1–5'
        if 'Week-of-6_11_2020' in base: extra = ', week of June 11, 2020'
        if 'SKIPS' in base: extra += ' (with skip patterns)'
        return f"Household Pulse Survey{p} questionnaire{extra}", 'Form or template', lang
    if base == '2020-Household-Pulse-Survey-User-Notes': return 'Household Pulse Survey Phase 1 user notes, 2020', 'Guidance', ''
    if base.startswith('Source-and-Accuracy-Statement-'):
        span = base.removeprefix('Source-and-Accuracy-Statement-').replace('-', ' ').replace('and', 'and')
        span = re.sub(r'([A-Za-z])(\d)', r'\1 \2', span)
        span = re.sub(r'([A-Z][a-z]+ \d+) ([A-Z][a-z]+ \d+)', '\\1–\\2', span)
        return f"Household Pulse Survey Phase 1 source and accuracy statement, {span}", 'Report', ''
    if base.startswith('Pulse _Static _Tables'): return 'Household Pulse Survey Phase 1 static tables sourcing specifications', 'Data', ''
    if base.startswith('TablesA1-A8'): return 'Household Pulse Survey: estimated response measures, all weeks (tables A1–A8)', 'Data', ''
    if base.startswith('TablesB1-B2'): return 'Household Pulse Survey: response rates by sample geography, all weeks (tables B1–B2)', 'Data', ''
    if 'Background' in base: return 'Household Pulse Survey: background', 'Report', ''
    if 'NR_Bias' in base: return 'Household Pulse Survey: nonresponse bias report, 2020', 'Report', ''
    if 'presentations/' in name or base.startswith('presentations'): return None
    return None

PRES = {'FCSM_SOGI_Presentation_2022': 'Sexual orientation and gender identity in the Household Pulse Survey (FCSM presentation, 2022)',
        'HPS_NAC_Sp_2021_050321': 'Household Pulse Survey: presentation to the Census National Advisory Committee, spring 2021',
        'Measur_SexOrientGenderID_Experiment_HPS_FCSM': 'Measuring sexual orientation and gender identity: an experiment in the Household Pulse Survey (FCSM presentation)',
        'SOGI_Residual_WP_Final': 'Sexual orientation and gender identity residual responses in the Household Pulse Survey (working paper)'}
PAGES = {'household-pulse-survey.html': ('Household Pulse Survey: measuring social and economic impacts during the coronavirus pandemic', 'Other document'),
         'household-pulse-survey/data.html': ('Household Pulse Survey data', 'Data'),
         'household-pulse-survey/datasets.html': ('Household Pulse Survey public use files', 'Data'),
         'household-pulse-survey/technical-documentation.html': ('Household Pulse Survey technical documentation', 'Guidance'),
         'household-pulse-survey/research-presentations.html': ('Household Pulse Survey research and presentations', 'Other document')}

def build(weeks=()):
    out = {}
    for src, ts, orig, mime in rows:
        if ts > '20230511' or '?' in orig: continue
        path = re.sub(r'^https?://', '', orig)
        if src == 'hhp-pages':
            k = path.split('programs-surveys/', 1)[1]
            if mime != 'text/html' or k not in PAGES: continue
            t, ty = PAGES[k]; f = ''; lang = ''
        else:
            name = path.split('/hhp/', 1)[1]
            if mime not in ('application/pdf',) and 'spreadsheet' not in mime: continue
            f = 'PDF' if mime == 'application/pdf' else 'Excel'
            if name.startswith('presentations/'):
                b = re.sub(r'\.pdf$', '', name.split('/', 1)[1]); t, ty, lang = PRES[b], 'Presentation', ''
            else:
                r = title(name)
                if not r: print('skip', name, file=sys.stderr); continue
                t, ty, lang = r
        key = path.lower().removeprefix('www.')
        out[key] = dict(key=key, ts=ts, orig=orig, fmt=f, title=t, type=ty, lang=lang)
    # Spanish versions go with the English document of the same title.
    eng = {}
    for d in out.values():
        if not d['lang']: eng.setdefault(d['title'], d)
    res = []
    for d in out.values():
        if d['lang']:
            e = eng.get(d['title'])
            if e: e.setdefault('versions', []).append(f"Spanish={d['ts']} {d['orig']}"); continue
            d['title'] += ' (Spanish)'
        res.append(d)
    # Repeated titles: keep the first capture, mention.
    seen = {}
    for d in sorted(res, key=lambda d: d['ts']):
        if d['title'] in seen: print('dup title', d['title'], d['key'], file=sys.stderr); continue
        seen[d['title']] = d
    return list(seen.values())

if __name__ == '__main__':
    r = build()
    print(len(r))
    import collections; print(collections.Counter(d['type'] for d in r))
    for d in sorted(r, key=lambda d: d['ts'])[:400]: print(d['ts'][:8], d['type'][:6], d['title'], '+es' if d.get('versions') else '')

WEEKS = "1/20/2006291913 2/20/2006281206 3/20/2007092048 4/20/2006032133 5/20/2006212006 6/20/2006180424 7/20/2006250021 8/20/2007080607 9/20/2007092046 10/20/2007161745 11/20/2007222107 12/20/2007291819 13/20/2009091928 14/20/2009232139 15/20/2010072124 16/20/2010221833 17/20/2011041953 18/20/2011182043 19/20/2012021520 20/20/2012170033 21/20/2101081637 22/21/2101271831 23/21/2102101639 24/21/2102241936 25/21/2103102039 26/21/2103290936 27/21/2104072054 28/21/2105061639 29/21/2105191628 30/21/2106021609 31/21/2106161818 32/21/2107011418 33/21/2107141857 34/21/2108111521 35/21/2108251736 36/21/2109081715 37/21/2109230031 38/21/2110061854 39/21/2110201448 40/21/2112221535 41/21/2201191757 42/22/2202162157 43/22/2203231505 44/22/2204201600 45/22/2205181806 46/22/2206222016 47/22/2207201551 48/22/2208171755 49/22/2210051724 50/22/2210261658 51/22/2211291817 52/23/2301061755 53/23/2301251518 54/23/2302222128 55/23/2303221907 56/23/2304201519"

def weeks():
    out = []
    for w in WEEKS.split():
        n, yy, ts = w.split('/')
        orig = f"https://www.census.gov/data/tables/20{yy}/demo/hhp/hhp{n}.html"
        out.append(dict(key=orig.removeprefix('https://www.'), ts='20' + ts + '00', orig=orig, fmt='',
                        title=f"Household Pulse Survey data tables: week {n}", type='Data', lang=''))
    return out

def tsv_rows():
    import csv, io
    rows = []
    for d in sorted(build() + weeks(), key=lambda d: d['ts']):
        rows.append([d['key'], 'Census', d['type'], f"{d['ts'][:4]}-{d['ts'][4:6]}", d['ts'], d['orig'], d['fmt'], d['title'], ' | '.join(d.get('versions', []))])
    return rows
