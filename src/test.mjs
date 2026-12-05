import { JSDOM, VirtualConsole } from 'jsdom';
import fs from 'node:fs';
const html = fs.readFileSync(new URL('../site/index.html', import.meta.url),'utf8');
const errors = [];
const vc = new VirtualConsole();
vc.on('jsdomError', e => errors.push('jsdomError: '+e.message));
vc.on('error', (...a) => errors.push('console.error: '+a.join(' ')));
const dom = new JSDOM(html, { runScripts:'dangerously', pretendToBeVisual:true, virtualConsole:vc, url:'https://x.test/',
  beforeParse(win){
    win.matchMedia = () => ({ matches:false, addEventListener(){}, removeEventListener(){} });
    win.fetch = mkFetch();
    win.scrollTo = ()=>{};
    Object.defineProperty(win.navigator,'clipboard',{value:{writeText:async()=>{}},configurable:true});
  }});
const w = dom.window;
function mkFetch(){ return async (u) => {
  const name = String(u).replace('data/','').replace('.json','');
  const p = new URL('../site/data/'+name+'.json', import.meta.url).pathname;
  if(!fs.existsSync(p)) return { ok:false };
  const txt = fs.readFileSync(p,'utf8');
  return { ok:true, json: async () => JSON.parse(txt) };
}; }
w.HTMLMediaElement.prototype.play = function(){ return Promise.resolve(); };
Object.defineProperty(w.HTMLMediaElement.prototype,'src',{set(v){ w.__lastSrc=v; },get(){ return w.__lastSrc; },configurable:true});
w.requestAnimationFrame = cb => setTimeout(()=>cb(Date.now()), 16);
w.cancelAnimationFrame = id => clearTimeout(id);
w.HTMLMediaElement.prototype.pause = function(){};
await new Promise(r => setTimeout(r, 1500));
if(errors.length) console.log('EARLY ERRORS:', errors.slice(0,5));
const d = w.document;
const rows = d.querySelectorAll('#surahList .srow');
console.log('surah rows:', rows.length);
console.log('first row:', rows[0] && rows[0].textContent.trim().replace(/\s+/g,' '));
// open surah 2
rows[1] && rows[1].dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 300));
const ay = d.querySelectorAll('#viewRead .ayah');
console.log('ayahs in surah 2:', ay.length);
console.log('ayah1 ar:', ay[0] && ay[0].querySelector('.ar').textContent.slice(0,40));
console.log('ayah1 tr:', ay[0] && ay[0].querySelector('.tr').textContent.slice(0,60));
console.log('bism shown:', !!d.querySelector('.bism'));
// play 3rd ayah
const pb = d.querySelector('#viewRead .ayah[data-i="2"] button[data-act="play"]');
pb && pb.dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 200));
console.log('player title:', d.getElementById('pTitle').textContent);
console.log('active ayah:', d.querySelector('.ayah.active') && d.querySelector('.ayah.active').id);
// settings sheet
d.getElementById('btnSettings').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 100));
console.log('settings fields:', d.querySelectorAll('#sheetBody .fld').length);
d.getElementById('btnSources').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 100));
console.log('sources len:', (d.querySelector('#sheetBody .src')||{textContent:''}).textContent.length);
// back
d.getElementById('scrim').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
d.getElementById('btnBack').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 200));
console.log('back -> list visible:', !d.getElementById('viewList').hidden, '| continue row:', (d.querySelector('#surahList .srow .num')||{textContent:'?'}).textContent);
// search
const q = d.getElementById('q'); q.value='nas'; q.dispatchEvent(new w.Event('input',{bubbles:true}));
await new Promise(r => setTimeout(r, 100));
console.log('search "nas":', d.querySelectorAll('#surahList .srow').length, 'rows');
// поиск по тексту теперь догружает весь Коран на лету — ждём и проверяем
const qbox = d.getElementById('q');
qbox.value = 'милостив';
qbox.dispatchEvent(new w.Event('input',{bubbles:true}));
await new Promise(r => setTimeout(r, 1500));
console.log('поиск по слову «милостив»:',
            d.querySelectorAll('#surahList .arow').length, 'аятов |',
            'первый:', (d.querySelector('#surahList .arow .abadge')||{textContent:'нет'}).textContent);
