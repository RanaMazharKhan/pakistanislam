# -*- coding: utf-8 -*-
"""DEC22 daily run: Salat-ul-Tasbih page pair UR+EN (competitor gap).
Competitor check 22 Dec 2026: UrduPoint/HamariWeb/Darsaal own pages did not surface in
search (same as 21 Dec); seasonal topics next 60 days already covered (Ayyam-e-Beed
23-25 Dec, Shab-e-Meraj night 5-6 Jan, Shaban, Shab-e-Barat expected late Jan, Ramadan
8/9 Feb). Gap: Salat-ul-Tasbih (نمازِ تسبیح) — a standard competitor topic, searched
heavily around Shab-e-Barat and Ramadan; portal had no dedicated page (only a mention
in english/itikaf). All content original wording; Arabic tasbih standard; hadith
grading stated honestly (scholars differ); Hanafi note; no invented rewards.
"""
import json, os, re

ROOT = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(ROOT, 'docs')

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
    if 'hreflang="en"' in t:
        t = sub_once(t, r'<link rel="alternate" hreflang="en" href="[^"]+">',
                     '<link rel="alternate" hreflang="en" href="' + en_url + '">', 'hreflang-en')
    else:
        t = sub_once(t, r'(<link rel="canonical" href="[^"]+">)',
                     r'\1\n<link rel="alternate" hreflang="en" href="' + en_url + '">', 'hreflang-en-add')
    if 'hreflang="ur"' in t:
        t = sub_once(t, r'<link rel="alternate" hreflang="ur" href="[^"]+">',
                     '<link rel="alternate" hreflang="ur" href="' + ur_url + '">', 'hreflang-ur')
    else:
        t = sub_once(t, r'(<link rel="alternate" hreflang="en" href="[^"]+">)',
                     r'\1\n<link rel="alternate" hreflang="ur" href="' + ur_url + '">', 'hreflang-ur-add')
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
    def _tog(m):
        return m.group(1) + target + '"'
    t2, n = re.subn(r'(<a class="[^"]*lang-toggle[^"]*" href=")[^"]+(")', _tog, t, count=1)
    assert n == 1, 'lang-toggle href not found'
    return t2

def set_faq_ld(t, faqs):
    ld = faq_ld(faqs)
    if 'application/ld+json' in t:
        t = sub_once(t, r'<script type="application/ld\+json">.*?</script>', ld, 'faq-ld-replace')
    else:
        t = sub_once(t, r'</head>', ld + '\n</head>', 'faq-ld-insert')
    return t

def replace_card(t, card_html):
    m = re.search(r'(<div class="card">\n)(.*)(\n</div>\n</div>\n<script>)', t, re.S)
    assert m, 'card markers not found'
    return t[:m.start(2)] + card_html + t[m.end(2):]

def replace_tilt(t, tilt_html):
    m = re.search(r'(<div class="tilt">)(.*)(\n</div>\n<footer>)', t, re.S)
    assert m, 'tilt markers not found'
    return t[:m.start(2)] + tilt_html + t[m.end(2):]

def add_css(t, extra):
    return sub_once(t, r'</style>', extra + '\n</style>', 'add-css')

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

DUA_CSS_UR = """.dua{border:1px solid #e7e1cf;border-radius:18px;padding:18px 20px;margin-top:16px;background:#fffdf6}
.dua h3{color:#0a4d3a;font-size:1.12rem}
.arabic{font-family:'Noto Naskh Arabic','Traditional Arabic',serif;font-size:1.45rem;line-height:2.2;color:#14332a;margin-top:8px}
.tarjuma{margin-top:8px;color:#3c4a43}
.src{margin-top:6px;color:#8a7a3a;font-size:.88rem}"""
TABLE_CSS_UR = """table{width:100%;border-collapse:collapse;margin-top:14px;background:#fff;border:1px solid #e7e1cf;border-radius:18px;overflow:hidden}
th,td{padding:11px 12px;text-align:right;border-bottom:1px solid #eee8d6}
th{background:#0a4d3a;color:#fff}
tr:last-child td{border-bottom:none}"""
AR_CSS_EN = """.ar{font-family:'Noto Naskh Arabic','Traditional Arabic',serif;font-size:1.65rem;line-height:2.2;text-align:right;color:#0a4d3a}
.tr{margin-top:8px;color:#3c4a43;font-style:italic}
.src{margin-top:6px;color:#b98a1e;font-size:.85rem;font-weight:700}"""
TABLE_CSS_EN = """table{width:100%;border-collapse:collapse;margin-top:14px;background:#fff;border:1px solid #e7e1cf;border-radius:18px;overflow:hidden}
th,td{padding:11px 12px;text-align:left;border-bottom:1px solid #eee8d6}
th{background:#0a4d3a;color:#fff}
tr:last-child td{border-bottom:none}"""

