# -*- coding: utf-8 -*-
"""DEC26 daily run: Sajdah-e-Sahw (سجدہ سہو) page pair UR+EN (competitor gap)
+ SEASONAL-EXPIRY SWEEP fix on ayyam-e-beed UR+EN.
Competitor check 26 Dec 2026: rotation/Cluster P complete, no new GSC export;
seasonal next 60 days covered (Shab-e-Meraj night 5-6 Jan, Shaban, Shab-e-Barat
expected 22/23 Jan evening, Ramadan 8/9 Feb; HamariWeb Shab-e-Meraj/27 Rajab
roza pages surfaced, ours already cover both). Sajdah-e-Sahw is a standard
heavily-searched namaz topic and our site had no page/mention at all.
Seasonal sweep: home templates already past-worded for Rajab Ayyam-e-Beed
(23-25 Dec), but ayyam-e-beed UR+EN still said 'this month ... are/fall on
23-25 Dec' in meta/H2/body/FAQ+schema -> moved to next (Shaban 13-15,
expected 22-24 Jan 2027, one day earlier possible; Ruet-e-Hilal caveat).
All content original; Hanafi main line with honest note on school differences."""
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
    ("سجدہ سہو کب واجب ہوتا ہے؟",
     "حنفی فقہ میں جب نماز کا کوئی واجب بھول کر چھوٹ جائے یا اپنے وقت سے مؤخر ہو جائے تو سجدہ سہو واجب ہوتا ہے — مثلاً پہلا قعدہ یا تشہد بھول جانا، پہلی دو رکعتوں میں قراءت چھوڑ دینا، یا کسی رکن میں اتنی دیر لگا دینا جتنی دیر میں تین مرتبہ سبحان اللہ کہا جا سکے۔ اگر فرض چھوٹ جائے تو صرف سجدہ سہو کافی نہیں، وہ فرض ادا کرنا ضروری ہے، ورنہ نماز نہیں ہوگی۔ سنت چھوٹنے پر سجدہ سہو واجب نہیں ہوتا۔"),
    ("سجدہ سہو کا طریقہ کیا ہے؟",
     "حنفی طریقہ یہ ہے کہ آخری قعدے میں تشہد پڑھ کر دائیں طرف ایک سلام پھیریں، پھر اللہ اکبر کہہ کر دو سجدے کریں — ہر سجدے میں معمول کی تسبیح پڑھیں — پھر دوبارہ قعدے میں بیٹھ کر تشہد، درود شریف اور دعا پڑھیں اور دونوں طرف سلام پھیر کر نماز مکمل کریں۔ اگر سجدہ سہو کرنا بھول کر دونوں طرف سلام بھی پھیر دیا ہو تو جب تک نماز کے منافی کوئی کام نہ کیا ہو، اسی وقت سجدہ سہو کر لیا جائے۔"),
    ("رکعتوں کی تعداد میں شک ہو جائے تو کیا کریں؟",
     "اگر شک ہو کہ تین رکعت ہوئی ہیں یا چار، تو پہلے غالب گمان پر عمل کریں — جس طرف دل کا رجحان زیادہ ہو اسی کو مان کر نماز پوری کریں اور آخر میں سجدہ سہو کریں۔ اگر کوئی غالب گمان نہ ہو تو کم تعداد کو بنیاد بنائیں، یعنی تین مان کر ایک رکعت اور پڑھیں، اور آخر میں سجدہ سہو کریں۔ جماعت میں امام کی پیروی کریں، اپنے شک کی وجہ سے الگ رکعت نہ بڑھائیں۔"),
    ("امام کے پیچھے غلطی ہو جائے تو سجدہ سہو کون کرے گا؟",
     "مقتدی کی اپنی غلطی پر سجدہ سہو نہیں ہوتا، کیونکہ امام اس کی نماز کا ضامن ہے۔ البتہ اگر امام سے سہو ہو اور وہ سجدہ سہو کرے تو مقتدی کو بھی امام کے ساتھ سجدہ سہو کرنا ہوگا، چاہے مقتدی بعد میں جماعت میں شامل ہوا ہو۔ مسبوق (جس کی کچھ رکعتیں رہ گئی ہوں) امام کے سلام کے بعد اپنی باقی رکعتیں پوری کرے گا؛ امام کے سجدہ سہو میں وہ بھی شریک ہوگا۔"),
]
FAQ_EN = [
    ("When does Sajdah-e-Sahw become wajib?",
     "In Hanafi fiqh, Sajdah-e-Sahw becomes wajib when a wajib act of the prayer is forgotten or delayed beyond its place — for example forgetting the first sitting (qa'da) or the tashahhud, leaving out the recitation in the first two rak'ahs, or pausing in a posture for as long as it takes to say SubhanAllah three times. If a fard act is missed, Sajdah-e-Sahw alone is not enough: that fard must be performed, otherwise the prayer is not valid. Leaving a sunnah does not make Sajdah-e-Sahw wajib."),
    ("How is Sajdah-e-Sahw performed?",
     "The Hanafi method is: in the final sitting, recite the tashahhud, give one salam to the right, then say Allahu Akbar and perform two prostrations, reciting the usual tasbih in each. Then sit again, recite the tashahhud, blessings (durood) and dua, and finish with salam to both sides. If you forgot and already gave salam to both sides, perform Sajdah-e-Sahw as soon as you remember, provided you have not done anything that breaks the prayer."),
    ("What should I do if I doubt how many rak'ahs I have prayed?",
     "If you doubt whether you have prayed three rak'ahs or four, first act on your stronger inclination: take the number your heart leans to, complete the prayer, and do Sajdah-e-Sahw at the end. If you have no stronger inclination, build on the smaller number — assume three, pray one more rak'ah, and do Sajdah-e-Sahw at the end. In congregation, follow the imam and do not add a rak'ah on your own because of your doubt."),
    ("If a mistake happens behind the imam, who performs Sajdah-e-Sahw?",
     "A follower does not perform Sajdah-e-Sahw for his own mistake, because the imam carries his prayer. But if the imam makes a mistake and performs Sajdah-e-Sahw, the followers must join him in it, even if a follower joined the congregation late. A latecomer (masbuq) who has rak'ahs remaining completes them after the imam's salam, and he also joins the imam in the Sajdah-e-Sahw."),
]

