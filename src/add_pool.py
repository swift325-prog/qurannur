# -*- coding: utf-8 -*-
"""Дописывает к вопросам уроков выборку слов из Корана."""
import io

# якорь (последний вопрос урока) -> код добавки
ADD = [
 # урок 6 — мадд
 ("{ar:'نُوحِيهَا', q:S.ui==='ru'?'Сколько счётов?':'How many counts?', opts:['два','четыре-пять','шесть'], ok:0}",
  "poolQ(S.ui==='ru'?'Сколько счётов тянуть?':'How many counts?',"
  " S.ui==='ru'?['два','четыре-пять','шесть']:['two','four or five','six'],"
  " {madd2:0, maddMut:1, maddMun:1, madd6:2}, 4)"),
 # урок 7 — хамза
 ("{ar:'ٱثْنَيْنِ', q:S.ui==='ru'?'Начинаем чтение с этого слова:':'You begin reading at this word:', opts:['уснайни','аснайни','иснайни','снайни'], ok:2}",
  "poolQ(S.ui==='ru'?'Какая здесь хамза?':'Which hamza is this?',"
  " S.ui==='ru'?['разделительная — звучит всегда','соединительная — пропадает при слитном чтении']"
  "            :['cutting — always sounded','joining — drops when read on'],"
  " {hamzaQat:0, hamzaWasl:1}, 4)"),
 # урок 8 — солнечные и лунные
 ("{ar:'ٱلْقَمَرُ', q:S.ui==='ru'?'Буква ق:':'The letter ق is:', opts:['солнечная','лунная'], ok:1}",
  "poolQ(S.ui==='ru'?'Что с буквой ل в артикле?':'What happens to the ل of the article?',"
  " S.ui==='ru'?['молчит, следующая буква удваивается','слышно']:['silent, the next letter doubles','heard'],"
  " {lamShams:0, lamQamar:1}, 4)"),
 # урок 12 — гунна
 ("{ar:'كَتَبَ', q:S.ui==='ru'?'Гунна здесь есть?':'Is there a ghunnah here?', opts:['да','нет'], ok:1}",
  "poolQ(S.ui==='ru'?'Гунна здесь нужна?':'Is a ghunnah needed here?',"
  " S.ui==='ru'?['да','нет']:['yes','no'], {ghunnah:0, noGhunnah:1}, 5)"),
 # урок 13 — нун
 ("{ar:'غَفُورٌ رَّحِيمٌ', q:S.ui==='ru'?'Гунна здесь есть?':'Is there a ghunnah here?', opts:['да','нет'], ok:1}",
  "poolQ(S.ui==='ru'?'Какое правило?':'Which rule?',"
  " S.ui==='ru'?['изхар','идгам','икляб','ихфа']:['izhar','idgham','iqlab','ikhfa'],"
  " {izhar:0, idghaamGh:1, idghaamNo:1, iqlab:2, ikhfa:3}, 6)"),
 # урок 14 — мим
 ("{ar:'عَلَيْهِمْ', q:S.ui==='ru'?'Перед точкой остановки мим:':'At a stop, the mim is:', opts:['гудит','читается чисто'], ok:1}",
  "poolQ(S.ui==='ru'?'Что делаем с мимом?':'What happens to the mim?',"
  " S.ui==='ru'?['приглушаем с гунной','сливаем с гунной','читаем чисто']"
  "            :['hidden, with ghunnah','merged, with ghunnah','clear'],"
  " {ikhfaShaf:0, idghaamShaf:1, izharShaf:2}, 5)"),
 # урок 15 — калькаля
 ("{ar:'كَتَبَ', q:S.ui==='ru'?'Калькаля здесь есть?':'Is there a qalqalah here?', opts:['да','нет'], ok:1}",
  "poolQ(S.ui==='ru'?'Калькаля здесь есть?':'Is there a qalqalah here?',"
  " S.ui==='ru'?['да','нет']:['yes','no'], {qalqalah:0, noQalqalah:1}, 5)"),
 # урок 16 — лям
 ("{ar:'ٱللَّهُ', q:S.ui==='ru'?'Что решает, твёрдый лям или мягкий?':'What decides heavy or light?', opts:['огласовка перед лямом','окончание слова','длина слова','место в аяте'], ok:0}",
  "poolQ(S.ui==='ru'?'Лям здесь:':'The lam here is:',"
  " S.ui==='ru'?['твёрдый','мягкий']:['heavy','light'], {lamHeavy:0, lamLight:1}, 5)"),
 # урок 17 — ра
 ("{ar:'فِرْعَوْنَ', q:S.ui==='ru'?'Ра здесь:':'The ra here is:', opts:['твёрдая','мягкая'], ok:1}",
  "poolQ(S.ui==='ru'?'Ра здесь:':'The ra here is:',"
  " S.ui==='ru'?['твёрдая','мягкая']:['heavy','light'], {raHeavy:0, raLight:1}, 5)"),
]

p = 'app.html'
s = io.open(p, encoding='utf-8').read()
done = 0
for anchor, add in ADD:
    if s.count(anchor) != 1:
        print('ПРОПУЩЕН якорь (найдено %d):' % s.count(anchor), anchor[:60])
        continue
    s = s.replace(anchor, anchor + '\n   ].concat(' + add + ').concat([', 1)
    done += 1
io.open(p, 'w', encoding='utf-8').write(s)
print('добавлено выборок:', done, 'из', len(ADD))
