# -*- coding: utf-8 -*-
"""DEC27 daily run: Tayammum (تیمم کا طریقہ) page pair UR+EN (competitor gap).
Competitor check 27 Dec 2026: rotation/Cluster P complete, no new GSC export;
seasonal next 60 days covered (Shab-e-Meraj night 5-6 Jan, Shaban crescent
8 Jan evening expected, Shab-e-Barat 23-24 Jan, Ramadan 8/9 Feb; HamariWeb
Shab-e-Meraj page surfaced, ours covers it). Tayammum is a standard
heavily-searched purification topic (dedicated guides surfaced in search;
UrduPoint/HamariWeb/Darsaal own pages did not) and our site had no dedicated
page (only Quran/Hadith text mentions). Seasonal sweep: home templates
ticker/cards/FAQ already past-worded for Rajab Ayyam-e-Beed (23-25 Dec),
next White Days Sha'ban late Jan; no expired present-tense line found.
All content original; Hanafi main line with honest note on school differences
(one strike/wrists vs two strikes/elbows; Ja'fari forehead method)."""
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
    t2, n = re.subn(r'(<a class="[^"]*lang-toggle[^"]*" href=")[^"]+(")',
                    lambda m: m.group(1) + target + '"', t, count=1)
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

TABLE_CSS_UR = """table{width:100%;border-collapse:collapse;margin-top:14px;background:#fff;border:1px solid #e7e1cf;border-radius:18px;overflow:hidden}
th,td{padding:11px 12px;text-align:right;border-bottom:1px solid #eee8d6}
th{background:#0a4d3a;color:#fff}
tr:last-child td{border-bottom:none}
.arabic{font-family:'Noto Naskh Arabic','Traditional Arabic',serif;font-size:1.45rem;line-height:2.2;color:#14332a;margin-top:8px}"""
TABLE_CSS_EN = """table{width:100%;border-collapse:collapse;margin-top:14px;background:#fff;border:1px solid #e7e1cf;border-radius:18px;overflow:hidden}
th,td{padding:11px 12px;text-align:left;border-bottom:1px solid #eee8d6}
th{background:#0a4d3a;color:#fff}
tr:last-child td{border-bottom:none}
.ar{font-family:'Noto Naskh Arabic','Traditional Arabic',serif;font-size:1.65rem;line-height:2.2;text-align:right;color:#0a4d3a}"""

