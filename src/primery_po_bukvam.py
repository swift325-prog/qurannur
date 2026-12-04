# -*- coding: utf-8 -*-
"""Для каждого правила подбирает из Корана по примеру на каждую букву,
которая это правило запускает. Ничего не придумывается."""
import json, collections, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(os.path.dirname(HERE), 'site', 'data')
AR = json.load(open(os.path.join(SITE, 'ar.json'), encoding='utf-8'))
TJ = json.load(open(os.path.join(SITE, 'tajweed.json'), encoding='utf-8'))
RULES, TJD = TJ['rules'], TJ['data']

LET = set('ابتثجحخدذرزسشصضطظعغفقكلمنهوي')
HAMZA = set('أإؤئءٱآ')
FATHA, KASRA, DAMMA, SUKUN, SHADDA = 'َ', 'ِ', 'ُ', 'ْ', 'ّ'

def words(text):
    out, i = [], 0
    for w in text.split(' '):
        if w: out.append((w, i))
        i += len(w) + 1
    return out

def nletters(w):
    return sum(1 for ch in w if ch in LET or ch in HAMZA or ch == 'ة')

def next_letter(frag, after):
    """Первая настоящая буква после позиции after."""
    for i in range(after, len(frag)):
        if frag[i] in LET or frag[i] in HAMZA:
            return frag[i], i
    return None, -1

def scan(rule, maxlet=7):
    """Возвращает {буква-триггер: Counter(фрагмент)} для правила."""
    ri = RULES.index(rule)
    by = collections.defaultdict(collections.Counter)
    where = {}
    for si, sura in enumerate(TJD):
        for ai, runs in enumerate(sura):
            ayah = AR[si][ai]
            wp = words(ayah)
            for st, en, r in runs:
                if r != ri: continue
                for k, (w, off) in enumerate(wp):
                    if not (off <= st < off + len(w)): continue
                    if nletters(w) > maxlet: break
                    hl_end = min(en, off + len(w)) - off
                    frag = w
                    trig, _ = next_letter(w, hl_end)
                    if trig is None and k + 1 < len(wp):
                        nxt = wp[k + 1][0]
                        if nletters(nxt) > maxlet: break
                        frag = w + ' ' + nxt
                        trig, _ = next_letter(nxt, 0)
                    if trig is None: break
                    by[trig][frag] += 1
                    where.setdefault((trig, frag), (si + 1, ai + 1))
                    break
    return by, where

def show(title, rule, letters=None, maxlet=7, per=1):
    by, where = scan(rule, maxlet)
    print('\n=== ' + title)
    keys = letters if letters else sorted(by, key=lambda L: -sum(by[L].values()))
    for L in keys:
        if L not in by:
            print('  %s — нет' % L); continue
        for frag, n in by[L].most_common(per):
            s, a = where[(L, frag)]
            print('  %s  %-28s %d:%d  (встречается %d)' % (L, frag, s, a, n))

THROAT = 'ءهعحغخ'
IDGH_GH = 'ينمو'
IDGH_NO = 'رل'
QALQ = 'قطبجد'

def scan_custom(test, maxlet=7):
    by = collections.defaultdict(collections.Counter)
    where = {}
    for si, sura in enumerate(AR):
        for ai, ayah in enumerate(sura):
            wp = words(ayah)
            for k, (w, _) in enumerate(wp):
                if nletters(w) > maxlet: continue
                nxt = wp[k + 1][0] if k + 1 < len(wp) else None
                r = test(w, nxt)
                if not r: continue
                trig, frag = r
                by[trig][frag] += 1
                where.setdefault((trig, frag), (si + 1, ai + 1))
    return by, where

def t_izhar(w, nxt):
    for i, ch in enumerate(w):
        if ch != 'ن' or i + 1 >= len(w) or w[i + 1] != SUKUN: continue
        trig, _ = next_letter(w, i + 2)
        if trig: return (trig, w) if trig in THROAT else None
        if nxt and nletters(nxt) <= 7:
            trig, _ = next_letter(nxt, 0)
            if trig in THROAT: return (trig, w + ' ' + nxt)
    return None

def t_izhar_shaf(w, nxt):
    for i, ch in enumerate(w):
        if ch != 'م' or i + 1 >= len(w) or w[i + 1] != SUKUN: continue
        trig, _ = next_letter(w, i + 2)
        if trig: return (trig, w) if trig not in 'بم' else None
    return None

def t_qalq_mid(w, nxt):
    core = [k for k, ch in enumerate(w) if ch in LET or ch in HAMZA or ch == 'ة']
    for i, ch in enumerate(w):
        if ch in QALQ and i + 1 < len(w) and w[i + 1] == SUKUN and i != core[-1]:
            return (ch, w)
    return None

def t_qalq_end(w, nxt):
    """Калькаля при остановке: буква последняя в слове, своей огласовки нет."""
    core = [k for k, ch in enumerate(w) if ch in LET or ch in HAMZA or ch == 'ة']
    if not core: return None
    last = core[-1]
    if w[last] not in QALQ: return None
    tail = w[last + 1:]
    if any(ch in (FATHA, KASRA, DAMMA, SHADDA) for ch in tail): return None
    return (w[last], w)

def t_ghunnah(w, nxt):
    for i, ch in enumerate(w):
        if ch in 'نم' and i + 1 < len(w) and w[i + 1] == SHADDA:
            return (ch, w)
    return None

show('Идгам с гунной', 'idghaam_ghunnah', list(IDGH_GH))
show('Идгам без гунны', 'idghaam_no_ghunnah', list(IDGH_NO))
show('Икляб', 'iqlab', ['ب'], per=2)
show('Ихфа (15 букв)', 'ikhfa', list('تثجدذزسشصضطظفقك'))
show('Ихфа шафави (мим перед б)', 'ikhfa_shafawi', ['ب'], per=2)
show('Идгам шафави (мим перед мим)', 'idghaam_shafawi', ['م'], per=2)

def show_custom(title, test, letters=None, per=1, maxlet=7):
    by, where = scan_custom(test, maxlet)
    print('\n=== ' + title)
    keys = letters if letters else sorted(by, key=lambda L: -sum(by[L].values()))
    for L in keys:
        if L not in by:
            print('  %s — нет' % L); continue
        for frag, n in by[L].most_common(per):
            s_, a_ = where[(L, frag)]
            print('  %s  %-28s %d:%d  (%d)' % (L, frag, s_, a_, n))

show_custom('Изхар — буквы горла', t_izhar, list(THROAT))
show_custom('Изхар шафави (мим перед прочими)', t_izhar_shaf, per=1)
show_custom('Калькаля в середине слова', t_qalq_mid, list(QALQ))
show_custom('Калькаля на остановке в конце', t_qalq_end, list(QALQ))
show_custom('Гунна', t_ghunnah, list('نم'), per=2)
