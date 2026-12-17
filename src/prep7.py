# -*- coding: utf-8 -*-
"""Собирает site/data/drills.json — прогонки для уроков.

Слова берутся из текста Корана (ar.json, Tanzil) и из разметки таджвида
(tajweed.json). Ничего не придумывается: огласовки те, что стоят в тексте.
Каждое слово хранится с сурой и аятом, откуда взято, и с диапазоном
подсветки — той части слова, где срабатывает правило.
"""
import json, collections, os

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(os.path.dirname(HERE), 'site', 'data')

AR = json.load(open(os.path.join(SITE, 'ar.json'), encoding='utf-8'))
TJ = json.load(open(os.path.join(SITE, 'tajweed.json'), encoding='utf-8'))
WQ = json.load(open(os.path.join(SITE, 'waqf.json'), encoding='utf-8'))
RULES = TJ['rules']
TJD = TJ['data']

LET   = set('ابتثجحخدذرزسشصضطظعغفقكلمنهوي')
HAMZA = set('أإؤئءٱآ')
TA    = 'ة'
FATHA, KASRA, DAMMA = 'َ', 'ِ', 'ُ'
TANW  = set('ًٌٍ')          # ан ин ун
SUKUN, SHADDA = 'ْ', 'ّ'
MADDA, DAGGER = 'ٓ', 'ٰ'         # ٓ  и  ٰ
SMALL = set('ۡۜ۟۠ۢۥۦ۪ۭۧۨ۫۬')
WAQF  = set('ۖۗۘۙۚۛۜ۝۞')

LIMIT = 16


def words_with_pos(text):
    """[(слово, смещение начала в аяте)] — пробелы пропускаются."""
    out, i = [], 0
    for w in text.split(' '):
        if w:
            out.append((w, i))
        i += len(w) + 1
    return out


def clean(word, allow):
    """Слово состоит только из букв и разрешённых значков."""
    for ch in word:
        if ch in LET or ch in HAMZA or ch == TA:
            continue
        if ch in allow:
            continue
        return False
    return True


def letters(word):
    return sum(1 for ch in word if ch in LET or ch in HAMZA or ch == TA)


def collect(test, allow=None, maxlet=7, minlet=2):
    """Проходит по всему Корану и собирает слова, прошедшие проверку."""
    seen = collections.Counter()
    where = {}
    for si, sura in enumerate(AR):
        for ai, ayah in enumerate(sura):
            for w, _ in words_with_pos(ayah):
                n = letters(w)
                if n < minlet or n > maxlet:
                    continue
                if allow is not None and not clean(w, allow):
                    continue
                hl = test(w)
                if hl is None:
                    continue
                seen[w] += 1
                if w not in where:
                    where[w] = (si + 1, ai + 1, hl)
    out = []
    for w, _ in seen.most_common(LIMIT):
        s, a, hl = where[w]
        item = {'w': w, 's': s, 'a': a}
        if hl:
            item['h'] = hl
        out.append(item)
    return out


def by_rule(rule_name, maxlet=8, need_haraka=False, limit=LIMIT):
    """Слова, в которых таджвид-разметка отметила нужное правило."""
    ri = RULES.index(rule_name)
    seen = collections.Counter()
    where = {}
    for si, sura in enumerate(TJD):
        for ai, runs in enumerate(sura):
            ayah = AR[si][ai]
            wp = words_with_pos(ayah)
            for st, en, r in runs:
                if r != ri:
                    continue
                for w, off in wp:
                    if off <= st < off + len(w):
                        if letters(w) > maxlet or (need_haraka and not has_haraka(w)):
                            break
                        seen[w] += 1
                        if w not in where:
                            where[w] = (si + 1, ai + 1, [st - off, min(en, off + len(w)) - off])
                        break
    out = []
    for w, _ in seen.most_common(limit):
        s, a, hl = where[w]
        out.append({'w': w, 's': s, 'a': a, 'h': hl})
    return out