TASBIH = "سُبْحَانَ اللَّهِ وَالْحَمْدُ لِلَّهِ وَلَا إِلَهَ إِلَّا اللَّهُ وَاللَّهُ أَكْبَرُ"

FAQ_UR = [
    ("نمازِ تسبیح میں کل کتنی تسبیح پڑھی جاتی ہے؟",
     "ہر رکعت میں 75 مرتبہ اور چار رکعات میں کل 300 مرتبہ۔ تسبیح یہ ہے: «سبحان اللہ والحمد للہ ولا الہ الا اللہ واللہ اکبر»۔ ہر رکعت میں ثناء کے بعد 15 مرتبہ اور باقی چھ جگہوں (قراءت کے بعد، رکوع، قومہ، پہلا سجدہ، جلسہ، دوسرا سجدہ) پر 10،10 مرتبہ پڑھی جاتی ہے۔"),
    ("نمازِ تسبیح کب پڑھی جائے؟",
     "اس کا کوئی مقرر وقت نہیں — دن یا رات کسی بھی وقت پڑھی جا سکتی ہے، البتہ مکروہ اوقات (طلوعِ آفتاب، زوال اور غروبِ آفتاب کے وقت) سے بچیں۔ حنفی فقہ میں فجر اور عصر کے بعد نفل پڑھنا بھی مکروہ ہے۔ لوگ عموماً شبِ برات، رمضان اور جمعہ کو پڑھتے ہیں، لیکن کسی خاص رات کے لیے اس کا ثبوت نہیں — یہ عام نفل نماز ہے۔"),
    ("کیا نمازِ تسبیح کی حدیث صحیح ہے؟",
     "یہ روایت سنن ابی داؤد، جامع ترمذی اور سنن ابن ماجہ میں آئی ہے کہ نبی کریم ﷺ نے یہ نماز اپنے چچا حضرت عباس رضی اللہ عنہ کو سکھائی۔ محدثین میں اس کی سند پر اختلاف ہے: بعض نے اسے ضعیف کہا اور بعض نے متعدد طرق کی وجہ سے حسن قرار دیا۔ اسی لیے بہت سے علماء اسے کبھی کبھار پڑھنے کی اجازت دیتے ہیں، لیکن اسے فرض، واجب یا کسی خاص رات کی مقررہ سنت سمجھنا درست نہیں۔"),
    ("کیا نمازِ تسبیح جماعت کے ساتھ پڑھی جا سکتی ہے؟",
     "بہتر یہی ہے کہ اکیلے پڑھی جائے، کیونکہ یہ نفل نماز ہے اور نفل کی جماعت کا باقاعدہ اہتمام حنفی فقہ میں مکروہ بتایا گیا ہے۔ گھر میں یا مسجد میں انفرادی طور پر پڑھنا ہی عام معمول ہے۔"),
]
FAQ_EN = [
    ("How many times is the tasbih recited in Salat-ul-Tasbih?",
     "75 times in each rak'ah and 300 times in total across the four rak'ahs. The tasbih is: \"Subhanallah walhamdulillah wa la ilaha illallah wallahu akbar\" (Glory be to Allah, all praise is for Allah, there is no god but Allah, and Allah is the Greatest). In each rak'ah it is recited 15 times after the Sana, and 10 times at each of the other six places: after the recitation, in ruku, in qawmah, in the first prostration, in the sitting between prostrations, and in the second prostration."),
    ("When should Salat-ul-Tasbih be prayed?",
     "It has no fixed time — it can be prayed at any time of day or night, except the disliked (makruh) times at sunrise, at zawal (midday) and at sunset. In the Hanafi school, voluntary prayers after Fajr and after Asr are also disliked. People commonly pray it on Shab-e-Barat, in Ramadan and on Fridays, but it is not established for any specific night — it is a general voluntary prayer."),
    ("Is the hadith of Salat-ul-Tasbih authentic?",
     "The narration appears in Sunan Abi Dawud, Jami at-Tirmidhi and Sunan Ibn Majah: the Prophet ﷺ taught this prayer to his uncle, Abbas (may Allah be pleased with him). Hadith scholars differ over its chain — some graded it weak, others graded it hasan because of its multiple routes. That is why many scholars permit praying it occasionally, while it should not be treated as obligatory or as a fixed Sunnah of any particular night."),
    ("Can Salat-ul-Tasbih be prayed in congregation?",
     "It is better prayed individually, because it is a voluntary (nafl) prayer, and organising a regular congregation for nafl prayers is regarded as disliked in the Hanafi school. Praying it alone, at home or in the mosque, is the usual practice."),
]

