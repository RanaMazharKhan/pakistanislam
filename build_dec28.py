# -*- coding: utf-8 -*-
"""DEC28 weekly query research implementation.
Research 28 Dec 2026: seasonal rising = Shab-e-Miraj night 5-6 Jan 2027
(confirmed, already covered), Sha'ban crescent eve 8 Jan, Shab-e-Barat
expected (competitor date pages live; HamariWeb country pages show stale/
conflicting dates), Ramadan 2027 first fast 8/9 Feb + Sehri/Iftar queries
(many new competitor timetable pages). Gap: no Namaz-e-Istisqa page
(dry winter season, standard searched topic); Shab-e-Barat surfaces gave
only '23-24 Jan' without both possibilities (1 Sha'ban 9 or 10 Jan ->
night begins evening of 22 or 23 Jan, 15 Sha'ban 23 or 24 Jan) and
ticker/card/events lacked expected label; Urdu names hub had no FAQ/schema;
Ramadan hub lacked a first-fast Sehri/Iftar FAQ for big cities.
All content original; dates expected + Ruet-e-Hilal final."""
import json, os, re
ROOT = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(ROOT, 'docs')
# reuse helpers from build_dec27.py (everything before its FAQ_UR)
_src = open(os.path.join(ROOT, 'build_dec27.py'), encoding='utf-8').read()
exec(_src.split('FAQ_UR = [')[0])

FAQ_UR = [
    ("نمازِ استسقاء کا طریقہ کیا ہے؟",
     "نمازِ استسقاء دو رکعت باجماعت پڑھی جاتی ہے، اس میں اذان اور اقامت نہیں ہوتی اور امام قراءت بلند آواز سے کرتا ہے۔ نماز کے بعد امام خطبہ دیتا ہے، پھر قبلہ رخ ہو کر ہاتھ اٹھا کر بارش کی دعا کرتا ہے اور اپنی چادر کا رخ بدلتا ہے؛ مقتدی دعا پر آمین کہتے ہیں۔ حنفی فقہ میں فتویٰ صاحبین کے قول پر ہے کہ نماز اور خطبہ دونوں ہیں۔"),
    ("نمازِ استسقاء کب اور کہاں پڑھی جاتی ہے؟",
     "یہ نماز بارش نہ ہونے اور قحط کی صورت میں پڑھی جاتی ہے۔ سنت یہ ہے کہ لوگ عیدگاہ یا کھلے میدان میں جمع ہوں، عاجزی اور سادہ لباس کے ساتھ نکلیں۔ وقت عام طور پر سورج نکلنے کے بعد کا رکھا جاتا ہے اور مکروہ اوقات سے بچا جاتا ہے۔ مسجد میں بھی پڑھی جا سکتی ہے، مگر کھلے میدان میں نکلنا سنت کے قریب تر ہے۔"),
    ("بارش کی دعا کیا ہے؟",
     "نبی ﷺ سے بارش کے لیے یہ دعا منقول ہے: اَللّٰهُمَّ اسْقِنَا غَيْثًا مُّغِيثًا مَّرِيئًا مَّرِيعًا نَّافِعًا غَيْرَ ضَارٍّ عَاجِلًا غَيْرَ اٰجِلٍ — اے اللہ! ہمیں ایسی بارش عطا فرما جو فریاد رسی کرنے والی، خوشگوار، سرسبز کرنے والی، نفع دینے والی ہو، نقصان دینے والی نہ ہو، جلد آنے والی ہو دیر کرنے والی نہ ہو (سنن ابی داؤد)۔ اس کے ساتھ استغفار اور توبہ بھی کثرت سے کریں۔"),
    ("کیا نمازِ استسقاء تین دن پڑھی جاتی ہے؟",
     "بہت سے علماء کے نزدیک تین دن تک نکل کر نماز و دعا کرنا مستحب ہے، اور ہر دن صدقہ و خیرات اور استغفار کا اہتمام کیا جائے۔ اگر پہلے یا دوسرے دن بارش ہو جائے تو شکر ادا کیا جائے۔ اصل مقصد عاجزی، توبہ اور حقوق العباد کی ادائیگی ہے؛ صرف رسم کے طور پر نماز پڑھ لینا کافی نہیں۔"),
]
FAQ_EN = [
    ("How is Namaz-e-Istisqa (the prayer for rain) performed?",
     "Namaz-e-Istisqa is two rak'ahs prayed in congregation, without adhan or iqamah, and the imam recites aloud. After the prayer the imam delivers a sermon, then faces the qiblah, raises his hands and supplicates for rain, reversing his cloak; the congregation says Ameen to the dua. In Hanafi fiqh the relied-upon view (of the two disciples) is that there is both prayer and sermon."),
    ("When and where is the Istisqa prayer offered?",
     "It is offered when rain is withheld and there is drought. The Sunnah is for people to gather at the Eidgah or an open field, going out with humility and in simple clothing. The time is usually after sunrise, avoiding the disliked times. It may also be prayed in the mosque, but going out to an open place is closer to the Sunnah."),
    ("What is the dua for rain?",
     "The Prophet (peace be upon him) supplicated for rain with these words: Allahumma-sqina ghaithan mughithan mari'an mari'an nafi'an ghaira darrin 'ajilan ghaira ajil — O Allah, send us rain that relieves, is wholesome and fertile, beneficial and not harmful, soon and not delayed (Sunan Abi Dawud). Along with it, seek forgiveness and repent abundantly."),
    ("Is Namaz-e-Istisqa prayed for three days?",
     "Many scholars hold it recommended to go out for prayer and dua for up to three days, with charity and istighfar each day. If rain comes on the first or second day, gratitude is offered. The real purpose is humility, repentance and fulfilling people's rights; merely performing the form is not enough."),
]