def by_rule_ctx(rule_name, maxlet=8, limit=LIMIT):
    """Как by_rule, но если правило срабатывает на последней букве слова,
    в пример попадает и следующее слово: иначе правила просто не видно —
    ученик смотрит на «мин» и не понимает, что с чем сливается."""
    ri = RULES.index(rule_name)
    seen, where, order = collections.Counter(), {}, []
    for si, sura in enumerate(TJD):
        for ai, runs in enumerate(sura):
            ayah = AR[si][ai]
            wp = words_with_pos(ayah)
            for st, en, r in runs:
                if r != ri:
                    continue
                for k, (w, off) in enumerate(wp):
                    if not (off <= st < off + len(w)):
                        continue
                    if letters(w) > maxlet:
                        break
                    hl = [st - off, min(en, off + len(w)) - off]
                    tail = w[hl[1]:]
                    frag = w
                    if not any(ch in LET or ch in HAMZA or ch == TA for ch in tail) and k + 1 < len(wp):
                        nxt = wp[k + 1][0]
                        if letters(nxt) <= maxlet:
                            frag = w + ' ' + nxt
                    if frag not in seen:
                        order.append(frag)
                        where[frag] = (si + 1, ai + 1, hl)
                    seen[frag] += 1
                    break
    best = sorted(order, key=lambda f: -seen[f])[:limit]
    return [{'w': f, 's': where[f][0], 'a': where[f][1], 'h': where[f][2]} for f in best]


def span(word, i):
    """Диапазон подсветки: сама буква вместе со всеми её значками."""
    base = i
    while base > 0 and not (word[base] in LET or word[base] in HAMZA or word[base] == TA):
        base -= 1
    end = i + 1
    while end < len(word) and not (word[end] in LET or word[end] in HAMZA or word[end] == TA):
        end += 1
    return [base, end]


def pos(word, chars):
    for i, ch in enumerate(word):
        if ch in chars:
            return span(word, i)
    return None


def has_haraka(word):
    return any(ch in (FATHA, KASRA, DAMMA) for ch in word)


drills = {}

# --- урок 2 и 3: простые слова, только три огласовки -----------------
plain = {FATHA, KASRA, DAMMA}
drills['simple'] = collect(lambda w: [], allow=plain, maxlet=3)

# --- урок 4: танвин ---------------------------------------------------
drills['tanween'] = collect(
    lambda w: pos(w, TANW),
    allow=plain | TANW | {DAGGER}, maxlet=6)

# --- урок 5: сукун и шадда -------------------------------------------
drills['sukun'] = collect(
    lambda w: pos(w, {SUKUN}),
    allow=plain | {SUKUN}, maxlet=6)
drills['shadda'] = collect(
    lambda w: pos(w, {SHADDA}),
    allow=plain | {SHADDA, SUKUN}, maxlet=6)

# --- урок 6: три степени долготы -------------------------------------
drills['madd2']      = by_rule('madd_2')
drills['maddMut']    = by_rule('madd_muttasil', limit=8)
drills['maddMun']    = by_rule('madd_munfasil', limit=8)
drills['madd6']      = by_rule('madd_6', need_haraka=True, limit=8)
drills['madd246']    = by_rule('madd_246')

# --- урок 7: два вида хамзы ------------------------------------------
drills['hamzaWasl'] = by_rule('hamzat_wasl')
drills['hamzaQat']  = collect(
    lambda w: None if '\u0671' in w else pos(w, set('أإؤئء')),
    allow=plain | {SUKUN, SHADDA} | TANW, maxlet=6)

# --- урок 8: солнечные и лунные --------------------------------------
drills['lamShams'] = by_rule('lam_shamsiyyah')

def lunar(w):
    # слово с артиклем, где над лям стоит сукун — значит её читают
    i = w.find('ٱ')          # ٱ
    if i < 0 or i + 2 >= len(w):
        return None
    if w[i + 1] != 'ل':
        return None
    return span(w, i + 2) if w[i + 2] == SUKUN else None

drills['lamQamar'] = collect(lunar, allow=plain | {SUKUN, DAGGER}, maxlet=8)

# вперемешку, чтобы ученик смотрел на значки, а не угадывал по порядку
mix = []
for a, b in zip(drills['lamShams'], drills['lamQamar']):
    mix.append(dict(a, k='s'))
    mix.append(dict(b, k='q'))
drills['lamMix'] = mix[:LIMIT]

# --- урок 9: та марбута ----------------------------------------------
def ta_end(w):
    core = [i for i, ch in enumerate(w) if ch in LET or ch in HAMZA or ch == TA]
    if not core or w[core[-1]] != TA:
        return None
    return span(w, core[-1])

drills['taMarbuta'] = collect(ta_end, allow=plain | TANW | {SUKUN, SHADDA, DAGGER}, maxlet=7)