FAQ_UR = [
    ("تیمم کب جائز ہوتا ہے؟",
     "تیمم اس وقت جائز ہوتا ہے جب پانی موجود نہ ہو یا پانی استعمال کرنا ممکن نہ ہو — مثلاً پانی تقریباً ایک میل یا اس سے زیادہ دور ہو، بیماری میں پانی کے استعمال سے مرض بڑھنے یا دیر سے ٹھیک ہونے کا غالب گمان ہو، شدید سردی میں گرم پانی کا انتظام نہ ہو اور جان یا عضو کو نقصان کا خوف ہو، یا پانی اتنا کم ہو کہ پینے کے لیے درکار ہو۔ اگر پانی قریب موجود ہو اور استعمال میں کوئی عذر نہ ہو تو تیمم جائز نہیں، وضو یا غسل ہی کرنا ہوگا۔"),
    ("تیمم کا طریقہ کیا ہے؟",
     "حنفی طریقہ یہ ہے: پاکی کی نیت کر کے بسم اللہ پڑھیں، دونوں ہتھیلیاں انگلیاں کشادہ کر کے پاک مٹی یا زمین کی جنس کی کسی چیز پر ماریں، زائد گرد جھاڑ کر سارے چہرے کا مسح کریں کہ کوئی جگہ رہ نہ جائے، پھر دوسری بار ہاتھ مٹی پر مار کر دونوں ہاتھوں کا کہنیوں سمیت مسح کریں اور انگلیوں کا خلال کریں۔ یہی طریقہ وضو اور غسل دونوں کے بدلے ہے؛ تیمم میں سر اور پاؤں کا مسح نہیں ہوتا۔"),
    ("کن چیزوں سے تیمم ہو سکتا ہے؟",
     "حنفی فقہ میں تیمم پاک مٹی اور زمین کی جنس کی ہر چیز سے ہو سکتا ہے — مٹی، ریت، پتھر، اینٹ، چونا اور مٹی کی دیوار وغیرہ، چاہے ان پر گرد ہو یا نہ ہو۔ لکڑی، لوہا، شیشہ اور پلاسٹک زمین کی جنس نہیں، ان سے تیمم نہیں ہوتا؛ البتہ اگر ان پر اتنی گرد ہو کہ ہاتھ مارنے سے گرد لگ جائے تو اس گرد سے تیمم ہو جائے گا۔ جس چیز سے تیمم کیا جائے اس کا پاک ہونا شرط ہے۔"),
    ("تیمم کب ٹوٹ جاتا ہے اور ایک تیمم سے کتنی نمازیں پڑھ سکتے ہیں؟",
     "تیمم ان تمام چیزوں سے ٹوٹ جاتا ہے جن سے وضو ٹوٹتا ہے، اور پانی کے استعمال پر قادر ہو جانے سے بھی ٹوٹ جاتا ہے — پانی مل جائے یا بیماری کا عذر ختم ہو جائے تو وضو یا غسل کرنا ہوگا۔ حنفی فقہ میں ایک تیمم سے، جب تک تیمم نہ ٹوٹے، فرض اور نفل جتنی چاہیں نمازیں پڑھ سکتے ہیں؛ ہر نماز کے لیے نیا تیمم ضروری نہیں۔ البتہ بعض دوسرے مسالک میں ہر فرض نماز کے لیے نیا تیمم کیا جاتا ہے، اپنے مسلک کے مطابق عمل کریں۔"),
]
FAQ_EN = [
    ("When is tayammum allowed?",
     "Tayammum is allowed when water is not available or cannot be used — for example, water is about a mile or more away, using water in illness is likely to worsen the illness or delay recovery, there is severe cold with no way to warm water and a real fear of harm, or the water at hand is so little that it is needed for drinking. If water is nearby and there is no excuse preventing its use, tayammum is not allowed; wudu or ghusl must be performed instead."),
    ("How is tayammum performed?",
     "The Hanafi method is: make the intention of purification and say Bismillah, strike both palms with fingers spread on clean earth or anything of the earth, shake off the excess dust and wipe the whole face so no part is left out, then strike the earth a second time and wipe both arms including the elbows, running the fingers between each other. The same method replaces both wudu and ghusl; the head and feet are not wiped in tayammum."),
    ("What can tayammum be performed with?",
     "In Hanafi fiqh, tayammum can be performed with clean earth and anything of the genus of the earth — soil, sand, stone, brick, lime and a mud wall, whether or not there is dust on them. Wood, iron, glass and plastic are not of the earth, so tayammum cannot be done with them; however, if they carry enough dust that striking them picks up dust, tayammum with that dust is valid. Whatever is used must be clean (tahir)."),
    ("What breaks tayammum, and how many prayers can be prayed with one tayammum?",
     "Tayammum is broken by everything that breaks wudu, and also by becoming able to use water — once water is found or the excuse of illness ends, wudu or ghusl must be performed. In Hanafi fiqh, with one tayammum you may pray as many obligatory and voluntary prayers as you wish until the tayammum breaks; a fresh tayammum for every prayer is not required. In some other schools a fresh tayammum is made for each obligatory prayer, so follow your own school."),
]

# --- UR page ---
tpl = open(os.path.join(DOCS, 'zakat-ul-fitr.html'), encoding='utf-8').read()
if 'table{' not in tpl:
    tpl = add_css(tpl, TABLE_CSS_UR)
t = head_common(tpl,
    "تیمم کا طریقہ — کب جائز ہے، فرائض اور مسائل | پاکستان اسلام پورٹل",
    "پانی نہ ملے یا استعمال نہ کر سکیں تو تیمم کی مکمل رہنمائی: تیمم کب جائز ہوتا ہے، مرحلہ وار طریقہ، کن چیزوں سے تیمم ہوتا ہے، تیمم کب ٹوٹتا ہے اور ایک تیمم سے کتنی نمازیں پڑھ سکتے ہیں — حنفی فقہ کے مطابق۔",
    "https://pakistanislam.tech/tayammum.html",
    "https://pakistanislam.tech/english/tayammum.html",
    "https://pakistanislam.tech/tayammum.html")