# --- UR page ---
tpl = open(os.path.join(DOCS, 'zakat-ul-fitr.html'), encoding='utf-8').read()
if '.dua{' not in tpl:
    tpl = add_css(tpl, DUA_CSS_UR)
if 'th,td' not in tpl:
    tpl = add_css(tpl, TABLE_CSS_UR)
t = head_common(tpl,
    "نمازِ تسبیح کا طریقہ — چار رکعت، 300 تسبیح | پاکستان اسلام پورٹل",
    "نمازِ تسبیح پڑھنے کا مکمل طریقہ: چار رکعت، ہر رکعت میں 75 مرتبہ تسبیح کی ترتیب، تسبیح کے الفاظ و ترجمہ، مناسب وقت اور حدیث کی حیثیت — مکمل رہنمائی۔",
    "https://pakistanislam.tech/salat-ul-tasbih.html",
    "https://pakistanislam.tech/english/salat-ul-tasbih.html",
    "https://pakistanislam.tech/salat-ul-tasbih.html")
t = set_faq_ld(t, FAQ_UR)
card = """<h1>📿 نمازِ تسبیح کا طریقہ — چار رکعت، 300 تسبیح</h1>
<p>نمازِ تسبیح چار رکعت نفل نماز ہے جس میں ایک خاص تسبیح ہر رکعت میں 75 مرتبہ، یعنی کل 300 مرتبہ پڑھی جاتی ہے۔ روایت ہے کہ نبی کریم ﷺ نے یہ نماز اپنے چچا حضرت عباس رضی اللہ عنہ کو سکھائی اور فرمایا کہ اگر ہو سکے تو روزانہ، ورنہ ہفتے میں ایک بار، ورنہ مہینے میں ایک بار، ورنہ سال میں ایک بار، ورنہ زندگی میں ایک بار ضرور پڑھو (سنن ابی داؤد، جامع ترمذی، سنن ابن ماجہ)۔ اس روایت کی سند پر محدثین میں اختلاف ہے — تفصیل نیچے دی گئی ہے۔</p>
<div class="dua"><h3>تسبیح کے الفاظ</h3><div class="arabic">""" + TASBIH + """</div>
<div class="tarjuma">ترجمہ: اللہ پاک ہے، تمام تعریفیں اللہ کے لیے ہیں، اللہ کے سوا کوئی معبود نہیں اور اللہ سب سے بڑا ہے۔</div>
<div class="src">یہی تسبیح پوری نماز میں 300 مرتبہ پڑھی جاتی ہے۔</div></div>
<h2>ہر رکعت میں 75 تسبیح کی ترتیب</h2>
<table>
<tr><th>جگہ</th><th>تعداد</th></tr>
<tr><td>ثناء کے بعد (قراءت سے پہلے)</td><td>15 مرتبہ</td></tr>
<tr><td>سورۃ الفاتحہ اور سورت کے بعد، کھڑے کھڑے</td><td>10 مرتبہ</td></tr>
<tr><td>رکوع میں (سبحان ربی العظیم کے بعد)</td><td>10 مرتبہ</td></tr>
<tr><td>قومے میں (سمع اللہ لمن حمدہ کے بعد کھڑے ہو کر)</td><td>10 مرتبہ</td></tr>
<tr><td>پہلے سجدے میں (سبحان ربی الاعلیٰ کے بعد)</td><td>10 مرتبہ</td></tr>
<tr><td>جلسے میں (دو سجدوں کے درمیان بیٹھ کر)</td><td>10 مرتبہ</td></tr>
<tr><td>دوسرے سجدے میں</td><td>10 مرتبہ</td></tr>
<tr><td><b>کل فی رکعت</b></td><td><b>75 مرتبہ</b></td></tr>
</table>
<h2>مرحلہ بہ مرحلہ طریقہ</h2>
<p><b>نیت:</b> دل میں نمازِ تسبیح کی نیت کر کے تکبیرِ تحریمہ کہیں اور ہاتھ باندھ لیں۔ ثناء پڑھ کر اوپر والی تسبیح 15 مرتبہ پڑھیں۔</p>
<p><b>قراءت:</b> اعوذ باللہ، بسم اللہ، سورۃ الفاتحہ اور کوئی سورت پڑھیں، پھر کھڑے کھڑے تسبیح 10 مرتبہ پڑھیں۔</p>
<p><b>رکوع و قومہ:</b> رکوع میں «سبحان ربی العظیم» کے بعد تسبیح 10 مرتبہ، پھر «سمع اللہ لمن حمدہ» کہہ کر کھڑے ہوں اور تسبیح 10 مرتبہ پڑھیں۔</p>
<p><b>سجدے:</b> پہلے سجدے میں «سبحان ربی الاعلیٰ» کے بعد تسبیح 10 مرتبہ، جلسے میں بیٹھ کر 10 مرتبہ اور دوسرے سجدے میں 10 مرتبہ پڑھیں۔ یوں ایک رکعت میں 75 تسبیح مکمل ہو گئی۔</p>
<p><b>باقی رکعات:</b> دوسری، تیسری اور چوتھی رکعت بھی اسی ترتیب سے پڑھیں۔ دو رکعت کے بعد قعدے میں صرف التحیات پڑھ کر کھڑے ہو جائیں (اگر چار رکعت ایک سلام سے پڑھ رہے ہوں)۔ آخری قعدے میں التحیات، درودِ ابراہیمی اور دعا پڑھ کر سلام پھیریں۔ چار رکعت دو سلام سے (2+2) بھی پڑھی جا سکتی ہیں — دونوں صورتیں علماء نے بیان کی ہیں۔</p>
<p>گنتی کے لیے انگلیوں کے پوروں پر شمار کرنا بہتر ہے؛ تسبیح دانے ہاتھ میں رکھنے سے نماز کی ہیئت متاثر ہو سکتی ہے۔ اگر کسی جگہ گنتی بھول جائیں تو اگلی جگہ پوری کر لیں، نماز دوبارہ پڑھنے کی ضرورت نہیں۔</p>
<h2>وقت اور موقع</h2>
<p>اس نماز کا کوئی مقرر وقت نہیں۔ مکروہ اوقات — طلوعِ آفتاب، زوال اور غروبِ آفتاب — میں نہ پڑھیں؛ حنفی فقہ میں فجر اور عصر کے بعد نفل بھی مکروہ ہے۔ پاکستان میں لوگ اسے عموماً <a href="shab-e-barat.html">شبِ برات</a>، رمضان کی راتوں اور جمعہ کو پڑھتے ہیں، لیکن یاد رہے کہ کسی خاص رات کے لیے اس کا الگ ثبوت نہیں — یہ عام نفل نماز ہے، جب چاہیں پڑھ سکتے ہیں۔ شبِ برات 1448ھ کی رات متوقع طور پر جنوری 2027 کے آخری حصے میں آئے گی؛ حتمی تاریخ مرکزی رویتِ ہلال کمیٹی کے اعلان سے طے ہوگی۔</p>
<h2>حدیث کی حیثیت — دیانت دارانہ وضاحت</h2>
<p>یہ روایت سنن ابی داؤد، جامع ترمذی اور سنن ابن ماجہ میں مختلف سندوں سے آئی ہے۔ محدثین میں اس پر اختلاف ہے: بعض نے سند کو ضعیف کہا، جبکہ بعض نے متعدد طرق کی بنا پر اسے حسن قرار دیا۔ اسی بنا پر بہت سے علماء — خصوصاً حنفی علماء — اسے کبھی کبھار پڑھنے کو جائز اور مستحب سمجھتے ہیں، بشرطیکہ اسے فرض، واجب یا کسی خاص رات کی مقررہ سنت نہ سمجھا جائے۔ جو شخص اس اختلاف کی وجہ سے نہ پڑھے، اس پر بھی کوئی ملامت نہیں۔ اصل اہمیت فرائض کی پابندی اور <a href="tahajjud.html">تہجد</a> جیسی ثابت شدہ نوافل کی ہے۔</p>
<h2>اکثر پوچھے جانے والے سوالات</h2>
""" + faq_visible(FAQ_UR) + """
<h2>مزید دیکھیں</h2>
<div class="links"><a href="shab-e-barat.html">شبِ برات</a><a href="tahajjud.html">نمازِ تہجد</a><a href="namaz-ka-tarika.html">نماز پڑھنے کا طریقہ</a><a href="index.html">آج کی نماز کے اوقات</a></div>
<p style="margin-top:14px;color:#5b6b63">نوٹ: یہ رہنمائی حنفی فقہ کے مطابق ہے، جو پاکستان میں عام ہے۔</p>"""
write(os.path.join(DOCS, 'salat-ul-tasbih.html'), replace_card(t, card))