# --- UR page ---
tpl = open(os.path.join(DOCS, 'tayammum.html'), encoding='utf-8').read()
t = head_common(tpl,
    "نمازِ استسقاء کا طریقہ — بارش کی نماز اور دعا | پاکستان اسلام پورٹل",
    "بارش نہ ہو تو نمازِ استسقاء کی مکمل رہنمائی: استسقاء کا طریقہ، کب اور کہاں پڑھی جاتی ہے، خطبہ و چادر بدلنا، بارش کی مسنون دعا عربی و ترجمے کے ساتھ — حنفی فقہ کے مطابق۔",
    "https://pakistanislam.tech/namaz-e-istisqa.html",
    "https://pakistanislam.tech/english/namaz-e-istisqa.html",
    "https://pakistanislam.tech/namaz-e-istisqa.html")
t = set_faq_ld(t, FAQ_UR)
card = """<h1>🌧️ نمازِ استسقاء کا طریقہ — بارش کی نماز</h1>
<p>جب بارش رک جائے اور زمین خشک ہو جائے تو اسلام نے <b>نمازِ استسقاء</b> سکھائی ہے — لوگ میدان میں جمع ہو کر دو رکعت نماز، خطبہ اور عاجزی بھری دعا کے ساتھ اللہ تعالیٰ سے بارش مانگتے ہیں۔ یہ صفحہ حنفی فقہ کے مطابق اس کا طریقہ، وقت اور بارش کی مسنون دعا بتاتا ہے۔</p>
<h2>استسقاء کی بنیاد قرآن و حدیث میں</h2>
<p>حضرت نوح علیہ السلام نے اپنی قوم سے فرمایا:</p>
<p class="arabic" dir="rtl" lang="ar">فَقُلْتُ اسْتَغْفِرُوا رَبَّكُمْ إِنَّهُ كَانَ غَفَّارًا ۝ يُرْسِلِ السَّمَاءَ عَلَيْكُم مِّدْرَارًا</p>
<p>”میں نے کہا: اپنے رب سے مغفرت مانگو، بے شک وہ بڑا بخشنے والا ہے؛ وہ تم پر موسلا دھار بارش برسائے گا“ (سورۃ نوح: 10–11)۔ حضرت عبداللہ بن زید رضی اللہ عنہ بیان کرتے ہیں کہ نبی ﷺ مصلیٰ (کھلے میدان) کی طرف تشریف لے گئے، بارش کی دعا کی، قبلہ رخ ہوئے، اپنی چادر کا رخ بدلا اور دو رکعت نماز پڑھی (صحیح بخاری 1026، صحیح مسلم 894)۔ حضرت ابوہریرہ رضی اللہ عنہ کی روایت میں ہے کہ آپ ﷺ نے بغیر اذان و اقامت کے دو رکعت پڑھائیں، پھر خطبہ دیا اور ہاتھ اٹھا کر دعا کی (سنن ابن ماجہ)۔</p>
<h2>نمازِ استسقاء کا مرحلہ وار طریقہ</h2>
<p>1. امام پہلے سے دن مقرر کر کے لوگوں کو اعلان کر دے؛ نکلنے سے پہلے <b>توبہ، استغفار، صدقہ</b> اور لوگوں کے حقوق ادا کرنے کی ترغیب دی جائے۔<br>
2. لوگ <b>عاجزی، سادہ لباس</b> اور خشوع کے ساتھ عیدگاہ یا کھلے میدان کی طرف نکلیں؛ بوڑھے، بچے اور کمزور بھی شامل ہوں تو بہتر ہے۔<br>
3. امام <b>دو رکعت نماز باجماعت</b> پڑھائے — اذان اور اقامت نہیں، قراءت بلند آواز سے ہو۔ پہلی رکعت میں سورۃ الاعلیٰ اور دوسری میں سورۃ الغاشیہ پڑھنا منقول ہے، کوئی بھی سورت پڑھی جا سکتی ہے۔<br>
4. نماز کے بعد امام <b>خطبہ</b> دے جس میں استغفار اور توبہ کی کثرت ہو۔<br>
5. پھر امام <b>قبلہ رخ</b> ہو کر ہاتھ اٹھا کر لمبی دعا کرے اور اپنی <b>چادر کا رخ بدل</b> لے (دایاں حصہ بائیں طرف اور بایاں دائیں طرف) — حالات بدلنے کی امید کی علامت کے طور پر؛ مقتدی آمین کہیں۔</p>
<p>حنفی فقہ میں امام ابوحنیفہ رحمہ اللہ کے نزدیک استسقاء اصل میں دعا و استغفار ہے، جبکہ صاحبین (امام ابویوسف و امام محمد رحمہما اللہ) کے نزدیک نماز اور خطبہ بھی ہیں — <b>فتویٰ صاحبین کے قول پر</b> ہے اور پاکستان میں یہی معمول ہے۔</p>
<h2>بارش کی مسنون دعا</h2>
<p class="arabic" dir="rtl" lang="ar">اَللّٰهُمَّ اسْقِنَا غَيْثًا مُّغِيثًا مَّرِيئًا مَّرِيعًا نَّافِعًا غَيْرَ ضَارٍّ عَاجِلًا غَيْرَ اٰجِلٍ</p>
<p>اے اللہ! ہمیں ایسی بارش عطا فرما جو فریاد رسی کرنے والی، خوشگوار، سرسبز کرنے والی، نفع دینے والی ہو، نقصان دینے والی نہ ہو، جلد آنے والی ہو، دیر کرنے والی نہ ہو (سنن ابی داؤد 1169)۔ جمعہ کے خطبے میں بھی امام بارش کی دعا کر سکتا ہے، جیسا کہ نبی ﷺ نے ایک صحابی کی درخواست پر جمعہ کے دن دعا فرمائی تھی (صحیح بخاری)۔</p>
<h2>وقت، جگہ اور چند اہم باتیں</h2>
<table><tr><th>بات</th><th>تفصیل</th></tr>
<tr><td>جگہ</td><td>عیدگاہ یا کھلا میدان سنت ہے؛ مسجد میں بھی جائز ہے</td></tr>
<tr><td>وقت</td><td>عام طور پر سورج نکلنے کے بعد؛ مکروہ اوقات (طلوع، زوال، غروب) سے بچیں</td></tr>
<tr><td>اذان و اقامت</td><td>نہیں ہوتی</td></tr>
<tr><td>کتنے دن</td><td>تین دن تک نکلنا مستحب؛ بارش ہو جائے تو شکر ادا کریں</td></tr>
<tr><td>ساتھ کے اعمال</td><td>توبہ، استغفار، صدقہ، حقوق العباد کی ادائیگی، روزہ رکھ کر نکلنا بھی بعض علماء کے نزدیک مستحب</td></tr></table>
<p>یاد رکھیں: بارش رکنے کی بڑی وجہ گناہ اور ناپ تول و حقوق میں کمی بتائی گئی ہے، اس لیے اصل علاج <b>توبہ اور اصلاح</b> ہے۔ نماز کا عمومی طریقہ <a href="namaz-ka-tarika.html">نماز پڑھنے کا طریقہ</a> صفحے پر اور حاجت کی نماز <a href="salat-ul-hajat.html">صلوٰۃ الحاجت</a> صفحے پر دیکھیں۔</p>
<h2>اکثر پوچھے جانے والے سوالات</h2>
""" + faq_visible(FAQ_UR) + """
<h2>مزید دیکھیں</h2>
<div class="links"><a href="namaz-ka-tarika.html">نماز پڑھنے کا طریقہ</a><a href="salat-ul-hajat.html">صلوٰۃ الحاجت</a><a href="salat-ul-tasbih.html">نمازِ تسبیح</a><a href="duas/index.html">مسنون دعائیں</a><a href="index.html">آج کی نماز کے اوقات</a></div>
<p style="margin-top:14px;color:#5b6b63">نوٹ: یہ رہنمائی حنفی فقہ کے مطابق ہے، جو پاکستان میں عام ہے۔ اپنی خاص صورت کے لیے مستند عالم سے رجوع کریں۔</p>"""
write(os.path.join(DOCS, 'namaz-e-istisqa.html'), replace_card(t, card))

