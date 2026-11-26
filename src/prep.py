import json, sys, os
D, O = sys.argv[1], sys.argv[2]
os.makedirs(O, exist_ok=True)

def load(name):
    with open(os.path.join(D, name), encoding='utf-8') as f:
        return json.load(f)['quran']

def group(rows):
    out = [[] for _ in range(114)]
    for r in rows:
        out[r['chapter']-1].append(r['text'].strip())
    return out

eds = {
    'ar': 'ara-quranuthmanihaf.json',
    'ru-abuadel': 'rus-abuadel.json',
    'ru-kuliev': 'rus-elmirkuliev.json',
    'en-pickthall': 'eng-mohammedmarmadu.json',
}
grouped = {}
for k, fn in eds.items():
    rows = load(fn)
    assert len(rows) == 6236, (k, len(rows))
    grouped[k] = group(rows)
    with open(os.path.join(O, k + '.json'), 'w', encoding='utf-8') as f:
        json.dump(grouped[k], f, ensure_ascii=False, separators=(',', ':'))

meta = json.load(open(os.path.join(D, 'surah-meta.json'), encoding='utf-8'))
surahs, start = [], 1
for i, m in enumerate(meta):
    cnt = len(grouped['ar'][i])
    assert int(m['count']) == cnt, (i, m['count'], cnt)
    surahs.append([i+1, m['title'], m['titleAr'], cnt,
                   'm' if m['place'] == 'Mecca' else 'd', start])
    start += cnt
assert start - 1 == 6236
with open(os.path.join(O, 'surahs.json'), 'w', encoding='utf-8') as f:
    json.dump(surahs, f, ensure_ascii=False, separators=(',', ':'))

print('ok', {k: round(os.path.getsize(os.path.join(O, k + '.json'))/1024) for k in eds})
print('surahs', len(surahs), 'first', surahs[0], 'last', surahs[-1])