# --- EN page ---
tpl = open(os.path.join(DOCS, 'english', 'zakat-ul-fitr.html'), encoding='utf-8').read()
if '.ar{' not in tpl:
    tpl = add_css(tpl, AR_CSS_EN)
if 'th,td' not in tpl:
    tpl = add_css(tpl, TABLE_CSS_EN)
t = head_common(tpl,
    "Salat-ul-Tasbih — How to Pray Four Rak'ahs with 300 Tasbih | Pakistan Islam Portal",
    "How to pray Salat-ul-Tasbih: four rak'ahs, the 75-times-per-rak'ah order of the tasbih, its words and meaning, suitable times and the status of its hadith — a complete guide.",
    "https://pakistanislam.tech/english/salat-ul-tasbih.html",
    "https://pakistanislam.tech/english/salat-ul-tasbih.html",
    "https://pakistanislam.tech/salat-ul-tasbih.html")
t = set_faq_ld(t, FAQ_EN)
tilt = """<h1>📿 Salat-ul-Tasbih — Four Rak'ahs, 300 Tasbih</h1>
<p>Salat-ul-Tasbih is a voluntary prayer of four rak'ahs in which a particular tasbih is recited 75 times in each rak'ah — 300 times in total. It is narrated that the Prophet ﷺ taught this prayer to his uncle, Abbas (may Allah be pleased with him), and said that if possible it should be prayed daily, otherwise once a week, otherwise once a month, otherwise once a year, otherwise once in a lifetime (Sunan Abi Dawud, Jami at-Tirmidhi, Sunan Ibn Majah). Hadith scholars differ over the chain of this narration — see the explanation below.</p>
<div class="ar">""" + TASBIH + """</div>
<p class="tr">Subhanallah walhamdulillah wa la ilaha illallah wallahu akbar — Glory be to Allah, all praise is for Allah, there is no god but Allah, and Allah is the Greatest.</p>
<p class="src">This tasbih is recited 300 times through the whole prayer.</p>
<h2>The order of 75 tasbih in each rak'ah</h2>
<table>
<tr><th>Place</th><th>Count</th></tr>
<tr><td>After the Sana (before the recitation)</td><td>15 times</td></tr>
<tr><td>After Surah Al-Fatiha and the surah, still standing</td><td>10 times</td></tr>
<tr><td>In ruku (after Subhana Rabbiyal Azeem)</td><td>10 times</td></tr>
<tr><td>In qawmah (standing after Sami Allahu liman hamidah)</td><td>10 times</td></tr>
<tr><td>In the first prostration (after Subhana Rabbiyal A'la)</td><td>10 times</td></tr>
<tr><td>In the sitting between the two prostrations</td><td>10 times</td></tr>
<tr><td>In the second prostration</td><td>10 times</td></tr>
<tr><td><b>Total per rak'ah</b></td><td><b>75 times</b></td></tr>
</table>
<h2>Step by step</h2>
<p><b>Intention:</b> intend Salat-ul-Tasbih in the heart, say the opening takbeer and fold the hands. Recite the Sana, then the tasbih above 15 times.</p>
<p><b>Recitation:</b> recite A'udhu billah, Bismillah, Surah Al-Fatiha and another surah, then, still standing, recite the tasbih 10 times.</p>
<p><b>Ruku and qawmah:</b> in ruku, after Subhana Rabbiyal Azeem, recite the tasbih 10 times; then stand saying Sami Allahu liman hamidah and recite it 10 times.</p>
<p><b>Prostrations:</b> in the first prostration, after Subhana Rabbiyal A'la, recite the tasbih 10 times; sitting between the prostrations, 10 times; and in the second prostration, 10 times. That completes 75 in one rak'ah.</p>
<p><b>Remaining rak'ahs:</b> pray the second, third and fourth rak'ahs in the same order. After two rak'ahs, sit and recite only the Tashahhud, then stand (if praying four rak'ahs with one salam). In the final sitting, recite the Tashahhud, Durood-e-Ibrahimi and a dua, then give salam. The four rak'ahs may also be prayed with two salams (2+2) — scholars have mentioned both ways.</p>
<p>Count on the fingertips; holding prayer beads can disturb the posture of the prayer. If you lose count at one place, make it up at the next — there is no need to repeat the prayer.</p>
<h2>Time and occasion</h2>
<p>This prayer has no fixed time. Avoid the disliked times — sunrise, zawal (midday) and sunset; in the Hanafi school, voluntary prayers after Fajr and after Asr are also disliked. In Pakistan people commonly pray it on <a href="/english/shab-e-barat.html">Shab-e-Barat</a>, on Ramadan nights and on Fridays, but it is not specifically established for any particular night — it is a general voluntary prayer that may be prayed whenever one wishes. The night of Shab-e-Barat 1448 AH is expected in the last part of January 2027; the final date will be set by the Central Ruet-e-Hilal Committee's announcement.</p>
<h2>The status of the hadith — an honest note</h2>
<p>The narration appears in Sunan Abi Dawud, Jami at-Tirmidhi and Sunan Ibn Majah through several chains. Hadith scholars differ over it: some graded the chain weak, while others graded it hasan because of its multiple routes. On that basis many scholars — especially Hanafi scholars — regard praying it occasionally as permissible and recommended, provided it is not treated as obligatory or as a fixed Sunnah of a particular night. Someone who leaves it because of this disagreement is not to be blamed. What matters most is guarding the obligatory prayers and established voluntary prayers such as <a href="/english/tahajjud.html">Tahajjud</a>.</p>
<h2>Frequently asked questions</h2>
""" + faq_visible_en(FAQ_EN) + """
<h2>See also</h2>
<div class="links"><a href="/english/shab-e-barat.html">Shab-e-Barat</a><a href="/english/tahajjud.html">Tahajjud Prayer</a><a href="/english/namaz-ka-tarika.html">How to Pray Salah</a><a href="/english/">Today's Prayer Times</a></div>
<p style="margin-top:14px;color:#5b6b63">Note: This guide follows the Hanafi school, which is common in Pakistan.</p>"""
write(os.path.join(DOCS, 'english', 'salat-ul-tasbih.html'), replace_tilt(t, tilt))

