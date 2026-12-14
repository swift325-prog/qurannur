import json, os, sys
SRC, DATA, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
html = open(SRC, encoding='utf-8').read()
os.makedirs(OUT, exist_ok=True)

# 1) fetch-mode build (artifact: index.html + data/)
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(html)

# 2) standalone single file with inlined data
names = ['surahs', 'ar', 'ru-abuadel', 'ru-fn', 'en-pickthall', 'tajweed', 'waqf', 'pages', 'duas', 'lesson-audio', 'drills',
         'time-Alafasy_128kbps', 'time-Husary_Muallim_128kbps']
blob = {n: json.load(open(os.path.join(DATA, n + '.json'), encoding='utf-8')) for n in names}
js = json.dumps(blob, ensure_ascii=False, separators=(',', ':'))
js = js.replace('<', '\\u003c').replace('\u2028', '\\u2028').replace('\u2029', '\\u2029')
inject = '<script>window.__QDATA__=' + js + ';</script>\n<script>'
single = html.replace('<script>\n/* ================= data ================= */',
                      inject + '\n/* ================= data ================= */', 1)
assert 'window.__QDATA__' in single

# в одном файле шрифт тоже должен быть внутри: относительных путей там нет
import base64
FONTS = os.path.join(os.path.dirname(DATA), 'fonts')
for face in ('Regular', 'Bold'):
    f = os.path.join(FONTS, 'ScheherazadeNew-' + face + '.woff2')
    b64 = base64.b64encode(open(f, 'rb').read()).decode('ascii')
    ref = "url('fonts/ScheherazadeNew-" + face + ".woff2')"
    assert single.count(ref) == 1, ref
    single = single.replace(ref, "url('data:font/woff2;base64," + b64 + "')", 1)
open(os.path.join(OUT, 'tartil-quran-v1.html'), 'w', encoding='utf-8').write(single)
print('index.html', os.path.getsize(os.path.join(OUT,'index.html')))
print('standalone', round(os.path.getsize(os.path.join(OUT,'tartil-quran-v1.html'))/1048576, 2), 'MB')
