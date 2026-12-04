# -*- coding: utf-8 -*-
"""Добавляет в app.html шесть уроков таджвида (12-17)."""
import io

L = []

L.append(r""" { id:'l12', ru:['Гунна','Носовой призвук'], en:['Ghunnah','The nasal hum'],
   body: () => {
     const ru = S.ui==='ru';
     let h = '<p>'+(ru?'Гунна — это призвук, который идёт не через рот, а через нос. Он есть в русском «нн» в слове «ванна», только в арабском его держат дольше — примерно два счёта, столько же, сколько короткий мадд.'
                      :'Ghunnah is a hum that comes through the nose rather than the mouth. English has it in “sunny”, but in Arabic it is held longer — about two counts, the same length as a short madd.')+'</p>';
     h += '<p>'+(ru?'Обязательна она всегда в двух случаях: нун с шаддой نّ и мим с шаддой مّ. Где бы они ни стояли — в начале, в середине, в конце.'
                      :'It is always required in two cases: nun with shadda نّ and mim with shadda مّ — wherever they stand in the word.')+'</p>';
     h += exTable(ru?'Два случая':'The two cases', '',
       [['إِنَّ', ru?'«инна» — нун с шаддой, держим нос':'“inna” — nun with shadda, hold the hum'],
        ['ثُمَّ', ru?'«сумма» — мим с шаддой':'“thumma” — mim with shadda']]);
     h += '<div class="note">'+(ru?'Простая проверка: зажми нос пальцами и скажи «инна». Если звук пропал или сдавился — гунна была. Если ничего не изменилось, значит ты её не произнёс.'
                                  :'A simple test: pinch your nose and say “inna”. If the sound dies or chokes, the ghunnah was there. If nothing changes, you did not make it.')+'</div>';
     h += drillWords('ghunnah', ru?'Прогонка: гунна в Коране':'Drill: ghunnah in the Quran', drillHint(ru));
     h += '<div class="note">'+(ru?'Гунна — основа для двух следующих уроков. В них нун и мим без огласовки тоже начинают гудеть, но уже по соседству с другими буквами.'
                                  :'Ghunnah underlies the next two lessons. There a vowelless nun and mim also start to hum, but because of the letter next to them.')+'</div>';
     return h;
   },
   quiz: () => [
     {ar:'إِنَّ', q:S.ui==='ru'?'Что здесь обязательно?':'What is required here?', opts:['остановка','гунна','калькаля','мадд 6'], ok:1},
     {ar:'ثُمَّ', q:S.ui==='ru'?'Сколько держат гунну?':'How long is the ghunnah held?', opts:['один счёт','два счёта','четыре счёта','шесть счётов'], ok:1},
     {ar:'مُحَمَّدٌ', q:S.ui==='ru'?'Гунна здесь есть?':'Is there a ghunnah here?', opts:['да, на мим с шаддой','нет'], ok:0},
     {ar:'كَتَبَ', q:S.ui==='ru'?'Гунна здесь есть?':'Is there a ghunnah here?', opts:['да','нет'], ok:1}
   ] }""")