qbox.value = 'nas';
qbox.dispatchEvent(new w.Event('input',{bubbles:true}));
await new Promise(r => setTimeout(r, 300));
console.log('ERRORS:', errors.length ? errors : 'none');
// --- tajweed checks
const r2 = d.querySelectorAll('#surahList .srow');
r2[0].dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 400));
const spans = d.querySelectorAll('#viewRead .ayah .tj');
console.log('tajweed spans in Al-Fatiha:', spans.length);
console.log('first span rule:', spans[0] && spans[0].dataset.rule, '| text:', spans[0] && JSON.stringify(spans[0].textContent));
const plain = [...d.querySelectorAll('#viewRead .ayah .ar')].map(n => {
  const c = n.cloneNode(true); c.querySelectorAll('.aend').forEach(x=>x.remove()); return c.textContent; }).join('|');
console.log('медальон конца аята:', (d.querySelector('#viewRead .ayah .aend')||{textContent:'нет'}).textContent);
const wqEl = d.querySelector('#viewRead .wq');
if(wqEl){
  wqEl.dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
  await new Promise(r => setTimeout(r, 150));
  console.log('пояснение к знаку:', (d.getElementById('sheetTitle')||{textContent:'—'}).textContent.trim().slice(0,60));
  d.getElementById('sheetClose').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
  await new Promise(r => setTimeout(r, 120));
}
console.log('знаков остановки на экране:', d.querySelectorAll('#viewRead .wq').length,
            '| пример:', (d.querySelector('#viewRead .wq')||{textContent:'нет'}).textContent);
console.log('text intact after colouring:', plain.split('|')[0]);
spans[0] && spans[0].dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 120));
console.log('rule sheet:', d.querySelector('#sheetTitle') && d.querySelector('#sheetTitle').textContent.trim());
console.log('sheet close btn:', !!d.getElementById('sheetClose'), '| open:', d.getElementById('sheet').classList.contains('on'));
d.getElementById('sheetClose').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 60));
console.log('after close, open:', d.getElementById('sheet').classList.contains('on'));
w.__legend();
await new Promise(r => setTimeout(r, 120));
console.log('legend rows:', d.querySelectorAll('#sheetBody .tjrow').length);
console.log('ERRORS2:', errors.length ? errors : 'none');
// --- word sync checks
await new Promise(r => setTimeout(r, 600));
const ws = d.querySelectorAll('#viewRead .ayah[data-i="0"] .w');
console.log('word spans in ayah 1:', ws.length, '| first:', ws[0] && JSON.stringify(ws[0].textContent));
// start playback on ayah 1
const pb2 = d.querySelector('#viewRead .ayah[data-i="0"] button[data-act="play"]');
pb2.dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 150));
const au = d.querySelector('audio') || null;
console.log('audio src:', (w.__lastSrc||'') );
console.log('player sub:', d.getElementById('pSub').textContent);
console.log('ERRORS3:', errors.length ? errors : 'none');