# --- EN page ---
tpl = open(os.path.join(DOCS, 'english', 'tayammum.html'), encoding='utf-8').read()
t = head_common(tpl,
    "Namaz-e-Istisqa — How to Pray for Rain, Dua and Method | Pakistan Islam Portal",
    "A complete guide to Namaz-e-Istisqa, the prayer for rain: the method, when and where it is offered, the sermon and reversing the cloak, and the masnoon dua for rain with translation — according to Hanafi fiqh.",
    "https://pakistanislam.tech/english/namaz-e-istisqa.html",
    "https://pakistanislam.tech/english/namaz-e-istisqa.html",
    "https://pakistanislam.tech/namaz-e-istisqa.html")
t = set_faq_ld(t, FAQ_EN)
tilt = """<h1>🌧️ Namaz-e-Istisqa — The Prayer for Rain</h1>
<p>When rain is withheld and the land dries up, Islam teaches <b>Namaz-e-Istisqa</b> — people gather in an open place for two rak'ahs of prayer, a sermon and a humble dua asking Allah Almighty for rain. This page explains its method, time and the masnoon dua for rain, according to Hanafi fiqh.</p>
<h2>The basis of Istisqa in the Quran and Hadith</h2>
<p>Prophet Nuh (peace be upon him) said to his people:</p>
<p class="ar" dir="rtl" lang="ar">فَقُلْتُ اسْتَغْفِرُوا رَبَّكُمْ إِنَّهُ كَانَ غَفَّارًا ۝ يُرْسِلِ السَّمَاءَ عَلَيْكُم مِّدْرَارًا</p>
<p>"I said: Seek forgiveness from your Lord; indeed He is Most Forgiving. He will send rain upon you in abundance" (Surah Nuh: 10–11). Abdullah ibn Zayd (may Allah be pleased with him) narrates that the Prophet (peace be upon him) went out to the prayer place, supplicated for rain, faced the qiblah, reversed his cloak and prayed two rak'ahs (Sahih al-Bukhari 1026, Sahih Muslim 894). Abu Hurayrah (may Allah be pleased with him) narrates that he prayed two rak'ahs without adhan or iqamah, then delivered a sermon and supplicated with raised hands (Sunan Ibn Majah).</p>
<h2>Step-by-step method</h2>
<p>1. The imam announces the day in advance; before going out, people are urged to <b>repent, seek forgiveness, give charity</b> and fulfil others' rights.<br>
2. People go out to the Eidgah or an open field with <b>humility and simple clothing</b>; including the elderly, children and the weak is better.<br>
3. The imam leads <b>two rak'ahs in congregation</b> — no adhan or iqamah, and the recitation is aloud. Surah Al-A'la in the first rak'ah and Surah Al-Ghashiyah in the second are reported; any surah may be recited.<br>
4. After the prayer the imam delivers a <b>sermon</b> with abundant istighfar and repentance.<br>
5. Then the imam faces the <b>qiblah</b>, raises his hands in a long dua and <b>reverses his cloak</b> (right side to the left and left to the right) as a sign of hoping for changed circumstances; the congregation says Ameen.</p>
<p>In Hanafi fiqh, Imam Abu Hanifa held Istisqa to be essentially dua and istighfar, while his two disciples (Imam Abu Yusuf and Imam Muhammad) held that there is also prayer and a sermon — the <b>relied-upon view is that of the two disciples</b>, and this is the practice in Pakistan.</p>
<h2>The masnoon dua for rain</h2>
<p class="ar" dir="rtl" lang="ar">اَللّٰهُمَّ اسْقِنَا غَيْثًا مُّغِيثًا مَّرِيئًا مَّرِيعًا نَّافِعًا غَيْرَ ضَارٍّ عَاجِلًا غَيْرَ اٰجِلٍ</p>
<p>O Allah, send us rain that relieves, is wholesome and fertile, beneficial and not harmful, soon and not delayed (Sunan Abi Dawud 1169). The imam may also supplicate for rain in the Friday sermon, as the Prophet (peace be upon him) did at a companion's request on a Friday (Sahih al-Bukhari).</p>
<h2>Time, place and important points</h2>
<table><tr><th>Point</th><th>Detail</th></tr>
<tr><td>Place</td><td>Eidgah or open field is the Sunnah; the mosque is also allowed</td></tr>
<tr><td>Time</td><td>Usually after sunrise; avoid the disliked times (sunrise, zenith, sunset)</td></tr>
<tr><td>Adhan and iqamah</td><td>None</td></tr>
<tr><td>How many days</td><td>Going out for up to three days is recommended; if rain comes, offer gratitude</td></tr>
<tr><td>Accompanying acts</td><td>Repentance, istighfar, charity, fulfilling people's rights; some scholars also recommend fasting before going out</td></tr></table>
<p>Remember: withholding of rain is linked in the hadith to sins and short measure in people's rights, so the real cure is <b>repentance and reform</b>. See the general method on our <a href="/english/namaz-ka-tarika.html">How to Pray Salah</a> page and the prayer of need on <a href="/english/salat-ul-hajat.html">Salat-ul-Hajat</a>.</p>
<h2>Frequently asked questions</h2>
""" + faq_visible_en(FAQ_EN) + """
<h2>See also</h2>
<div class="links"><a href="/english/namaz-ka-tarika.html">How to Pray Salah</a><a href="/english/salat-ul-hajat.html">Salat-ul-Hajat</a><a href="/english/salat-ul-tasbih.html">Salat-ul-Tasbih</a><a href="/english/duas/">Masnoon Duas</a><a href="/english/">Today's Prayer Times</a></div>
<p style="margin-top:14px;color:#5b6b63">Note: This guide follows the Hanafi school, which is common in Pakistan. For your specific situation, consult a qualified scholar.</p>"""
write(os.path.join(DOCS, 'english', 'namaz-e-istisqa.html'), replace_tilt(t, tilt))