# --- UR page ---
tpl = open(os.path.join(DOCS, 'zakat-ul-fitr.html'), encoding='utf-8').read()
if 'table{' not in tpl:
    tpl = add_css(tpl, TABLE_CSS_UR)
t = head_common(tpl,
    "سجدہ سہو — کب واجب ہوتا ہے اور اس کا طریقہ | پاکستان اسلام پورٹل",
    "نماز میں بھول ہو جائے تو سجدہ سہو کی مکمل رہنمائی: سجدہ سہو کب واجب ہوتا ہے، اس کا مرحلہ وار طریقہ، رکعتوں میں شک، امام کے پیچھے غلطی اور کن صورتوں میں نماز دہرانی پڑتی ہے — حنفی فقہ کے مطابق۔",
    "https://pakistanislam.tech/sajdah-e-sahw.html",
    "https://pakistanislam.tech/english/sajdah-e-sahw.html",
    "https://pakistanislam.tech/sajdah-e-sahw.html")
t = set_faq_ld(t, FAQ_UR)
card = """<h1>🕌 سجدہ سہو — نماز میں بھول کی تلافی</h1>
<p>نماز میں بھول جانا انسانی فطرت ہے — خود نبی کریم ﷺ سے بھی نماز میں سہو ہوا اور آپ ﷺ نے اس کی تلافی کا طریقہ سکھایا۔ <b>سجدہ سہو</b> وہ دو اضافی سجدے ہیں جو نماز کے آخر میں بھول کی کمی پوری کرنے کے لیے کیے جاتے ہیں۔ یہ صفحہ حنفی فقہ کے مطابق بتاتا ہے کہ سجدہ سہو کب واجب ہوتا ہے، اس کا طریقہ کیا ہے اور کن صورتوں میں یہ کافی نہیں ہوتا۔</p>
<h2>سجدہ سہو کی بنیاد</h2>
<p>حضرت عبداللہ بن مسعود رضی اللہ عنہ روایت کرتے ہیں کہ نبی ﷺ نے فرمایا: «جب تم میں سے کسی کو نماز میں شک ہو جائے تو درست بات تلاش کرے، اسی پر نماز پوری کرے، پھر سلام پھیرے اور دو سجدے کرے» (صحیح بخاری و صحیح مسلم)۔ ایک مرتبہ آپ ﷺ نے ظہر کی نماز پانچ رکعت پڑھا دی، صحابہ کرام رضی اللہ عنہم نے بتایا تو آپ ﷺ نے سلام کے بعد دو سجدے کیے (صحیح بخاری و صحیح مسلم)۔ اسی سے معلوم ہوا کہ بھول کی تلافی سجدہ سہو سے ہوتی ہے، نماز دہرانا ضروری نہیں۔</p>
<h2>سجدہ سہو کب واجب ہوتا ہے؟</h2>
<p>حنفی فقہ میں سجدہ سہو اس وقت واجب ہوتا ہے جب نماز کا کوئی <b>واجب</b> بھول کر چھوٹ جائے یا اپنے مقام سے مؤخر ہو جائے۔ عام مثالیں یہ ہیں:</p>
<table><tr><th>صورت</th><th>حکم</th></tr>
<tr><td>پہلا قعدہ (دو رکعت کے بعد بیٹھنا) بھول کر کھڑے ہو جانا</td><td>سجدہ سہو واجب؛ اگر ابھی قیام کے قریب ہوں تو واپس بیٹھ جائیں، پورے کھڑے ہو جائیں تو واپس نہ آئیں، آخر میں سجدہ سہو کریں</td></tr>
<tr><td>تشہد (التحیات) بھول جانا</td><td>سجدہ سہو واجب</td></tr>
<tr><td>پہلی دو رکعتوں میں سورۃ فاتحہ یا اس کے ساتھ سورت چھوڑ دینا</td><td>سجدہ سہو واجب</td></tr>
<tr><td>کسی رکن میں اتنی دیر ٹھہرنا جتنی دیر میں تین بار سبحان اللہ کہا جا سکے</td><td>سجدہ سہو واجب</td></tr>
<tr><td>رکعتوں کی تعداد میں شک</td><td>غالب گمان یا کم تعداد پر بنیاد رکھ کر آخر میں سجدہ سہو</td></tr>
<tr><td>کوئی سنت چھوٹ جانا (مثلاً ثناء یا رفع الیدین)</td><td>سجدہ سہو واجب نہیں، نماز ہو جاتی ہے</td></tr>
<tr><td>کوئی فرض چھوٹ جانا (مثلاً ایک سجدہ یا رکوع)</td><td>صرف سجدہ سہو کافی نہیں — چھوٹا ہوا فرض ادا کرنا ضروری ہے، ورنہ نماز نہیں ہوگی</td></tr></table>
<h2>سجدہ سہو کا مرحلہ وار طریقہ</h2>
<p>1. آخری قعدے میں <b>تشہد</b> پڑھیں۔<br>
2. دائیں طرف <b>ایک سلام</b> پھیریں (السلام علیکم ورحمۃ اللہ)۔<br>
3. <b>اللہ اکبر</b> کہہ کر سجدے میں جائیں اور معمول کی تسبیح (سبحان ربی الاعلیٰ) پڑھیں۔<br>
4. اللہ اکبر کہہ کر اٹھیں، پھر دوسرا سجدہ اسی طرح کریں۔<br>
5. دوبارہ قعدے میں بیٹھ کر <b>تشہد، درود شریف اور دعا</b> پڑھیں۔<br>
6. دونوں طرف <b>سلام</b> پھیر کر نماز مکمل کریں۔</p>
<p>سجدہ سہو کے لیے الگ اذان یا اقامت نہیں ہوتی اور اس میں کوئی خاص دعا مقرر نہیں — عام سجدے کی تسبیح ہی پڑھی جاتی ہے۔ یہ حنفی طریقہ ہے؛ بعض دوسرے مسالک میں سجدہ سہو سلام سے پہلے کیا جاتا ہے، اس لیے اپنے مسلک کے مطابق عمل کریں۔ نماز کا مکمل طریقہ ہمارے <a href="namaz-ka-tarika.html">نماز پڑھنے کا طریقہ</a> صفحے پر موجود ہے۔</p>
<h2>اگر سجدہ سہو کرنا بھی بھول جائیں؟</h2>
<p>اگر دونوں طرف سلام پھیرنے کے بعد یاد آئے اور ابھی نماز کے منافی کوئی کام نہ کیا ہو — بات نہ کی ہو، قبلے سے رخ نہ موڑا ہو، وضو نہ ٹوٹا ہو — تو اسی وقت دو سجدے کر کے تشہد وغیرہ پڑھ کر سلام پھیر لیں۔ اگر نماز سے پوری طرح فارغ ہو کر اٹھ گئے ہوں یا بات چیت کر لی ہو تو سجدہ سہو کا وقت گزر گیا؛ ایسی صورت میں نماز دہرانا چاہیے۔ قضا نماز کے مسائل <a href="qaza-namaz.html">قضا نماز</a> کے صفحے پر دیکھیں۔</p>
<h2>جماعت میں سجدہ سہو</h2>
<p>مقتدی کی اپنی غلطی پر سجدہ سہو نہیں ہوتا، کیونکہ امام اس کی نماز کا ضامن ہے۔ اگر امام سے سہو ہو اور وہ سجدہ سہو کرے تو تمام مقتدی امام کے ساتھ سجدہ سہو کریں گے۔ مسبوق — جس کی کچھ رکعتیں رہ گئی ہوں — امام کے ساتھ سجدہ سہو میں شریک ہوگا اور پھر امام کے سلام کے بعد اپنی باقی رکعتیں پوری کرے گا۔ اگر امام سجدہ سہو کرنا بھول جائے اور مقتدی سبحان اللہ کہہ کر یاد دلائیں تو امام کو سجدہ سہو کر لینا چاہیے۔</p>
<h2>رکعتوں میں شک کی صورت</h2>
<p>اگر شک ہو کہ تین رکعت ہوئی ہیں یا چار تو پہلے غالب گمان دیکھیں: جس طرف رجحان زیادہ ہو اسی کو مان کر نماز پوری کریں اور آخر میں سجدہ سہو کریں۔ اگر کوئی رجحان نہ ہو تو کم تعداد کو بنیاد بنائیں — تین مان کر ایک رکعت اور پڑھیں — اور آخر میں سجدہ سہو کریں۔ یہی اصول نبی ﷺ نے سکھایا ہے کہ شک کی صورت میں یقین والی (کم) تعداد پر بنیاد رکھی جائے (صحیح مسلم)۔</p>
<h2>اکثر پوچھے جانے والے سوالات</h2>
""" + faq_visible(FAQ_UR) + """
<h2>مزید دیکھیں</h2>
<div class="links"><a href="namaz-ka-tarika.html">نماز پڑھنے کا طریقہ</a><a href="qaza-namaz.html">قضا نماز</a><a href="safar-ki-namaz.html">سفر کی نماز (قصر)</a><a href="namaz-ke-baad-azkar.html">نماز کے بعد کے اذکار</a><a href="index.html">آج کی نماز کے اوقات</a></div>
<p style="margin-top:14px;color:#5b6b63">نوٹ: یہ رہنمائی حنفی فقہ کے مطابق ہے، جو پاکستان میں عام ہے۔ جہاں مسالک کا اختلاف ہے وہاں اس کی نشاندہی کر دی گئی ہے؛ اپنی خاص صورت کے لیے مستند عالم سے رجوع کریں۔</p>"""
write(os.path.join(DOCS, 'sajdah-e-sahw.html'), replace_card(t, card))