// --- lessons
d.getElementById('btnBack').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 150));
const tabL = d.getElementById('tabL');
console.log('tabs present:', !!tabL, '|', tabL && tabL.textContent);
tabL.dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 150));
const cards = d.querySelectorAll('#paneLessons .lcard');
console.log('lesson cards:', cards.length, '| first:', cards[0] && cards[0].textContent.replace(/\s+/g,' ').trim());
cards[0].dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 200));
console.log('alphabet cells:', d.querySelectorAll('#viewLesson .lcell').length);
console.log('quiz question:', (d.querySelector('#quizBox .qt')||{textContent:''}).textContent, '| options:', d.querySelectorAll('#quizBox .opts button').length);
const ok = d.querySelector('#quizBox .opts button');
ok.dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 1700));
console.log('after answer, question now:', (d.querySelector('#quizBox .qn')||{textContent:'-'}).textContent);
// lesson 5
d.getElementById('btnBack').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 150));
const c5 = d.querySelectorAll('#paneLessons .lcard')[4];
c5.dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 200));
// второй урок: прогонка всех букв с огласовками
d.getElementById('btnBack').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 150));
d.querySelectorAll('#paneLessons .lcard')[1].dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 250));
const drows = d.querySelectorAll('#viewLesson .drl-row');
console.log('строк прогонки во 2-м уроке:', drows.length,
            '| первая строка:', drows[0] ? drows[0].textContent.trim().replace(/\s+/g,' ') : 'нет');

// прогонки словами из Корана: урок 6 (мадд) и урок 8 (солнечные и лунные)
async function openLessonN(n){
  d.getElementById('btnBack').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
  await new Promise(r => setTimeout(r, 150));
  d.querySelectorAll('#paneLessons .lcard')[n].dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
  await new Promise(r => setTimeout(r, 400));
}
await openLessonN(5);
let dw = d.querySelectorAll('#viewLesson .drl-w');
console.log('слов в прогонках урока «мадд»:', dw.length,
            '| первое:', dw[0] ? dw[0].textContent.trim().replace(/\s+/g,' ') : 'нет',
            '| подсвечено:', d.querySelectorAll('#viewLesson .drl-wa .hl').length);
await openLessonN(7);
dw = d.querySelectorAll('#viewLesson .drl-w');
console.log('слов в прогонке «солнечные и лунные»:', dw.length,
            '| первое:', dw[0] ? dw[0].textContent.trim().replace(/\s+/g,' ') : 'нет');
if(dw[0]){
  dw[0].dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
  await new Promise(r => setTimeout(r, 300));
  console.log('нажатие на слово открыло:', d.getElementById('title').firstChild.textContent,
              '| скрыт ли урок:', d.getElementById('viewLesson').hidden);
}
await openLessonN(9);
console.log('знаков остановки в 10-м уроке:', d.querySelectorAll('#viewLesson .ltable tr').length,
            '| примеров обязательной остановки:', d.querySelectorAll('#viewLesson [data-waqf] .drl-w').length);

// последний урок: открыть и пройти проверку
const lcards = [...d.querySelectorAll('.lcard')];
lcards[lcards.length-1].dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 300));
console.log('последний урок:', d.getElementById('title').firstChild.textContent,
            '| таблиц:', d.querySelectorAll('#viewLesson .ltable').length,
            '| заметок:', d.querySelectorAll('#viewLesson .note').length);
const qOpts = [...d.querySelectorAll('#quizBox .opts button')];
console.log('вариантов в проверке:', qOpts.length, '|', qOpts.map(b=>b.textContent).join(' / ').slice(0,70));
if(qOpts.length){ qOpts[0].dispatchEvent(new w.MouseEvent('click',{bubbles:true})); await new Promise(r=>setTimeout(r,250)); }
console.log('после ответа показан отклик:', !!d.querySelector('#quizBox .qfb'));
d.getElementById('btnBack').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 250));
console.log('lesson 5 tables:', d.querySelectorAll('#viewLesson .ltable').length, '| title:', d.getElementById('title').firstChild.textContent);

