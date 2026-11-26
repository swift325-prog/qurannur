import json, os, sys
D, O = sys.argv[1], sys.argv[2]
# 1) Arabic text from the exact Tanzil file the tajweed offsets refer to
ayahs = {}
for line in open(os.path.join(D,'quran-uthmani-tanzil.txt'), encoding='utf-8-sig'):
    line = line.rstrip('\n').strip()
    if not line or '|' not in line: continue
    s,a,t = line.split('|',2)
    ayahs[(int(s),int(a))] = t
assert len(ayahs)==6236
# Tanzil's uthmani file glues the basmala onto ayah 1 of every surah except 1 and 9.
BISM = ayahs[(1,1)]
PFX  = BISM + ' '
SHIFT = {}
for (su,ay) in list(ayahs):
    if ay==1 and su not in (1,9) and ayahs[(su,ay)].startswith(PFX):
        ayahs[(su,ay)] = ayahs[(su,ay)][len(PFX):]
        SHIFT[(su,ay)] = len(PFX)
print('stripped basmala from', len(SHIFT), 'surahs')
surahs = json.load(open(os.path.join(O,'surahs.json'), encoding='utf-8'))
ar = []
for s in surahs:
    n = s[3]
    rows = [ayahs[(s[0], i+1)] for i in range(n)]
    ar.append(rows)
json.dump(ar, open(os.path.join(O,'ar.json'),'w',encoding='utf-8'), ensure_ascii=False, separators=(',',':'))

# 2) tajweed -> per-char rule index with priority, compressed to runs
RULES = ['madd_6','madd_muttasil','madd_munfasil','madd_246','madd_2','qalqalah','ghunnah',
         'idghaam_ghunnah','ikhfa','ikhfa_shafawi','idghaam_shafawi','iqlab','idghaam_no_ghunnah',
         'idghaam_mutajanisayn','idghaam_mutaqaribayn','lam_shamsiyyah','hamzat_wasl','silent']
PRI = {r:i for i,r in enumerate(RULES)}   # lower index = higher priority
tj = json.load(open(os.path.join(D,'tajweed.json'), encoding='utf-8'))

# Ikhfa/iqlab spans in the source data cover the noon AND the letter after it
# (the nasal sound carries into it). Colour only the first base letter, the way
# printed colour-coded mushafs do.
TRIM = {'ikhfa', 'ikhfa_shafawi', 'iqlab'}
def is_base(ch):
    o = ord(ch)
    return (0x0621 <= o <= 0x064A) or o in (0x0671, 0x0672, 0x0673, 0x0675) or (0x0677 <= o <= 0x06D3)
def trim_end(text, a, b):
    seen = 0
    for i in range(a, min(b, len(text))):
        if is_base(text[i]):
            seen += 1
            if seen == 2: return i
    return b
by = {}
unknown=set()
for row in tj:
    key=(row['surah'],row['ayah'])
    t = ayahs.get(key)
    if t is None: continue
    sh = SHIFT.get(key, 0)
    marks = [None]*len(t)
    for an in sorted(row['annotations'], key=lambda a: PRI.get(a['rule'], 99), reverse=True):
        r = an['rule']
        if r not in PRI: unknown.add(r); continue
        a0, a1 = an['start']-sh, an['end']-sh
        if a1 <= 0: continue
        if r in TRIM: a1 = trim_end(t, max(0,a0), a1)
        for i in range(max(0,a0), min(len(t), a1)):
            marks[i] = PRI[r]
    runs=[]; i=0
    while i < len(marks):
        if marks[i] is None: i+=1; continue
        j=i
        while j+1 < len(marks) and marks[j+1]==marks[i]: j+=1
        runs.append([i, j+1, marks[i]]); i=j+1
    if runs: by[key]=runs
out=[]
for s in surahs:
    out.append([by.get((s[0], i+1), []) for i in range(s[3])])
bism_runs = by.get((1,1), [])
json.dump({'rules':RULES,'data':out,'bism':BISM,'bismRuns':bism_runs}, open(os.path.join(O,'tajweed.json'),'w',encoding='utf-8'),
          ensure_ascii=False, separators=(',',':'))
print('unknown rules:', unknown or 'none')
print('ar.json', round(os.path.getsize(os.path.join(O,'ar.json'))/1024),'KB')
print('tajweed.json', round(os.path.getsize(os.path.join(O,'tajweed.json'))/1024),'KB')
print('sample 1:1 ->', out[0][0][:4], '| text', ar[0][0][:12])
