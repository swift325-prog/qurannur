# Знаки остановки (вакф) из варианта Танзиль с паузами.
#
# Полностью заменить текст нельзя: смещения разметки таджвида рассчитаны на тот
# вариант, что уже лежит в приложении (проверено — 99,3% против 64%). Поэтому из
# файла с паузами берутся только сами знаки и номер слова, после которого они
# стоят; текст остаётся прежним, разметка не сдвигается.
# usage: python3 -I prep5.py <с_паузами.txt> <наш_текст.txt> <out.json>
import sys, io, json, re, difflib

src_path, base_path, out_path = sys.argv[1], sys.argv[2], sys.argv[3]

MARK_ONLY = re.compile('^[ۖ-ۜ۩]+$')
HAS_MARK  = re.compile('[ۖ-ۜ۩]')
LETTERS   = re.compile('[^ء-يٱ-ۓ]')

def load(p):
    d = {}
    for line in io.open(p, encoding='utf-8-sig'):
        line = line.rstrip('\n').strip()
        if not line or line.startswith('#') or '|' not in line: continue
        s, a, t = line.split('|', 2)
        d[(int(s), int(a))] = t
    return d

def bare(w): return LETTERS.sub('', w)

src, base = load(src_path), load(base_path)
assert len(src) == len(base) == 6236

out, total, realigned = {}, 0, 0
for key in sorted(base):
    base_words = base[key].split()
    marks = []            # (индекс слова в тексте-источнике, знак)
    src_words = []
    for w in src[key].split():
        if MARK_ONLY.match(w):
            marks.append((len(src_words) - 1, w))
        elif HAS_MARK.search(w):
            mk = HAS_MARK.findall(w)[0]
            # Малая син над садом (2:245, 7:69, 52:37, 88:22) — не сакта, а
            # указание читать сад как син (Хафс по пути аш-Шатыбийи). Знак тот
            # же, но стоит внутри слова сразу после ص. Паузой это не считается.
            i = w.index(mk)
            if mk == '\u06dc' and i > 0 and w[i - 1] == 'ص':
                src_words.append(HAS_MARK.sub('', w))
            else:
                marks.append((len(src_words), mk))
                src_words.append(HAS_MARK.sub('', w))
        else:
            src_words.append(w)
    if not marks: continue

    if len(src_words) == len(base_words):
        mapping = list(range(len(src_words)))
    else:
        # слова разбиты иначе — сопоставляем по буквам
        realigned += 1
        a = [bare(w) for w in src_words]
        b = [bare(w) for w in base_words]
        mapping = [None] * len(a)
        for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            for k in range(i1, i2):
                mapping[k] = min(j1 + (k - i1), len(b) - 1) if op != 'delete' else (j1 - 1 if j1 else 0)

    got = []
    for idx, m in marks:
        if idx < 0: continue
        j = mapping[idx] if idx < len(mapping) and mapping[idx] is not None else None
        if j is None: continue
        got.append([j, m])
        total += 1
    if got: out['%d:%d' % key] = got

json.dump(out, io.open(out_path, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('аятов со знаками:', len(out), '| знаков всего:', total, '| пересобрано по буквам:', realigned)
kinds = {}
for v in out.values():
    for _, m in v: kinds[m] = kinds.get(m, 0) + 1
print('по видам:', ', '.join('%s %d' % (k, n) for k, n in sorted(kinds.items(), key=lambda x: -x[1])))
