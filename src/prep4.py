# Список городов для выбора места: GeoNames cities15000 (CC BY 4.0).
# Русские названия: для России — отдельный выверенный список ru-cities (сопоставление
# по координатам), для остальных стран — название с языковой меткой ru из GeoNames,
# но только если его транслитерация близка к латинскому написанию: так отсеиваются
# исторические и разговорные формы («Сталино», «Хаджибей», «Питер»).
# usage: python3 -I prep4.py <cities15000.txt> <geoname_alt_names.json> <towns.csv> <out.json>
import sys, json, io, re, csv, math

cities_path, alt_path, towns_path, out_path = sys.argv[1:5]

TR = {'а':'a','б':'b','в':'v','г':'g','ґ':'g','д':'d','е':'e','ё':'e','є':'ye','ж':'zh',
      'з':'z','и':'i','і':'i','ї':'yi','й':'y','к':'k','л':'l','м':'m','н':'n','о':'o',
      'п':'p','р':'r','с':'s','т':'t','у':'u','ў':'u','ф':'f','х':'kh','ц':'ts','ч':'ch',
      'ш':'sh','щ':'shch','ъ':'','ы':'y','ь':'','э':'e','ю':'yu','я':'ya'}
CYR = re.compile("^[Ѐ-ӿ][Ѐ-ӿ '’.\\-]*$")
ARB = re.compile("^[؀-ۿ][؀-ۿ ـ.\\-]*$")


# Города, чьё русское название сильно расходится с латинским написанием:
# автоматический отбор их не находит, вписаны вручную.
OVERRIDE = {
 'the hague':'Гаага','munich':'Мюнхен','koln':'Кёльн','cologne':'Кёльн','warsaw':'Варшава',
 'naples':'Неаполь','venice':'Венеция','geneve':'Женева','geneva':'Женева','zurich':'Цюрих',
 'beijing':'Пекин','jeddah':'Джидда','kuwait city':'Эль-Кувейт','algiers':'Алжир',
 'antwerpen':'Антверпен','antwerp':'Антверпен','samarkand':'Самарканд','khujand':'Худжанд',
 'new york city':'Нью-Йорк','montreal':'Монреаль','mexico city':'Мехико','athens':'Афины',
 'florence':'Флоренция','new delhi':'Нью-Дели','damascus':'Дамаск','riyadh':'Эр-Рияд',
 'sharjah':'Шарджа','ashgabat':'Ашхабад','sao paulo':'Сан-Паулу','jakarta':'Джакарта',
 'luxembourg':'Люксембург','odessa':'Одесса','odesa':'Одесса','milan':'Милан','turin':'Турин',
 'genoa':'Генуя','lyon':'Лион','marseille':'Марсель','nice':'Ницца','hamburg':'Гамбург',
 'dusseldorf':'Дюссельдорф','stuttgart':'Штутгарт','nuremberg':'Нюрнберг','leipzig':'Лейпциг',
 'dresden':'Дрезден','eindhoven':'Эйндховен','groningen':'Гронинген','nijmegen':'Неймеген',
 'haarlem':'Харлем','arnhem':'Арнем','basrah':'Басра','basra':'Басра','mosul':'Мосул',
 'mashhad':'Мешхед','isfahan':'Исфахан','shiraz':'Шираз','tabriz':'Тебриз','shymkent':'Шымкент',
 'karagandy':'Караганда','oskemen':'Усть-Каменогорск','oral':'Уральск','petropavl':'Петропавловск',
 'turkistan':'Туркестан','andijon':'Андижан','qarshi':'Карши','nukus':'Нукус','osh':'Ош',
 'copenhagen':'Копенгаген','gothenburg':'Гётеборг','rotterdam':'Роттердам','istanbul':'Стамбул',
 'izmir':'Измир','bursa':'Бурса','antalya':'Анталья','konya':'Конья','gaziantep':'Газиантеп',
 'lisbon':'Лиссабон','porto':'Порту','seville':'Севилья','valencia':'Валенсия',
 'munchen':'Мюнхен','frankfurt am main':'Франкфурт-на-Майне','the bronx':'','brooklyn':'',
}
def ov_key(s):
    s = s.lower().replace('\u0131','i').replace('\u0130','i')
    import unicodedata
    s = ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')
    return re.sub(r"[^a-z ]", '', s).strip()

def translit(s): return ''.join(TR.get(c, c) for c in s.lower())
def norm(s): return re.sub(r"[^a-zЀ-ӿ]", '', s.lower().replace('ё', 'е'))

def lev(a, b):
    if a == b: return 0
    if not a or not b: return max(len(a), len(b))
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j-1] + 1, prev[j-1] + (ca != cb)))
        prev = cur
    return prev[-1]

def close_enough(cyr, latin):
    base = norm(latin)
    return lev(norm(translit(cyr)), base) <= max(2, len(base) // 3)

# --- выверенные русские названия городов России, индекс по координатной клетке
ru_towns = []
with io.open(towns_path, encoding='utf-8') as f:
    for r in csv.DictReader(f):
        try: ru_towns.append((r['city'].strip(), float(r['lat']), float(r['lon'])))
        except (ValueError, KeyError): pass
grid = {}
for nm, la, lo in ru_towns:
    grid.setdefault((round(la * 4), round(lo * 4)), []).append((nm, la, lo))

def ru_town_at(lat, lon):
    best, bestd = '', 1e9
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            for nm, la, lo in grid.get((round(lat * 4) + dy, round(lon * 4) + dx), []):
                d = (la - lat) ** 2 + ((lo - lon) * math.cos(math.radians(lat))) ** 2
                if d < bestd: best, bestd = nm, d
    return best if bestd < 0.09 ** 2 else ''   # ~10 км

alt = json.load(io.open(alt_path, encoding='utf-8'))

rows = []
for line in io.open(cities_path, encoding='utf-8'):
    p = line.rstrip('\n').split('\t')
    if len(p) < 18: continue
    gid, name, cc, fc = p[0], p[1], p[8], p[7]
    try:
        lat, lon, pop = float(p[4]), float(p[5]), int(p[14] or 0)
    except ValueError:
        continue
    if pop < 50000 and fc != 'PPLC': continue

    a = alt.get(gid, {})
    ru = ru_town_at(lat, lon) if cc == 'RU' else ''
    if not ru:
        ru = OVERRIDE.get(ov_key(name), '')
    if not ru:
        cand = (a.get('ru') or '').strip()
        if cand and CYR.match(cand) and close_enough(cand, name):
            ru = cand
        else:
            for c in (p[3] or '').split(','):
                c = c.strip()
                if CYR.match(c) and close_enough(c, name): ru = c; break

    ar = (a.get('ar') or '').strip()
    if not ar:
        for c in (p[3] or '').split(','):
            if ARB.match(c.strip()): ar = c.strip(); break

    rows.append((name, ru if ru != name else '', ar, cc, round(lat, 4), round(lon, 4), pop, p[17]))

rows.sort(key=lambda r: -r[6])

tzs, tzi, out = [], {}, []
for name, ru, ar, cc, lat, lon, pop, tz in rows:
    if tz not in tzi: tzi[tz] = len(tzs); tzs.append(tz)
    out.append([name, ru, ar, cc, lat, lon, tzi[tz]])

json.dump({'tz': tzs, 'c': out}, io.open(out_path, 'w', encoding='utf-8'),
          ensure_ascii=False, separators=(',', ':'))
print('городов:', len(out), '| поясов:', len(tzs),
      '| с русским:', sum(1 for r in out if r[1]), '| с арабским:', sum(1 for r in out if r[2]))