t = set_faq_ld(t, FAQ_UR)
card = """<h1>🏜️ تیمم کا طریقہ — پانی نہ ملے تو پاکی</h1>
<p>اسلام نے نماز کے لیے پاکی کو شرط رکھا ہے، لیکن جہاں پانی نہ ملے یا پانی کا استعمال ممکن نہ ہو وہاں <b>تیمم</b> کی رخصت دی ہے — پاک مٹی سے چہرے اور ہاتھوں کا مسح کر کے نماز پڑھ لی جائے۔ یہ صفحہ حنفی فقہ کے مطابق بتاتا ہے کہ تیمم کب جائز ہوتا ہے، اس کا طریقہ کیا ہے اور کن باتوں سے ٹوٹ جاتا ہے۔</p>
<h2>تیمم کی بنیاد قرآن و حدیث میں</h2>
<p>اللہ تعالیٰ کا ارشاد ہے:</p>
<p class="arabic" dir="rtl" lang="ar">فَلَمْ تَجِدُوا مَاءً فَتَيَمَّمُوا صَعِيدًا طَيِّبًا فَامْسَحُوا بِوُجُوهِكُمْ وَأَيْدِيكُمْ مِنْهُ</p>
<p>”پھر تم پانی نہ پاؤ تو پاک زمین سے تیمم کر لو، اپنے چہروں اور ہاتھوں پر اس سے مسح کر لو“ (سورۃ المائدہ: 6)۔ حضرت عمار بن یاسر رضی اللہ عنہ کو سفر میں غسل کی حاجت ہوئی اور پانی نہ ملا تو نبی ﷺ نے انہیں تیمم سکھایا: زمین پر ہاتھ مار کر چہرے اور ہاتھوں کا مسح (صحیح بخاری 338، صحیح مسلم 368)۔ ایک اور روایت میں ہے کہ آپ ﷺ نے فرمایا: ”پاک مٹی مسلمان کے لیے وضو کا کام دیتی ہے، چاہے دس سال پانی نہ ملے“ (سنن ابی داؤد، جامع ترمذی)۔</p>
<h2>تیمم کب جائز ہوتا ہے؟</h2>
<table><tr><th>صورت</th><th>حکم</th></tr>
<tr><td>پانی تقریباً ایک میل یا اس سے زیادہ دور ہو</td><td>تیمم جائز ہے؛ قریب ہونے کا گمان ہو تو پہلے تلاش کر لینا چاہیے</td></tr>
<tr><td>بیماری میں پانی استعمال کرنے سے مرض بڑھنے یا دیر سے ٹھیک ہونے کا غالب گمان ہو</td><td>تیمم جائز ہے — یہ گمان تجربے یا معتبر طبیب کی رائے سے ہو</td></tr>
<tr><td>شدید سردی ہو، گرم پانی کا انتظام نہ ہو اور جان یا عضو کے نقصان کا خوف ہو</td><td>تیمم جائز ہے؛ گرم پانی مل سکے تو وضو/غسل ہی ہوگا</td></tr>
<tr><td>پانی اتنا کم ہو کہ پینے کے لیے درکار ہو</td><td>پانی پینے کے لیے رکھ کر تیمم کر لیں</td></tr>
<tr><td>پانی تک پہنچنے میں جان، مال یا عزت کا خطرہ ہو</td><td>تیمم جائز ہے</td></tr>
<tr><td>جنازہ یا عید کی نماز فوت ہونے کا خوف ہو اور وضو کرنے جائیں تو نماز نکل جائے</td><td>حنفی فقہ میں تیمم کر کے شامل ہو سکتے ہیں (ولی کے علاوہ کے لیے)؛ پانچ وقت کی نماز کے لیے یہ عذر نہیں</td></tr>
<tr><td>پانی قریب موجود ہو اور کوئی عذر نہ ہو</td><td>تیمم جائز نہیں — <a href="wuzu.html">وضو</a> یا <a href="ghusl.html">غسل</a> ہی کرنا ہوگا</td></tr></table>
<h2>تیمم کا مرحلہ وار طریقہ</h2>
<p>1. دل میں <b>پاکی حاصل کرنے کی نیت</b> کریں کہ یہ تیمم وضو یا غسل کے بدلے ہے۔<br>
2. <b>بسم اللہ</b> پڑھ کر دونوں ہتھیلیاں انگلیاں کشادہ کر کے پاک مٹی یا زمین کی جنس کی کسی چیز پر ماریں، ہاتھ آگے پیچھے کر کے زائد گرد جھاڑ لیں۔<br>
3. دونوں ہاتھوں سے <b>سارے چہرے کا مسح</b> کریں — پیشانی سے ٹھوڑی تک اور ایک کان سے دوسرے کان تک، کوئی جگہ رہ نہ جائے؛ داڑھی کا خلال بھی کریں۔<br>
4. دوسری بار اسی طرح <b>ہاتھ مٹی پر ماریں</b> اور گرد جھاڑیں۔<br>
5. پہلے دائیں پھر بائیں ہاتھ کا <b>کہنیوں سمیت مسح</b> کریں — انگلیوں کے سروں سے کہنی تک کوئی جگہ رہ نہ جائے، انگلیوں کا خلال کریں اور انگوٹھوں کا مسح بھی کریں۔</p>
<p>تیمم میں سر کا مسح اور پاؤں دھونا نہیں ہوتا۔ یہی ایک طریقہ <b>وضو اور غسل دونوں</b> کے بدلے ہے — جنابت کی حالت میں بھی یہی تیمم کافی ہے، پورے بدن پر مٹی ملنا ضروری نہیں۔ نماز کا مکمل طریقہ <a href="namaz-ka-tarika.html">نماز پڑھنے کا طریقہ</a> صفحے پر دیکھیں۔</p>
<h2>تیمم کے فرائض، شرائط اور سنتیں</h2>
<p><b>فرائض تین ہیں:</b> (1) نیت کرنا، (2) ایک بار ہاتھ مار کر سارے چہرے کا مسح، (3) دوسری بار ہاتھ مار کر دونوں ہاتھوں کا کہنیوں سمیت مسح۔ <b>شرائط:</b> جس چیز سے تیمم ہو وہ پاک ہو اور زمین کی جنس سے ہو، مسح کم از کم تین انگلیوں سے ہو، اور پانی کا عذر موجود ہو۔ <b>سنتیں:</b> بسم اللہ پڑھنا، ہتھیلیوں کی طرف سے ہاتھ مارنا، انگلیاں کشادہ رکھنا، ہاتھ آگے پیچھے کرنا، گرد جھاڑنا، ترتیب (پہلے چہرہ پھر دایاں پھر بایاں ہاتھ) اور پے درپے کرنا۔</p>
<h2>کن چیزوں سے تیمم ہو سکتا ہے؟</h2>
<p>حنفی فقہ میں تیمم <b>زمین کی جنس</b> کی ہر پاک چیز سے ہو سکتا ہے: مٹی، ریت، پتھر، اینٹ، چونا، مٹی یا اینٹ کی دیوار — گرد ہو یا نہ ہو۔ لکڑی، لوہا، شیشہ، پلاسٹک اور کپڑا زمین کی جنس نہیں؛ ان پر اتنی گرد ہو کہ ہاتھ مارنے سے گرد لگ جائے تو اس گرد سے تیمم ہو جائے گا، ورنہ نہیں۔ سفر میں سہولت کے لیے پاک مٹی کی چھوٹی تھیلی یا مٹی کا ڈھیلا ساتھ رکھا جا سکتا ہے۔</p>
<h2>تیمم کب ٹوٹ جاتا ہے؟</h2>
<p>تیمم ان تمام چیزوں سے ٹوٹ جاتا ہے جن سے وضو ٹوٹتا ہے۔ اس کے علاوہ <b>پانی کے استعمال پر قادر ہو جانا</b> بھی تیمم توڑ دیتا ہے — پانی مل جائے یا بیماری کا عذر ختم ہو جائے تو وضو یا غسل کرنا ہوگا۔ اگر نماز کے دوران پانی مل جائے اور استعمال ممکن ہو تو حنفی فقہ میں تیمم ٹوٹ جاتا ہے اور نماز وضو کر کے دوبارہ پڑھنی ہوگی۔ حنفی فقہ میں <b>ایک تیمم سے</b> جب تک نہ ٹوٹے فرض و نفل جتنی چاہیں نمازیں پڑھ سکتے ہیں اور قرآن بھی پڑھ سکتے ہیں۔</p>
<h2>مسالک کا اختلاف — ایک نوٹ</h2>
<p>اوپر والا طریقہ (دو بار ہاتھ مارنا، کہنیوں تک مسح) حنفی اور شافعی فقہ کا ہے۔ بعض دوسرے مسالک حضرت عمار رضی اللہ عنہ کی حدیث کی بنیاد پر ایک بار ہاتھ مار کر چہرے اور ہاتھوں کا گٹوں تک مسح کرتے ہیں۔ جعفری فقہ میں ایک بار ہاتھ مار کر پیشانی اور دونوں ہاتھوں کی پشت کا مسح کیا جاتا ہے۔ ہر مسلک کی دلیل موجود ہے — اپنے مسلک کے مطابق عمل کریں۔</p>
<h2>اکثر پوچھے جانے والے سوالات</h2>
""" + faq_visible(FAQ_UR) + """
<h2>مزید دیکھیں</h2>
<div class="links"><a href="wuzu.html">وضو کا طریقہ</a><a href="ghusl.html">غسل کا طریقہ</a><a href="namaz-ka-tarika.html">نماز پڑھنے کا طریقہ</a><a href="safar-ki-namaz.html">سفر کی نماز (قصر)</a><a href="index.html">آج کی نماز کے اوقات</a></div>
<p style="margin-top:14px;color:#5b6b63">نوٹ: یہ رہنمائی حنفی فقہ کے مطابق ہے، جو پاکستان میں عام ہے۔ جہاں مسالک کا اختلاف ہے وہاں اس کی نشاندہی کر دی گئی ہے؛ اپنی خاص صورت کے لیے مستند عالم سے رجوع کریں۔</p>"""
write(os.path.join(DOCS, 'tayammum.html'), replace_card(t, card))