def replace_all(path, pairs):
    s = open(path, encoding='utf-8').read(); orig = s
    for a, b in pairs:
        if b in s and a not in s:
            print('SKIP already:', os.path.relpath(path, ROOT), a[:40]); continue
        assert a in s, f"NOT FOUND in {path}: {a[:70]}"
        s = s.replace(a, b)
    if s != orig:
        write(path, s)

# --- Shab-e-Barat alignment: both possibilities everywhere ---
UR_OLD_FAQ = "متوقع تاریخ 23 تا 24 جنوری 2027 کی رات ہے (15 شعبان 1448ھ)۔ حتمی اعلان رویتِ ہلال کمیٹی کرے گی۔"
UR_NEW_FAQ = "متوقع تاریخ یہ ہے: رات 22 یا 23 جنوری 2027 کی شام سے شروع ہوگی اور 15 شعبان 23 یا 24 جنوری 2027 کو ہوگا، اس لیے کہ 1 شعبان 9 یا 10 جنوری کو متوقع ہے۔ حتمی اعلان رویتِ ہلال کمیٹی کرے گی۔"
replace_all(os.path.join(DOCS, 'shab-e-barat.html'), [
    ("15 شعبان 1448 کی متوقع تاریخ (23 تا 24 جنوری 2027)",
     "15 شعبان 1448 کی متوقع تاریخ (رات 22 یا 23 جنوری 2027 کی شام سے، 15 شعبان 23 یا 24 جنوری)"),
    ("1448 ہجری میں اس کی متوقع تاریخ <b>23 تا 24 جنوری 2027 کی درمیانی رات</b> ہے۔",
     "1448 ہجری میں اس کی متوقع تاریخ یہ ہے کہ رات <b>22 یا 23 جنوری 2027 کی شام سے</b> شروع ہوگی اور 15 شعبان <b>23 یا 24 جنوری 2027</b> کو ہوگا — اس لیے کہ 1 شعبان 9 یا 10 جنوری کو متوقع ہے۔"),
    (UR_OLD_FAQ, UR_NEW_FAQ),
])
EN_OLD_FAQ = "The expected date is the night of 23–24 January 2027 (15 Sha'ban 1448 AH). The final announcement comes from the Ruet-e-Hilal Committee."
EN_NEW_FAQ = "The expected date: the night begins on the evening of 22 or 23 January 2027 and 15 Sha'ban falls on 23 or 24 January 2027, because 1 Sha'ban is expected on 9 or 10 January. The final announcement comes from the Ruet-e-Hilal Committee."
replace_all(os.path.join(DOCS, 'english', 'shab-e-barat.html'), [
    ("The expected date of 15 Sha'ban 1448 (night of 23–24 January 2027)",
     "The expected date of 15 Sha'ban 1448 (night beginning the evening of 22 or 23 January 2027, 15 Sha'ban on 23 or 24 January)"),
    ("In 1448 AH its expected date is the <b>night of 23–24 January 2027</b>.",
     "In 1448 AH the night is expected to begin on the <b>evening of 22 or 23 January 2027</b>, with 15 Sha'ban on <b>23 or 24 January 2027</b> — because 1 Sha'ban is expected on 9 or 10 January."),
    (EN_OLD_FAQ, EN_NEW_FAQ),
])
replace_all(os.path.join(DOCS, 'events.html'), [
    ("<tr><td>شبِ برات</td><td>15 شعبان 1448</td><td>23 تا 24 جنوری 2027</td></tr>",
     "<tr><td>شبِ برات</td><td>15 شعبان 1448</td><td>متوقع: رات 22 یا 23 جنوری 2027 کی شام سے (15 شعبان 23 یا 24 جنوری)</td></tr>"),
])
replace_all(os.path.join(DOCS, 'english', 'events.html'), [
    ("<tr><td>Shab-e-Barat</td><td>15 Sha'ban 1448</td><td>Night of 23–24 January 2027</td></tr>",
     "<tr><td>Shab-e-Barat</td><td>15 Sha'ban 1448</td><td>Expected: night beginning the evening of 22 or 23 January 2027 (15 Sha'ban on 23 or 24 January)</td></tr>"),
])
replace_all(os.path.join(ROOT, 'templates', 'index.html'), [
    ("شبِ برات 23–24 جنوری 2027", "شبِ برات متوقع 22 یا 23 جنوری 2027 کی شام سے"),
    ("<div class=\"mini\"><h3>✨ شبِ برات</h3><p>15 شعبان 1448 — <b>23–24 جنوری 2027</b></p>",
     "<div class=\"mini\"><h3>✨ شبِ برات</h3><p>15 شعبان 1448 — <b>متوقع رات 22 یا 23 جنوری 2027 کی شام سے</b> (15 شعبان 23 یا 24 جنوری)</p>"),
])
replace_all(os.path.join(ROOT, 'templates', 'english_index.html'), [
    ("Shab-e-Barat 23–24 January 2027", "Shab-e-Barat expected from the evening of 22 or 23 January 2027"),
])