L.append(r""" { id:'l13', ru:['Нун без огласовки и танвин','Четыре правила, которые решает соседняя буква'], en:['Nun sakinah and tanween','Four rules decided by the next letter'],
   body: () => {
     const ru = S.ui==='ru';
     let h = '<p>'+(ru?'Нун с сукуном (نْ) и танвин (ً ٍ ٌ) ведут себя совершенно одинаково: танвин — это и есть скрытый нун в конце слова. Как их прочитать, решает буква, которая идёт следом. Правил всего четыре, и они покрывают весь Коран.'
                      :'A nun with sukun (نْ) and a tanween (ً ٍ ٌ) behave exactly alike: a tanween is simply a hidden nun at the end of a word. How to read them is decided by the letter that follows. There are four rules, and they cover the whole Quran.')+'</p>';

     h += '<h3>'+(ru?'1. Изхар — читаем чисто':'1. Izhar — read it clearly')+'</h3>';
     h += '<p>'+(ru?'Если дальше идёт буква горла — ء ه ع ح غ خ — нун произносят обычно, чётко, без всякого гудения.'
                      :'If a throat letter follows — ء ه ع ح غ خ — the nun is pronounced plainly and clearly, with no hum.')+'</p>';
     h += '<table class="ltable">'+
       '<tr><td class="ar">مِنْهُمْ</td><td>'+(ru?'«минхум» — нун слышен полностью':'“minhum” — the nun is fully heard')+'</td></tr>'+
       '<tr><td class="ar">عَلِيمٌ حَكِيمٌ</td><td>'+(ru?'«ʿалӣмун хакӣм» — танвин звучит как чистый «н»':'“ʿalīmun ḥakīm” — the tanween sounds as a clean “n”')+'</td></tr></table>';
     h += drillWords('izhar', ru?'Прогонка: изхар':'Drill: izhar', drillHint(ru));

     h += '<h3>'+(ru?'2. Идгам — нун сливается со следующей буквой':'2. Idgham — the nun merges into the next letter')+'</h3>';
     h += '<p>'+(ru?'Перед шестью буквами — ي ر م ل و ن — нун не произносят отдельно: он уходит в следующую букву, и та удваивается. Четыре из них оставляют гунну (ي ن م و), а две — ر и ل — нет: слияние получается сухим.'
                      :'Before six letters — ي ر م ل و ن — the nun is not sounded separately: it merges into the next letter, which doubles. Four of them keep the ghunnah (ي ن م و); two — ر and ل — do not, and the merge is dry.')+'</p>';
     h += '<table class="ltable">'+
       '<tr><td class="ar">مَن يَشَآءُ</td><td>'+(ru?'«май-йашāʾу» — с гунной, нун не слышен':'“may-yashāʾu” — with ghunnah, no separate nun')+'</td></tr>'+
       '<tr><td class="ar">غَفُورٌ رَّحِيمٌ</td><td>'+(ru?'«гафӯрур-рахӣм» — без гунны, сразу в ر':'“ghafūrur-raḥīm” — no ghunnah, straight into ر')+'</td></tr></table>';
     h += drillWords('idghaamGh', ru?'Прогонка: идгам с гунной':'Drill: idgham with ghunnah', '');
     h += drillWords('idghaamNo', ru?'Прогонка: идгам без гунны (ر и ل)':'Drill: idgham without ghunnah (ر and ل)', '');

     h += '<h3>'+(ru?'3. Икляб — нун превращается в мим':'3. Iqlab — the nun turns into a mim')+'</h3>';
     h += '<p>'+(ru?'Перед одной-единственной буквой ب нун становится мимом, и его тянут с гунной. В Коране это помечено маленьким мимом над нуном: ۢ — значок сам подсказывает, что делать.'
                      :'Before one single letter, ب, the nun becomes a mim and is held with a ghunnah. In the Quran it is marked with a small mim above the nun: ۢ — the sign itself tells you what to do.')+'</p>';
     h += '<table class="ltable">'+
       '<tr><td class="ar">مِنۢ بَعْدِ</td><td>'+(ru?'«мим-баʿди», а не «мин-баʿди»':'“mim-baʿdi”, not “min-baʿdi”')+'</td></tr></table>';
     h += drillWords('iqlab', ru?'Прогонка: икляб':'Drill: iqlab', '');

     h += '<h3>'+(ru?'4. Ихфа — приглушение':'4. Ikhfa — the hidden nun')+'</h3>';
     h += '<p>'+(ru?'Все оставшиеся пятнадцать букв дают ихфу: нун не произносят чисто, но и не сливают — он звучит приглушённо, носом, а язык уже готовится к следующей букве. Это самое частое из четырёх правил.'
                      :'The remaining fifteen letters give ikhfa: the nun is neither clear nor merged — it sounds muffled, through the nose, while the tongue is already moving to the next letter. This is the commonest of the four.')+'</p>';
     h += '<table class="ltable">'+
       '<tr><td class="ar">كُنتُمْ</td><td>'+(ru?'«кунтум» — нун приглушён, гудит в нос':'“kuntum” — the nun is muffled, humming in the nose')+'</td></tr>'+
       '<tr><td class="ar">عِندَ</td><td>'+(ru?'«ʿинда» — то же самое':'“ʿinda” — the same')+'</td></tr></table>';
     h += drillWords('ikhfa', ru?'Прогонка: ихфа':'Drill: ikhfa', '');

     h += '<div class="note">'+(ru?'Запоминать пятнадцать букв ихфы не нужно. Запомни шесть букв горла (изхар), шесть букв слияния ي ر م ل و ن (идгам) и одну ب (икляб) — всё остальное будет ихфа.'
                                  :'You need not memorise the fifteen ikhfa letters. Learn the six throat letters (izhar), the six merging letters ي ر م ل و ن (idgham) and the single ب (iqlab) — everything else is ikhfa.')+'</div>';
     return h;
   },
   quiz: () => [
     {ar:'مِنْهُمْ', q:S.ui==='ru'?'Какое правило?':'Which rule?', opts:['изхар','идгам','икляб','ихфа'], ok:0},
     {ar:'مَن يَشَآءُ', q:S.ui==='ru'?'Какое правило?':'Which rule?', opts:['изхар','идгам с гунной','икляб','ихфа'], ok:1},
     {ar:'مِنۢ بَعْدِ', q:S.ui==='ru'?'Как читается?':'How is it read?', opts:['мин-баʿди','мим-баʿди','ми-баʿди','минн-баʿди'], ok:1},
     {ar:'كُنتُمْ', q:S.ui==='ru'?'Какое правило?':'Which rule?', opts:['изхар','идгам','икляб','ихфа'], ok:3},
     {ar:'غَفُورٌ رَّحِيمٌ', q:S.ui==='ru'?'Гунна здесь есть?':'Is there a ghunnah here?', opts:['да','нет'], ok:1}
   ] }""")