# --- EN page ---
tpl = open(os.path.join(DOCS, 'english', 'zakat-ul-fitr.html'), encoding='utf-8').read()
if 'table{' not in tpl:
    tpl = add_css(tpl, TABLE_CSS_EN)
t = head_common(tpl,
    "How to Perform Tayammum — When It Is Allowed, Fard Acts and Rules | Pakistan Islam Portal",
    "A complete guide to tayammum (dry ablution) when water is unavailable or cannot be used: when it is allowed, the step-by-step method, what it can be performed with, what breaks it, and how many prayers one tayammum covers — according to Hanafi fiqh.",
    "https://pakistanislam.tech/english/tayammum.html",
    "https://pakistanislam.tech/english/tayammum.html",
    "https://pakistanislam.tech/tayammum.html")
t = set_faq_ld(t, FAQ_EN)
tilt = """<h1>🏜️ How to Perform Tayammum — Purification Without Water</h1>
<p>Islam makes purification a condition for prayer, but where water is not available or cannot be used, it gives the concession of <b>tayammum</b> — wiping the face and hands with clean earth and then praying. This page explains, according to Hanafi fiqh, when tayammum is allowed, how it is performed, and what breaks it.</p>
<h2>The basis of tayammum in the Quran and Hadith</h2>
<p>Allah Almighty says:</p>
<p class="ar" dir="rtl" lang="ar">فَلَمْ تَجِدُوا مَاءً فَتَيَمَّمُوا صَعِيدًا طَيِّبًا فَامْسَحُوا بِوُجُوهِكُمْ وَأَيْدِيكُمْ مِنْهُ</p>
<p>"And if you do not find water, then perform tayammum with clean earth and wipe your faces and your hands with it" (Surah Al-Ma'idah: 6). Ammar ibn Yasir (may Allah be pleased with him) was in a state of janabah on a journey with no water, and the Prophet ﷺ taught him tayammum: striking the earth and wiping the face and hands (Sahih al-Bukhari 338, Sahih Muslim 368). In another narration he ﷺ said: "Clean earth is a means of purification for a Muslim, even if he does not find water for ten years" (Sunan Abi Dawud, Jami' at-Tirmidhi).</p>
<h2>When is tayammum allowed?</h2>
<table><tr><th>Situation</th><th>Ruling</th></tr>
<tr><td>Water is about a mile or more away</td><td>Tayammum is allowed; if water is likely nearby, search for it first</td></tr>
<tr><td>In illness, using water is likely to worsen the illness or delay recovery</td><td>Tayammum is allowed — this judgement comes from experience or a trustworthy doctor's advice</td></tr>
<tr><td>Severe cold, no way to warm water, and a fear of harm to life or limb</td><td>Tayammum is allowed; if warm water can be had, wudu/ghusl must be done</td></tr>
<tr><td>Water is so little that it is needed for drinking</td><td>Keep the water for drinking and perform tayammum</td></tr>
<tr><td>Reaching the water puts life, property or honour at risk</td><td>Tayammum is allowed</td></tr>
<tr><td>Fear of missing the Janazah or Eid prayer if you go to make wudu</td><td>In Hanafi fiqh you may join with tayammum (for those other than the guardian); this excuse does not apply to the five daily prayers</td></tr>
<tr><td>Water is nearby and there is no excuse</td><td>Tayammum is not allowed — <a href="/english/wuzu.html">wudu</a> or <a href="/english/ghusl.html">ghusl</a> must be performed</td></tr></table>
<h2>Step-by-step method</h2>
<p>1. Make the <b>intention</b> in your heart that this tayammum is in place of wudu or ghusl.<br>
2. Say <b>Bismillah</b> and strike both palms, fingers spread, on clean earth or anything of the earth; move the hands forward and back and shake off the excess dust.<br>
3. Wipe the <b>whole face</b> with both hands — from the forehead to the chin and from ear to ear, leaving no part out; run the fingers through the beard.<br>
4. Strike the earth a <b>second time</b> in the same way and shake off the dust.<br>
5. Wipe the right arm and then the left <b>including the elbows</b> — from the fingertips to the elbow, leaving no part out; run the fingers between each other and wipe the thumbs as well.</p>
<p>The head is not wiped and the feet are not washed in tayammum. This one method replaces <b>both wudu and ghusl</b> — in a state of janabah this same tayammum is enough; rubbing earth over the whole body is not required. See the full method of prayer on our <a href="/english/namaz-ka-tarika.html">How to Pray Salah</a> page.</p>
<h2>Fard acts, conditions and sunnahs of tayammum</h2>
<p><b>The fard acts are three:</b> (1) the intention, (2) one strike and wiping the whole face, (3) a second strike and wiping both arms including the elbows. <b>Conditions:</b> what is used must be clean and of the genus of the earth, the wiping must be with at least three fingers, and a valid excuse regarding water must exist. <b>Sunnahs:</b> saying Bismillah, striking with the palms, keeping the fingers spread, moving the hands forward and back, shaking off the dust, the order (face, then right arm, then left), and doing it without delay.</p>
<h2>What can tayammum be performed with?</h2>
<p>In Hanafi fiqh, tayammum can be performed with anything clean that is <b>of the genus of the earth</b>: soil, sand, stone, brick, lime, and a mud or brick wall — with or without dust on it. Wood, iron, glass, plastic and cloth are not of the earth; if they carry enough dust that striking them picks up dust, tayammum with that dust is valid, otherwise not. For travel, a small pouch of clean earth or a clod of earth can be carried for convenience.</p>
<h2>What breaks tayammum?</h2>
<p>Tayammum is broken by everything that breaks wudu. In addition, <b>becoming able to use water</b> also breaks it — once water is found or the excuse of illness ends, wudu or ghusl must be performed. If water becomes available during the prayer and can be used, in Hanafi fiqh the tayammum breaks and the prayer is repeated after wudu. In Hanafi fiqh, <b>with one tayammum</b>, as long as it does not break, you may pray as many obligatory and voluntary prayers as you wish and also read the Quran.</p>
<h2>A note on the differences between schools</h2>
<p>The method above (two strikes, wiping up to the elbows) is that of the Hanafi and Shafi'i schools. Some other schools, on the basis of the hadith of Ammar (may Allah be pleased with him), strike once and wipe the face and the hands up to the wrists. In the Ja'fari school, the palms are struck once and the forehead and the backs of both hands are wiped. Each school has its evidence — follow your own school.</p>
<h2>Frequently asked questions</h2>
""" + faq_visible_en(FAQ_EN) + """
<h2>See also</h2>
<div class="links"><a href="/english/wuzu.html">How to Perform Wudu</a><a href="/english/ghusl.html">How to Perform Ghusl</a><a href="/english/namaz-ka-tarika.html">How to Pray Salah</a><a href="/english/safar-ki-namaz.html">Qasr Prayer (Travel)</a><a href="/english/">Today's Prayer Times</a></div>
<p style="margin-top:14px;color:#5b6b63">Note: This guide follows the Hanafi school, which is common in Pakistan. Where the schools differ, that is pointed out; for your specific situation, consult a qualified scholar.</p>"""
write(os.path.join(DOCS, 'english', 'tayammum.html'), replace_tilt(t, tilt))