# --- hub links ---
patch_file(os.path.join(DOCS, 'namaz-ka-tarika.html'),
           '<a href="witr-namaz.html">وتر کی نماز</a>',
           '<a href="salat-ul-tasbih.html">نمازِ تسبیح</a>')
patch_file(os.path.join(DOCS, 'english', 'namaz-ka-tarika.html'),
           '<a href="/english/witr-namaz.html">Witr Prayer</a>',
           '<a href="/english/salat-ul-tasbih.html">Salat-ul-Tasbih</a>')
patch_file(os.path.join(DOCS, 'shab-e-barat.html'),
           '<a href="shaban.html">شعبان 1448</a>',
           '<a href="salat-ul-tasbih.html">نمازِ تسبیح کا طریقہ</a>')
patch_file(os.path.join(DOCS, 'english', 'shab-e-barat.html'),
           '<a href="/english/shaban.html">Sha\'ban 1448</a>',
           '<a href="/english/salat-ul-tasbih.html">Salat-ul-Tasbih</a>')

# --- SITEMAP_STATIC ---
upd = os.path.join(ROOT, 'scripts', 'update.py')
s = open(upd, encoding='utf-8').read()
if '"salat-ul-tasbih.html"' not in s:
    anchor = '    "witr-namaz.html",'
    assert s.count(anchor) == 1, 'sitemap anchor not found'
    s = s.replace(anchor, anchor + '\n    "salat-ul-tasbih.html",\n    "english/salat-ul-tasbih.html",', 1)
    write(upd, s)