// --- путь обучения: продолжить, отметки, повторение, мост к сурам
{
  const pane = d.getElementById('paneLessons');
  console.log('путь на пустом:', pane.querySelector('.lpath .ph').textContent, '|',
              pane.querySelector('.lpath .pn').textContent,
              '| повторение скрыто:', pane.querySelectorAll('.prev').length === 0);

  w.localStorage.setItem('qurannur.lprog', JSON.stringify(
    {l1:{score:8,total:8}, l2:{score:4,total:4}, l3:{score:4,total:4}, l4:{score:1,total:4}}));
  pane.innerHTML = w.renderLessons ? w.renderLessons() : pane.innerHTML;
  const ph = pane.querySelector('.lpath .ph').textContent;
  console.log('путь частично:', ph, '| дальше:', pane.querySelector('.lpath .pn').textContent,
              '| галочек:', pane.querySelectorAll('.lcard .done').length,
              '| недобрано:', pane.querySelectorAll('.lcard .part').length,
              '| повторение есть:', pane.querySelectorAll('.prev').length === 1);

  const LESSONS_N = d.querySelectorAll('.lcard').length;
  const full = {}; for(let i=1;i<=LESSONS_N;i++) full['l'+i] = {score:10,total:10};
  w.localStorage.setItem('qurannur.lprog', JSON.stringify(full));
  pane.innerHTML = w.renderLessons ? w.renderLessons() : pane.innerHTML;
  console.log('всё пройдено:', pane.querySelector('.lpath .pn').textContent,
              '| коротких сур в мосту:', pane.querySelectorAll('.lsur button').length,
              '| первая:', pane.querySelector('.lsur button').textContent);
  w.localStorage.removeItem('qurannur.lprog');
}

// --- вопросы из Корана: два захода в урок дают разные слова
{
  await w.ensureDrills();
  const probe = [6, 7, 8, 12, 13, 14, 15, 16, 17];
  const bad = [];
  let varies = 0;
  for(const n of probe){
    const L = w.eval('LESSONS')[n - 1];
    const a = L.quiz(), b = L.quiz();
    if(a.some(q => !q.opts || q.ok == null || q.ok >= q.opts.length || !q.ar)) bad.push(n);
    if(a.map(q => q.ar).join(' ') !== b.map(q => q.ar).join(' ')) varies++;
    if(a.length < 8) bad.push('мало вопросов в ' + n);
  }
  console.log('уроков с выборкой:', probe.length, '| слова меняются в:', varies,
              '| плохие вопросы:', bad.length ? bad : 'нет');
}

// --- русские названия сур
{
  const SRU = w.eval('SRU');
  const bad = [];
  if(!SRU || SRU.length !== 114) bad.push('файл не загрузился');
  else SRU.forEach((x, i) => { if(!x || !x[0] || !x[1] || /[A-Za-z]/.test(x[0])) bad.push(i+1); });
  const rows = [...d.querySelectorAll('#surahList .srow')];
  const first = rows.length ? rows[0].textContent : '';
  console.log('русских названий:', SRU ? SRU.length : 0,
              '| в списке первая:', first.replace(/\s+/g,' ').trim().slice(0, 48),
              '| плохие:', bad.length ? bad.slice(0,5) : 'нет');
}

// --- полоса проигрывателя: скорость, повтор, отрывок
{
  const chips = [...d.querySelectorAll('#pChips button')].map(b => b.id + '=' + b.textContent.trim());
  const left = s => { const e = d.querySelector(s); return e ? Math.round(e.getBoundingClientRect().left) : -1; };
  console.log('кнопки полосы:', chips.join(' | '),
              '| ровно по левому краю:', left('#pPrev') === left('#chSpeed'));
}

