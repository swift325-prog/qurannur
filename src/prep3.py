import json, os, sys
RAW, O = sys.argv[1], sys.argv[2]
surahs = json.load(open(os.path.join(O,'surahs.json'), encoding='utf-8'))
ar = json.load(open(os.path.join(O,'ar.json'), encoding='utf-8'))
RECITERS = ['Alafasy_128kbps','Husary_Muallim_128kbps','Abdul_Basit_Murattal_64kbps',
            'Minshawy_Murattal_128kbps','Saood_ash-Shuraym_128kbps']
for rec in RECITERS:
    src = os.path.join(RAW, rec + '.json')
    if not os.path.exists(src): print('skip', rec); continue
    rows = json.load(open(src, encoding='utf-8'))
    by = {(r['surah'], r['ayah']): r.get('segments') or [] for r in rows}
    out, kept, clipped = [], 0, 0
    for s in surahs:
        chap = []
        for i in range(s[3]):
            nw = len(ar[s[0]-1][i].split())
            flat = []
            for seg in by.get((s[0], i+1), []):
                w0, w1, t0, t1 = seg[0], seg[1], seg[2], seg[3]
                if w0 >= nw: clipped += 1; continue
                if w1 > nw: w1 = nw; clipped += 1
                flat += [w0, w1, t0, t1]
            if flat: kept += 1
            chap.append(flat)
        out.append(chap)
    p = os.path.join(O, 'time-' + rec + '.json')
    json.dump(out, open(p,'w',encoding='utf-8'), separators=(',',':'))
    print(rec, 'ayahs with timings:', kept, '| clipped:', clipped, '|', round(os.path.getsize(p)/1024), 'KB')