# --- EN page ---
tpl = open(os.path.join(DOCS, 'english', 'zakat-ul-fitr.html'), encoding='utf-8').read()
if 'table{' not in tpl:
    tpl = add_css(tpl, TABLE_CSS_EN)
t = head_common(tpl,
    "Sajdah-e-Sahw — When It Is Wajib and How to Perform It | Pakistan Islam Portal",
    "A complete guide to Sajdah-e-Sahw, the prostration of forgetfulness: when it becomes wajib, the step-by-step method, doubt about rak'ahs, mistakes behind the imam, and when the prayer must be repeated — according to Hanafi fiqh.",
    "https://pakistanislam.tech/english/sajdah-e-sahw.html",
    "https://pakistanislam.tech/english/sajdah-e-sahw.html",
    "https://pakistanislam.tech/sajdah-e-sahw.html")
t = set_faq_ld(t, FAQ_EN)
tilt = """<h1>🕌 Sajdah-e-Sahw — Making Up for Forgetfulness in Prayer</h1>
<p>Forgetting in prayer is human — the Prophet ﷺ himself once forgot in prayer and taught us how to make up for it. <b>Sajdah-e-Sahw</b> (the prostration of forgetfulness) is the pair of extra prostrations performed at the end of the prayer to make up for a mistake. This page explains, according to Hanafi fiqh, when Sajdah-e-Sahw becomes wajib, how it is performed, and when it is not enough.</p>
<h2>The basis of Sajdah-e-Sahw</h2>
<p>Abdullah ibn Mas'ud (may Allah be pleased with him) reported that the Prophet ﷺ said: "If one of you doubts in his prayer, let him seek what is correct, complete his prayer on that basis, then give salam and perform two prostrations" (Sahih al-Bukhari and Sahih Muslim). On one occasion he ﷺ prayed Dhuhr as five rak'ahs; when the Companions told him, he performed two prostrations after the salam (Sahih al-Bukhari and Sahih Muslim). This shows that forgetfulness is made up with Sajdah-e-Sahw — repeating the whole prayer is not required.</p>
<h2>When does Sajdah-e-Sahw become wajib?</h2>
<p>In Hanafi fiqh, Sajdah-e-Sahw becomes wajib when a <b>wajib</b> act of the prayer is forgotten or delayed beyond its place. Common examples:</p>
<table><tr><th>Situation</th><th>Ruling</th></tr>
<tr><td>Forgetting the first sitting (after two rak'ahs) and standing up</td><td>Sajdah-e-Sahw is wajib; if you are still close to sitting, sit back down, but if you have fully stood, do not return — do Sajdah-e-Sahw at the end</td></tr>
<tr><td>Forgetting the tashahhud</td><td>Sajdah-e-Sahw is wajib</td></tr>
<tr><td>Leaving out Surah Al-Fatihah or the surah after it in the first two rak'ahs</td><td>Sajdah-e-Sahw is wajib</td></tr>
<tr><td>Pausing in a posture for as long as it takes to say SubhanAllah three times</td><td>Sajdah-e-Sahw is wajib</td></tr>
<tr><td>Doubt about the number of rak'ahs</td><td>Build on the stronger inclination or the smaller number, then Sajdah-e-Sahw at the end</td></tr>
<tr><td>Leaving a sunnah (e.g. the opening dua or raising the hands)</td><td>Sajdah-e-Sahw is not wajib; the prayer is valid</td></tr>
<tr><td>Missing a fard act (e.g. one prostration or the bowing)</td><td>Sajdah-e-Sahw alone is not enough — the missed fard must be performed, otherwise the prayer is not valid</td></tr></table>
<h2>Step-by-step method</h2>
<p>1. In the final sitting, recite the <b>tashahhud</b>.<br>
2. Give <b>one salam</b> to the right (Assalamu alaikum wa rahmatullah).<br>
3. Say <b>Allahu Akbar</b> and prostrate, reciting the usual tasbih (Subhana Rabbiyal A'la).<br>
4. Rise saying Allahu Akbar, then perform the second prostration the same way.<br>
5. Sit again and recite the <b>tashahhud, blessings (durood) and dua</b>.<br>
6. Finish with <b>salam to both sides</b>.</p>
<p>There is no separate adhan or iqamah for Sajdah-e-Sahw and no special dua is prescribed for it — the usual tasbih of prostration is recited. This is the Hanafi method; in some other schools Sajdah-e-Sahw is done before the salam, so follow your own school. The full method of prayer is on our <a href="/english/namaz-ka-tarika.html">How to Pray Salah</a> page.</p>
<h2>If you also forget the Sajdah-e-Sahw</h2>
<p>If you remember after giving salam to both sides and have not yet done anything that breaks the prayer — not spoken, not turned away from the qibla, and your wudu is intact — perform the two prostrations right away, then the tashahhud and salam. If you have fully left the prayer, stood up and moved away, or spoken, the time for Sajdah-e-Sahw has passed and the prayer should be repeated. See our <a href="/english/qaza-namaz.html">Qaza Prayer</a> page for making up prayers.</p>
<h2>Sajdah-e-Sahw in congregation</h2>
<p>A follower does not perform Sajdah-e-Sahw for his own mistake, because the imam carries his prayer. If the imam makes a mistake and performs Sajdah-e-Sahw, all the followers join him in it. A latecomer (masbuq) who has rak'ahs remaining joins the imam in the Sajdah-e-Sahw and then, after the imam's salam, completes his remaining rak'ahs. If the imam forgets the Sajdah-e-Sahw and the followers remind him by saying SubhanAllah, the imam should perform it.</p>
<h2>Doubt about the number of rak'ahs</h2>
<p>If you doubt whether you have prayed three rak'ahs or four, first check your stronger inclination: take the number you lean to, complete the prayer, and do Sajdah-e-Sahw at the end. If you have no inclination either way, build on the smaller number — assume three and pray one more rak'ah — then do Sajdah-e-Sahw at the end. This is the principle the Prophet ﷺ taught: in doubt, build on the number you are certain of, the smaller one (Sahih Muslim).</p>
<h2>Frequently asked questions</h2>
""" + faq_visible_en(FAQ_EN) + """
<h2>See also</h2>
<div class="links"><a href="/english/namaz-ka-tarika.html">How to Pray Salah</a><a href="/english/qaza-namaz.html">Qaza Prayer</a><a href="/english/safar-ki-namaz.html">Qasr Prayer (Travel)</a><a href="/english/namaz-ke-baad-azkar.html">Adhkar After Prayer</a><a href="/english/">Today's Prayer Times</a></div>
<p style="margin-top:14px;color:#5b6b63">Note: This guide follows the Hanafi school, which is common in Pakistan. Where the schools differ, that is pointed out; for your specific situation, consult a qualified scholar.</p>"""
write(os.path.join(DOCS, 'english', 'sajdah-e-sahw.html'), replace_tilt(t, tilt))