# --- урок 10: знаки остановки ----------------------------------------
SIGNS = ['ۘ', 'ۗ', 'ۖ', 'ۚ', 'ۙ', 'ۛ', 'ۜ']
ex = {s: [] for s in SIGNS}
for key, marks in WQ.items():
    si, ai = (int(x) for x in key.split(':'))
    ayah = AR[si - 1][ai - 1]
    wp = words_with_pos(ayah)
    for wi, sign in marks:
        if sign not in ex or len(ex[sign]) >= 3:
            continue
        # В waqf.json номер слова считается от нуля, и знак стоит ПОСЛЕ
        # этого слова — так же, как его рисует читалка. Раньше номер читался
        # как счёт от единицы, и в примерах знак оказывался на слово раньше.
        if wi < 0 or wi >= len(wp):
            continue
        frag = ' '.join(w for w, _ in wp[max(0, wi - 2):wi + 1])
        ex[sign].append({'w': frag + ' ' + sign, 's': si, 'a': ai})
drills['waqf'] = ex

# --- уроки 12-17: правила таджвида ------------------------------------
# Всё, что размечено в тексте, берём из разметки. Изхар, лям в слове
# «Аллах» и ра в ней не размечены — ищем их сами по огласовкам.

THROAT = set('ءأإؤئهعحغخ')     # буквы горла: после них нун читается чисто

drills['ghunnah']     = by_rule('ghunnah')
drills['idghaamGh'] = by_rule_ctx('idghaam_ghunnah')
drills['idghaamNo'] = by_rule_ctx('idghaam_no_ghunnah')
drills['iqlab'] = by_rule_ctx('iqlab')
drills['ikhfa'] = by_rule_ctx('ikhfa')
drills['ikhfaShaf'] = by_rule_ctx('ikhfa_shafawi')
drills['idghaamShaf'] = by_rule_ctx('idghaam_shafawi')
drills['qalqalah']    = by_rule('qalqalah')

def nun_izhar(w):
    """Нун с сукуном, за которым идёт буква горла — читается чисто."""
    for i, ch in enumerate(w):
        if ch != 'ن' or i + 1 >= len(w) or w[i + 1] != SUKUN:
            continue
        for j in range(i + 2, len(w)):
            if w[j] in LET or w[j] in HAMZA:
                return [i, j + 1] if w[j] in THROAT else None
    return None

drills['izhar'] = collect(nun_izhar, allow=plain | {SUKUN, SHADDA, DAGGER} | TANW, maxlet=7)

def mim_izhar(w):
    """Мим с сукуном, за которым НЕ б и не м — губы просто смыкаются."""
    for i, ch in enumerate(w):
        if ch != 'م' or i + 1 >= len(w) or w[i + 1] != SUKUN:
            continue
        for j in range(i + 2, len(w)):
            if w[j] in LET or w[j] in HAMZA:
                return [i, j + 1] if w[j] not in ('ب', 'م') else None
    return None

drills['izharShaf'] = collect(mim_izhar, allow=plain | {SUKUN, SHADDA, DAGGER} | TANW, maxlet=7)

def lam_allah_pos(w):
    """Позиция ляма в слове «Аллах»: два ляма подряд, второй с шаддой,
    дальше ха в конце слова. Возвращает (начало ляма, позиция подсветки)."""
    core = [k for k, ch in enumerate(w) if ch in LET or ch in HAMZA or ch == TA]
    if len(core) < 3 or w[core[-1]] != 'ه':
        return None
    for n in range(1, len(core) - 1):
        i = core[n]
        if w[i] != 'ل' or w[core[n - 1]] != 'ل':
            continue
        if i + 1 >= len(w) or w[i + 1] != SHADDA:
            continue
        if core[n + 1] != core[-1]:
            continue
        return (i, span(w, i))
    return None


def last_haraka(w):
    h = None
    for ch in w:
        if ch in (FATHA, KASRA, DAMMA):
            h = ch
    return h