else:
    print('SKIP (already present): scripts/update.py SITEMAP_STATIC')

# --- validation ---
NEW = {'salat-ul-tasbih.html': FAQ_UR, 'english/salat-ul-tasbih.html': FAQ_EN}
EDITED = ['namaz-ka-tarika.html', 'english/namaz-ka-tarika.html',
          'shab-e-barat.html', 'english/shab-e-barat.html']
errs = []
for rel in list(NEW) + EDITED:
    c = open(os.path.join(DOCS, rel), encoding='utf-8').read()
    if '{{' in c:
        errs.append(rel + ': template leftover')
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', c, re.S)
    if not m:
        errs.append(rel + ': no JSON-LD'); continue
    try:
        ld = json.loads(m.group(1))
    except Exception as e:
        errs.append(rel + ': JSON-LD parse fail ' + str(e)); continue
    for ent in ld.get('mainEntity', []):
        q = ent.get('name', ''); a = ent.get('acceptedAnswer', {}).get('text', '')
        # visible check: q/a appear outside the JSON-LD block too
        body = c[:m.start()] + c[m.end():]
        if q not in body or a not in body:
            errs.append(rel + ': schema FAQ not visible: ' + q[:40])
    for tag in ('div', 'table', 'p'):
        if c.count(f'<{tag}') != c.count(f'</{tag}>'):
            errs.append(f"{rel}: <{tag}> imbalance {c.count('<'+tag)} vs {c.count('</'+tag+'>')}")
for rel, faqs in NEW.items():
    c = open(os.path.join(DOCS, rel), encoding='utf-8').read()
    if 'https://pakistanislam.tech/' + rel not in c:
        errs.append(rel + ': canonical missing')
    if 'lang-toggle' not in c or 'hreflang="en"' not in c or 'hreflang="ur"' not in c:
        errs.append(rel + ': toggle/hreflang missing')
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', c, re.S)
    ents = json.loads(m.group(1)).get('mainEntity', [])
    if len(ents) != len(faqs):
        errs.append(f"{rel}: schema FAQs {len(ents)} != {len(faqs)}")
    if 'Noto Nastaliq Urdu' not in c and 'english/' not in rel:
        errs.append(rel + ': Nastaliq font missing')
print('VALIDATION ERRORS:', errs if errs else 'NONE — 2 new + 4 edited pages OK')