# --- hub links ---
patch_file(os.path.join(DOCS, 'namaz-ka-tarika.html'),
           '<a href="safar-ki-namaz.html">سفر کی نماز (قصر)</a>',
           '<a href="sajdah-e-sahw.html">سجدہ سہو</a>')
patch_file(os.path.join(DOCS, 'english', 'namaz-ka-tarika.html'),
           '<a href="/english/safar-ki-namaz.html">Qasr Prayer (Travel)</a>',
           '<a href="/english/sajdah-e-sahw.html">Sajdah-e-Sahw</a>')
patch_file(os.path.join(DOCS, 'qaza-namaz.html'),
           '<a href="safar-ki-namaz.html">سفر کی نماز (قصر)</a>',
           '<a href="sajdah-e-sahw.html">سجدہ سہو</a>')
patch_file(os.path.join(DOCS, 'english', 'qaza-namaz.html'),
           '<a href="/english/safar-ki-namaz.html">Qasr Prayer (Travel)</a>',
           '<a href="/english/sajdah-e-sahw.html">Sajdah-e-Sahw</a>')

# --- SITEMAP_STATIC ---
upd = os.path.join(ROOT, 'scripts', 'update.py')
s = open(upd, encoding='utf-8').read()
if '"sajdah-e-sahw.html"' not in s:
    anchor = '    "english/safar-ki-namaz.html",'
    assert s.count(anchor) == 1, 'sitemap anchor not found'
    s = s.replace(anchor, anchor + '\n    "sajdah-e-sahw.html",\n    "english/sajdah-e-sahw.html",', 1)
    write(upd, s)