// --- прослушивание выделенного текста
try {
  const ays = d.querySelectorAll('#viewRead .ayah');
  const out = [];
  if(ays.length > 4){
    const pick = (a, b, c, e) => {
      const w1 = ays[a].querySelectorAll('.w'), w2 = ays[c].querySelectorAll('.w');
      const rng = d.createRange(); rng.setStartBefore(w1[b]); rng.setEndAfter(w2[e]);
      const sel = w.getSelection(); sel.removeAllRanges(); sel.addRange(rng);
      return w.eval('selWords()');
    };
    const wasHidden = d.getElementById('viewRead').hidden;
    d.getElementById('viewRead').hidden = false;
    const one = pick(1, 1, 1, 3);
    out.push('внутри аята: ' + JSON.stringify(one));
    const many = pick(2, 0, 4, 1);
    out.push('через аяты: ' + JSON.stringify(many));
    w.getSelection().removeAllRanges();
    // палец цепляет хвост предыдущего слова — оно не должно попасть в отрывок
    {
      const ws = ays[1].querySelectorAll('.w');
      const texts = n => { const tw = d.createTreeWalker(n, 4); const a = []; let x; while(x = tw.nextNode()) a.push(x); return a; };
      const t0 = texts(ws[0]).pop(), t2 = texts(ws[2])[0];
      const rng = d.createRange();
      rng.setStart(t0, Math.max(0, t0.length - 1));
      rng.setEnd(t2, Math.min(2, t2.length));
      const sel = w.getSelection(); sel.removeAllRanges(); sel.addRange(rng);
      const got = w.eval('selWords()');
      w.eval('snapSelection()');
      const lit = [...d.querySelectorAll('.w.wsel')];
      out.push('хвост не цепляется: ' + (got && got.wFrom === 1) +
               ' | подсвечено слов: ' + lit.length +
               ' | первое подсвеченное верное: ' + (lit[0] === ws[1]) +
               ' | родное выделение снято: ' + (w.getSelection().rangeCount === 0));
      w.eval('clearSel()');
    }
    w.getSelection().removeAllRanges();
    out.push('без выделения: ' + JSON.stringify(w.eval('selWords()')));
    d.getElementById('viewRead').hidden = wasHidden;
  }
  console.log('выделение →', out.join(' | ') || 'аятов мало');
} catch(e){ console.log('выделение → СБОЙ:', e && (e.message || e.name), e && e.stack ? String(e.stack).split('\n')[1] : ''); }
// --- в тексте Корана родного выделения нет
{
  const ar = d.querySelector('.ayah .ar');
  const st = ar ? w.getComputedStyle(ar) : null;
  console.log('выделение текста отключено:', st ? (st.userSelect === 'none' || st.webkitUserSelect === 'none') : 'нет блока',
              '| свои обработчики ведения:', typeof w.eval('wordAt') === 'function');
}
console.log('ERRORS4f:', errors.length ? errors : 'none');