L.append(r""" { id:'l14', ru:['Мим без огласовки','Три правила для مْ'], en:['Mim sakinah','Three rules for مْ'],
   body: () => {
     const ru = S.ui==='ru';
     let h = '<p>'+(ru?'С мимом без огласовки (مْ) проще, чем с нуном: правил не четыре, а три, и решает всё та же соседняя буква. Называют их «губными», потому что мим произносят губами.'
                      :'A vowelless mim (مْ) is simpler than the nun: three rules instead of four, decided by the same thing — the letter that follows. They are called “labial” because the mim is made with the lips.')+'</p>';

     h += '<h3>'+(ru?'1. Перед ب — приглушение':'1. Before ب — hidden')+'</h3>';
     h += '<p>'+(ru?'Губы не смыкаются до конца, звук уходит в нос и тянется с гунной.'
                      :'The lips do not fully close; the sound goes into the nose and is held with a ghunnah.')+'</p>';
     h += '<table class="ltable"><tr><td class="ar">كُنتُم بِهِۦ</td><td>'+(ru?'«кунтум-бихи» — мим гудит':'“kuntum-bihi” — the mim hums')+'</td></tr></table>';
     h += drillWords('ikhfaShaf', ru?'Прогонка: мим перед ب':'Drill: mim before ب', drillHint(ru));

     h += '<h3>'+(ru?'2. Перед другим م — слияние':'2. Before another م — merging')+'</h3>';
     h += '<p>'+(ru?'Два мима становятся одним удвоенным, с гунной.'
                      :'The two mims become a single doubled one, with ghunnah.')+'</p>';
     h += '<table class="ltable"><tr><td class="ar">لَهُم مِّن</td><td>'+(ru?'«лахум-мин» — один долгий мим':'“lahum-min” — one long mim')+'</td></tr></table>';
     h += drillWords('idghaamShaf', ru?'Прогонка: мим перед م':'Drill: mim before م', '');

     h += '<h3>'+(ru?'3. Перед всеми остальными — чисто':'3. Before anything else — clear')+'</h3>';
     h += '<p>'+(ru?'Губы спокойно смыкаются, мим звучит обычно, без гудения и без натяжки.'
                      :'The lips close calmly; the mim sounds plain, with no hum and no strain.')+'</p>';
     h += '<table class="ltable"><tr><td class="ar">ٱلْحَمْدُ</td><td>'+(ru?'«аль-хамду» — мим обычный':'“al-ḥamdu” — an ordinary mim')+'</td></tr></table>';
     h += drillWords('izharShaf', ru?'Прогонка: мим перед остальными буквами':'Drill: mim before other letters', '');

     h += '<div class="note">'+(ru?'Частая ошибка — тянуть мим там, где этого не нужно, просто по привычке. Гунна у мима только в двух случаях: перед ب и перед م. Во всех остальных — чистый короткий звук.'
                                  :'A common mistake is humming the mim out of habit where it does not belong. The mim takes a ghunnah in two cases only: before ب and before م. Everywhere else it is a plain short sound.')+'</div>';
     return h;
   },
   quiz: () => [
     {ar:'كُنتُم بِهِۦ', q:S.ui==='ru'?'Что делаем с мимом?':'What happens to the mim?', opts:['читаем чисто','приглушаем с гунной','сливаем','пропускаем'], ok:1},
     {ar:'لَهُم مِّن', q:S.ui==='ru'?'Что делаем с мимом?':'What happens to the mim?', opts:['читаем чисто','сливаем с гунной','превращаем в нун','пропускаем'], ok:1},
     {ar:'ٱلْحَمْدُ', q:S.ui==='ru'?'Гунна на мим здесь нужна?':'Does the mim need a ghunnah here?', opts:['да','нет'], ok:1},
     {ar:'عَلَيْهِمْ', q:S.ui==='ru'?'Перед точкой остановки мим:':'At a stop, the mim is:', opts:['гудит','читается чисто'], ok:1}
   ] }""")