else:
    print('SKIP (already present): scripts/update.py SITEMAP_STATIC')

# --- SEASONAL-EXPIRY SWEEP: ayyam-e-beed UR+EN (Rajab 23-25 Dec now past) ---
def sweep(path, pairs):
    c = open(path, encoding='utf-8').read()
    orig = c
    for old, new in pairs:
        if new in c and old not in c:
            print('SKIP (already swept):', os.path.relpath(path, ROOT), old[:40])
            continue
        assert c.count(old) >= 1, f'SWEEP ANCHOR MISSING in {path}: {old[:80]}'
        c = c.replace(old, new)
    if c != orig:
        write(path, c)
    return c

sweep(os.path.join(DOCS, 'ayyam-e-beed.html'), [
    ("رجب 1448: 23، 24، 25 دسمبر 2026۔",
     "اگلے ایامِ بیض شعبان 1448 میں متوقع 22، 23، 24 جنوری 2027۔"),
    ("<h2>اس مہینے ایامِ بیض کب ہیں؟</h2>\n<p>رجب 1448ھ کے ایامِ بیض پاکستان میں <b>بدھ 23 دسمبر، جمعرات 24 دسمبر اور جمعہ 25 دسمبر 2026</b> کو ہیں (13، 14، 15 رجب)۔ یکم رجب 11 دسمبر 2026 سے یہ تاریخیں طے ہو گئی ہیں (مرکزی رویتِ ہلال کمیٹی کا اعلان)۔ ام القریٰ کیلنڈر کے حساب سے یہی دن 22، 23 اور 24 دسمبر ہیں — پاکستان میں چاند عموماً ایک دن بعد نظر آتا ہے، اس لیے یہاں کی تاریخ ایک دن بعد ہے۔</p>",
     "<h2>اگلے ایامِ بیض کب ہیں؟</h2>\n<p>رجب 1448ھ کے ایامِ بیض پاکستان میں 23 تا 25 دسمبر 2026 کو گزر چکے ہیں۔ اگلے ایامِ بیض شعبان 1448ھ کے ہیں — متوقع طور پر <b>جمعہ 22 جنوری، ہفتہ 23 جنوری اور اتوار 24 جنوری 2027</b> (13، 14، 15 شعبان)۔ یہ تاریخیں متوقع ہیں: شعبان کا چاند 8 جنوری 2027 کی شام دیکھا جائے گا اور حتمی اعلان مرکزی رویتِ ہلال کمیٹی کرے گی، اس لیے ایک دن کا فرق ممکن ہے۔ 15 شعبان کی رات شبِ برات ہے — تفصیل <a href=\"shab-e-barat.html\">شبِ برات کے صفحے</a> پر دیکھیں۔</p>"),
    ("اس مہینے (رجب 1448ھ) ایامِ بیض کب ہیں؟",
     "اگلے ایامِ بیض (شعبان 1448ھ) کب ہیں؟"),
    ("پاکستان میں رجب کی 13 تاریخ بدھ 23 دسمبر، 14 تاریخ جمعرات 24 دسمبر اور 15 تاریخ جمعہ 25 دسمبر 2026 کو ہے۔ یکم رجب 11 دسمبر 2026 سے یہ تاریخیں طے ہو گئی ہیں (مرکزی رویتِ ہلال کمیٹی کا اعلان)۔",
     "رجب کے ایامِ بیض 23 تا 25 دسمبر 2026 کو گزر چکے ہیں۔ اگلے ایامِ بیض شعبان کی 13، 14 اور 15 تاریخ ہیں — پاکستان میں متوقع طور پر جمعہ 22 جنوری، ہفتہ 23 جنوری اور اتوار 24 جنوری 2027۔ یہ تاریخیں متوقع ہیں، حتمی اعلان مرکزی رویتِ ہلال کمیٹی کرے گی اور ایک دن کا فرق ممکن ہے۔"),
    ("<p style=\"margin-top:14px;color:#5b6b63\">نوٹ: رجب کی تاریخیں طے شدہ ہیں؛ آگے کے مہینوں کی تاریخیں متوقع ہیں، حتمی اعلان رویتِ ہلال کمیٹی کرتی ہے۔</p>",
     "<p style=\"margin-top:14px;color:#5b6b63\">نوٹ: شعبان اور آگے کے مہینوں کی تاریخیں متوقع ہیں؛ حتمی اعلان رویتِ ہلال کمیٹی کرتی ہے اور ایک دن کا فرق ممکن ہے۔</p>"),
])
sweep(os.path.join(DOCS, 'english', 'ayyam-e-beed.html'), [
    ("Rajab 1448: 23, 24, 25 December 2026.",
     "the next White Days are expected in Sha'ban 1448 on 22, 23, 24 January 2027."),
    ("<h2>When are the White Days this month?</h2>\n<p>The White Days of Rajab 1448 in Pakistan are <b>Wednesday 23 December, Thursday 24 December and Friday 25 December 2026</b> (13th, 14th and 15th of Rajab). 1 Rajab fell on 11 December 2026, as announced by the Ruet-e-Hilal Committee. By the Umm al-Qura calendar the same days are 22, 23 and 24 December — in Pakistan the moon is usually sighted a day later, so the local date is one day after.</p>",
     "<h2>When are the next White Days?</h2>\n<p>The White Days of Rajab 1448 in Pakistan have passed (23–25 December 2026). The next White Days are those of Sha'ban 1448 — expected on <b>Friday 22 January, Saturday 23 January and Sunday 24 January 2027</b> (13th, 14th and 15th of Sha'ban). These dates are expected: the Sha'ban crescent will be looked for on the evening of 8 January 2027 and the final announcement will be made by the Central Ruet-e-Hilal Committee, so a one-day difference is possible. The night of 15 Sha'ban is Shab-e-Barat — see the <a href=\"/english/shab-e-barat.html\">Shab-e-Barat page</a>.</p>"),
    ("When are the White Days this month (Rajab 1448)?",
     "When are the next White Days (Sha'ban 1448)?"),
    ("In Pakistan they fall on Wednesday 23 December (13th), Thursday 24 December (14th) and Friday 25 December 2026 (15th). 1 Rajab fell on 11 December 2026, as announced by the Ruet-e-Hilal Committee.",
     "The Rajab White Days have passed (23–25 December 2026). The next White Days are the 13th, 14th and 15th of Sha'ban — expected in Pakistan on Friday 22 January, Saturday 23 January and Sunday 24 January 2027. These dates are expected; the final announcement is made by the Central Ruet-e-Hilal Committee and a one-day difference is possible."),
    ("Note: the Rajab dates are fixed; later months' dates are expected, and the final announcement is made by the Ruet-e-Hilal Committee.",
     "Note: the Sha'ban and later months' dates are expected; the final announcement is made by the Ruet-e-Hilal Committee and a one-day difference is possible."),
])

# --- validation ---
NEW = {'sajdah-e-sahw.html': FAQ_UR, 'english/sajdah-e-sahw.html': FAQ_EN}
EDITED = ['namaz-ka-tarika.html', 'english/namaz-ka-tarika.html',
          'qaza-namaz.html', 'english/qaza-namaz.html',
          'ayyam-e-beed.html', 'english/ayyam-e-beed.html']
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
for rel in ('ayyam-e-beed.html', 'english/ayyam-e-beed.html'):
    c = open(os.path.join(DOCS, rel), encoding='utf-8').read()
    for stale in ('اس مہینے ایامِ بیض کب ہیں', 'کو ہیں (13', 'this month (Rajab',
                  'they fall on Wednesday 23 December', 'are <b>Wednesday 23 December'):
        if stale in c:
            errs.append(rel + ': stale seasonal wording remains: ' + stale)
print('VALIDATION ERRORS:', errs if errs else 'NONE — 2 new + 6 edited pages OK')