// --- кнопка у аята: пауза, пока этот аят звучит
{
  const errors = [];
  const сел = () => [...d.querySelectorAll('.ayah > .ayah-top > button[data-act="play"]')]
                      .filter(b => b.getAttribute('aria-label') === 'pause');
  w.eval('S.surah=1; S.ayah=2; S.playing=true; paintPlay();');
  let п = сел();
  if(п.length !== 1) errors.push('пауз должно быть ровно одна, а их ' + п.length);
  else {
    if(+п[0].closest('.ayah').dataset.i !== 2) errors.push('пауза не у того аята');
    if(!п[0].classList.contains('on')) errors.push('кнопка паузы не подсвечена');
    if(!п[0].querySelector('svg').innerHTML.includes('h3v14')) errors.push('значок не сменился на паузу');
  }
  w.eval('S.ayah=3; updatePlayerInfo();');
  п = сел();
  if(п.length !== 1 || +п[0].closest('.ayah').dataset.i !== 3) errors.push('пауза не переехала на следующий аят');
  w.eval('S.playing=false; paintPlay();');
  if(сел().length) errors.push('после остановки пауза осталась');
  console.log('ERRORS4g:', errors.length ? errors : 'none');

// --- размер арабского: шаг из шапки, упоры, множитель для уроков
{
  const errors = [];
  const ar = () => w.getComputedStyle(d.documentElement).getPropertyValue('--ar-size').trim();
  const k  = () => +w.getComputedStyle(d.documentElement).getPropertyValue('--les-k');
  w.eval('S.arSize = 34; applyVars();');
  const k34 = k();
  w.eval('stepArSize(1);');
  if(ar() !== '36px') errors.push('шаг вверх дал ' + ar());
  if(!(k() > k34)) errors.push('буквы в уроках не выросли вместе с Кораном');
  w.eval('for(let i=0;i<40;i++) stepArSize(1);');
  if(ar() !== '60px') errors.push('верхний упор не держит: ' + ar());
  w.eval('for(let i=0;i<40;i++) stepArSize(-1);');
  if(ar() !== '22px') errors.push('нижний упор не держит: ' + ar());
  w.eval('S.arSize = 34; applyVars();');
  console.log('ERRORS4h:', errors.length ? errors : 'none');
}

// --- карточка новичку и закладка в одно касание
{
  const errors = [];
  if(!d.querySelector('#btnFontDn') || !d.querySelector('#btnFontUp')) errors.push('нет кнопок размера в шапке');
  const bm = d.querySelector('.ayah > .ayah-top > button[data-act="bm"]');
  if(!bm) errors.push('нет флажка закладки у аята');
  const ключи = ['hintTitle','hintTabs','hintTap','hintSel','hintOk','juzWhat','bookmark','szNow','szMin','szMax'];
  ключи.forEach(k => { if(!w.eval('t("'+k+'")') || w.eval('t("'+k+'")') === k) errors.push('нет перевода ' + k); });
  console.log('ERRORS4i:', errors.length ? errors : 'none');
}
}
console.log('ERRORS4e:', errors.length ? errors : 'none');
console.log('ERRORS4d:', errors.length ? errors : 'none');
console.log('ERRORS4c:', errors.length ? errors : 'none');
console.log('ERRORS4b:', errors.length ? errors : 'none');
console.log('ERRORS4:', errors.length ? errors : 'none');

// --- намаз
d.getElementById('btnBack').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 150));
d.getElementById('tabN').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 150));
console.log('namaz tab label:', d.getElementById('tabN').textContent,
            '| запрос координат:', !!d.getElementById('prLocBtn'));
// поиск города
const cs = d.getElementById('prCitySearch');
cs.value = 'Махач';
cs.dispatchEvent(new w.Event('input',{bubbles:true}));
await new Promise(r => setTimeout(r, 700));
const items = [...d.querySelectorAll('#prCityList .pcitem')];
console.log('поиск «Махач»:', items.slice(0,3).map(x=>x.textContent).join(' / ') || 'пусто');
cs.value = 'amsterd';
cs.dispatchEvent(new w.Event('input',{bubbles:true}));
await new Promise(r => setTimeout(r, 500));
const it2 = [...d.querySelectorAll('#prCityList .pcitem')];
console.log('поиск «amsterd»:', it2.slice(0,3).map(x=>x.textContent).join(' / ') || 'пусто');
it2[0].dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 300));
console.log('выбран город:', d.querySelector('.pcoord') ? d.querySelector('.pcoord').textContent : '—');
const prRows = [...d.querySelectorAll('#prTimesPane .plist .prow')].slice(0,6)
  .map(r => r.querySelector('.pname').textContent+' '+r.querySelector('.ptime').textContent);
console.log('времена:', prRows.join('  '));
console.log('отсчёт:', d.getElementById('prNextName').textContent, '/', d.getElementById('prLeft').textContent);
console.log('метод:', d.getElementById('prMethodSel').value, '| вариантов:', d.getElementById('prMethodSel').options.length);
d.getElementById('prMethodSel').value = 'russia';
d.getElementById('prMethodSel').dispatchEvent(new w.Event('change',{bubbles:true}));
await new Promise(r => setTimeout(r, 120));
const fajrRu = d.querySelector('#prTimesPane .plist .prow .ptime').textContent;
[...d.querySelectorAll('#prMadhabSeg button')].find(b=>b.dataset.v==='hanafi')
  .dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 120));
