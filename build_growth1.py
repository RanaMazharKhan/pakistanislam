# -*- coding: utf-8 -*-
"""GROWTH BATCH 1 (31 Dec 2026 user instruction: grow site, traffic, new
articles). 6 new page pairs UR+EN, competitor-gap topics (UrduPoint /
HamariWeb / Darsaal structure only, all text original):
1. jamat-ul-vida        — Ramadan last Friday, expected Fri 5 Mar 2027
2. roza-rakhne-ka-tarika— Ramadan prep: niyat, mufsidaat, qaza/kaffara/fidya
3. zakat-ke-masail      — nisab, kis par farz, Ramadan zakat season
4. iman-e-mufassal-mujmal — queued 31 Dec note, chhe-kalme pair
5. sajdah-e-tilawat     — evergreen namaz cluster gap
6. 40-rabbana-duain     — UrduPoint + Darsaal dedicated pages, site had none
Dates expected + Ruet-e-Hilal caveat. Skeleton: azan-ka-jawab (UR card /
EN tilt). No deploy here — main agent deploys via browser."""
import json, os, re
ROOT = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(ROOT, 'docs')
BASE = 'https://pakistanislam.tech/'

def faq_ld(faqs):
    ents = [{"@type": "Question", "name": q,
             "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]
    return ('<script type="application/ld+json">' +
            json.dumps({"@context": "https://schema.org", "@type": "FAQPage",
                        "mainEntity": ents}, ensure_ascii=False) + '</script>')

def sub_once(s, pat, rep, label):
    s2, n = re.subn(pat, rep, s, count=1)
    assert n == 1, f"REPLACE FAILED ({label}): {pat}"
    return s2

def head_common(tpl, title, desc, canon, en_url, ur_url):
    t = tpl
    t = sub_once(t, r'<title>.*?</title>', '<title>' + title + '</title>', 'title')
    t = sub_once(t, r'<meta name="description" content=".*?">',
                 '<meta name="description" content="' + desc + '">', 'desc')
    t = sub_once(t, r'<link rel="canonical" href="[^"]+">',
                 '<link rel="canonical" href="' + canon + '">', 'canonical')
    t = sub_once(t, r'<link rel="alternate" hreflang="en" href="[^"]+">',
                 '<link rel="alternate" hreflang="en" href="' + en_url + '">', 'hreflang-en')
    t = sub_once(t, r'<link rel="alternate" hreflang="ur" href="[^"]+">',
                 '<link rel="alternate" hreflang="ur" href="' + ur_url + '">', 'hreflang-ur')
    t = sub_once(t, r'<meta property="og:title" content=".*?">',
                 '<meta property="og:title" content="' + title + '">', 'og:title')
    t = sub_once(t, r'<meta property="og:description" content=".*?">',
                 '<meta property="og:description" content="' + desc + '">', 'og:desc')
    t = sub_once(t, r'<meta property="og:url" content="[^"]+">',
                 '<meta property="og:url" content="' + canon + '">', 'og:url')
    if '<meta name="twitter:title"' in t:
        t = sub_once(t, r'<meta name="twitter:title" content=".*?">',
                     '<meta name="twitter:title" content="' + title + '">', 'tw:title')
        t = sub_once(t, r'<meta name="twitter:description" content=".*?">',
                     '<meta name="twitter:description" content="' + desc + '">', 'tw:desc')
    target = ur_url if '/english/' in canon else en_url
    t2, n = re.subn(r'(<a class="[^"]*lang-toggle[^"]*" href=")[^"]+(")',
                    lambda m: m.group(1) + target + '"', t, count=1)
    assert n == 1, 'lang-toggle href not found'
    return t2

def set_faq_ld(t, faqs):
    return sub_once(t, r'<script type="application/ld\+json">.*?</script>',
                    faq_ld(faqs), 'faq-ld-replace')

def replace_card(t, card_html):
    m = re.search(r'(<div class="card">\n)(.*)(\n</div>\n</div>\n<script>)', t, re.S)
    assert m, 'card markers not found'
    return t[:m.start(2)] + card_html + t[m.end(2):]

def replace_tilt(t, tilt_html):
    m = re.search(r'(<div class="tilt">)(.*)(\n</div>\n<footer>)', t, re.S)
    assert m, 'tilt markers not found'
    return t[:m.start(2)] + tilt_html + t[m.end(2):]

def faq_visible(faqs):
    return '\n'.join(f'<p><b>{q}</b><br>{a}</p>' for q, a in faqs)

def faq_visible_en(faqs):
    return '\n'.join('<div class="faq"><b>' + q + '</b><p>' + a + '</p></div>' for q, a in faqs)

def write(path, content):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print('wrote', os.path.relpath(path, ROOT))

def patch_file(path, anchor, insertion, must=True):
    with open(path, encoding='utf-8') as f:
        s = f.read()
    if insertion.strip()[:60] in s:
        print('SKIP (already present):', os.path.relpath(path, ROOT))
        return False
    n = s.count(anchor)
    if n != 1:
        msg = f"ANCHOR count={n} (want 1) in {os.path.relpath(path, ROOT)}"
        if must:
            raise AssertionError(msg)
        print('WARN:', msg)
        return False
    write(path, s.replace(anchor, anchor + insertion, 1))
    return True

def make_pair(slug, ur_title, ur_desc, ur_card, ur_faqs,
              en_title, en_desc, en_tilt, en_faqs):
    ur_url, en_url = BASE + slug + '.html', BASE + 'english/' + slug + '.html'
    tpl = open(os.path.join(DOCS, 'azan-ka-jawab.html'), encoding='utf-8').read()
    t = head_common(tpl, ur_title, ur_desc, ur_url, en_url, ur_url)
    t = set_faq_ld(t, ur_faqs)
    write(os.path.join(DOCS, slug + '.html'), replace_card(t, ur_card))
    tpl = open(os.path.join(DOCS, 'english', 'azan-ka-jawab.html'), encoding='utf-8').read()
    t = head_common(tpl, en_title, en_desc, en_url, en_url, ur_url)
    t = set_faq_ld(t, en_faqs)
    write(os.path.join(DOCS, 'english', slug + '.html'), replace_tilt(t, en_tilt))

NOTE_UR = '<p style="margin-top:14px;color:#5b6b63">نوٹ: یہ مضمون اسی ویب سائٹ کی اپنی تحریر ہے؛ اپنی خاص صورت کے لیے معتبر عالم سے رجوع کریں۔</p>'
NOTE_EN = '<p style="margin-top:14px;color:#5b6b63">Note: This article is this website\'s own writing; for your specific situation, consult a reliable scholar.</p>'

# ============================================================ 1. JAMAT-UL-VIDA
FAQ_UR = [
    ("جمعۃ الوداع 2027 میں کب ہے؟",
     "جمعۃ الوداع رمضان المبارک کا آخری جمعہ ہوتا ہے۔ پاکستان میں رمضان 1448 کا پہلا روزہ 8 یا 9 فروری 2027 کو متوقع ہے، اس حساب سے جمعۃ الوداع جمعہ 5 مارچ 2027 کو ہوگا۔ حتمی تاریخ رویتِ ہلال کمیٹی کے اعلان سے طے ہوگی۔"),
    ("کیا جمعۃ الوداع کی کوئی خاص نماز ہے؟",
     "نہیں، جمعۃ الوداع کے لیے قرآن و سنت میں کوئی الگ خاص نماز مقرر نہیں؛ اس دن عام جمعے کی طرح خطبہ اور دو رکعت فرض پڑھے جاتے ہیں۔ البتہ رمضان کے آخری جمعے کی برکت کی وجہ سے اس دن توبہ، استغفار، تلاوت اور دعا کا خاص اہتمام مستحب ہے۔"),
    ("جمعۃ الوداع کو قضا عمری پڑھنا کیسا ہے؟",
     "جمعۃ الوداع کے دن چار رکعت قضا عمری پڑھ کر ساری عمر کی قضا نمازوں کی معافی کی جو روایت مشہور ہے، وہ محدثین کے نزدیک ثابت نہیں۔ قضا نمازیں اپنی اصل تعداد کے مطابق الگ الگ پڑھنا ہی لازم ہے؛ اس دن نوافل اور توبہ کا اہتمام ضرور کریں مگر قضا کا بدل نہ سمجھیں۔"),
    ("جمعۃ الوداع کا خطبہ سننا کیوں ضروری ہے؟",
     "جمعے کا خطبہ سننا واجب ہے اور خطبے کے دوران خاموش رہنا لازم ہے؛ اس دن مساجد میں رش زیادہ ہوتا ہے اس لیے وقت سے پہلے پہنچیں، غسل اور خوشبو کا اہتمام کریں اور خطبہ توجہ سے سنیں۔"),
]
FAQ_EN = [
    ("When is Jamat-ul-Vida in 2027 in Pakistan?",
     "Jamat-ul-Vida (Jumu'atul Wida) is the last Friday of Ramadan. The first fast of Ramadan 1448 in Pakistan is expected on 8 or 9 February 2027, which makes Jamat-ul-Vida fall on Friday, 5 March 2027. The final date is confirmed by the Ruet-e-Hilal Committee's announcement."),
    ("Is there a special prayer for Jamat-ul-Vida?",
     "No — the Quran and Sunnah do not prescribe a separate special prayer for the last Friday of Ramadan; the usual Jumu'ah khutbah and two rak'ahs are prayed. Because it is the blessed last Friday of Ramadan, extra tawbah, istighfar, recitation and dua on this day are recommended."),
    ("What is Qaza-e-Umri prayed on Jamat-ul-Vida?",
     "The popular belief that four rak'ahs of 'Qaza-e-Umri' on Jamat-ul-Vida make up for a lifetime of missed prayers is not established according to the hadith scholars. Missed prayers must be made up individually in their actual number; do offer nawafil and repentance on this day, but not as a substitute for qaza."),
    ("Why is listening to the Jamat-ul-Vida khutbah important?",
     "Listening to the Friday khutbah is obligatory and remaining silent during it is required. Mosques are crowded on this day, so arrive early, perform ghusl, wear fragrance, and listen to the khutbah attentively."),
]
make_pair('jamat-ul-vida',
    "جمعۃ الوداع 2027 پاکستان — تاریخ، فضیلت اور اہتمام | پاکستان اسلام پورٹل",
    "جمعۃ الوداع 2027 پاکستان میں کب ہے؟ رمضان کے آخری جمعے کی متوقع تاریخ 5 مارچ 2027، اس کی فضیلت، قضا عمری کی حقیقت اور اس دن کا مسنون اہتمام۔",
    """<h1>🕌 جمعۃ الوداع 2027 — رمضان کا آخری جمعہ</h1>
<p><b>جمعۃ الوداع</b> رمضان المبارک کے آخری جمعے کو کہا جاتا ہے — وہ جمعہ جس کے بعد رمضان رخصت ہونے والا ہوتا ہے۔ پاکستان میں رمضان 1448 کا پہلا روزہ <b>8 یا 9 فروری 2027</b> کو متوقع ہے، اس حساب سے جمعۃ الوداع <b>جمعہ 5 مارچ 2027</b> کو ہوگا (25 یا 26 رمضان)۔ حتمی تاریخ رویتِ ہلال کمیٹی کے اعلان سے طے ہوگی، اس لیے اسے متوقع سمجھیں۔</p>
<h2>جمعۃ الوداع کی فضیلت</h2>
<p>جمعے کا دن ویسے ہی ہفتے کے دنوں کا سردار ہے، اور جب یہ جمعہ رمضان کے آخری عشرے میں آئے تو اس کی برکت دوہری ہو جاتی ہے: ایک طرف جمعے کی فضیلت، دوسری طرف رمضان کی آخری گھڑیاں اور شبِ قدر کی تلاش کا زمانہ۔ اسی لیے اس دن مساجد میں غیر معمولی رش ہوتا ہے اور لوگ رمضان کو الوداع کہتے ہوئے توبہ و استغفار کا خاص اہتمام کرتے ہیں۔ یاد رہے کہ قرآن و سنت میں اس جمعے کے لیے کوئی الگ عبادت مقرر نہیں — فضیلت اسی اجتماع کی ہے: رمضان + جمعہ + آخری عشرہ۔</p>
<h2>اس دن کا مسنون اہتمام</h2>
<table><tr><th>عمل</th><th>تفصیل</th></tr>
<tr><td>غسل و خوشبو</td><td>جمعے کے لیے غسل کرنا اور خوشبو لگانا سنت ہے</td></tr>
<tr><td>جلدی مسجد جانا</td><td>خطبے سے پہلے پہنچیں؛ اس دن رش زیادہ ہوتا ہے</td></tr>
<tr><td>سورۃ الکہف</td><td>جمعے کے دن سورۃ الکہف کی تلاوت کی فضیلت آئی ہے</td></tr>
<tr><td>درود شریف</td><td>جمعے کے دن نبی کریم ﷺ پر کثرت سے درود پڑھیں</td></tr>
<tr><td>دعا کی گھڑی</td><td>جمعے میں دعا کی قبولیت کی ایک خاص گھڑی ہے، خصوصاً عصر کے بعد تلاش کریں</td></tr>
<tr><td>توبہ و استغفار</td><td>رمضان کے رخصت ہونے سے پہلے گناہوں کی معافی مانگیں</td></tr>
<tr><td>صدقہ و خیرات</td><td>آخری عشرے میں صدقہ اور فطرانے کی ادائیگی کا اہتمام کریں</td></tr></table>
<h2>قضا عمری کی حقیقت</h2>
<p>برصغیر میں یہ بات مشہور ہے کہ جمعۃ الوداع کے دن چار رکعت «قضا عمری» پڑھ لینے سے ساری عمر کی قضا نمازیں معاف ہو جاتی ہیں۔ محدثین کے نزدیک اس بارے میں کوئی صحیح روایت ثابت نہیں، اس لیے اسے قضا کا بدل سمجھنا درست نہیں۔ جس کی نمازیں قضا ہوں، وہ ان کا حساب لگا کر الگ الگ قضا پڑھے — جمعۃ الوداع اس عزم اور توبہ کا بہترین دن ضرور ہے۔ اسی طرح اس دن کے لیے مخصوص رکعتوں یا مخصوص دعاؤں کی جو فہرستیں گردش کرتی ہیں، ان کی بھی کوئی معتبر بنیاد نہیں؛ عام نوافل، تلاوت اور دعا ہی کافی ہے۔</p>
<h2>اکثر پوچھے جانے والے سوالات</h2>
""" + faq_visible(FAQ_UR) + """
<h2>مزید دیکھیں</h2>
<div class="links"><a href="ramadan.html">رمضان 2027 — سحری و افطار ٹائم ٹیبل</a><a href="namaz-e-juma.html">جمعہ کی نماز کا طریقہ</a><a href="laylatul-qadr.html">شبِ قدر</a><a href="chand-raat.html">چاند رات</a><a href="eid-prayer-time.html">عید کی نماز کا وقت</a><a href="events.html">اسلامی تقریبات 2027</a></div>
""" + NOTE_UR, FAQ_UR,
    "Jamat-ul-Vida 2027 in Pakistan — Date and Significance | Pakistan Islam Portal",
    "When is Jamat-ul-Vida (Jumu'atul Wida) 2027 in Pakistan? The expected date of Ramadan's last Friday, 5 March 2027, its significance, the reality of Qaza-e-Umri, and what to do on this day.",
    """<h1>🕌 Jamat-ul-Vida 2027 — The Last Friday of Ramadan</h1>
<p><b>Jamat-ul-Vida</b> (Jumu'atul Wida) is the last Friday of Ramadan — the Friday after which the blessed month departs. The first fast of Ramadan 1448 in Pakistan is expected on <b>8 or 9 February 2027</b>, which places Jamat-ul-Vida on <b>Friday, 5 March 2027</b> (25 or 26 Ramadan). The final date follows the Ruet-e-Hilal Committee's announcement, so treat this as expected.</p>
<h2>Significance of Jamat-ul-Vida</h2>
<p>Friday is already the best day of the week, and when it falls in the last ten days of Ramadan its blessing is doubled: the virtue of Jumu'ah together with the final hours of Ramadan and the search for Laylatul Qadr. That is why mosques are exceptionally crowded on this day and people bid farewell to Ramadan with repentance and istighfar. Note that the Quran and Sunnah prescribe no separate act of worship for this Friday — its virtue is this combination: Ramadan + Friday + the last ten days.</p>
<h2>What to do on this day</h2>
<table><tr><th>Act</th><th>Detail</th></tr>
<tr><td>Ghusl and fragrance</td><td>Bathing and wearing fragrance for Jumu'ah is Sunnah</td></tr>
<tr><td>Go to the masjid early</td><td>Arrive before the khutbah; crowds are larger this day</td></tr>
<tr><td>Surah Al-Kahf</td><td>Reciting Surah Al-Kahf on Friday carries special virtue</td></tr>
<tr><td>Durood</td><td>Send abundant blessings upon the Prophet ﷺ on Friday</td></tr>
<tr><td>The hour of dua</td><td>Friday has a special hour when dua is accepted; seek it especially after Asr</td></tr>
<tr><td>Tawbah and istighfar</td><td>Seek forgiveness before Ramadan departs</td></tr>
<tr><td>Charity</td><td>Give sadaqah and arrange your Fitrana in the last ten days</td></tr></table>
<h2>The reality of Qaza-e-Umri</h2>
<p>A belief common in the subcontinent holds that praying four rak'ahs of "Qaza-e-Umri" on Jamat-ul-Vida makes up for a lifetime of missed prayers. According to the hadith scholars, no authentic narration establishes this, so it should not be treated as a substitute for qaza. Whoever has missed prayers should calculate them and make them up individually — Jamat-ul-Vida is, however, an excellent day for that resolve and for repentance. Likewise, lists of special rak'ahs or special duas circulated for this day have no reliable basis; ordinary nawafil, recitation and dua are enough.</p>
<h2>Frequently asked questions</h2>
""" + faq_visible_en(FAQ_EN) + """
<h2>See also</h2>
<div class="links"><a href="/english/ramadan.html">Ramadan 2027 — Sehri &amp; Iftar Timetable</a><a href="/english/namaz-e-juma.html">How to Pray Jumu'ah</a><a href="/english/laylatul-qadr.html">Laylatul Qadr</a><a href="/english/chand-raat.html">Chand Raat</a><a href="/english/eid-prayer-time.html">Eid Prayer Time</a><a href="/english/events.html">Islamic Events 2027</a></div>
""" + NOTE_EN, FAQ_EN)

# ============================================================ 2. ROZA
FAQ_UR = [
    ("روزے کی نیت کیسے کی جاتی ہے؟",
     "روزے کی نیت دل کے ارادے کا نام ہے؛ سحری کے لیے اٹھنا اور روزہ رکھنے کا قصد ہی نیت ہے، زبان سے الفاظ کہنا ضروری نہیں۔ رمضان کے روزے کی نیت رات سے صبح صادق سے پہلے تک کر لینی چاہیے؛ حنفی فقہ کے مطابق رمضان کا روزہ دن کے نصفِ شرعی سے پہلے نیت کرنے سے بھی ہو جاتا ہے۔"),
    ("روزہ کن چیزوں سے ٹوٹ جاتا ہے؟",
     "جان بوجھ کر کھانے پینے، جماع، قے کرنے (منہ بھر کر)، اور حیض و نفاس سے روزہ ٹوٹ جاتا ہے۔ بھول کر کھا پی لینے سے روزہ نہیں ٹوٹتا۔ انجکشن، سرمہ، خوشبو اور مسواک سے روزہ نہیں ٹوٹتا؛ البتہ ناک یا کان میں دوا ڈالنے سے احتیاط کریں۔"),
    ("روزہ چھوٹ جائے تو قضا اور کفارہ کیا ہے؟",
     "بیماری، سفر یا کسی عذر سے روزہ چھوٹے تو بعد میں اس کی قضا رکھنی ہوگی۔ بغیر عذر جان بوجھ کر رمضان کا روزہ توڑنے پر قضا کے ساتھ کفارہ بھی ہے: ساٹھ مسلسل روزے، نہ ہو سکیں تو ساٹھ مسکینوں کو کھانا کھلانا۔ جو شخص بڑھاپے یا دائمی بیماری کی وجہ سے روزہ نہ رکھ سکے، وہ ہر روزے کے بدلے فدیہ دے۔"),
    ("سحری کا آخری وقت اور افطار کا وقت کیا ہے؟",
     "سحری صبح صادق (فجر کا وقت شروع ہونے) تک کھائی جا سکتی ہے اور افطار سورج غروب ہوتے ہی (مغرب کی اذان پر) کیا جاتا ہے۔ اپنے شہر کے درست اوقات اسی ویب سائٹ کے رمضان ٹائم ٹیبل میں دیکھیں؛ سحری میں تاخیر اور افطار میں جلدی سنت ہے۔"),
]
FAQ_EN = [
    ("How is the intention (niyyah) for a fast made?",
     "The intention for fasting is the resolve of the heart; waking for Sehri with the purpose of fasting is itself the niyyah, and spoken words are not required. The intention for a Ramadan fast should be made during the night before dawn; in Hanafi fiqh a Ramadan fast is also valid if the intention is made before the shar'i midday."),
    ("What breaks the fast?",
     "Eating or drinking deliberately, marital relations, vomiting a mouthful deliberately, and menstruation or post-natal bleeding break the fast. Eating or drinking forgetfully does not break it. Injections, kohl (surma), fragrance and miswak do not break the fast; be cautious with drops in the nose or ears."),
    ("What are qaza, kaffara and fidya for a missed fast?",
     "A fast missed due to illness, travel or another excuse is made up later (qaza). Deliberately breaking a Ramadan fast without excuse requires qaza plus kaffara: sixty consecutive fasts, or feeding sixty poor people if unable. A person who cannot fast due to old age or chronic illness gives fidya for each fast."),
    ("What are the last time for Sehri and the time for Iftar?",
     "Sehri may be eaten until dawn (the start of Fajr time), and Iftar is at sunset, with the Maghrib azan. See your city's exact times in this website's Ramadan timetable; delaying Sehri and hastening Iftar is Sunnah."),
]
make_pair('roza-rakhne-ka-tarika',
    "روزہ رکھنے کا طریقہ — نیت، روزہ توڑنے والی چیزیں، قضا و کفارہ | پاکستان اسلام پورٹل",
    "روزہ رکھنے کا مکمل طریقہ: روزے کی نیت، سحری و افطار کے اوقات، روزہ کن چیزوں سے ٹوٹتا ہے، قضا، کفارہ اور فدیہ کے احکام آسان اردو میں۔",
    """<h1>🌙 روزہ رکھنے کا طریقہ اور روزے کے مسائل</h1>
<p>رمضان المبارک کے روزے اسلام کا چوتھا رکن ہیں۔ قرآن میں ارشاد ہے کہ روزے تم پر فرض کیے گئے جیسے تم سے پہلوں پر فرض کیے گئے تھے، تاکہ تم پرہیزگار بن جاؤ (البقرہ: 183)۔ اس صفحے پر روزے کی نیت، سحری و افطار، روزہ توڑنے والی چیزیں اور قضا، کفارہ و فدیہ کے بنیادی احکام آسان ترتیب سے دیے گئے ہیں۔ پاکستان میں رمضان 1448 کا پہلا روزہ <b>8 یا 9 فروری 2027</b> کو متوقع ہے؛ حتمی اعلان رویتِ ہلال کمیٹی کرے گی۔</p>
<h2>روزے کی نیت</h2>
<p>نیت دل کے ارادے کا نام ہے۔ سحری کے لیے اٹھنا اور روزہ رکھنے کا قصد کرنا ہی نیت ہے؛ زبان سے مخصوص الفاظ کہنا ضروری نہیں، البتہ کہہ لینا بھی جائز ہے۔ رمضان کے روزے کی نیت رات کو سونے سے پہلے یا سحری کے وقت کر لینی چاہیے۔</p>
<p class="arabic" dir="rtl" lang="ar">وَبِصَوْمِ غَدٍ نَّوَيْتُ مِنْ شَهْرِ رَمَضَانَ</p>
<p>اس کا مطلب ہے: میں نے رمضان کے کل کے روزے کی نیت کی۔ یاد رہے کہ اصل نیت دل کی ہے، یہ الفاظ اس کی ترجمانی ہیں۔</p>
<h2>سحری اور افطار</h2>
<p>سحری کھانا سنت اور باعثِ برکت ہے؛ نبی کریم ﷺ نے فرمایا سحری کھایا کرو، اس میں برکت ہے (صحیح بخاری: 1923)۔ سحری صبح صادق یعنی فجر کا وقت شروع ہونے تک کھائی جا سکتی ہے، اور اس میں تاخیر کرنا سنت ہے۔ افطار سورج غروب ہوتے ہی مغرب کی اذان پر کیا جاتا ہے؛ افطار میں جلدی کرنا سنت ہے۔ کھجور یا پانی سے افطار کرنا مسنون ہے۔ اپنے شہر کے درست اوقات <a href="ramadan.html">رمضان ٹائم ٹیبل</a> میں دیکھیں۔</p>
<h2>روزہ کن چیزوں سے ٹوٹتا ہے؟</h2>
<table><tr><th>صورت</th><th>حکم</th></tr>
<tr><td>جان بوجھ کر کھانا پینا</td><td>روزہ ٹوٹ گیا — قضا اور کفارہ</td></tr>
<tr><td>بھول کر کھا پی لینا</td><td>روزہ نہیں ٹوٹتا، روزہ جاری رکھیں</td></tr>
<tr><td>منہ بھر کر جان بوجھ کر قے</td><td>روزہ ٹوٹ گیا — صرف قضا</td></tr>
<tr><td>خود بخود قے آ جائے</td><td>روزہ نہیں ٹوٹتا</td></tr>
<tr><td>حیض و نفاس</td><td>روزہ ٹوٹ گیا — بعد میں قضا</td></tr>
<tr><td>انجکشن، سرمہ، خوشبو، مسواک</td><td>روزہ نہیں ٹوٹتا</td></tr>
<tr><td>غسل کرنا، کلی کرنا</td><td>روزہ نہیں ٹوٹتا (پانی حلق سے نیچے نہ جائے)</td></tr>
<tr><td>ناک یا کان میں دوا کے قطرے</td><td>احتیاط کریں؛ حلق تک پہنچے تو روزہ ٹوٹ سکتا ہے</td></tr></table>
<h2>قضا، کفارہ اور فدیہ</h2>
<p><b>قضا:</b> بیماری، سفر، حیض یا کسی شرعی عذر سے روزہ چھوٹ جائے تو رمضان کے بعد اس کی قضا رکھنی ہوگی۔ <b>کفارہ:</b> بغیر عذر جان بوجھ کر رمضان کا روزہ توڑنے پر قضا کے ساتھ کفارہ لازم ہے — ساٹھ مسلسل روزے، اور اگر اس کی طاقت نہ ہو تو ساٹھ مسکینوں کو کھانا کھلانا۔ <b>فدیہ:</b> جو شخص بڑھاپے یا ایسی دائمی بیماری کی وجہ سے روزہ نہ رکھ سکے جس سے صحت یابی کی امید نہ ہو، وہ ہر روزے کے بدلے ایک مسکین کو کھانا کھلائے یا اس کی قیمت فدیہ کے طور پر دے؛ فدیے کی مقدار صدقہ فطر کے برابر رکھی جاتی ہے۔ حاملہ اور دودھ پلانے والی عورت اگر روزہ نہ رکھ سکے تو بعد میں قضا کرے۔</p>
<h2>اکثر پوچھے جانے والے سوالات</h2>
""" + faq_visible(FAQ_UR) + """
<h2>مزید دیکھیں</h2>
<div class="links"><a href="ramadan.html">رمضان 2027 — سحری و افطار ٹائم ٹیبل</a><a href="duas/sehri-iftar.html">سحری و افطار کی دعائیں</a><a href="taraweeh.html">تراویح کی نماز</a><a href="itikaf.html">اعتکاف کا طریقہ</a><a href="zakat-ul-fitr.html">زکوٰۃ الفطر (فطرانہ)</a><a href="jamat-ul-vida.html">جمعۃ الوداع</a></div>
""" + NOTE_UR, FAQ_UR,
    "How to Fast in Ramadan — Niyyah, What Breaks the Fast, Qaza and Kaffara | Pakistan Islam Portal",
    "How to keep the Ramadan fast: the intention (niyyah), Sehri and Iftar times, what breaks the fast, and the rulings of qaza, kaffara and fidya explained simply.",
    """<h1>🌙 How to Fast in Ramadan and the Rulings of Fasting</h1>
<p>The fasts of Ramadan are the fourth pillar of Islam. The Quran says fasting was prescribed for you as it was prescribed for those before you, so that you may attain taqwa (Al-Baqarah: 183). This page explains the intention, Sehri and Iftar, what breaks the fast, and the rulings of qaza, kaffara and fidya. The first fast of Ramadan 1448 in Pakistan is expected on <b>8 or 9 February 2027</b>; the final announcement is made by the Ruet-e-Hilal Committee.</p>
<h2>The intention (niyyah) for fasting</h2>
<p>Niyyah is the resolve of the heart. Waking for Sehri with the purpose of fasting is itself the intention; specific spoken words are not required, though saying them is permissible. Make the intention at night before sleeping or at Sehri time.</p>
<p class="ar" dir="rtl" lang="ar">وَبِصَوْمِ غَدٍ نَّوَيْتُ مِنْ شَهْرِ رَمَضَانَ</p>
<p>This means: I intend to fast tomorrow in the month of Ramadan. Remember, the real intention is in the heart; these words only express it.</p>
<h2>Sehri and Iftar</h2>
<p>Eating Sehri is Sunnah and a source of blessing; the Prophet ﷺ said: take Sehri, for in it there is blessing (Sahih al-Bukhari: 1923). Sehri may be eaten until dawn, the start of Fajr time, and delaying it is Sunnah. Iftar is at sunset with the Maghrib azan, and hastening it is Sunnah; breaking the fast with dates or water is the Prophetic practice. See your city's exact times in the <a href="/english/ramadan.html">Ramadan timetable</a>.</p>
<h2>What breaks the fast?</h2>
<table><tr><th>Situation</th><th>Ruling</th></tr>
<tr><td>Eating or drinking deliberately</td><td>Fast broken — qaza and kaffara</td></tr>
<tr><td>Eating or drinking forgetfully</td><td>Fast not broken; continue fasting</td></tr>
<tr><td>Deliberately vomiting a mouthful</td><td>Fast broken — qaza only</td></tr>
<tr><td>Vomiting involuntarily</td><td>Fast not broken</td></tr>
<tr><td>Menstruation or post-natal bleeding</td><td>Fast broken — qaza later</td></tr>
<tr><td>Injections, kohl, fragrance, miswak</td><td>Fast not broken</td></tr>
<tr><td>Bathing, rinsing the mouth</td><td>Fast not broken (water must not reach the throat)</td></tr>
<tr><td>Nose or ear drops</td><td>Be cautious; if it reaches the throat the fast may break</td></tr></table>
<h2>Qaza, kaffara and fidya</h2>
<p><b>Qaza:</b> a fast missed due to illness, travel, menstruation or another valid excuse is made up after Ramadan. <b>Kaffara:</b> deliberately breaking a Ramadan fast without excuse requires qaza plus kaffara — sixty consecutive fasts, or feeding sixty poor people if unable. <b>Fidya:</b> a person who cannot fast due to old age or a chronic illness with no hope of recovery feeds a poor person, or gives its value, for each fast; the amount is set equal to Sadaqat-ul-Fitr. A pregnant or breastfeeding woman who cannot fast makes up the fasts later.</p>
<h2>Frequently asked questions</h2>
""" + faq_visible_en(FAQ_EN) + """
<h2>See also</h2>
<div class="links"><a href="/english/ramadan.html">Ramadan 2027 — Sehri &amp; Iftar Timetable</a><a href="/english/duas/sehri-iftar.html">Sehri &amp; Iftar Duas</a><a href="/english/taraweeh.html">Taraweeh Prayer</a><a href="/english/itikaf.html">Itikaf</a><a href="/english/zakat-ul-fitr.html">Zakat-ul-Fitr (Fitrana)</a><a href="/english/jamat-ul-vida.html">Jamat-ul-Vida</a></div>
""" + NOTE_EN, FAQ_EN)

# ============================================================ 3. ZAKAT
FAQ_UR = [
    ("زکوٰۃ کس پر فرض ہے؟",
     "زکوٰۃ اس مسلمان پر فرض ہے جس کے پاس نصاب کے برابر یا اس سے زیادہ مال (سونا، چاندی، نقدی یا تجارت کا مال) پورا ایک قمری سال رہا ہو۔ نصاب ساڑھے سات تولہ سونا یا ساڑھے باون تولہ چاندی کے برابر مال ہے؛ جس کے پاس صرف چاندی کے نصاب کے برابر مال ہو اس پر بھی زکوٰۃ فرض ہے۔"),
    ("زکوٰۃ کی شرح کتنی ہے؟",
     "نقدی، سونے، چاندی اور تجارت کے مال پر زکوٰۃ کی شرح ڈھائی فیصد (2.5%) ہے۔ اپنی زکوٰۃ کا حساب اسی ویب سائٹ کے زکوٰۃ کیلکولیٹر سے لگا سکتے ہیں۔"),
    ("زکوٰۃ کن لوگوں کو دی جا سکتی ہے؟",
     "قرآن نے زکوٰۃ کے آٹھ مصارف بیان کیے ہیں: فقیر، مسکین، زکوٰۃ کے عامل، مؤلفۃ القلوب، غلام آزاد کرانا، قرض دار، اللہ کی راہ میں اور مسافر (التوبہ: 60)۔ اپنے والدین، اولاد اور میاں بیوی ایک دوسرے کو زکوٰۃ نہیں دے سکتے؛ غریب رشتہ داروں کو دینا دوہرا اجر رکھتا ہے۔"),
    ("کیا زکوٰۃ رمضان میں ہی دینا ضروری ہے؟",
     "نہیں، زکوٰۃ اس وقت فرض ہوتی ہے جب نصاب پر پورا قمری سال گزر جائے، مہینہ کوئی بھی ہو۔ لوگ اجر کی امید میں رمضان میں ادا کرتے ہیں، یہ اچھا ہے، مگر سال پورا ہونے کے بعد تاخیر کرنا درست نہیں۔"),
]
FAQ_EN = [
    ("Who must pay zakat?",
     "Zakat is obligatory on a Muslim who has owned wealth equal to or above the nisab (gold, silver, cash or trade goods) for a full lunar year. The nisab is 7.5 tola of gold or 52.5 tola of silver; whoever holds wealth equal to the silver nisab also owes zakat."),
    ("What is the rate of zakat?",
     "The rate of zakat on cash, gold, silver and trade goods is 2.5 percent. You can calculate your zakat with this website's zakat calculator."),
    ("Who can receive zakat?",
     "The Quran lists eight categories: the poor, the needy, zakat administrators, those whose hearts are reconciled, freeing slaves, debtors, in the cause of Allah, and the stranded traveller (At-Tawbah: 60). Parents, children and spouses cannot give zakat to one another; giving to poor relatives carries a double reward."),
    ("Must zakat be paid in Ramadan?",
     "No — zakat becomes due when a full lunar year passes over the nisab, in whichever month that falls. People often pay in Ramadan hoping for greater reward, which is good, but delaying beyond the completion of the year is not correct."),
]
make_pair('zakat-ke-masail',
    "زکوٰۃ کے مسائل — نصاب، شرح اور مصارف | پاکستان اسلام پورٹل",
    "زکوٰۃ کس پر فرض ہے، نصاب کتنا ہے، شرح ڈھائی فیصد، کن اموال پر زکوٰۃ ہے اور کن لوگوں کو دی جا سکتی ہے — زکوٰۃ کے بنیادی مسائل آسان اردو میں، کیلکولیٹر کے لنک کے ساتھ۔",
    """<h1>💰 زکوٰۃ کے مسائل — نصاب، شرح اور مصارف</h1>
<p>زکوٰۃ اسلام کا تیسرا رکن ہے۔ قرآن میں بار بار نماز کے ساتھ زکوٰۃ کا حکم آیا ہے، اور اس کا مقصد مال کی پاکیزگی اور معاشرے کے غریب طبقے کی کفالت ہے۔ پاکستان میں زیادہ تر لوگ رمضان میں زکوٰۃ ادا کرتے ہیں، اس لیے رمضان سے پہلے اس کے بنیادی مسائل جاننا ضروری ہے۔</p>
<h2>نصاب کیا ہے؟</h2>
<p>نصاب مال کی وہ کم از کم مقدار ہے جس پر زکوٰۃ فرض ہوتی ہے: <b>ساڑھے سات تولہ سونا</b> (تقریباً 87.48 گرام) یا <b>ساڑھے باون تولہ چاندی</b> (تقریباً 612.36 گرام)۔ جس کے پاس نقدی، سونا، چاندی اور تجارت کا مال ملا کر چاندی کے نصاب کے برابر یا زیادہ ہو اور اس پر پورا قمری سال گزر جائے، اس پر زکوٰۃ فرض ہے۔ آج کل چاندی کا نصاب کم ہونے کی وجہ سے اکثر اہلِ علم اسی کو بنیاد بناتے ہیں تاکہ غریبوں کا زیادہ فائدہ ہو۔</p>
<h2>کن اموال پر زکوٰۃ ہے؟</h2>
<table><tr><th>مال</th><th>زکوٰۃ</th></tr>
<tr><td>نقدی، بینک بیلنس، سونا، چاندی</td><td>ڈھائی فیصد (2.5%)</td></tr>
<tr><td>تجارت کا مال (دکان کا اسٹاک وغیرہ)</td><td>قیمت پر ڈھائی فیصد</td></tr>
<tr><td>رہائشی گھر، ذاتی گاڑی، استعمال کی چیزیں</td><td>زکوٰۃ نہیں</td></tr>
<tr><td>کرائے پر دی گئی جائیداد</td><td>جائیداد پر نہیں، بچت کرایہ پر ہوگی</td></tr>
<tr><td>قرض (جو وصول ہونے کی امید ہو)</td><td>مال میں شامل کر کے زکوٰۃ دیں</td></tr>
<tr><td>واجب الادا قرض</td><td>کل مال سے منہا کر کے حساب کریں</td></tr></table>
<p>عورت کے زیور پر بھی زکوٰۃ فرض ہے، خواہ وہ استعمال میں ہو؛ یہ حنفی فقہ کا معروف موقف ہے۔ اپنی زکوٰۃ کا حساب <a href="zakat-calculator.html">زکوٰۃ کیلکولیٹر</a> سے لگائیں۔</p>
<h2>زکوٰۃ کے مصارف</h2>
<p>قرآن نے زکوٰۃ کے آٹھ مصارف بیان کیے ہیں (التوبہ: 60): فقیر، مسکین، زکوٰۃ جمع کرنے والے عامل، جن کے دلوں کو اسلام کی طرف مائل کرنا ہو، غلام آزاد کرانا، قرض دار، اللہ کی راہ میں، اور مسافر۔ اپنے والدین، دادا دادی، اولاد اور میاں بیوی ایک دوسرے کو زکوٰۃ نہیں دے سکتے؛ البتہ غریب بہن بھائیوں اور دیگر رشتہ داروں کو دینے سے صدقے کے ساتھ صلہ رحمی کا اجر بھی ملتا ہے۔ مسجد کی تعمیر یا عام فلاحی کاموں میں زکوٰۃ نہیں لگائی جا سکتی کیونکہ وہاں کسی غریب کو مالک بنانا نہیں پایا جاتا۔</p>
<h2>زکوٰۃ کب ادا کریں؟</h2>
<p>زکوٰۃ اس تاریخ کو فرض ہوتی ہے جب نصاب پر پورا قمری سال گزر جائے؛ مہینہ رمضان ہو یا کوئی اور، تاخیر درست نہیں۔ بہت سے لوگ اجر کی امید میں رمضان کو اپنی زکوٰۃ کی تاریخ بنا لیتے ہیں — یہ جائز ہے بشرطیکہ سال پورا ہونے سے پہلے یا اسی وقت ادا ہو جائے۔ پیشگی زکوٰۃ دینا بھی جائز ہے۔</p>
<h2>اکثر پوچھے جانے والے سوالات</h2>
""" + faq_visible(FAQ_UR) + """
<h2>مزید دیکھیں</h2>
<div class="links"><a href="zakat-calculator.html">زکوٰۃ کیلکولیٹر</a><a href="zakat-ul-fitr.html">زکوٰۃ الفطر (فطرانہ) 2027</a><a href="ramadan.html">رمضان 2027</a><a href="roza-rakhne-ka-tarika.html">روزہ رکھنے کا طریقہ</a><a href="events.html">اسلامی تقریبات</a></div>
""" + NOTE_UR, FAQ_UR,
    "Zakat Rules — Nisab, Rate and Who Can Receive It | Pakistan Islam Portal",
    "Who must pay zakat, what the nisab is, the 2.5 percent rate, which wealth is zakatable and who can receive zakat — the basic rulings explained simply, with a calculator link.",
    """<h1>💰 Zakat Rules — Nisab, Rate and Recipients</h1>
<p>Zakat is the third pillar of Islam. The Quran repeatedly commands zakat alongside prayer; its purpose is to purify wealth and support the poor of society. In Pakistan most people pay zakat in Ramadan, so knowing its basic rulings before Ramadan matters.</p>
<h2>What is the nisab?</h2>
<p>The nisab is the minimum amount of wealth on which zakat becomes due: <b>7.5 tola of gold</b> (about 87.48 grams) or <b>52.5 tola of silver</b> (about 612.36 grams). Whoever holds cash, gold, silver and trade goods together equal to or above the silver nisab for a full lunar year owes zakat. Because the silver nisab is lower today, most scholars use it as the basis so the poor benefit more.</p>
<h2>Which wealth is zakatable?</h2>
<table><tr><th>Wealth</th><th>Zakat</th></tr>
<tr><td>Cash, bank balance, gold, silver</td><td>2.5 percent</td></tr>
<tr><td>Trade goods (shop stock etc.)</td><td>2.5 percent of their value</td></tr>
<tr><td>Home you live in, personal car, items of use</td><td>No zakat</td></tr>
<tr><td>Rented-out property</td><td>Not on the property; on saved rent</td></tr>
<tr><td>Loans owed to you (likely recoverable)</td><td>Include in wealth and pay zakat</td></tr>
<tr><td>Debts you owe</td><td>Deduct from total wealth first</td></tr></table>
<p>Zakat is also due on a woman's gold jewellery even if she wears it; this is the well-known Hanafi position. Calculate yours with the <a href="/english/zakat-calculator.html">zakat calculator</a>.</p>
<h2>Who can receive zakat?</h2>
<p>The Quran lists eight categories (At-Tawbah: 60): the poor, the needy, zakat administrators, those whose hearts are to be reconciled, freeing slaves, debtors, in the cause of Allah, and the stranded traveller. Parents, grandparents, children and spouses cannot give zakat to one another; giving to poor siblings and other relatives earns the reward of both charity and keeping family ties. Zakat cannot be spent on mosque construction or general welfare works, because no poor person becomes its owner there.</p>
<h2>When should zakat be paid?</h2>
<p>Zakat becomes due on the date a full lunar year passes over the nisab; whether the month is Ramadan or another, delay is not correct. Many people make Ramadan their zakat date hoping for greater reward — this is permissible provided payment is made by the time the year completes. Paying zakat in advance is also allowed.</p>
<h2>Frequently asked questions</h2>
""" + faq_visible_en(FAQ_EN) + """
<h2>See also</h2>
<div class="links"><a href="/english/zakat-calculator.html">Zakat Calculator</a><a href="/english/zakat-ul-fitr.html">Zakat-ul-Fitr (Fitrana) 2027</a><a href="/english/ramadan.html">Ramadan 2027</a><a href="/english/roza-rakhne-ka-tarika.html">How to Fast in Ramadan</a><a href="/english/events.html">Islamic Events</a></div>
""" + NOTE_EN, FAQ_EN)

# ============================================================ 4. IMAN
FAQ_UR = [
    ("ایمانِ مفصل کیا ہے؟",
     "ایمانِ مفصل ایمان کی تفصیل ہے: اللہ پر، اس کے فرشتوں پر، اس کی کتابوں پر، اس کے رسولوں پر، قیامت کے دن پر، اچھی بری تقدیر اللہ کی طرف سے ہونے پر اور موت کے بعد اٹھائے جانے پر ایمان لانا۔ یہ سات باتیں حدیثِ جبریل میں بیان ہوئی ہیں (صحیح مسلم: 8)۔"),
    ("ایمانِ مجمل کیا ہے؟",
     "ایمانِ مجمل ایمان کا مختصر اقرار ہے: میں اللہ پر ایمان لایا جیسا کہ وہ اپنے ناموں اور صفات کے ساتھ ہے، اور میں نے اس کے تمام احکام قبول کیے۔ یہ دراصل ایمانِ مفصل ہی کا خلاصہ ہے جو بچوں کو یاد کرایا جاتا ہے۔"),
    ("ایمانِ مفصل اور مجمل میں کیا فرق ہے؟",
     "ایمانِ مفصل میں ایمان کی سات باتیں تفصیل سے بیان ہیں، جبکہ ایمانِ مجمل انہی باتوں کا مختصر اقرار ہے۔ دونوں کا مفہوم ایک ہی ہے؛ مجمل خلاصہ ہے اور مفصل اس کی تفصیل۔"),
    ("کیا ایمانِ مفصل و مجمل حدیث میں اسی ترتیب سے آئے ہیں؟",
     "ایمان کی سات باتیں حدیثِ جبریل میں آئی ہیں، مگر «ایمانِ مفصل» اور «ایمانِ مجمل» کے نام اور یہ مخصوص الفاظ بعد کے علماء کی ترتیب ہیں تاکہ بچوں کو ایمان سکھانا آسان ہو۔ مفہوم قرآن و سنت سے ثابت ہے۔"),
]
FAQ_EN = [
    ("What is Iman-e-Mufassal?",
     "Iman-e-Mufassal is faith in detail: belief in Allah, His angels, His books, His messengers, the Day of Judgement, that good and bad destiny are from Allah, and being raised after death. These seven matters are stated in the Hadith of Jibril (Sahih Muslim: 8)."),
    ("What is Iman-e-Mujmal?",
     "Iman-e-Mujmal is the brief declaration of faith: I believe in Allah as He is, with His names and attributes, and I accept all His commands. It is a summary of Iman-e-Mufassal, taught to children to memorise."),
    ("What is the difference between Iman-e-Mufassal and Iman-e-Mujmal?",
     "Iman-e-Mufassal lists the seven articles of faith in detail, while Iman-e-Mujmal is a short declaration of the same faith. Their meaning is one; Mujmal is the summary and Mufassal its detail."),
    ("Do Iman-e-Mufassal and Mujmal appear in hadith in this exact form?",
     "The seven articles of faith appear in the Hadith of Jibril, but the names Iman-e-Mufassal and Iman-e-Mujmal and this exact wording are a later arrangement by scholars to make teaching faith to children easy. The meaning is established from the Quran and Sunnah."),
]
make_pair('iman-e-mufassal-mujmal',
    "ایمانِ مفصل اور ایمانِ مجمل — عربی متن، ترجمہ اور مطلب | پاکستان اسلام پورٹل",
    "ایمانِ مفصل اور ایمانِ مجمل کا مکمل عربی متن، اردو ترجمہ اور آسان مطلب؛ ایمان کی سات باتیں اور دونوں میں فرق۔",
    """<h1>☪️ ایمانِ مفصل اور ایمانِ مجمل</h1>
<p>ہر مسلمان بچہ سب سے پہلے کلمے کے ساتھ <b>ایمانِ مفصل</b> اور <b>ایمانِ مجمل</b> یاد کرتا ہے۔ یہ دراصل ایمان کی وہ سات باتیں ہیں جو حدیثِ جبریل میں نبی کریم ﷺ نے بیان فرمائیں: اللہ پر، فرشتوں پر، کتابوں پر، رسولوں پر، آخرت کے دن پر اور اچھی بری تقدیر پر ایمان (صحیح مسلم: 8)۔ اس صفحے پر دونوں کا عربی متن، ترجمہ اور مطلب دیا گیا ہے۔</p>
<h2>ایمانِ مفصل</h2>
<p class="arabic" dir="rtl" lang="ar">آمَنْتُ بِاللَّهِ وَمَلَائِكَتِهِ وَكُتُبِهِ وَرُسُلِهِ وَالْيَوْمِ الْآخِرِ وَالْقَدَرِ خَيْرِهِ وَشَرِّهِ مِنَ اللَّهِ تَعَالَىٰ وَالْبَعْثِ بَعْدَ الْمَوْتِ</p>
<p><b>ترجمہ:</b> میں ایمان لایا اللہ پر، اس کے فرشتوں پر، اس کی کتابوں پر، اس کے رسولوں پر، قیامت کے دن پر، اور اس بات پر کہ اچھی اور بری تقدیر اللہ تعالیٰ کی طرف سے ہے، اور موت کے بعد اٹھائے جانے پر۔</p>
<table><tr><th>نمبر</th><th>ایمان کی بات</th><th>مطلب</th></tr>
<tr><td>1</td><td>اللہ پر ایمان</td><td>اللہ ایک ہے، اس کا کوئی شریک نہیں، وہی عبادت کے لائق ہے</td></tr>
<tr><td>2</td><td>فرشتوں پر ایمان</td><td>فرشتے اللہ کی نورانی مخلوق ہیں جو اس کے حکم کی نافرمانی نہیں کرتے</td></tr>
<tr><td>3</td><td>کتابوں پر ایمان</td><td>تورات، زبور، انجیل اور قرآن اللہ کی نازل کردہ کتابیں ہیں؛ قرآن آخری اور محفوظ ہے</td></tr>
<tr><td>4</td><td>رسولوں پر ایمان</td><td>تمام انبیاء اللہ کے بھیجے ہوئے ہیں؛ محمد ﷺ آخری نبی ہیں</td></tr>
<tr><td>5</td><td>قیامت کے دن پر ایمان</td><td>ایک دن سب کو اٹھایا جائے گا اور اعمال کا حساب ہوگا</td></tr>
<tr><td>6</td><td>تقدیر پر ایمان</td><td>اچھی اور بری تقدیر اللہ کے علم اور فیصلے سے ہے</td></tr>
<tr><td>7</td><td>موت کے بعد اٹھنا</td><td>موت کے بعد دوبارہ زندہ کیا جانا حق ہے</td></tr></table>
<h2>ایمانِ مجمل</h2>
<p class="arabic" dir="rtl" lang="ar">آمَنْتُ بِاللَّهِ كَمَا هُوَ بِأَسْمَائِهِ وَصِفَاتِهِ وَقَبِلْتُ جَمِيعَ أَحْكَامِهِ</p>
<p><b>ترجمہ:</b> میں اللہ پر ایمان لایا جیسا کہ وہ اپنے ناموں اور صفات کے ساتھ ہے، اور میں نے اس کے تمام احکام قبول کیے۔ یہ ایمانِ مفصل ہی کا مختصر اقرار ہے — «مجمل» کا مطلب ہی خلاصہ ہے، جبکہ «مفصل» کا مطلب تفصیل ہے۔</p>
<h2>ایک وضاحت</h2>
<p>ایمان کی یہ سات باتیں قرآن و حدیث سے ثابت ہیں، مگر «ایمانِ مفصل» اور «ایمانِ مجمل» کے نام اور یہ مخصوص الفاظ بعد کے علماء نے ترتیب دیے تاکہ بچوں اور نئے مسلمانوں کو ایمان سکھانا آسان ہو۔ اس لیے ان الفاظ کو حدیث کے الفاظ سمجھنا درست نہیں، البتہ ان کا مفہوم مکمل طور پر درست اور ثابت ہے۔</p>
<h2>اکثر پوچھے جانے والے سوالات</h2>
""" + faq_visible(FAQ_UR) + """
<h2>مزید دیکھیں</h2>
<div class="links"><a href="chhe-kalme.html">چھ کلمے</a><a href="ayatul-kursi.html">آیت الکرسی</a><a href="namaz-ka-tarika.html">نماز پڑھنے کا طریقہ</a><a href="duas/index.html">مسنون دعائیں</a><a href="surah/index.html">قرآن کریم — ترجمہ</a></div>
""" + NOTE_UR, FAQ_UR,
    "Iman-e-Mufassal and Iman-e-Mujmal — Arabic Text and Meaning | Pakistan Islam Portal",
    "The complete Arabic text, translation and simple meaning of Iman-e-Mufassal and Iman-e-Mujmal; the seven articles of faith and the difference between the two.",
    """<h1>☪️ Iman-e-Mufassal and Iman-e-Mujmal</h1>
<p>Every Muslim child memorises <b>Iman-e-Mufassal</b> and <b>Iman-e-Mujmal</b> along with the Kalmas. They are the seven articles of faith the Prophet ﷺ stated in the Hadith of Jibril: belief in Allah, His angels, His books, His messengers, the Last Day, and divine decree, good and bad (Sahih Muslim: 8). This page gives both texts with translation and meaning.</p>
<h2>Iman-e-Mufassal (faith in detail)</h2>
<p class="ar" dir="rtl" lang="ar">آمَنْتُ بِاللَّهِ وَمَلَائِكَتِهِ وَكُتُبِهِ وَرُسُلِهِ وَالْيَوْمِ الْآخِرِ وَالْقَدَرِ خَيْرِهِ وَشَرِّهِ مِنَ اللَّهِ تَعَالَىٰ وَالْبَعْثِ بَعْدَ الْمَوْتِ</p>
<p><b>Transliteration:</b> Amantu billahi wa mala'ikatihi wa kutubihi wa rusulihi wal-yawmil-akhiri wal-qadari khayrihi wa sharrihi minallahi ta'ala wal-ba'thi ba'dal-mawt. <b>Meaning:</b> I believe in Allah, His angels, His books, His messengers, the Day of Judgement, that good and bad destiny are from Allah Almighty, and being raised after death.</p>
<table><tr><th>No.</th><th>Article of faith</th><th>Meaning</th></tr>
<tr><td>1</td><td>Belief in Allah</td><td>Allah is One, He has no partner, and He alone deserves worship</td></tr>
<tr><td>2</td><td>Belief in the angels</td><td>Angels are Allah's creation of light who never disobey Him</td></tr>
<tr><td>3</td><td>Belief in the books</td><td>The Torah, Psalms, Gospel and Quran are Allah's revealed books; the Quran is the last and preserved</td></tr>
<tr><td>4</td><td>Belief in the messengers</td><td>All prophets were sent by Allah; Muhammad ﷺ is the final Prophet</td></tr>
<tr><td>5</td><td>Belief in the Last Day</td><td>Everyone will be raised and deeds will be accounted</td></tr>
<tr><td>6</td><td>Belief in destiny</td><td>Good and bad destiny are by Allah's knowledge and decree</td></tr>
<tr><td>7</td><td>Resurrection after death</td><td>Being brought back to life after death is true</td></tr></table>
<h2>Iman-e-Mujmal (faith in brief)</h2>
<p class="ar" dir="rtl" lang="ar">آمَنْتُ بِاللَّهِ كَمَا هُوَ بِأَسْمَائِهِ وَصِفَاتِهِ وَقَبِلْتُ جَمِيعَ أَحْكَامِهِ</p>
<p><b>Transliteration:</b> Amantu billahi kama huwa bi-asma'ihi wa sifatihi wa qabiltu jami'a ahkamih. <b>Meaning:</b> I believe in Allah as He is, with His names and attributes, and I accept all His commands. This is the short declaration of the same faith — "Mujmal" means summary, while "Mufassal" means detail.</p>
<h2>A clarification</h2>
<p>These seven articles of faith are established from the Quran and hadith, but the names Iman-e-Mufassal and Iman-e-Mujmal and this exact wording were arranged by later scholars to make teaching faith to children and new Muslims easy. The words should not be taken as the literal wording of a hadith, though their meaning is entirely correct and established.</p>
<h2>Frequently asked questions</h2>
""" + faq_visible_en(FAQ_EN) + """
<h2>See also</h2>
<div class="links"><a href="/english/chhe-kalme.html">Six Kalmas</a><a href="/english/ayatul-kursi.html">Ayatul Kursi</a><a href="/english/namaz-ka-tarika.html">How to Pray Salah</a><a href="/english/duas/index.html">Masnoon Duas</a><a href="/english/surah/">The Holy Quran — Translation</a></div>
""" + NOTE_EN, FAQ_EN)

# ============================================================ 5. SAJDAH-E-TILAWAT
FAQ_UR = [
    ("سجدہ تلاوت کا طریقہ کیا ہے؟",
     "سجدہ تلاوت کا طریقہ یہ ہے کہ وضو کی حالت میں قبلہ رخ کھڑے ہو کر یا بیٹھ کر تکبیر کہتے ہوئے سجدے میں جائیں، سجدے میں سبحان ربی الاعلیٰ پڑھیں، پھر تکبیر کہتے ہوئے اٹھ جائیں۔ اس میں تشہد اور سلام نہیں ہے۔ نماز کے اندر آیتِ سجدہ آئے تو اسی وقت سجدہ کر کے نماز جاری رکھیں۔"),
    ("قرآن میں سجدہ تلاوت کتنی جگہ ہے؟",
     "حنفی فقہ کے مطابق قرآن کریم میں چودہ آیات ایسی ہیں جنہیں پڑھنے یا سننے پر سجدہ تلاوت واجب ہوتا ہے۔ مصحف میں ان مقامات پر «۩» کا نشان اور حاشیے میں سجدہ لکھا ہوتا ہے۔"),
    ("سجدہ تلاوت واجب ہے یا سنت؟",
     "حنفی فقہ کے مطابق سجدہ تلاوت واجب ہے؛ دوسرے فقہی مکاتب کے نزدیک سنت ہے۔ آیتِ سجدہ پڑھنے والے اور سننے والے دونوں پر سجدہ لازم آتا ہے، خواہ سننے کا ارادہ نہ بھی ہو۔"),
    ("سجدہ تلاوت میں کون سی دعا پڑھی جاتی ہے؟",
     "سجدے میں عام سجدے کی طرح سبحان ربی الاعلیٰ پڑھا جاتا ہے۔ اس کے علاوہ یہ دعا بھی منقول ہے: سجد وجھی للذی خلقہ وصورہ وشق سمعہ وبصرہ بحولہ وقوتہ — میرے چہرے نے اس ذات کو سجدہ کیا جس نے اسے پیدا کیا اور اس کی صورت بنائی اور اپنی قدرت سے اس کے کان اور آنکھ بنائے۔"),
]
FAQ_EN = [
    ("How is Sajdah-e-Tilawat performed?",
     "To perform Sajdah-e-Tilawat, in a state of wudu and facing the qibla, say Allahu Akbar and go into prostration, recite Subhana Rabbiyal-A'la in the prostration, then rise saying Allahu Akbar. There is no tashahhud or salam in it. If a verse of prostration comes during prayer, prostrate at that point and continue the prayer."),
    ("How many places of Sajdah-e-Tilawat are in the Quran?",
     "According to Hanafi fiqh, there are fourteen verses in the Quran on reciting or hearing which Sajdah-e-Tilawat becomes wajib (obligatory). In the mushaf these places are marked with the ۩ sign and the word sajdah in the margin."),
    ("Is Sajdah-e-Tilawat wajib or Sunnah?",
     "In Hanafi fiqh Sajdah-e-Tilawat is wajib (obligatory); in other schools it is Sunnah. It becomes due on both the reciter and the listener of the verse of prostration, even if the listener did not intend to listen."),
    ("What dua is recited in Sajdah-e-Tilawat?",
     "Subhana Rabbiyal-A'la is recited as in an ordinary prostration. This dua is also reported: Sajada wajhi lilladhi khalaqahu wa sawwarahu wa shaqqa sam'ahu wa basarahu bi-hawlihi wa quwwatih — my face has prostrated to the One who created it, fashioned it, and split open its hearing and sight by His power."),
]
make_pair('sajdah-e-tilawat',
    "سجدہ تلاوت کا طریقہ — کتنی جگہ ہے، دعا اور احکام | پاکستان اسلام پورٹل",
    "سجدہ تلاوت کا مکمل طریقہ، قرآن میں چودہ مقامات، سجدے کی دعا، واجب یا سنت ہونے کا حکم اور نماز میں آیتِ سجدہ آنے کی صورت۔",
    """<h1>📖 سجدہ تلاوت کا طریقہ</h1>
<p>قرآن کریم کی بعض آیات میں سجدے کا ذکر یا حکم آیا ہے؛ ایسی آیت پڑھنے یا سننے پر <b>سجدہ تلاوت</b> کیا جاتا ہے۔ حنفی فقہ کے مطابق یہ سجدہ <b>واجب</b> ہے اور قرآن میں اس کے <b>چودہ مقامات</b> ہیں، جن پر مصحف میں «۩» کا نشان بنا ہوتا ہے۔</p>
<h2>سجدہ تلاوت کا طریقہ</h2>
<table><tr><th>مرحلہ</th><th>عمل</th></tr>
<tr><td>1</td><td>وضو کی حالت میں قبلہ رخ کھڑے ہوں یا بیٹھ جائیں</td></tr>
<tr><td>2</td><td>«اللہ اکبر» کہتے ہوئے سجدے میں جائیں (ہاتھ نہ اٹھائیں)</td></tr>
<tr><td>3</td><td>سجدے میں کم از کم تین بار «سبحان ربی الاعلیٰ» پڑھیں</td></tr>
<tr><td>4</td><td>«اللہ اکبر» کہتے ہوئے اٹھ جائیں — تشہد اور سلام نہیں ہے</td></tr></table>
<p>اگر نماز کے اندر آیتِ سجدہ پڑھی جائے تو اسی وقت سجدہ کر کے اٹھیں اور نماز جاری رکھیں؛ اگر آیت سورت کے آخر میں ہو اور فوراً رکوع کر لیا جائے تو رکوع کی نیت میں سجدہ تلاوت کی نیت کر لینے سے بھی ادا ہو جاتا ہے۔ نماز سے باہر آیت پڑھی ہو تو فوراً سجدہ کرنا بہتر ہے، تاخیر ہو جائے تو بعد میں بھی کر سکتے ہیں۔</p>
<h2>سجدہ تلاوت کی دعا</h2>
<p class="arabic" dir="rtl" lang="ar">سَجَدَ وَجْهِي لِلَّذِي خَلَقَهُ وَصَوَّرَهُ وَشَقَّ سَمْعَهُ وَبَصَرَهُ بِحَوْلِهِ وَقُوَّتِهِ</p>
<p><b>ترجمہ:</b> میرے چہرے نے اس ذات کو سجدہ کیا جس نے اسے پیدا کیا، اس کی صورت بنائی اور اپنی قدرت و طاقت سے اس کے کان اور آنکھ بنائے۔ یہ دعا سنن ترمذی میں منقول ہے؛ عام تسبیح «سبحان ربی الاعلیٰ» پڑھنا بھی کافی ہے۔</p>
<h2>اہم احکام</h2>
<p>سجدہ تلاوت کے لیے وضو، قبلہ رخ ہونا اور ستر کا ڈھانپنا شرط ہے، جیسے نماز میں ہوتا ہے۔ آیت پڑھنے والے اور سننے والے دونوں پر سجدہ لازم آتا ہے، چاہے سننے کا ارادہ نہ ہو۔ ایک ہی مجلس میں ایک ہی آیت بار بار پڑھی جائے تو ایک ہی سجدہ کافی ہے؛ مجلس بدل جائے تو دوبارہ سجدہ کرنا ہوگا۔ حیض و نفاس کی حالت میں عورت پر سجدہ تلاوت لازم نہیں آتا۔</p>
<h2>اکثر پوچھے جانے والے سوالات</h2>
""" + faq_visible(FAQ_UR) + """
<h2>مزید دیکھیں</h2>
<div class="links"><a href="namaz-ka-tarika.html">نماز پڑھنے کا طریقہ</a><a href="sajdah-e-sahw.html">سجدہ سہو کا طریقہ</a><a href="surah/index.html">قرآن کریم — ترجمہ</a><a href="wuzu.html">وضو کا طریقہ</a><a href="namaz-ke-baad-azkar.html">نماز کے بعد کے اذکار</a></div>
""" + NOTE_UR, FAQ_UR,
    "Sajdah-e-Tilawat — How to Perform It, Its Dua and Rulings | Pakistan Islam Portal",
    "How to perform Sajdah-e-Tilawat, the fourteen places in the Quran, the dua of the prostration, whether it is wajib or Sunnah, and what to do when the verse comes in prayer.",
    """<h1>📖 How to Perform Sajdah-e-Tilawat</h1>
<p>Certain verses of the Quran mention or command prostration; on reciting or hearing such a verse, <b>Sajdah-e-Tilawat</b> (the prostration of recitation) is performed. In Hanafi fiqh this prostration is <b>wajib</b> (obligatory) and there are <b>fourteen places</b> for it in the Quran, marked with the ۩ sign in the mushaf.</p>
<h2>How to perform it</h2>
<table><tr><th>Step</th><th>Action</th></tr>
<tr><td>1</td><td>In a state of wudu, stand or sit facing the qibla</td></tr>
<tr><td>2</td><td>Say "Allahu Akbar" and go into prostration (do not raise the hands)</td></tr>
<tr><td>3</td><td>Recite "Subhana Rabbiyal-A'la" at least three times</td></tr>
<tr><td>4</td><td>Rise saying "Allahu Akbar" — there is no tashahhud or salam</td></tr></table>
<p>If the verse of prostration is recited during prayer, prostrate at that point, rise, and continue the prayer; if the verse is at the end of the surah and you go straight into ruku, intending the Sajdah-e-Tilawat within the ruku also discharges it. Outside prayer it is better to prostrate immediately, though it may be done later if delayed.</p>
<h2>Dua of Sajdah-e-Tilawat</h2>
<p class="ar" dir="rtl" lang="ar">سَجَدَ وَجْهِي لِلَّذِي خَلَقَهُ وَصَوَّرَهُ وَشَقَّ سَمْعَهُ وَبَصَرَهُ بِحَوْلِهِ وَقُوَّتِهِ</p>
<p><b>Transliteration:</b> Sajada wajhi lilladhi khalaqahu wa sawwarahu wa shaqqa sam'ahu wa basarahu bi-hawlihi wa quwwatih. <b>Meaning:</b> My face has prostrated to the One who created it, fashioned it, and split open its hearing and sight by His power and might. This dua is reported in Sunan at-Tirmidhi; reciting the usual Subhana Rabbiyal-A'la is also sufficient.</p>
<h2>Important rulings</h2>
<p>Wudu, facing the qibla and covering the awrah are conditions, as in prayer. The prostration becomes due on both the reciter and the listener, even without intending to listen. If the same verse is repeated in one sitting, one prostration suffices; if the sitting changes, it is done again. A woman in menstruation or post-natal bleeding does not owe Sajdah-e-Tilawat.</p>
<h2>Frequently asked questions</h2>
""" + faq_visible_en(FAQ_EN) + """
<h2>See also</h2>
<div class="links"><a href="/english/namaz-ka-tarika.html">How to Pray Salah</a><a href="/english/sajdah-e-sahw.html">Sajdah-e-Sahw</a><a href="/english/surah/">The Holy Quran — Translation</a><a href="/english/wuzu.html">How to Perform Wudu</a><a href="/english/namaz-ke-baad-azkar.html">Adhkar After Prayer</a></div>
""" + NOTE_EN, FAQ_EN)

# ============================================================ 6. RABBANA
# (ref, arabic, urdu, english) — standard Quranic texts; translations own words.
RABBANA = [
 ("البقرہ 2:127","رَبَّنَا تَقَبَّلْ مِنَّا ۖ إِنَّكَ أَنتَ السَّمِيعُ الْعَلِيمُ","اے ہمارے رب! ہم سے قبول فرما، بے شک تو سننے والا، جاننے والا ہے۔","Our Lord, accept this from us; indeed You are the All-Hearing, the All-Knowing."),
 ("البقرہ 2:128","رَبَّنَا وَاجْعَلْنَا مُسْلِمَيْنِ لَكَ وَمِن ذُرِّيَّتِنَا أُمَّةً مُّسْلِمَةً لَّكَ وَأَرِنَا مَنَاسِكَنَا وَتُبْ عَلَيْنَا ۖ إِنَّكَ أَنتَ التَّوَّابُ الرَّحِيمُ","اے ہمارے رب! ہمیں اپنا فرمانبردار بنا اور ہماری اولاد میں سے بھی اپنی فرمانبردار امت بنا، ہمیں ہماری عبادت کے طریقے دکھا اور ہماری توبہ قبول فرما، بے شک تو توبہ قبول کرنے والا، رحم کرنے والا ہے۔","Our Lord, make us submissive to You and from our descendants a nation submissive to You; show us our rites of worship and accept our repentance; indeed You are the Most Forgiving, the Most Merciful."),
 ("البقرہ 2:201","رَبَّنَا آتِنَا فِي الدُّنْيَا حَسَنَةً وَفِي الْآخِرَةِ حَسَنَةً وَقِنَا عَذَابَ النَّارِ","اے ہمارے رب! ہمیں دنیا میں بھلائی دے اور آخرت میں بھی بھلائی دے اور ہمیں آگ کے عذاب سے بچا۔","Our Lord, give us good in this world and good in the Hereafter, and shield us from the punishment of the Fire."),
 ("البقرہ 2:250","رَبَّنَا أَفْرِغْ عَلَيْنَا صَبْرًا وَثَبِّتْ أَقْدَامَنَا وَانصُرْنَا عَلَى الْقَوْمِ الْكَافِرِينَ","اے ہمارے رب! ہم پر صبر انڈیل دے، ہمارے قدم جما دے اور کافر قوم پر ہماری مدد فرما۔","Our Lord, pour patience upon us, make our feet firm, and help us against the disbelieving people."),
 ("البقرہ 2:286","رَبَّنَا لَا تُؤَاخِذْنَا إِن نَّسِينَا أَوْ أَخْطَأْنَا","اے ہمارے رب! اگر ہم بھول جائیں یا خطا کر بیٹھیں تو ہماری پکڑ نہ فرما۔","Our Lord, do not take us to task if we forget or make a mistake."),
 ("البقرہ 2:286","رَبَّنَا وَلَا تَحْمِلْ عَلَيْنَا إِصْرًا كَمَا حَمَلْتَهُ عَلَى الَّذِينَ مِن قَبْلِنَا","اے ہمارے رب! ہم پر ایسا بوجھ نہ ڈال جیسا تو نے ہم سے پہلوں پر ڈالا تھا۔","Our Lord, do not lay on us a burden like the one You laid on those before us."),
 ("البقرہ 2:286","رَبَّنَا وَلَا تُحَمِّلْنَا مَا لَا طَاقَةَ لَنَا بِهِ ۖ وَاعْفُ عَنَّا وَاغْفِرْ لَنَا وَارْحَمْنَا ۚ أَنتَ مَوْلَانَا فَانصُرْنَا عَلَى الْقَوْمِ الْكَافِرِينَ","اے ہمارے رب! ہم پر وہ بوجھ نہ ڈال جس کی ہم میں طاقت نہ ہو، ہمیں معاف فرما، ہماری مغفرت فرما اور ہم پر رحم فرما؛ تو ہی ہمارا مالک ہے، پس کافر قوم پر ہماری مدد فرما۔","Our Lord, do not burden us beyond our strength; pardon us, forgive us and have mercy on us; You are our Master, so help us against the disbelieving people."),
 ("آل عمران 3:8","رَبَّنَا لَا تُزِغْ قُلُوبَنَا بَعْدَ إِذْ هَدَيْتَنَا وَهَبْ لَنَا مِن لَّدُنكَ رَحْمَةً ۚ إِنَّكَ أَنتَ الْوَهَّابُ","اے ہمارے رب! ہدایت دینے کے بعد ہمارے دلوں کو ٹیڑھا نہ کر اور ہمیں اپنے پاس سے رحمت عطا فرما، بے شک تو بہت عطا کرنے والا ہے۔","Our Lord, do not let our hearts deviate after You have guided us, and grant us mercy from Yourself; indeed You are the Bestower."),
 ("آل عمران 3:9","رَبَّنَا إِنَّكَ جَامِعُ النَّاسِ لِيَوْمٍ لَّا رَيْبَ فِيهِ ۚ إِنَّ اللَّهَ لَا يُخْلِفُ الْمِيعَادَ","اے ہمارے رب! تو لوگوں کو اس دن جمع کرنے والا ہے جس میں کوئی شک نہیں؛ بے شک اللہ وعدہ خلافی نہیں کرتا۔","Our Lord, You will gather mankind on a Day about which there is no doubt; indeed Allah does not break His promise."),
 ("آل عمران 3:16","رَبَّنَا إِنَّنَا آمَنَّا فَاغْفِرْ لَنَا ذُنُوبَنَا وَقِنَا عَذَابَ النَّارِ","اے ہمارے رب! ہم ایمان لے آئے، پس ہمارے گناہ معاف فرما اور ہمیں آگ کے عذاب سے بچا۔","Our Lord, we have believed, so forgive us our sins and shield us from the punishment of the Fire."),
 ("آل عمران 3:53","رَبَّنَا آمَنَّا بِمَا أَنزَلْتَ وَاتَّبَعْنَا الرَّسُولَ فَاكْتُبْنَا مَعَ الشَّاهِدِينَ","اے ہمارے رب! ہم اس پر ایمان لائے جو تو نے نازل کیا اور رسول کی پیروی کی، پس ہمیں گواہی دینے والوں میں لکھ لے۔","Our Lord, we believe in what You revealed and follow the Messenger, so record us among the witnesses."),
 ("آل عمران 3:147","رَبَّنَا اغْفِرْ لَنَا ذُنُوبَنَا وَإِسْرَافَنَا فِي أَمْرِنَا وَثَبِّتْ أَقْدَامَنَا وَانصُرْنَا عَلَى الْقَوْمِ الْكَافِرِينَ","اے ہمارے رب! ہمارے گناہ اور ہمارے کاموں میں ہماری زیادتی معاف فرما، ہمارے قدم جما دے اور کافر قوم پر ہماری مدد فرما۔","Our Lord, forgive us our sins and our excesses in our affairs, make our feet firm, and help us against the disbelieving people."),
 ("آل عمران 3:191","رَبَّنَا مَا خَلَقْتَ هَٰذَا بَاطِلًا سُبْحَانَكَ فَقِنَا عَذَابَ النَّارِ","اے ہمارے رب! تو نے یہ سب بے مقصد نہیں بنایا؛ تو پاک ہے، پس ہمیں آگ کے عذاب سے بچا۔","Our Lord, You did not create this in vain; glory be to You, so shield us from the punishment of the Fire."),
 ("آل عمران 3:192","رَبَّنَا إِنَّكَ مَن تُدْخِلِ النَّارَ فَقَدْ أَخْزَيْتَهُ ۖ وَمَا لِلظَّالِمِينَ مِنْ أَنصَارٍ","اے ہمارے رب! جسے تو آگ میں داخل کرے اسے تو نے رسوا کر دیا، اور ظالموں کا کوئی مددگار نہیں۔","Our Lord, whoever You admit to the Fire, You have disgraced him, and the wrongdoers have no helpers."),
 ("آل عمران 3:193","رَبَّنَا إِنَّنَا سَمِعْنَا مُنَادِيًا يُنَادِي لِلْإِيمَانِ أَنْ آمِنُوا بِرَبِّكُمْ فَآمَنَّا ۚ رَبَّنَا فَاغْفِرْ لَنَا ذُنُوبَنَا وَكَفِّرْ عَنَّا سَيِّئَاتِنَا وَتَوَفَّنَا مَعَ الْأَبْرَارِ","اے ہمارے رب! ہم نے ایک پکارنے والے کو ایمان کی طرف پکارتے سنا کہ اپنے رب پر ایمان لاؤ، پس ہم ایمان لے آئے؛ اے ہمارے رب! ہمارے گناہ معاف فرما، ہماری برائیاں مٹا دے اور ہمیں نیکوں کے ساتھ موت دے۔","Our Lord, we heard a caller calling to faith: believe in your Lord — and we believed. Our Lord, forgive us our sins, wipe away our misdeeds, and cause us to die with the righteous."),
 ("آل عمران 3:194","رَبَّنَا وَآتِنَا مَا وَعَدتَّنَا عَلَىٰ رُسُلِكَ وَلَا تُخْزِنَا يَوْمَ الْقِيَامَةِ ۗ إِنَّكَ لَا تُخْلِفُ الْمِيعَادَ","اے ہمارے رب! جو تو نے اپنے رسولوں کے ذریعے ہم سے وعدہ کیا وہ ہمیں عطا فرما اور قیامت کے دن ہمیں رسوا نہ کر؛ بے شک تو وعدہ خلافی نہیں کرتا۔","Our Lord, grant us what You promised us through Your messengers and do not disgrace us on the Day of Resurrection; indeed You do not break Your promise."),
 ("المائدہ 5:83","رَبَّنَا آمَنَّا فَاكْتُبْنَا مَعَ الشَّاهِدِينَ","اے ہمارے رب! ہم ایمان لے آئے، پس ہمیں گواہی دینے والوں میں لکھ لے۔","Our Lord, we have believed, so record us among the witnesses."),
 ("المائدہ 5:114","رَبَّنَا أَنزِلْ عَلَيْنَا مَائِدَةً مِّنَ السَّمَاءِ تَكُونُ لَنَا عِيدًا لِّأَوَّلِنَا وَآخِرِنَا وَآيَةً مِّنكَ ۖ وَارْزُقْنَا وَأَنتَ خَيْرُ الرَّازِقِينَ","اے ہمارے رب! ہم پر آسمان سے دسترخوان نازل فرما جو ہمارے اگلوں اور پچھلوں کے لیے عید ہو اور تیری طرف سے نشانی ہو، اور ہمیں رزق دے، تو بہترین رزق دینے والا ہے۔","Our Lord, send down to us a table from heaven, to be a festival for the first and last of us and a sign from You; provide for us, for You are the best of providers."),
 ("الاعراف 7:23","رَبَّنَا ظَلَمْنَا أَنفُسَنَا وَإِن لَّمْ تَغْفِرْ لَنَا وَتَرْحَمْنَا لَنَكُونَنَّ مِنَ الْخَاسِرِينَ","اے ہمارے رب! ہم نے اپنی جانوں پر ظلم کیا، اور اگر تو نے ہمیں معاف نہ کیا اور ہم پر رحم نہ کیا تو ہم نقصان اٹھانے والوں میں ہو جائیں گے۔","Our Lord, we have wronged ourselves; if You do not forgive us and have mercy on us, we will surely be among the losers."),
 ("الاعراف 7:47","رَبَّنَا لَا تَجْعَلْنَا مَعَ الْقَوْمِ الظَّالِمِينَ","اے ہمارے رب! ہمیں ظالم قوم کے ساتھ نہ کرنا۔","Our Lord, do not place us with the wrongdoing people."),
 ("الاعراف 7:89","رَبَّنَا افْتَحْ بَيْنَنَا وَبَيْنَ قَوْمِنَا بِالْحَقِّ وَأَنتَ خَيْرُ الْفَاتِحِينَ","اے ہمارے رب! ہمارے اور ہماری قوم کے درمیان حق کے ساتھ فیصلہ فرما، اور تو بہترین فیصلہ کرنے والا ہے۔","Our Lord, decide between us and our people in truth; You are the best of deciders."),
 ("الاعراف 7:126","رَبَّنَا أَفْرِغْ عَلَيْنَا صَبْرًا وَتَوَفَّنَا مُسْلِمِينَ","اے ہمارے رب! ہم پر صبر انڈیل دے اور ہمیں مسلمان ہونے کی حالت میں موت دے۔","Our Lord, pour patience upon us and cause us to die as Muslims."),
 ("یونس 10:85","رَبَّنَا لَا تَجْعَلْنَا فِتْنَةً لِّلْقَوْمِ الظَّالِمِينَ","اے ہمارے رب! ہمیں ظالم قوم کے لیے آزمائش نہ بنا۔","Our Lord, do not make us a trial for the wrongdoing people."),
 ("یونس 10:86","وَنَجِّنَا بِرَحْمَتِكَ مِنَ الْقَوْمِ الْكَافِرِينَ","اور اپنی رحمت سے ہمیں کافر قوم سے نجات دے۔ (یہ دعا پچھلی آیت کے ساتھ ہے)","And save us, by Your mercy, from the disbelieving people. (This continues the previous verse.)"),
 ("ابراہیم 14:40","رَبِّ اجْعَلْنِي مُقِيمَ الصَّلَاةِ وَمِن ذُرِّيَّتِي ۚ رَبَّنَا وَتَقَبَّلْ دُعَاءِ","اے میرے رب! مجھے نماز قائم کرنے والا بنا اور میری اولاد میں سے بھی؛ اے ہمارے رب! اور میری دعا قبول فرما۔","My Lord, make me and my descendants establishers of prayer; our Lord, accept my supplication."),
 ("ابراہیم 14:41","رَبَّنَا اغْفِرْ لِي وَلِوَالِدَيَّ وَلِلْمُؤْمِنِينَ يَوْمَ يَقُومُ الْحِسَابُ","اے ہمارے رب! جس دن حساب قائم ہو، مجھے، میرے والدین کو اور مومنوں کو معاف فرما۔","Our Lord, forgive me, my parents and the believers on the Day the reckoning is established."),
 ("الکہف 18:10","رَبَّنَا آتِنَا مِن لَّدُنكَ رَحْمَةً وَهَيِّئْ لَنَا مِنْ أَمْرِنَا رَشَدًا","اے ہمارے رب! ہمیں اپنے پاس سے رحمت عطا فرما اور ہمارے کام میں ہمارے لیے درستی کا سامان کر دے۔","Our Lord, grant us mercy from Yourself and prepare for us right guidance in our affair."),
 ("المؤمنون 23:29","رَبِّ أَنزِلْنِي مُنزَلًا مُّبَارَكًا وَأَنتَ خَيْرُ الْمُنزِلِينَ","اے میرے رب! مجھے بابرکت جگہ اتار، اور تو بہترین اتارنے والا ہے۔","My Lord, land me in a blessed landing; You are the best of those who bring to land."),
 ("المؤمنون 23:94","رَبِّ فَلَا تَجْعَلْنِي فِي الْقَوْمِ الظَّالِمِينَ","اے میرے رب! مجھے ظالم قوم میں شامل نہ کرنا۔","My Lord, do not place me among the wrongdoing people."),
 ("المؤمنون 23:109","رَبَّنَا آمَنَّا فَاغْفِرْ لَنَا وَارْحَمْنَا وَأَنتَ خَيْرُ الرَّاحِمِينَ","اے ہمارے رب! ہم ایمان لے آئے، پس ہمیں معاف فرما اور ہم پر رحم فرما، اور تو بہترین رحم کرنے والا ہے۔","Our Lord, we have believed, so forgive us and have mercy on us; You are the best of the merciful."),
 ("المؤمنون 23:118","رَّبِّ اغْفِرْ وَارْحَمْ وَأَنتَ خَيْرُ الرَّاحِمِينَ","اے میرے رب! معاف فرما اور رحم فرما، اور تو بہترین رحم کرنے والا ہے۔","My Lord, forgive and have mercy; You are the best of the merciful."),
 ("الفرقان 25:65","رَبَّنَا اصْرِفْ عَنَّا عَذَابَ جَهَنَّمَ ۖ إِنَّ عَذَابَهَا كَانَ غَرَامًا","اے ہمارے رب! ہم سے جہنم کا عذاب ہٹا دے، بے شک اس کا عذاب چمٹ جانے والا ہے۔","Our Lord, turn away from us the punishment of Hell; indeed its punishment is ever-clinging."),
 ("الفرقان 25:74","رَبَّنَا هَبْ لَنَا مِنْ أَزْوَاجِنَا وَذُرِّيَّاتِنَا قُرَّةَ أَعْيُنٍ وَاجْعَلْنَا لِلْمُتَّقِينَ إِمَامًا","اے ہمارے رب! ہمیں ہماری بیویوں اور اولاد کی طرف سے آنکھوں کی ٹھنڈک عطا فرما اور ہمیں پرہیزگاروں کا امام بنا۔","Our Lord, grant us from our spouses and descendants comfort to our eyes, and make us leaders of the righteous."),
 ("غافر 40:7","رَبَّنَا وَسِعْتَ كُلَّ شَيْءٍ رَّحْمَةً وَعِلْمًا فَاغْفِرْ لِلَّذِينَ تَابُوا وَاتَّبَعُوا سَبِيلَكَ وَقِهِمْ عَذَابَ الْجَحِيمِ","اے ہمارے رب! تیری رحمت اور علم ہر چیز کو گھیرے ہوئے ہے، پس ان لوگوں کو معاف فرما جنہوں نے توبہ کی اور تیرے راستے کی پیروی کی، اور انہیں جہنم کے عذاب سے بچا۔","Our Lord, Your mercy and knowledge encompass all things, so forgive those who repent and follow Your way, and shield them from the punishment of Hell."),
 ("غافر 40:8","رَبَّنَا وَأَدْخِلْهُمْ جَنَّاتِ عَدْنٍ الَّتِي وَعَدتَّهُمْ","اے ہمارے رب! انہیں ہمیشگی کے باغوں میں داخل فرما جن کا تو نے ان سے وعدہ کیا ہے۔","Our Lord, admit them to the Gardens of Eden which You promised them."),
 ("الحشر 59:10","رَبَّنَا اغْفِرْ لَنَا وَلِإِخْوَانِنَا الَّذِينَ سَبَقُونَا بِالْإِيمَانِ وَلَا تَجْعَلْ فِي قُلُوبِنَا غِلًّا لِّلَّذِينَ آمَنُوا ۚ رَبَّنَا إِنَّكَ رَءُوفٌ رَّحِيمٌ","اے ہمارے رب! ہمیں اور ہمارے ان بھائیوں کو معاف فرما جو ایمان میں ہم سے آگے گزرے، اور ایمان والوں کے لیے ہمارے دلوں میں کوئی کدورت نہ رکھ؛ اے ہمارے رب! بے شک تو شفقت کرنے والا، رحم کرنے والا ہے۔","Our Lord, forgive us and our brothers who preceded us in faith, and put no resentment in our hearts toward the believers; our Lord, You are Kind and Merciful."),
 ("الممتحنہ 60:4","رَبَّنَا عَلَيْكَ تَوَكَّلْنَا وَإِلَيْكَ أَنَبْنَا وَإِلَيْكَ الْمَصِيرُ","اے ہمارے رب! ہم نے تجھی پر بھروسا کیا، تیری ہی طرف رجوع کیا اور تیری ہی طرف لوٹنا ہے۔","Our Lord, in You we trust, to You we turn, and to You is the final return."),
 ("الممتحنہ 60:5","رَبَّنَا لَا تَجْعَلْنَا فِتْنَةً لِّلَّذِينَ كَفَرُوا وَاغْفِرْ لَنَا رَبَّنَا ۖ إِنَّكَ أَنتَ الْعَزِيزُ الْحَكِيمُ","اے ہمارے رب! ہمیں کافروں کے لیے آزمائش نہ بنا اور ہمیں معاف فرما؛ اے ہمارے رب! بے شک تو غالب، حکمت والا ہے۔","Our Lord, do not make us a trial for the disbelievers, and forgive us, our Lord; indeed You are the Almighty, the All-Wise."),
 ("التحریم 66:8","رَبَّنَا أَتْمِمْ لَنَا نُورَنَا وَاغْفِرْ لَنَا ۖ إِنَّكَ عَلَىٰ كُلِّ شَيْءٍ قَدِيرٌ","اے ہمارے رب! ہمارا نور ہمارے لیے پورا کر دے اور ہمیں معاف فرما؛ بے شک تو ہر چیز پر قادر ہے۔","Our Lord, perfect our light for us and forgive us; indeed You have power over all things."),
 ("نوح 71:28","رَّبِّ اغْفِرْ لِي وَلِوَالِدَيَّ وَلِمَن دَخَلَ بَيْتِيَ مُؤْمِنًا وَلِلْمُؤْمِنِينَ وَالْمُؤْمِنَاتِ","اے میرے رب! مجھے، میرے والدین کو، میرے گھر میں مومن ہو کر داخل ہونے والے کو اور تمام مومن مردوں اور عورتوں کو معاف فرما۔","My Lord, forgive me, my parents, whoever enters my house as a believer, and the believing men and women."),
]
assert len(RABBANA) == 40, len(RABBANA)
FAQ_UR = [
    ("40 ربنا دعائیں کیا ہیں؟",
     "40 ربنا دعائیں قرآن کریم کی وہ مشہور دعائیں ہیں جو «ربنا» (اے ہمارے رب) سے شروع ہوتی ہیں اور انبیاء و صالحین نے مانگیں۔ اس صفحے پر چالیس دعائیں عربی متن، حوالے اور اردو ترجمے کے ساتھ دی گئی ہیں۔"),
    ("ربنا دعائیں کب پڑھنی چاہئیں؟",
     "ربنا دعائیں کسی بھی وقت پڑھی جا سکتی ہیں، خاص طور پر نماز کے بعد، سجدے میں، تہجد میں اور رمضان و شبِ قدر جیسی بابرکت راتوں میں۔ یہ قرآنی دعائیں ہیں، اس لیے نماز کے اندر بھی پڑھی جا سکتی ہیں۔"),
    ("سب سے مشہور ربنا دعا کون سی ہے؟",
     "سب سے مشہور دعا «ربنا آتنا فی الدنیا حسنۃ وفی الآخرۃ حسنۃ وقنا عذاب النار» ہے (البقرہ: 201)، جو نبی کریم ﷺ کثرت سے پڑھا کرتے تھے اور دنیا و آخرت دونوں کی بھلائی کو جامع ہے۔"),
    ("کیا 40 ربنا کی فہرست ہر جگہ ایک جیسی ہے؟",
     "مختلف چھپی ہوئی فہرستوں میں ترتیب اور انتخاب میں معمولی فرق ملتا ہے، کیونکہ بعض دعائیں ایک ہی آیت میں دو ہیں اور بعض «ربی» سے شروع ہوتی ہیں۔ اس صفحے کی فہرست مشہور ترتیب کے مطابق ہے اور ہر دعا کا حوالہ ساتھ دیا گیا ہے تاکہ قرآن میں خود دیکھ سکیں۔"),
]
FAQ_EN = [
    ("What are the 40 Rabbana duas?",
     "The 40 Rabbana duas are the well-known supplications of the Quran that begin with 'Rabbana' (Our Lord), prayed by prophets and righteous people. This page lists forty of them with Arabic text, references and English translation."),
    ("When should the Rabbana duas be recited?",
     "The Rabbana duas can be recited at any time, especially after prayer, in prostration, in Tahajjud, and on blessed nights such as Ramadan and Laylatul Qadr. Being Quranic duas, they may also be recited inside the prayer."),
    ("Which is the most famous Rabbana dua?",
     "The most famous is 'Rabbana atina fid-dunya hasanatan wa fil-akhirati hasanatan wa qina adhaban-nar' (Al-Baqarah: 201), which the Prophet ﷺ recited frequently and which gathers the good of both this world and the Hereafter."),
    ("Is the list of 40 Rabbana duas the same everywhere?",
     "Printed lists differ slightly in order and selection, because some verses contain two duas and some begin with 'Rabbi' rather than 'Rabbana'. This page follows the well-known arrangement and gives the reference with each dua so you can check it in the Quran yourself."),
]
ur_items = '\n'.join(
    f'<h3>{i}. {ref}</h3><p class="arabic" dir="rtl" lang="ar">{ar}</p><p>{ur}</p>'
    for i, (ref, ar, ur, en) in enumerate(RABBANA, 1))
en_items = '\n'.join(
    f'<h3>{i}. {ref}</h3><p class="ar" dir="rtl" lang="ar">{ar}</p><p>{en}</p>'
    for i, (ref, ar, ur, en) in enumerate(RABBANA, 1))
make_pair('40-rabbana-duain',
    "40 ربنا دعائیں — عربی متن، اردو ترجمہ اور حوالے | پاکستان اسلام پورٹل",
    "قرآن کریم کی 40 ربنا دعائیں مکمل عربی متن، اردو ترجمے اور سورت و آیت کے حوالے کے ساتھ؛ ربنا آتنا فی الدنیا حسنۃ سمیت تمام مشہور قرآنی دعائیں۔",
    """<h1>🤲 40 ربنا دعائیں — قرآن کریم کی دعائیں</h1>
<p>قرآن کریم میں انبیاء اور صالحین کی مانگی ہوئی دعائیں «<b>ربنا</b>» یعنی «اے ہمارے رب» سے شروع ہوتی ہیں۔ یہ چالیس دعائیں مسلمانوں میں «<b>40 ربنا دعائیں</b>» کے نام سے مشہور ہیں اور روزانہ، نماز کے بعد اور بابرکت راتوں میں پڑھی جاتی ہیں۔ نیچے ہر دعا کا عربی متن، حوالہ اور اردو ترجمہ دیا گیا ہے۔</p>
""" + ur_items + """
<h2>اکثر پوچھے جانے والے سوالات</h2>
""" + faq_visible(FAQ_UR) + """
<h2>مزید دیکھیں</h2>
<div class="links"><a href="duas/index.html">مسنون دعائیں</a><a href="ayatul-kursi.html">آیت الکرسی</a><a href="duas/durood-ibrahimi.html">درودِ ابراہیمی</a><a href="namaz-ke-baad-azkar.html">نماز کے بعد کے اذکار</a><a href="surah/index.html">قرآن کریم — ترجمہ</a></div>
""" + NOTE_UR, FAQ_UR,
    "40 Rabbana Duas — Arabic Text, Translation and References | Pakistan Islam Portal",
    "The 40 Rabbana duas of the Quran with complete Arabic text, English translation and surah-verse references, including Rabbana atina fid-dunya hasanah.",
    """<h1>🤲 40 Rabbana Duas — Supplications from the Quran</h1>
<p>The supplications of the prophets and the righteous in the Quran begin with "<b>Rabbana</b>" — "Our Lord". These forty duas are known among Muslims as the "<b>40 Rabbana duas</b>" and are recited daily, after prayer, and on blessed nights. Below is each dua with its Arabic text, reference and English translation.</p>
""" + en_items + """
<h2>Frequently asked questions</h2>
""" + faq_visible_en(FAQ_EN) + """
<h2>See also</h2>
<div class="links"><a href="/english/duas/index.html">Masnoon Duas</a><a href="/english/ayatul-kursi.html">Ayatul Kursi</a><a href="/english/duas/durood-ibrahimi.html">Durood-e-Ibrahimi</a><a href="/english/namaz-ke-baad-azkar.html">Adhkar After Prayer</a><a href="/english/surah/">The Holy Quran — Translation</a></div>
""" + NOTE_EN, FAQ_EN)

# ============================================================ HUB LINKS
# 1. jamat-ul-vida <- ramadan + namaz-e-juma
patch_file(os.path.join(DOCS, 'ramadan.html'),
           '<a href="taraweeh.html">تراویح کی نماز</a>',
           '<a href="jamat-ul-vida.html">جمعۃ الوداع 2027</a>')
patch_file(os.path.join(DOCS, 'namaz-e-juma.html'),
           '<a href="namaz-ke-baad-azkar.html">نماز کے بعد کے اذکار</a>',
           '<a href="jamat-ul-vida.html">جمعۃ الوداع</a>')
patch_file(os.path.join(DOCS, 'english', 'ramadan.html'),
           '<a href="/english/taraweeh.html">Taraweeh Prayer</a>',
           '<a href="/english/jamat-ul-vida.html">Jamat-ul-Vida 2027</a>')
patch_file(os.path.join(DOCS, 'english', 'namaz-e-juma.html'),
           '<a href="/english/namaz-ke-baad-azkar.html">Adhkar After Prayer</a>',
           '<a href="/english/jamat-ul-vida.html">Jamat-ul-Vida</a>')
# 2. roza <- ramadan + duas/index (sehri-iftar topic card)
patch_file(os.path.join(DOCS, 'ramadan.html'),
           '<a href="duas/sehri-iftar.html">سحری و افطار کی دعائیں</a>',
           '<a href="roza-rakhne-ka-tarika.html">روزہ رکھنے کا طریقہ</a>')
patch_file(os.path.join(DOCS, 'duas', 'index.html'),
           '<a class="topic" href="sehri-iftar.html"><b>سحری و افطار کی دعائیں</b><span>روزے کی نیت اور افطار کی دعا — عربی متن، اردو ترجمہ اور طریقہ</span></a>',
           '\n<a class="topic" href="../roza-rakhne-ka-tarika.html"><b>روزہ رکھنے کا طریقہ</b><span>نیت، روزہ توڑنے والی چیزیں، قضا، کفارہ اور فدیہ کے مسائل</span></a>')
patch_file(os.path.join(DOCS, 'english', 'ramadan.html'),
           '<a href="/english/duas/sehri-iftar.html">Sehri &amp; Iftar Duas</a>',
           '<a href="/english/roza-rakhne-ka-tarika.html">How to Fast in Ramadan</a>')
patch_file(os.path.join(DOCS, 'english', 'duas', 'index.html'),
           '<div class="mini"><h3>🌙 Sehri &amp; Iftar Duas</h3><p>The intention for Sehri and the Iftar dua — Arabic text, English translation and method.</p><a href="/english/duas/sehri-iftar.html">View →</a></div>',
           '\n<div class="mini"><h3>🌙 How to Fast in Ramadan</h3><p>Niyyah, what breaks the fast, qaza, kaffara and fidya explained.</p><a href="/english/roza-rakhne-ka-tarika.html">View →</a></div>')
# 3. zakat-ke-masail <- zakat-calculator + zakat-ul-fitr
patch_file(os.path.join(DOCS, 'zakat-calculator.html'),
           '<a href="zakat-ul-fitr.html">زکوٰۃ الفطر (فطرانہ) 2027</a>',
           '<a href="zakat-ke-masail.html">زکوٰۃ کے مسائل</a>')
patch_file(os.path.join(DOCS, 'zakat-ul-fitr.html'),
           '<a href="laylatul-qadr.html">لیلۃ القدر</a>',
           '<a href="zakat-ke-masail.html">زکوٰۃ کے مسائل</a>')
patch_file(os.path.join(DOCS, 'english', 'zakat-calculator.html'),
           '<a href="/english/zakat-ul-fitr.html">Zakat-ul-Fitr 2027</a>',
           '<a href="/english/zakat-ke-masail.html">Zakat Rules</a>')
patch_file(os.path.join(DOCS, 'english', 'zakat-ul-fitr.html'),
           '<a href="/english/laylatul-qadr.html">Laylatul Qadr</a>',
           '<a href="/english/zakat-ke-masail.html">Zakat Rules</a>')
# 4. iman <- chhe-kalme + ayatul-kursi
patch_file(os.path.join(DOCS, 'chhe-kalme.html'),
           '<a href="ayatul-kursi.html">آیت الکرسی</a>',
           '<a href="iman-e-mufassal-mujmal.html">ایمانِ مفصل و مجمل</a>')
patch_file(os.path.join(DOCS, 'ayatul-kursi.html'),
           '<a href="chhe-kalme.html">چھ کلمے</a>',
           '<a href="iman-e-mufassal-mujmal.html">ایمانِ مفصل و مجمل</a>')
patch_file(os.path.join(DOCS, 'english', 'chhe-kalme.html'),
           '<a href="/english/ayatul-kursi.html">Ayatul Kursi</a>',
           '<a href="/english/iman-e-mufassal-mujmal.html">Iman-e-Mufassal &amp; Mujmal</a>')
patch_file(os.path.join(DOCS, 'english', 'ayatul-kursi.html'),
           '<a href="/english/chhe-kalme.html">Six Kalmas</a>',
           '<a href="/english/iman-e-mufassal-mujmal.html">Iman-e-Mufassal &amp; Mujmal</a>')
# 5. sajdah-e-tilawat <- namaz-ka-tarika + sajdah-e-sahw
patch_file(os.path.join(DOCS, 'namaz-ka-tarika.html'),
           '<a href="azan-ka-jawab.html">اذان کا جواب</a>',
           '<a href="sajdah-e-tilawat.html">سجدہ تلاوت</a>', must=False)
patch_file(os.path.join(DOCS, 'sajdah-e-sahw.html'),
           '<a href="namaz-ke-baad-azkar.html">نماز کے بعد کے اذکار</a>',
           '<a href="sajdah-e-tilawat.html">سجدہ تلاوت</a>')
patch_file(os.path.join(DOCS, 'english', 'namaz-ka-tarika.html'),
           '<a href="/english/azan-ka-jawab.html">How to Respond to the Azan</a>',
           '<a href="/english/sajdah-e-tilawat.html">Sajdah-e-Tilawat</a>', must=False)
patch_file(os.path.join(DOCS, 'english', 'sajdah-e-sahw.html'),
           '<a href="/english/namaz-ke-baad-azkar.html">Adhkar After Prayer</a>',
           '<a href="/english/sajdah-e-tilawat.html">Sajdah-e-Tilawat</a>')
# 6. rabbana <- duas/index + ayatul-kursi
patch_file(os.path.join(DOCS, 'duas', 'index.html'),
           '<a class="topic" href="durood-ibrahimi.html"><b>درودِ ابراہیمی</b><span>نبی ﷺ کا سکھایا ہوا درود — عربی متن، اردو ترجمہ اور فضیلت</span></a>',
           '\n<a class="topic" href="../40-rabbana-duain.html"><b>40 ربنا دعائیں</b><span>قرآن کریم کی چالیس ربنا دعائیں — عربی متن، اردو ترجمہ اور حوالے</span></a>')
patch_file(os.path.join(DOCS, 'ayatul-kursi.html'),
           '<a href="namaz-ke-baad-azkar.html">نماز کے بعد کے اذکار</a>',
           '<a href="40-rabbana-duain.html">40 ربنا دعائیں</a>')
patch_file(os.path.join(DOCS, 'english', 'duas', 'index.html'),
           '<div class="mini"><h3>🌹 Durood-e-Ibrahimi</h3><p>The durood the Prophet (peace be upon him) himself taught — Arabic text, English translation and virtues.</p><a href="/english/duas/durood-ibrahimi.html">View →</a></div>',
           '\n<div class="mini"><h3>🤲 40 Rabbana Duas</h3><p>The forty Rabbana supplications of the Quran — Arabic text, translation and references.</p><a href="/english/40-rabbana-duain.html">View →</a></div>')
patch_file(os.path.join(DOCS, 'english', 'ayatul-kursi.html'),
           '<a href="/english/namaz-ke-baad-azkar.html">Adhkar After Prayer</a>',
           '<a href="/english/40-rabbana-duain.html">40 Rabbana Duas</a>')

# ============================================================ SITEMAP_STATIC
SLUGS = ['jamat-ul-vida', 'roza-rakhne-ka-tarika', 'zakat-ke-masail',
         'iman-e-mufassal-mujmal', 'sajdah-e-tilawat', '40-rabbana-duain']
upd = os.path.join(ROOT, 'scripts', 'update.py')
s = open(upd, encoding='utf-8').read()
anchor = '    "english/azan-ka-jawab.html",'
assert s.count(anchor) == 1, 'sitemap anchor not found'
add = ''
for slug in SLUGS:
    for rel in (slug + '.html', 'english/' + slug + '.html'):
        if '"' + rel + '"' not in s:
            add += '\n    "' + rel + '",'
if add:
    write(upd, s.replace(anchor, anchor + add, 1))
else:
    print('SKIP (already present): scripts/update.py SITEMAP_STATIC')

# ============================================================ VALIDATION
EDITED = ['ramadan.html', 'english/ramadan.html', 'namaz-e-juma.html',
          'english/namaz-e-juma.html', 'duas/index.html',
          'english/duas/index.html', 'zakat-calculator.html',
          'english/zakat-calculator.html', 'zakat-ul-fitr.html',
          'english/zakat-ul-fitr.html', 'chhe-kalme.html',
          'english/chhe-kalme.html', 'ayatul-kursi.html',
          'english/ayatul-kursi.html', 'namaz-ka-tarika.html',
          'english/namaz-ka-tarika.html', 'sajdah-e-sahw.html',
          'english/sajdah-e-sahw.html']
errs = []
for rel in [x + '.html' for x in SLUGS] + ['english/' + x + '.html' for x in SLUGS] + EDITED:
    c = open(os.path.join(DOCS, rel), encoding='utf-8').read()
    if '{{' in c:
        errs.append(rel + ': template leftover')
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', c, re.S)
    if not m:
        if rel not in EDITED:
            errs.append(rel + ': no JSON-LD')
        continue
    try:
        ld = json.loads(m.group(1))
    except Exception as e:
        errs.append(rel + ': JSON-LD parse fail ' + str(e)); continue
    body = c[:m.start()] + c[m.end():]
    for ent in ld.get('mainEntity', []):
        q = ent.get('name', ''); a = ent.get('acceptedAnswer', {}).get('text', '')
        if q not in body or a not in body:
            errs.append(rel + ': schema FAQ not visible: ' + q[:40])
    for tag in ('div', 'table', 'p'):
        if c.count(f'<{tag}') != c.count(f'</{tag}>'):
            errs.append(f"{rel}: <{tag}> imbalance {c.count('<'+tag)} vs {c.count('</'+tag+'>')}")
for slug in SLUGS:
    for rel in (slug + '.html', 'english/' + slug + '.html'):
        c = open(os.path.join(DOCS, rel), encoding='utf-8').read()
        if BASE + rel not in c:
            errs.append(rel + ': canonical missing')
        if 'lang-toggle' not in c or 'hreflang="en"' not in c or 'hreflang="ur"' not in c:
            errs.append(rel + ': toggle/hreflang missing')
        m = re.search(r'<script type="application/ld\+json">(.*?)</script>', c, re.S)
        ents = json.loads(m.group(1)).get('mainEntity', [])
        if len(ents) != 4:
            errs.append(f"{rel}: schema FAQs {len(ents)} != 4")
        if 'english/' not in rel and 'Noto Nastaliq Urdu' not in c:
            errs.append(rel + ': Nastaliq font missing')
        if 'Noto Naskh Arabic' not in c:
            errs.append(rel + ': Naskh Arabic font missing')
# hub-link presence
HUB_CHECKS = {
 'ramadan.html': ['jamat-ul-vida.html', 'roza-rakhne-ka-tarika.html'],
 'english/ramadan.html': ['jamat-ul-vida.html', 'roza-rakhne-ka-tarika.html'],
 'namaz-e-juma.html': ['jamat-ul-vida.html'],
 'english/namaz-e-juma.html': ['jamat-ul-vida.html'],
 'duas/index.html': ['roza-rakhne-ka-tarika.html', '40-rabbana-duain.html'],
 'english/duas/index.html': ['roza-rakhne-ka-tarika.html', '40-rabbana-duain.html'],
 'zakat-calculator.html': ['zakat-ke-masail.html'],
 'english/zakat-calculator.html': ['zakat-ke-masail.html'],
 'zakat-ul-fitr.html': ['zakat-ke-masail.html'],
 'english/zakat-ul-fitr.html': ['zakat-ke-masail.html'],
 'chhe-kalme.html': ['iman-e-mufassal-mujmal.html'],
 'english/chhe-kalme.html': ['iman-e-mufassal-mujmal.html'],
 'ayatul-kursi.html': ['iman-e-mufassal-mujmal.html', '40-rabbana-duain.html'],
 'english/ayatul-kursi.html': ['iman-e-mufassal-mujmal.html', '40-rabbana-duain.html'],
 'namaz-ka-tarika.html': ['sajdah-e-tilawat.html'],
 'english/namaz-ka-tarika.html': ['sajdah-e-tilawat.html'],
 'sajdah-e-sahw.html': ['sajdah-e-tilawat.html'],
 'english/sajdah-e-sahw.html': ['sajdah-e-tilawat.html'],
}
for rel, needles in HUB_CHECKS.items():
    c = open(os.path.join(DOCS, rel), encoding='utf-8').read()
    for n in needles:
        if n not in c:
            errs.append(f'{rel}: hub link missing {n}')
s2 = open(upd, encoding='utf-8').read()
for slug in SLUGS:
    for rel in (slug + '.html', 'english/' + slug + '.html'):
        if '"' + rel + '"' not in s2:
            errs.append('scripts/update.py: SITEMAP_STATIC missing ' + rel)
print('VALIDATION ERRORS:', errs if errs else 'NONE — 12 new + 18 edited pages OK')
