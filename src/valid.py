import json, sys, collections
D='/home/claude/qapp/data/'
tj = json.load(open(D+'tajweed.json', encoding='utf-8'))
QAL = set('قطبجد')
def check(fn):
    rows = json.load(open(D+fn, encoding='utf-8'))['quran']
    idx = {(r['chapter'], r['verse']): r['text'] for r in rows}
    stat = collections.Counter(); bad = collections.Counter(); ex=[]
    for a in tj:
        t = idx.get((a['surah'], a['ayah']))
        if t is None: continue
        for an in a['annotations']:
            s, e, rule = an['start'], an['end'], an['rule']
            if e > len(t): stat['oob'] += 1; continue
            frag = t[s:e]
            stat['total'] += 1
            if rule == 'qalqalah':
                ok = any(c in QAL for c in frag)
            elif rule == 'lam_shamsiyyah':
                ok = 'ل' in frag
            elif rule == 'hamzat_wasl':
                ok = ('ٱ' in frag) or ('ا' in frag)
            elif rule == 'iqlab':
                ok = ('ن' in frag) or ('ً' in frag or 'ٌ' in frag or 'ٍ' in frag) or 'م' in frag
            else:
                continue
            stat['checked'] += 1
            if ok: stat['ok'] += 1
            else:
                bad[rule]+=1
                if len(ex)<4: ex.append((a['surah'],a['ayah'],rule,repr(frag),repr(t[max(0,s-4):e+4])))
    return stat, bad, ex
for fn in ['ara-quranuthmanihaf.json','ara-quranuthmanienc.json']:
    st,bad,ex = check(fn)
    print(fn, dict(st), 'bad:', dict(bad))
    for e in ex: print('   ', e)