def lam_scan():
    """Твёрдый лям или мягкий, решает огласовка перед ним. Если в самом
    слове её нет (ٱللَّه с соединительным алифом), смотрим предыдущее слово —
    при слитном чтении именно оно и задаёт звук."""
    seen = {'h': {}, 'l': {}}
    order = {'h': [], 'l': []}
    for si, sura in enumerate(AR):
        for ai, ayah in enumerate(sura):
            wp = words_with_pos(ayah)
            for k, (w, _) in enumerate(wp):
                r = lam_allah_pos(w)
                if not r:
                    continue
                i, hl = r
                before = last_haraka(w[:i])
                frag, shift = w, 0
                if before is None:
                    if k == 0:
                        before = FATHA          # начинают чтение — «Аллāху»
                    else:
                        prev = wp[k - 1][0]
                        if any(ch in TANW for ch in prev):
                            continue            # танвин перед — случай для другого урока
                        before = last_haraka(prev)
                        if before is None:
                            continue
                        frag, shift = prev + ' ' + w, len(prev) + 1
                kind = 'l' if before == KASRA else 'h'
                if frag in seen[kind]:
                    seen[kind][frag][0] += 1
                    continue
                seen[kind][frag] = [1, si + 1, ai + 1, [hl[0] + shift, hl[1] + shift]]
                order[kind].append(frag)
    out = {}
    for kind in ('h', 'l'):
        best = sorted(order[kind], key=lambda f: -seen[kind][f][0])[:LIMIT]
        out[kind] = [{'w': f, 's': seen[kind][f][1], 'a': seen[kind][f][2],
                      'h': seen[kind][f][3]} for f in best]
    return out


_lam = lam_scan()
drills['lamHeavy'] = _lam['h']
drills['lamLight'] = _lam['l']

def ra_pick(vowels):
    def test(w):
        for i, ch in enumerate(w):
            if ch != 'ر':
                continue
            for j in range(i + 1, len(w)):
                if w[j] in (FATHA, KASRA, DAMMA):
                    return span(w, i) if w[j] in vowels else None
                if w[j] in LET or w[j] in HAMZA:
                    break
        return None
    return test

drills['raHeavy'] = collect(ra_pick({FATHA, DAMMA}), allow=plain | {SUKUN, SHADDA, DAGGER}, maxlet=6)
drills['raLight'] = collect(ra_pick({KASRA}), allow=plain | {SUKUN, SHADDA, DAGGER}, maxlet=6)

# Отрицательные примеры: без них в тесте нельзя спросить «правило здесь есть?»
QALQ = set('قطبجد')

def no_qalqalah(w):
    hit = None
    for i, ch in enumerate(w):
        if i + 1 < len(w) and w[i + 1] == SUKUN and (ch in LET or ch in HAMZA):
            if ch in QALQ:
                return None
            hit = span(w, i)
    return hit

drills['noQalqalah'] = collect(no_qalqalah, allow=plain | {SUKUN, DAGGER}, maxlet=6)

def no_ghunnah(w):
    """Нун или мим есть, но без шадды — гунна не нужна. Слова, которые
    кончаются на нун или мим, не берём: там всё решает следующее слово."""
    core = [k for k, ch in enumerate(w) if ch in LET or ch in HAMZA or ch == TA]
    if not core or w[core[-1]] in ('ن', 'م'):
        return None
    found = False
    for i, ch in enumerate(w):
        if ch not in ('ن', 'م'):
            continue
        found = True
        # нужна своя огласовка: с сукуном нун гудит при ихфе, с шаддой — всегда
        if i + 1 >= len(w) or w[i + 1] not in (FATHA, KASRA, DAMMA):
            return None
    return [] if found else None

drills['noGhunnah'] = collect(no_ghunnah, allow=plain | {SUKUN, DAGGER}, maxlet=6)

# вперемешку — чтобы ученик смотрел на огласовку, а не на порядок
for name, a, b in (('lamMixAllah', 'lamHeavy', 'lamLight'), ('raMix', 'raHeavy', 'raLight')):
    mix = []
    for x, y in zip(drills[a], drills[b]):
        mix.append(dict(x, k='h'))
        mix.append(dict(y, k='l'))
    drills[name] = mix[:LIMIT]

# --- примеры по буквам: по одному на каждую букву, запускающую правило ---
# Их печатать руками нельзя: значки в тексте идут в своём порядке
# (шадда раньше огласовки), и набранное на глаз слово не совпадёт.

