# -*- coding: utf-8 -*-
"""Режет большие файлы данных на части по сурам.

Зачем: раньше приложение скачивало весь Коран со всеми переводами (5 МБ)
ещё до показа списка сур. Теперь при открытии суры грузится только она.
Большие файлы остаются на месте — они нужны для поиска по всему Корану
и для офлайна; их приложение тянет только когда это действительно нужно.
"""
import json, os, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), 'site', 'data')
OUT  = os.path.join(DATA, 's')

J = lambda n: json.load(open(os.path.join(DATA, n + '.json'), encoding='utf-8'))

def write(sub, idx, obj):
    d = os.path.join(OUT, sub)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, str(idx) + '.json'), 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, separators=(',', ':'))

if os.path.isdir(OUT):
    shutil.rmtree(OUT)

total = 0

# --- тексты: арабский и переводы (список из 114 списков аятов) ---
for name in ['ar', 'ru-abuadel', 'en-pickthall']:
    d = J(name)
    for i, sura in enumerate(d):
        write(name, i + 1, sura)
    total += len(d)
    print('%-28s %3d файлов' % (name, len(d)))

# --- таджвид: разметка по сурам, а общее (правила, басмала) отдельно ---
tj = J('tajweed')
meta = {k: v for k, v in tj.items() if k != 'data'}
with open(os.path.join(DATA, 'tajweed-meta.json'), 'w', encoding='utf-8') as f:
    json.dump(meta, f, ensure_ascii=False, separators=(',', ':'))
for i, sura in enumerate(tj['data']):
    write('tajweed', i + 1, sura)
total += len(tj['data'])
print('%-28s %3d файлов + tajweed-meta.json' % ('tajweed', len(tj['data'])))

# --- знаки остановки: ключи вида "сура:аят" раскладываем по сурам ---
wq = J('waqf')
bysura = {}
for key, val in wq.items():
    s = int(key.split(':')[0])
    bysura.setdefault(s, {})[key] = val
for i in range(1, 115):
    write('waqf', i, bysura.get(i, {}))
total += 114
print('%-28s %3d файлов' % ('waqf', 114))

# --- тайминги слов по чтецам ---
n_t = 0
for fn in sorted(os.listdir(DATA)):
    if not fn.startswith('time-') or not fn.endswith('.json'):
        continue
    name = fn[:-5]
    d = J(name)
    for i, sura in enumerate(d):
        write(name, i + 1, sura)
    n_t += len(d)
    print('%-28s %3d файлов' % (name, len(d)))
total += n_t

def size(p):
    return sum(os.path.getsize(os.path.join(r, f))
               for r, _, fs in os.walk(p) for f in fs)

print('\nвсего частей: %d, занимают %.1f МБ' % (total, size(OUT) / 1048576))
fat = os.path.join(OUT, 'ar', '1.json')
print('для примера, «Аль-Фатиха» по-арабски: %d байт' % os.path.getsize(fat))