L.append(r""" { id:'l15', ru:['Калькаля','Лёгкий отскок на пяти буквах'], en:['Qalqalah','A light bounce on five letters'],
   body: () => {
     const ru = S.ui==='ru';
     let h = '<p>'+(ru?'Пять букв — ق ط ب ج د — устроены так, что без гласного их просто не слышно: язык или губы смыкаются, и звук пропадает. Чтобы буква не потерялась, её размыкают с лёгким отскоком, будто коротким эхом. Это и есть калькаля.'
                      :'Five letters — ق ط ب ج د — cannot be heard without a vowel: the tongue or lips close and the sound vanishes. To keep the letter from being lost, it is released with a light bounce, a short echo. That is qalqalah.')+'</p>';
     h += '<div class="note">'+(ru?'Арабы запоминают их по фразе قُطْبُ جَدٍّ. В ней стоят все пять.'
                                  :'They are remembered by the phrase قُطْبُ جَدٍّ, which contains all five.')+'</div>';
     h += '<p>'+(ru?'Отскок не должен превращаться в гласный. «Ад» — а не «ада», не «ади» и не «аду». Короткое размыкание, и всё.'
                      :'The bounce must not become a vowel. “ad” — not “ada”, “adi” or “adu”. A short release, nothing more.')+'</p>';
     h += exTable(ru?'Два размера отскока':'Two sizes of bounce', '',
       [['يَجْعَلُونَ', ru?'в середине слова — малая, едва заметная':'inside the word — minor, barely noticeable'],
        ['أَحَدْ', ru?'на остановке в конце — большая, слышная':'at a stop at the end — major, clearly heard']]);
     h += drillWords('qalqalah', ru?'Прогонка: калькаля в Коране':'Drill: qalqalah in the Quran', drillHint(ru));
     h += '<div class="note">'+(ru?'Проверить себя легко на суре «Аль-Ихляс»: она заканчивается словом أَحَدْ. Прочитай его с остановкой и послушай, остался ли звук «д» слышен.'
                                  :'An easy check is Surah Al-Ikhlas: it ends with أَحَدْ. Read it with a stop and listen for whether the “d” is still audible.')+'</div>';
     return h;
   },
   quiz: () => [
     {ar:'قطبجد', q:S.ui==='ru'?'Сколько букв калькаля?':'How many qalqalah letters are there?', opts:['три','четыре','пять','шесть'], ok:2},
     {ar:'أَحَدْ', q:S.ui==='ru'?'Как прочитать с остановкой?':'How is it read at a stop?', opts:['ахада','ахад с отскоком','ахаду','ахади'], ok:1},
     {ar:'يَجْعَلُونَ', q:S.ui==='ru'?'Какая здесь калькаля?':'Which qalqalah is this?', opts:['малая, в середине слова','большая, на остановке','её здесь нет'], ok:0},
     {ar:'كَتَبَ', q:S.ui==='ru'?'Калькаля здесь есть?':'Is there a qalqalah here?', opts:['да','нет'], ok:1}
   ] }""")