# --- hub links ---
patch_file(os.path.join(DOCS, 'wuzu.html'),
           '<a href="ghusl.html">غسل کا طریقہ</a>',
           '<a href="tayammum.html">تیمم کا طریقہ</a>')
patch_file(os.path.join(DOCS, 'english', 'wuzu.html'),
           '<a href="/english/ghusl.html">How to Perform Ghusl</a>',
           '<a href="/english/tayammum.html">How to Perform Tayammum</a>')
patch_file(os.path.join(DOCS, 'ghusl.html'),
           '<a href="wuzu.html">وضو کا طریقہ</a>',
           '<a href="tayammum.html">تیمم کا طریقہ</a>')
patch_file(os.path.join(DOCS, 'english', 'ghusl.html'),
           '<a href="/english/wuzu.html">How to Perform Wudu</a>',
           '<a href="/english/tayammum.html">How to Perform Tayammum</a>')
patch_file(os.path.join(DOCS, 'namaz-ka-tarika.html'),
           '<a href="sajdah-e-sahw.html">سجدہ سہو</a>',
           '<a href="tayammum.html">تیمم کا طریقہ</a>')
patch_file(os.path.join(DOCS, 'english', 'namaz-ka-tarika.html'),
           '<a href="/english/sajdah-e-sahw.html">Sajdah-e-Sahw</a>',
           '<a href="/english/tayammum.html">How to Perform Tayammum</a>')