# --- hub links for istisqa + shaban on events ---
patch_file(os.path.join(DOCS, 'namaz-ka-tarika.html'),
           '<a href="tayammum.html">تیمم کا طریقہ</a>',
           '<a href="namaz-e-istisqa.html">نمازِ استسقاء</a>')
patch_file(os.path.join(DOCS, 'english', 'namaz-ka-tarika.html'),
           '<a href="/english/tayammum.html">How to Perform Tayammum</a>',
           '<a href="/english/namaz-e-istisqa.html">Namaz-e-Istisqa (Prayer for Rain)</a>')
patch_file(os.path.join(DOCS, 'events.html'),
           '<a href="chand-raat.html">چاند رات — تاریخیں</a>',
           '<a href="shaban.html">شعبان 1448 — مکمل صفحہ</a>')
patch_file(os.path.join(DOCS, 'english', 'events.html'),
           '<a href="/english/chand-raat.html">Chand Raat — Dates</a>',
           '<a href="/english/shaban.html">Sha\'ban 1448 — Full Page</a>')

# --- Ramadan hub: first-fast Sehri/Iftar FAQ (own timetable figures) ---
RAM_UR = ("پہلے روزے کی سحری اور افطار کا وقت لاہور، کراچی اور اسلام آباد میں کیا ہوگا؟",
          "اگر پہلا روزہ 8 فروری 2027 کو ہو تو اندازاً اوقات یہ ہیں: لاہور سحری ختم 5:28 صبح، افطار 5:43 شام؛ کراچی سحری ختم 5:53 صبح، افطار 6:22 شام؛ اسلام آباد سحری ختم 5:35 صبح، افطار 5:45 شام۔ اگر روزہ 9 فروری سے شروع ہو تو اوقات تقریباً ایک منٹ کے فرق سے یہی رہیں گے۔ یہ اوقات کراچی میتھڈ (حنفی) سے حساب کیے گئے ہیں؛ حتمی اوقات اپنی مسجد کے کیلنڈر سے ملا لیں۔")
