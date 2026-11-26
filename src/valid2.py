import json, collections
D='/home/claude/qapp/data/'
tj = json.load(open(D+'tajweed.json', encoding='utf-8'))
txt = {}
for line in open(D+'quran-uthmani-tanzil.txt', encoding='utf-8-sig'):
    line=line.strip()
    if not line or '|' not in line: continue
    s,a,t = line.split('|',2)
    txt[(int(s),int(a))] = t
print('ayahs:', len(txt))
QAL=set('قطبجد'); st=collections.Counter(); bad=collections.Counter(); ex=[]
for an_row in tj:
    t = txt.get((an_row['surah'], an_row['ayah']))
    if t is None: st['missing']+=1; continue
    for an in an_row['annotations']:
        s,e,rule = an['start'],an['end'],an['rule']
        st['total']+=1
        if e>len(t): st['oob']+=1; continue
        frag=t[s:e]
        if rule=='qalqalah': ok=any(c in QAL for c in frag)
        elif rule=='lam_shamsiyyah': ok=('ل' in frag)
        elif rule=='hamzat_wasl': ok=('ٱ' in frag or 'ا' in frag)
        elif rule=='madd_6': ok=any(c in 'اوىيٰٓ' for c in frag)
        else: continue
        st['checked']+=1
        if ok: st['ok']+=1
        else:
            bad[rule]+=1
            if len(ex)<5: ex.append((an_row['surah'],an_row['ayah'],rule,repr(frag)))
print(dict(st)); print('bad:',dict(bad)); [print('  ',e) for e in ex]