L.append(r""" { id:'l16', ru:['Лям в слове «Аллах»','Когда твёрдо, а когда мягко'], en:['The lam in “Allah”','When it is heavy and when it is light'],
   body: () => {
     const ru = S.ui==='ru';
     let h = '<p>'+(ru?'В слове ٱللَّه лям читают двумя разными способами, и выбирает за нас огласовка, которая стоит перед ним. Больше ничего знать не нужно.'
                      :'In the word ٱللَّه the lam is read in two different ways, and the choice is made by the vowel that comes before it. Nothing else matters.')+'</p>';
     h += '<h3>'+(ru?'После фатхи и даммы — твёрдо':'After fatha and damma — heavy')+'</h3>';
     h += '<p>'+(ru?'Рот раскрывается, звук идёт полным, густым — как русское «л» в слове «лодка», только ещё плотнее.'
                      :'The mouth opens and the sound is full and thick — like the “l” in “all”, only heavier.')+'</p>';
     h += '<table class="ltable">'+
       '<tr><td class="ar">وَٱللَّهُ</td><td>'+(ru?'«уаллāху» — перед лямом фатха':'“wallāhu” — a fatha before the lam')+'</td></tr>'+
       '<tr><td class="ar">إِنَّ ٱللَّهَ</td><td>'+(ru?'«инналлāха» — тоже фатха':'“innallāha” — a fatha as well')+'</td></tr></table>';
     h += drillWords('lamHeavy', ru?'Прогонка: твёрдый лям':'Drill: the heavy lam', drillHint(ru));
     h += '<h3>'+(ru?'После кясры — мягко':'After kasra — light')+'</h3>';
     h += '<p>'+(ru?'Звук тонкий, как обычное русское «ль».'
                      :'The sound is thin, close to the “l” in “leaf”.')+'</p>';
     h += '<table class="ltable">'+
       '<tr><td class="ar">بِسْمِ ٱللَّهِ</td><td>'+(ru?'«бисмилляхи» — перед лямом кясра':'“bismillāhi” — a kasra before the lam')+'</td></tr>'+
       '<tr><td class="ar">لِلَّهِ</td><td>'+(ru?'«лилляхи» — кясра на самом ل':'“lillāhi” — the kasra sits on the ل itself')+'</td></tr></table>';
     h += drillWords('lamLight', ru?'Прогонка: мягкий лям':'Drill: the light lam', '');
     h += '<div class="note">'+(ru?'Смотреть надо на звук перед лямом, а не на окончание самого слова. В ٱللَّهِ окончание «-хи», но после دُونِ лям мягкий, а после إِنَّ — твёрдый. Решает то, что слева по чтению, то есть предыдущее слово.'
                                  :'Look at the sound before the lam, not at the ending of the word itself. ٱللَّهِ ends in “-hi”, yet after دُونِ the lam is light and after إِنَّ it is heavy. What decides is the word before it.')+'</div>';
     h += drillWords('lamMixAllah', ru?'Вперемешку — определи сам':'Mixed — work it out yourself', ru?'Здесь твёрдые и мягкие идут вперемешку. Смотри на огласовку перед лямом.':'Heavy and light are mixed here. Look at the vowel before the lam.');
     return h;
   },
   quiz: () => [
     {ar:'بِسْمِ ٱللَّهِ', q:S.ui==='ru'?'Лям здесь:':'The lam here is:', opts:['твёрдый','мягкий'], ok:1},
     {ar:'إِنَّ ٱللَّهَ', q:S.ui==='ru'?'Лям здесь:':'The lam here is:', opts:['твёрдый','мягкий'], ok:0},
     {ar:'لِلَّهِ', q:S.ui==='ru'?'Лям здесь:':'The lam here is:', opts:['твёрдый','мягкий'], ok:1},
     {ar:'ٱللَّهُ', q:S.ui==='ru'?'Что решает, твёрдый лям или мягкий?':'What decides heavy or light?', opts:['огласовка перед лямом','окончание слова','длина слова','место в аяте'], ok:0}
   ] }""")