RAM_EN = ("What are the Sehri and Iftar times for the first fast in Lahore, Karachi and Islamabad?",
          "If the first fast is on 8 February 2027, the approximate times are: Lahore Sehri ends 5:28 AM, Iftar 5:43 PM; Karachi Sehri ends 5:53 AM, Iftar 6:22 PM; Islamabad Sehri ends 5:35 AM, Iftar 5:45 PM. If Ramadan starts on 9 February instead, the times differ by about a minute. These are calculated with the Karachi method (Hanafi); confirm the final times with your mosque calendar.")
for rel, faq, vis in [('ramadan.html', RAM_UR, f'<div class="faq"><b>{RAM_UR[0]}</b><p>{RAM_UR[1]}</p></div>'),
                      ('english/ramadan.html', RAM_EN, f'<div class="faq"><b>{RAM_EN[0]}</b><p>{RAM_EN[1]}</p></div>')]:
    p = os.path.join(DOCS, rel); s = open(p, encoding='utf-8').read()
    if faq[0] in s:
        print('SKIP ramadan faq', rel); continue
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)
    ld = json.loads(m.group(1))
    ld['mainEntity'].append({"@type": "Question", "name": faq[0],
                              "acceptedAnswer": {"@type": "Answer", "text": faq[1]}})
    s = s[:m.start(1)] + json.dumps(ld, ensure_ascii=False) + s[m.end(1):]
    # insert visible after last faq div
    idx = s.rfind('<div class="faq">')
    end = s.index('</div>', idx) + len('</div>')
    s = s[:end] + '\n' + vis + s[end:]
    write(p, s)

