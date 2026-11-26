import fs from 'node:fs';
const s = fs.readFileSync(new URL('app.html', import.meta.url),'utf8');
const i = s.indexOf('const I18N = {');
const end = s.indexOf('\n};', i) + 3;
const block = s.slice(i, end).replace('const I18N =', 'globalThis.__I = ');
eval(block);
const I = globalThis.__I;
const used = new Set([...s.matchAll(/\bt\('([A-Za-z_][A-Za-z0-9_]*)'\)/g)].map(m=>m[1]));
let bad = 0;
for(const lang of Object.keys(I)){
  const miss = [...used].filter(k => !(k in I[lang])).sort();
  if(miss.length){ bad++; console.log('НЕТ в '+lang+' ('+miss.length+'):', miss.join(', ')); }
}
console.log('ключей используется:', used.size, '| языков:', Object.keys(I).join('/'),
            bad ? '| ЕСТЬ ПРОПУСКИ' : '| все переводы на месте');
process.exit(bad ? 1 : 0);