const asrH = [...d.querySelectorAll('#prTimesPane .plist .prow')][3].querySelector('.ptime').textContent;
console.log('ДУМ РФ фаджр:', fajrRu, '| аср по ханафи:', asrH);
[...d.querySelectorAll('#prSeg button')].find(b=>b.dataset.p==='qibla')
  .dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 150));
console.log('кибла:', d.querySelector('#prQiblaPane .qdeg').textContent,
            '|', d.querySelectorAll('#prQiblaPane .qsub')[1].textContent.trim(),
            '| стрелка:', d.getElementById('qMat').getAttribute('transform'));
console.log('ERRORS5:', errors.length ? errors.slice(0,6) : 'none');


// --- дуа
d.getElementById('tabD').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 600));
const chips = [...d.querySelectorAll('#duaChips button')];
console.log('вкладка дуа:', d.getElementById('tabD').textContent, '| разделов:', chips.length,
            '|', chips.slice(0,3).map(c=>c.textContent).join(' / '));
let dcards = [...d.querySelectorAll('.dcard')];
console.log('мольб в первом разделе:', dcards.length, '| первая:',
            dcards[0].querySelector('.dtitle').textContent, '—', dcards[0].querySelector('.dref').textContent);
console.log('длина арабского:', dcards[0].querySelector('.dar').textContent.trim().length,
            '| перевод:', (dcards[0].querySelector('.dtr')||{textContent:''}).textContent.slice(0,60));
// переключение раздела
chips[6].dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 300));
dcards = [...d.querySelectorAll('.dcard')];
console.log('раздел «'+chips[6].textContent+'»:', dcards.length, 'мольб |',
            dcards.map(c=>c.querySelector('.dref').textContent).join(', '));
// переход в Коран
dcards[0].querySelector('[data-act="open"]').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 400));
console.log('после «В Коране»:', d.getElementById('title').firstChild.textContent,
            '| аятов на экране:', d.querySelectorAll('#viewRead .ayah').length);
console.log('ERRORS6:', errors.length ? errors.slice(0,6) : 'none');


// --- закладки, поиск, продолжение
d.getElementById('btnBack').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 200));
d.getElementById('tabQ').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 250));
console.log('карточка продолжения:', (d.querySelector('.cont .cwhere')||{textContent:'нет'}).textContent);
// поиск по переводу
const qi = d.getElementById('q');
qi.value = 'милосерд'; qi.dispatchEvent(new w.Event('input',{bubbles:true}));
await new Promise(r => setTimeout(r, 900));
console.log('поиск «милосерд»:', (d.querySelector('.shdr')||{textContent:'нет заголовка'}).textContent,
            '| первый:', (d.querySelector('.arow .abadge')||{textContent:'—'}).textContent);
// поиск по арабскому
qi.value = 'الرحمن'; qi.dispatchEvent(new w.Event('input',{bubbles:true}));
await new Promise(r => setTimeout(r, 900));
console.log('поиск по-арабски:', (d.querySelector('.shdr')||{textContent:'нет'}).textContent,
            '| первый:', (d.querySelector('.arow .abadge')||{textContent:'—'}).textContent);
qi.value = ''; qi.dispatchEvent(new w.Event('input',{bubbles:true}));
await new Promise(r => setTimeout(r, 300));
// закладка
d.querySelectorAll('.srow')[1].dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 400));
const moreBtn = d.querySelector('.ayah .mini[data-act="more"]');
console.log('кнопок у аята:', d.querySelector('.ayah').querySelectorAll('.mini').length);
moreBtn.dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 250));
const arows = [...d.querySelectorAll('#sheetBody .bigrow')];
console.log('в листе действий:', arows.map(r=>r.textContent).join(' / '));
arows.find(r=>r.dataset.a==='bm').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 250));
console.log('закладка поставлена:', moreBtn.classList.contains('on'));
d.getElementById('btnBack').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 300));
[...d.querySelectorAll('#qSeg button')].find(b=>b.dataset.q==='bm').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 300));
console.log('в закладках:', d.querySelectorAll('#surahList .arow').length,
            '| первая:', (d.querySelector('#surahList .arow .abadge')||{textContent:'—'}).textContent);