def ex_rule(rule_name, letters, maxlet=8):
    """По примеру на каждую букву-триггер, из разметки таджвида."""
    ri = RULES.index(rule_name)
    by, where = {}, {}
    for si, sura in enumerate(TJD):
        for ai, runs in enumerate(sura):
            ayah = AR[si][ai]
            wp = words_with_pos(ayah)
            for st, en, r in runs:
                if r != ri:
                    continue
                for k, (w, off) in enumerate(wp):
                    if not (off <= st < off + len(w)):
                        continue
                    if letters(w) > maxlet if False else nlet(w) > maxlet:
                        break
                    hl = [st - off, min(en, off + len(w)) - off]
                    trig = first_letter(w, hl[1])
                    frag = w
                    if trig is None and k + 1 < len(wp):
                        nxt = wp[k + 1][0]
                        if nlet(nxt) > maxlet:
                            break
                        frag = w + ' ' + nxt
                        trig = first_letter(nxt, 0)
                    if trig is None:
                        break
                    key = (trig, frag)
                    by.setdefault(trig, collections.Counter())[frag] += 1
                    where.setdefault(key, (si + 1, ai + 1, hl))
                    break
    out = []
    for L in letters:
        if L not in by:
            continue
        frag = by[L].most_common(1)[0][0]
        s_, a_, hl = where[(L, frag)]
        out.append({'w': frag, 's': s_, 'a': a_, 'h': hl, 'n': L})
    return out


def nlet(w):
    return letters(w)


def first_letter(frag, start):
    for i in range(start, len(frag)):
        if frag[i] in LET or frag[i] in HAMZA:
            return frag[i]
    return None


def ex_custom(test, labels, maxlet=8):
    """То же, но правило ищем сами: test(слово, следующее) -> (метка, фрагмент, подсветка)."""
    by, where = {}, {}
    for si, sura in enumerate(AR):
        for ai, ayah in enumerate(sura):
            wp = words_with_pos(ayah)
            for k, (w, _) in enumerate(wp):
                if nlet(w) > maxlet:
                    continue
                nxt = wp[k + 1][0] if k + 1 < len(wp) else None
                r = test(w, nxt)
                if not r:
                    continue
                lab, frag, hl = r
                by.setdefault(lab, collections.Counter())[frag] += 1
                where.setdefault((lab, frag), (si + 1, ai + 1, hl))
    out = []
    for lab in labels:
        if lab not in by:
            continue
        frag = by[lab].most_common(1)[0][0]
        s_, a_, hl = where[(lab, frag)]
        out.append({'w': frag, 's': s_, 'a': a_, 'h': hl, 'n': labels[lab]})
    return out


THROAT_L = 'ءهعحغخ'

def t_izhar_ex(w, nxt):
    for i, ch in enumerate(w):
        if ch != 'ن' or i + 1 >= len(w) or w[i + 1] != SUKUN:
            continue
        trig = first_letter(w, i + 2)
        if trig:
            return (trig, w, [i, i + 2]) if trig in THROAT_L else None
        if nxt and nlet(nxt) <= 8:
            trig = first_letter(nxt, 0)
            if trig in THROAT_L:
                return (trig, w + ' ' + nxt, [i, i + 2])
    return None

def t_mim_izhar_ex(w, nxt):
    for i, ch in enumerate(w):
        if ch != 'م' or i + 1 >= len(w) or w[i + 1] != SUKUN:
            continue
        trig = first_letter(w, i + 2)
        if trig and trig not in 'بم':
            return (trig, w, [i, i + 2])
    return None

QALQ_L = 'قطبجد'

def t_qalq_mid_ex(w, nxt):
    core = [k for k, ch in enumerate(w) if ch in LET or ch in HAMZA or ch == TA]
    for i, ch in enumerate(w):
        if ch in QALQ_L and i + 1 < len(w) and w[i + 1] == SUKUN and i != core[-1]:
            return (ch, w, [i, i + 2])
    return None

def t_qalq_end_ex(w, nxt):
    core = [k for k, ch in enumerate(w) if ch in LET or ch in HAMZA or ch == TA]
    if not core:
        return None
    last = core[-1]
    if w[last] not in QALQ_L:
        return None
    if any(ch in (FATHA, KASRA, DAMMA, SHADDA) for ch in w[last + 1:]):
        return None
    return (w[last], w, span(w, last))

def t_ghunnah_ex(w, nxt):
    """Шадда на первой букве слова приходит от слияния с предыдущим
    словом — как пример на гунну это сбивает, берём только внутри слова."""
    core = [k for k, ch in enumerate(w) if ch in LET or ch in HAMZA or ch == TA]
    for i, ch in enumerate(w):
        if ch in 'نم' and i + 1 < len(w) and w[i + 1] == SHADDA:
            if core and i == core[0]:
                return None
            return (ch, w, span(w, i))
    return None