L.append(r""" { id:'l17', ru:['Буква ра','Твёрдая и мягкая'], en:['The letter ra','Heavy and light'],
   body: () => {
     const ru = S.ui==='ru';
     let h = '<p>'+(ru?'С ра то же разделение, что и с лямом, но правило проще: обычно всё решает её собственная огласовка.'
                      :'The ra divides the same way as the lam, but the rule is simpler: its own vowel usually decides.')+'</p>';
     h += exTable(ru?'Своя огласовка решает':'Its own vowel decides', '',
       [['رَبِّ', ru?'фатха — твёрдая, «рабби»':'fatha — heavy, “rabbi”'],
        ['رُسُل', ru?'дамма — твёрдая, «русул»':'damma — heavy, “rusul”'],
        ['رِجَال', ru?'кясра — мягкая, «риджāл»':'kasra — light, “rijāl”']]);
     h += drillWords('raHeavy', ru?'Прогонка: твёрдая ра':'Drill: the heavy ra', drillHint(ru));
     h += drillWords('raLight', ru?'Прогонка: мягкая ра':'Drill: the light ra', '');
     h += '<h3>'+(ru?'Если на ра сукун':'When the ra has a sukun')+'</h3>';
     h += '<p>'+(ru?'Тогда своей огласовки у неё нет, и звук берут от предыдущей буквы: после фатхи и даммы — твёрдая, после кясры — мягкая.'
                      :'Then it has no vowel of its own and takes its quality from the letter before: heavy after fatha and damma, light after kasra.')+'</p>';
     h += '<table class="ltable">'+
       '<tr><td class="ar">مَرْيَمَ</td><td>'+(ru?'перед ра фатха — твёрдая':'a fatha before the ra — heavy')+'</td></tr>'+
       '<tr><td class="ar">فِرْعَوْنَ</td><td>'+(ru?'перед ра кясра — мягкая':'a kasra before the ra — light')+'</td></tr></table>';
     h += drillWords('raMix', ru?'Вперемешку — определи сам':'Mixed — work it out yourself', ru?'Твёрдые и мягкие идут вперемешку. Смотри на огласовку самой ра.':'Heavy and light are mixed. Look at the vowel on the ra itself.');
     h += '<div class="note">'+(ru?'У ра есть и более тонкие случаи — при остановке в конце слова и несколько слов-исключений. Их разбирают с преподавателем: ухо здесь надёжнее любого правила.'
                                  :'The ra has finer cases too — at a stop at the end of a word, and a few exceptional words. Those are worked through with a teacher: here the ear is more reliable than any rule.')+'</div>';
     return h;
   },
   quiz: () => [
     {ar:'رَبِّ', q:S.ui==='ru'?'Ра здесь:':'The ra here is:', opts:['твёрдая','мягкая'], ok:0},
     {ar:'رِجَال', q:S.ui==='ru'?'Ра здесь:':'The ra here is:', opts:['твёрдая','мягкая'], ok:1},
     {ar:'مَرْيَمَ', q:S.ui==='ru'?'На ра сукун. Что решает звук?':'The ra has a sukun. What decides?', opts:['предыдущая огласовка','следующая буква','длина слова','ничего'], ok:0},
     {ar:'فِرْعَوْنَ', q:S.ui==='ru'?'Ра здесь:':'The ra here is:', opts:['твёрдая','мягкая'], ok:1}
   ] }""")

p = 'app.html'
s = io.open(p, encoding='utf-8').read()
mark = "     {ar:'إِيَّاكَ', q:S.ui==='ru'?'Что даёт шадда на ي?':'What does the shadda on ي give?', opts:['долгий гласный','удвоение буквы','остановку','ничего'], ok:1}\n   ] }\n];"
assert s.count(mark) == 1, 'якорь не найден'
s = s.replace(mark, mark[:-2].rstrip() + ',\n\n' + ',\n\n'.join(L) + '\n];')
io.open(p, 'w', encoding='utf-8').write(s)
print('добавлено уроков:', len(L))