# --- Urdu names hub: visible FAQs + FAQPage schema ---
NAMES_UR = [
    ("پاکستانی اسلامی نام بچوں کے لیے کہاں ملیں گے؟",
     "اس صفحے پر بچوں (لڑکوں) اور بچیوں (لڑکیوں) کے 400 اسلامی نام معانی کے ساتھ دیے گئے ہیں — 200 لڑکوں کے اور 200 لڑکیوں کے۔ نام چنتے وقت اچھا معنی دیکھیں اور انبیاء، صحابہ اور اہلِ بیت کے ناموں کو ترجیح دیں۔"),
    ("بچی کا اسلامی نام معانی کے ساتھ کیسے چنیں؟",
     "بچی کے نام میں معنی کی خوبصورتی اور آسانیِ تلفظ دیکھیں۔ اس صفحے کی فہرست میں ہر نام کے ساتھ اس کا اردو معنی دیا گیا ہے تاکہ آپ معنی سمجھ کر نام رکھ سکیں۔ ایسے ناموں سے بچیں جن کے معنی برے ہوں۔"),
    ("ماں اور باپ کے نام ملا کر بچے کا نام رکھنا کیسا ہے؟",
     "ماں باپ کے ناموں کے حروف یا حصے ملا کر نام بنانا لوگوں میں عام ہے، مگر بنے ہوئے نام کا معنی ضرور جانچیں — اگر معنی اچھا اور بامقصد ہو تو کوئی حرج نہیں، ورنہ قرآن و سنت سے ثابت اچھا نام رکھنا بہتر ہے۔"),
    ("اسمائے حسنیٰ سے نام رکھنا کیسا ہے؟",
     "اللہ تعالیٰ کے اسمائے حسنیٰ سے نام رکھتے وقت «عبد» لگا کر رکھا جاتا ہے، جیسے عبدالرحمٰن، عبداللہ۔ بغیر «عبد» کے صرف «رحمٰن» یا «خالق» جیسے خاص نام رکھنا مناسب نہیں۔ اسمائے حسنیٰ کی مکمل فہرست ہمارے اسمائے حسنیٰ صفحے پر موجود ہے۔"),
]
p = os.path.join(DOCS, 'names', 'index.html'); s = open(p, encoding='utf-8').read()
if NAMES_UR[0][0] not in s:
    vis = '<h2>اکثر پوچھے جانے والے سوالات</h2>\n' + '\n'.join(
        f'<div class="faq"><b>{q}</b><p>{a}</p></div>' for q, a in NAMES_UR) + '\n'
    anchor = '<div class="links"><a href="asma-ul-husna.html">اسمائے حسنیٰ</a>'
    assert s.count(anchor) == 1, s.count(anchor)
    s = s.replace(anchor, vis + anchor, 1)
    assert 'application/ld+json' not in s
    s = s.replace('</head>', faq_ld(NAMES_UR) + '\n</head>', 1)
    write(p, s)