def t_lam_ex(w, nxt):
    return None

def t_ra_ex(w, nxt):
    for i, ch in enumerate(w):
        if ch != 'ر':
            continue
        nx = w[i + 1] if i + 1 < len(w) else ''
        if nx in (FATHA, DAMMA, KASRA):
            return ({FATHA: 'f', DAMMA: 'd', KASRA: 'k'}[nx], w, span(w, i))
        if nx == SUKUN:
            prev = None
            for ch2 in w[:i]:
                if ch2 in (FATHA, KASRA, DAMMA):
                    prev = ch2
            if prev == KASRA:
                return ('sk', w, span(w, i))
            if prev in (FATHA, DAMMA):
                return ('sf', w, span(w, i))
    return None

L_RU = lambda ch: ch
drills['exIzhar']     = ex_custom(t_izhar_ex, {c: c for c in THROAT_L})
drills['exMimIzhar']  = ex_custom(t_mim_izhar_ex, {c: c for c in 'دتسوش'})
drills['exQalqMid']   = ex_custom(t_qalq_mid_ex, {c: c for c in QALQ_L})
drills['exQalqEnd']   = ex_custom(t_qalq_end_ex, {c: c for c in QALQ_L})
drills['exGhunnah']   = ex_custom(t_ghunnah_ex, {'ن': 'ن', 'م': 'م'})
drills['exRa']        = ex_custom(t_ra_ex, {'f': 'фатха', 'd': 'дамма', 'k': 'кясра',
                                            'sf': 'сукун после фатхи', 'sk': 'сукун после кясры'})
drills['exIdghGh']    = ex_rule('idghaam_ghunnah', 'ينمو')
drills['exIdghNo']    = ex_rule('idghaam_no_ghunnah', 'رل')
drills['exIqlab']     = ex_rule('iqlab', 'ب')
drills['exIkhfa']     = ex_rule('ikhfa', 'تثجدذزسشصضطظفقك')
drills['exMimIkhfa']  = ex_rule('ikhfa_shafawi', 'ب')
drills['exMimIdgh']   = ex_rule('idghaam_shafawi', 'م')

# лям в слове «Аллах»: по примеру на каждую огласовку перед ним
_lam_ex = {'h': [], 'd': [], 'l': []}
_lam_cnt = {'h': collections.Counter(), 'd': collections.Counter(), 'l': collections.Counter()}
_lam_where = {}
for si, sura in enumerate(AR):
    for ai, ayah in enumerate(sura):
        wp = words_with_pos(ayah)
        for k, (w, _) in enumerate(wp):
            r = lam_allah_pos(w)
            if not r:
                continue
            i, hl = r
            before = last_haraka(w[:i])
            frag, shift = w, 0
            if before is None:
                if k == 0:
                    before = FATHA
                else:
                    prev = wp[k - 1][0]
                    if any(ch in TANW for ch in prev):
                        continue
                    before = last_haraka(prev)
                    if before is None:
                        continue
                    frag, shift = prev + ' ' + w, len(prev) + 1
            kind = {FATHA: 'h', DAMMA: 'd', KASRA: 'l'}[before]
            _lam_cnt[kind][frag] += 1
            _lam_where.setdefault((kind, frag), (si + 1, ai + 1, [hl[0] + shift, hl[1] + shift]))
LAM_RU = {'h': 'после фатхи — твёрдый', 'd': 'после даммы — твёрдый', 'l': 'после кясры — мягкий'}
drills['exLam'] = []
for kind in ('h', 'd', 'l'):
    for frag, _ in _lam_cnt[kind].most_common(1):
        s_, a_, hl = _lam_where[(kind, frag)]
        drills['exLam'].append({'w': frag, 's': s_, 'a': a_, 'h': hl, 'n': LAM_RU[kind]})

out = {'note': 'слова взяты из текста Корана (Tanzil), огласовки не изменялись',
       'drills': drills}
path = os.path.join(SITE, 'drills.json')
json.dump(out, open(path, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

for k, v in drills.items():
    n = sum(len(x) for x in v.values()) if isinstance(v, dict) else len(v)
    print('%-12s %3d' % (k, n))
print('\nзаписано:', path, os.path.getsize(path), 'байт')