# --- SITEMAP_STATIC ---
upd = os.path.join(ROOT, 'scripts', 'update.py')
s = open(upd, encoding='utf-8').read()
if '"tayammum.html"' not in s:
    anchor = '    "english/sajdah-e-sahw.html",'
    assert s.count(anchor) == 1, 'sitemap anchor not found'
    s = s.replace(anchor, anchor + '\n    "tayammum.html",\n    "english/tayammum.html",', 1)
    write(upd, s)
else:
    print('SKIP (already present): scripts/update.py SITEMAP_STATIC')

# --- validation ---
NEW = {'tayammum.html': FAQ_UR, 'english/tayammum.html': FAQ_EN}
EDITED = ['wuzu.html', 'english/wuzu.html', 'ghusl.html', 'english/ghusl.html',
          'namaz-ka-tarika.html', 'english/namaz-ka-tarika.html']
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
    body = c[:m.start()] + c[m.end():]
    for ent in ld.get('mainEntity', []):
        q = ent.get('name', ''); a = ent.get('acceptedAnswer', {}).get('text', '')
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
    if 'Noto Naskh Arabic' not in c:
        errs.append(rel + ': Naskh Arabic font missing for Quranic block')
print('VALIDATION ERRORS:', errs if errs else 'NONE — 2 new + 6 edited pages OK')