else:
    print('SKIP names faq')

# --- SITEMAP_STATIC ---
upd = os.path.join(ROOT, 'scripts', 'update.py')
s = open(upd, encoding='utf-8').read()
if '"namaz-e-istisqa.html"' not in s:
    anchor = '    "english/tayammum.html",'
    assert s.count(anchor) == 1
    s = s.replace(anchor, anchor + '\n    "namaz-e-istisqa.html",\n    "english/namaz-e-istisqa.html",', 1)
    write(upd, s)
else:
    print('SKIP sitemap')

# --- fix pre-existing events links-div imbalance (stray </div>) ---
replace_all(os.path.join(DOCS, 'events.html'), [
    ('</a></div><a href="rajab.html">', '</a><a href="rajab.html">'),
])
replace_all(os.path.join(DOCS, 'english', 'events.html'), [
    ('</a></div><a href="/english/rajab.html">', '</a><a href="/english/rajab.html">'),
])

# --- validation ---
CHECK = ['namaz-e-istisqa.html', 'english/namaz-e-istisqa.html', 'shab-e-barat.html',
         'english/shab-e-barat.html', 'ramadan.html', 'english/ramadan.html',
         'names/index.html', 'events.html', 'english/events.html',
         'namaz-ka-tarika.html', 'english/namaz-ka-tarika.html']
errs = []
for rel in CHECK:
    c = open(os.path.join(DOCS, rel), encoding='utf-8').read()
    if '{{' in c:
        errs.append(rel + ': template leftover')
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', c, re.S)
    if m:
        try:
            ld = json.loads(m.group(1))
        except Exception as e:
            errs.append(rel + ': JSON-LD parse fail ' + str(e)); continue
        body = re.sub(r'<[^>]+>', '', c[:m.start()] + c[m.end():])
        for ent in ld.get('mainEntity', []):
            q = ent.get('name', ''); a = ent.get('acceptedAnswer', {}).get('text', '')
            if q not in body or a not in body:
                errs.append(rel + ': schema FAQ not visible: ' + q[:40])
    for tag in ('div', 'table', 'p'):
        if c.count(f'<{tag}') != c.count(f'</{tag}>'):
            errs.append(f"{rel}: <{tag}> imbalance {c.count('<'+tag)} vs {c.count('</'+tag+'>')}")
for rel in ['namaz-e-istisqa.html', 'english/namaz-e-istisqa.html']:
    c = open(os.path.join(DOCS, rel), encoding='utf-8').read()
    if 'https://pakistanislam.tech/' + rel not in c:
        errs.append(rel + ': canonical missing')
    if 'lang-toggle' not in c or 'hreflang="en"' not in c or 'hreflang="ur"' not in c:
        errs.append(rel + ': toggle/hreflang missing')
    if 'english/' not in rel and 'Noto Nastaliq Urdu' not in c:
        errs.append(rel + ': Nastaliq missing')
    if 'Noto Naskh Arabic' not in c:
        errs.append(rel + ': Naskh missing')
# no stale single-date shab wording on aligned surfaces
for rel in ['shab-e-barat.html', 'english/shab-e-barat.html', 'events.html', 'english/events.html']:
    c = open(os.path.join(DOCS, rel), encoding='utf-8').read()
    if '23–24 January' in c or '23 تا 24 جنوری 2027 کی درمیانی' in c:
        errs.append(rel + ': stale shab date remains')
for rel in ['templates/index.html', 'templates/english_index.html']:
    c = open(os.path.join(ROOT, rel), encoding='utf-8').read()
    if '23–24' in c:
        errs.append(rel + ': stale shab date remains')
print('VALIDATION ERRORS:', errs if errs else 'NONE — DEC28 OK')