console.log('ERRORS7:', errors.length ? errors.slice(0,6) : 'none');


// --- страницы и джузы
d.getElementById('btnBack').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 250));
[...d.querySelectorAll('#qSeg button')].find(b=>b.dataset.q==='pages').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 400));
const juzRows = [...d.querySelectorAll('#surahList .arow')];
console.log('джузов в списке:', juzRows.length, '|', juzRows[0].textContent.slice(0,40), '|', juzRows[14].textContent.slice(0,40));
d.getElementById('pgInput').value = '299';
d.getElementById('pgGo').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 600));
console.log('открыта страница:', d.getElementById('title').firstChild.textContent, '/', d.getElementById('subtitle').textContent);
const pgAyahs = [...d.querySelectorAll('#viewRead .ayah')].map(n => (+n.dataset.s+1)+':'+(+n.dataset.i+1));
console.log('аятов на странице 299:', pgAyahs.length, '| с', pgAyahs[0], 'по', pgAyahs[pgAyahs.length-1]);
d.getElementById('pgNext').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 500));
console.log('после «следующая»:', d.getElementById('title').firstChild.textContent);
d.getElementById('btnBack').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 250));
[...d.querySelectorAll('#qSeg button')].find(b=>b.dataset.q==='suras').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 300));
d.querySelectorAll('.srow')[17].dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 500));
console.log('в суре видны разрывы страниц:', d.querySelectorAll('#viewRead .pbreak').length,
            '| подзаголовок:', d.getElementById('subtitle').textContent);
console.log('ERRORS8:', errors.length ? errors.slice(0,6) : 'none');


// --- хифз
console.log('панель хифза:', (d.querySelector('#viewRead .hzn')||{textContent:'нет'}).textContent);
d.querySelector('#viewRead .ayah .mini[data-act="more"]').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 250));
[...d.querySelectorAll('#sheetBody .bigrow')].find(r=>r.dataset.a==='hz').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 250));
console.log('аят отмечен выученным | в панели:', d.querySelector('#viewRead .hzn').textContent);
d.getElementById('hzOpen').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 400));
console.log('тренировка началась одной кнопкой:', !!d.getElementById('hzStatus'));
d.getElementById('hzTune').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 250));
console.log('форма настройки:', !!d.getElementById('hzStart'),
            '| отрывок:', d.getElementById('hzFrom').value, '-', d.getElementById('hzTo').value);
[...d.querySelectorAll('#hzHide button')].find(b=>b.dataset.v==='first').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
d.getElementById('hzTo').value = '3';
d.getElementById('hzStart').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 400));
console.log('тренировка идёт:', (d.getElementById('hzStatus')||{textContent:'нет'}).textContent.slice(0,60));
console.log('текст скрыт:', d.getElementById('viewRead').classList.contains('hzfirst'));
d.querySelector('#viewRead .ayah .ar').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 120));
console.log('аят раскрыт по нажатию:', d.querySelectorAll('#viewRead .ayah.hzrv').length);
d.getElementById('hzStopBtn').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 200));
console.log('после «Закончить»: панель', !!d.getElementById('hzStatus'),
            '| класс скрытия', d.getElementById('viewRead').classList.contains('hzfirst'));
d.getElementById('btnBack').dispatchEvent(new w.MouseEvent('click',{bubbles:true}));
await new Promise(r => setTimeout(r, 300));
console.log('в списке сур:', d.querySelectorAll('.srow')[17].querySelector('.sname span').textContent);
console.log('ERRORS9:', errors.length ? errors.slice(0,6) : 'none');

console.log("DONE");
process.exit(0);
