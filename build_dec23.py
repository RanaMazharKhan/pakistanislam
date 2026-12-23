# -*- coding: utf-8 -*-
"""DEC23 daily run: Salat-ul-Hajat (صلوۃ الحاجت) page pair UR+EN (competitor gap).
Competitor check 23 Dec 2026: HamariWeb surfaced with Shab-e-Meraj nafil guide (our
shab-e-meraj page already covers rakats FAQ); Darsaal Masnoon Duain list includes
Salat-ul-Hajat as a standard topic; UrduPoint own pages did not surface. Seasonal next
60 days covered (Ayyam-e-Beed 23-25 Dec today, Shab-e-Meraj night 5-6 Jan, Shaban,
Shab-e-Barat expected late Jan, Ramadan 8/9 Feb). Gap: Salat-ul-Hajat dedicated page
missing. All content original; dua text standard (Tirmidhi 479 / Ibn Majah 1384);
grading stated honestly (chain weak, Tirmidhi called it gharib); no guaranteed
acceptance claim; Hanafi note."""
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

DUA_AR = "لَا إِلَهَ إِلَّا اللَّهُ الْحَلِيمُ الْكَرِيمُ، سُبْحَانَ اللَّهِ رَبِّ الْعَرْشِ الْعَظِيمِ، الْحَمْدُ لِلَّهِ رَبِّ الْعَالَمِينَ، أَسْأَلُكَ مُوجِبَاتِ رَحْمَتِكَ وَعَزَائِمَ مَغْفِرَتِكَ وَالْغَنِيمَةَ مِنْ كُلِّ بِرٍّ وَالسَّلَامَةَ مِنْ كُلِّ إِثْمٍ، لَا تَدَعْ لِي ذَنْبًا إِلَّا غَفَرْتَهُ، وَلَا هَمًّا إِلَّا فَرَّجْتَهُ، وَلَا حَاجَةً هِيَ لَكَ رِضًا إِلَّا قَضَيْتَهَا، يَا أَرْحَمَ الرَّاحِمِينَ"

FAQ_UR = [
    ("صلوۃ الحاجت میں کتنی رکعت پڑھی جاتی ہیں؟",
     "دو رکعت نفل نماز پڑھی جاتی ہے۔ اچھی طرح وضو کر کے دو رکعت پڑھیں، پھر اللہ کی حمد و ثناء اور نبی کریم ﷺ پر درود پڑھ کر اپنی جائز حاجت کے لیے دعا مانگیں۔ کچھ کتابوں میں چار رکعت کا ذکر بھی ملتا ہے، لیکن مشہور روایت میں دو رکعت ہی بیان ہوئی ہیں۔"),
    ("صلوۃ الحاجت کس وقت پڑھی جائے؟",
     "اس کا کوئی مقرر وقت نہیں — دن یا رات کسی بھی وقت پڑھی جا سکتی ہے، البتہ مکروہ اوقات (طلوعِ آفتاب، زوال اور غروبِ آفتاب) سے بچیں؛ حنفی فقہ میں فجر اور عصر کے بعد نفل بھی مکروہ ہے۔ رات کا آخری حصہ، تہجد کے وقت، دعا کے لیے خاص طور پر مبارک بتایا گیا ہے۔"),
    ("کیا صلوۃ الحاجت کی حدیث صحیح ہے؟",
     "یہ روایت جامع ترمذی (479) اور سنن ابن ماجہ (1384) میں آئی ہے۔ امام ترمذی نے اسے غریب کہا ہے اور محدثین کے نزدیک اس کی سند ضعیف ہے۔ اسی لیے بہت سے علماء اسے عام نفل نماز اور دعا کے طور پر پڑھنے کی اجازت دیتے ہیں، لیکن اسے مقررہ سنت یا حاجت پوری ہونے کی ضمانت سمجھنا درست نہیں۔ اصل بات یہ ہے کہ نفل نماز اور دعا بذاتِ خود ثابت شدہ عبادت ہیں۔"),
    ("صلوۃ الحاجت اور نمازِ استخارہ میں کیا فرق ہے؟",
     "صلوۃ الحاجت کسی ضرورت یا مشکل کے حل کے لیے پڑھی جاتی ہے — مقصد حاجت پوری ہونے کی دعا ہے۔ نمازِ استخارہ کسی فیصلے میں رہنمائی کے لیے ہے، جب دو راستوں میں سے ایک چننا ہو اور سمجھ نہ آئے کہ کون سا بہتر ہے۔ دونوں میں دو رکعت نفل کے بعد دعا مانگی جاتی ہے، لیکن دعا اور مقصد الگ الگ ہیں۔"),
]
FAQ_EN = [
    ("How many rak'ahs are prayed in Salat-ul-Hajat?",
     "Two rak'ahs of voluntary (nafl) prayer. Make wudu well, pray two rak'ahs, then praise Allah, send blessings on the Prophet ﷺ, and ask Allah for your lawful need. Some books mention four rak'ahs as well, but the well-known narration describes two rak'ahs."),
    ("When should Salat-ul-Hajat be prayed?",
     "It has no fixed time — it can be prayed at any time of day or night, except the disliked (makruh) times at sunrise, at zawal (midday) and at sunset; in the Hanafi school, voluntary prayers after Fajr and after Asr are also disliked. The last part of the night, at Tahajjud time, is especially blessed for dua."),
    ("Is the hadith of Salat-ul-Hajat authentic?",
     "The narration appears in Jami at-Tirmidhi (479) and Sunan Ibn Majah (1384). Imam at-Tirmidhi called it gharib, and hadith scholars regard its chain as weak. That is why many scholars permit praying it as a general voluntary prayer followed by dua, while it should not be treated as a fixed Sunnah or as a guarantee that the need will be fulfilled. The underlying acts — voluntary prayer and dua — are themselves firmly established."),
    ("What is the difference between Salat-ul-Hajat and Istikhara?",
     "Salat-ul-Hajat is prayed for a need or difficulty — its purpose is to ask Allah to fulfil that need. Istikhara is prayed for guidance in a decision, when one must choose between options and does not know which is better. Both involve two rak'ahs of nafl followed by dua, but the dua and the purpose are different."),
]

# --- UR page ---
tpl = open(os.path.join(DOCS, 'zakat-ul-fitr.html'), encoding='utf-8').read()
if '.dua{' not in tpl:
    tpl = add_css(tpl, DUA_CSS_UR)
t = head_common(tpl,
    "صلوۃ الحاجت کا طریقہ — دو رکعت اور دعا | پاکستان اسلام پورٹل",
    "صلوۃ الحاجت پڑھنے کا مکمل طریقہ: دو رکعت نفل، حاجت کی دعا عربی متن و اردو ترجمے کے ساتھ، مناسب وقت، استخارہ سے فرق اور حدیث کی حیثیت — مکمل رہنمائی۔",
    "https://pakistanislam.tech/salat-ul-hajat.html",
    "https://pakistanislam.tech/english/salat-ul-hajat.html",
    "https://pakistanislam.tech/salat-ul-hajat.html")
t = set_faq_ld(t, FAQ_UR)
card = """<h1>🤲 صلوۃ الحاجت کا طریقہ — دو رکعت اور دعا</h1>
<p>صلوۃ الحاجت وہ نفل نماز ہے جو کسی ضرورت، مشکل یا پریشانی کے وقت اللہ تعالیٰ سے حاجت پوری ہونے کی دعا کے لیے پڑھی جاتی ہے۔ روایت ہے کہ جس شخص کو اللہ تعالیٰ سے یا کسی انسان سے کوئی حاجت ہو، وہ اچھی طرح وضو کرے، دو رکعت نماز پڑھے، پھر اللہ کی حمد و ثناء کرے، نبی کریم ﷺ پر درود بھیجے اور پھر یہ دعا پڑھے (جامع ترمذی 479، سنن ابن ماجہ 1384)۔ اس روایت کی سند پر محدثین کی رائے نیچے دیانت داری سے بیان کی گئی ہے۔</p>
<h2>مرحلہ بہ مرحلہ طریقہ</h2>
<p><b>1۔ وضو:</b> اچھی طرح، اطمینان سے <a href="wuzu.html">وضو</a> کریں۔</p>
<p><b>2۔ دو رکعت نفل:</b> دل میں صلوۃ الحاجت کی نیت کر کے دو رکعت عام نفل نماز کی طرح پڑھیں — ہر رکعت میں سورۃ الفاتحہ کے بعد کوئی سورت پڑھیں۔ کسی خاص سورت یا مخصوص تعداد کا ثبوت نہیں؛ جو سورت یاد ہو وہی پڑھیں۔</p>
<p><b>3۔ حمد، ثناء اور درود:</b> سلام کے بعد پہلے اللہ تعالیٰ کی حمد و ثناء کریں اور نبی کریم ﷺ پر <a href="duas/durood-ibrahimi.html">درود</a> بھیجیں — دعا کی قبولیت کے آداب میں یہ ترتیب ثابت ہے۔</p>
<p><b>4۔ حاجت کی دعا:</b> پھر درج ذیل دعا پڑھیں اور اس کے بعد اپنی حاجت اپنے الفاظ میں، عاجزی اور یقین کے ساتھ مانگیں۔</p>
<div class="dua"><h3>حاجت کی دعا</h3><div class="arabic">""" + DUA_AR + """</div>
<div class="tarjuma">ترجمہ: اللہ کے سوا کوئی معبود نہیں، وہ بردبار اور کرم والا ہے۔ اللہ پاک ہے، عرشِ عظیم کا رب ہے۔ تمام تعریفیں اللہ کے لیے ہیں جو تمام جہانوں کا رب ہے۔ اے اللہ! میں تجھ سے تیری رحمت کو واجب کرنے والے اعمال اور تیری مغفرت کے پختہ اسباب مانگتا ہوں، ہر نیکی میں حصہ اور ہر گناہ سے سلامتی مانگتا ہوں۔ میرا کوئی گناہ ایسا نہ چھوڑ جسے تو نے بخش نہ دیا ہو، کوئی غم ایسا نہ چھوڑ جسے تو نے دور نہ کر دیا ہو، اور کوئی ایسی حاجت جس میں تیری رضا ہو، ایسی نہ چھوڑ جسے تو نے پورا نہ کر دیا ہو — اے سب سے زیادہ رحم فرمانے والے!</div>
<div class="src">جامع ترمذی 479، سنن ابن ماجہ 1384</div></div>
<h2>وقت اور موقع</h2>
<p>اس نماز کا کوئی مقرر وقت نہیں۔ مکروہ اوقات — طلوعِ آفتاب، زوال اور غروبِ آفتاب — میں نہ پڑھیں؛ حنفی فقہ میں فجر اور عصر کے بعد نفل بھی مکروہ ہے۔ رات کا آخری حصہ، جب <a href="tahajjud.html">تہجد</a> پڑھی جاتی ہے، دعا کے لیے خاص طور پر مبارک وقت بتایا گیا ہے۔ رجب، شعبان اور رمضان کی راتوں میں بھی لوگ اس کا اہتمام کرتے ہیں، لیکن کسی خاص رات کے لیے اس کا الگ ثبوت نہیں — یہ عام نفل نماز ہے، ضرورت کے وقت جب چاہیں پڑھیں۔</p>
<h2>دعا کے آداب اور توقع</h2>
<p>حاجت جائز ہو، دل حاضر ہو اور اللہ تعالیٰ کی رحمت سے مایوسی نہ ہو۔ دعا کے ساتھ ساتھ ظاہری اسباب بھی اختیار کریں — مثلاً رزق کی حاجت ہو تو حلال کوشش بھی جاری رکھیں۔ اگر حاجت فوراً پوری نہ ہو تو یہ نہ سمجھیں کہ دعا رد ہو گئی؛ ثابت ہے کہ دعا یا تو اسی صورت میں قبول ہوتی ہے، یا اس کے بدلے کوئی آفت ٹل جاتی ہے، یا آخرت کے لیے ذخیرہ ہو جاتی ہے۔ ضرورت باقی رہے تو یہ نماز دوبارہ بھی پڑھی جا سکتی ہے۔</p>
<h2>حدیث کی حیثیت — دیانت دارانہ وضاحت</h2>
<p>یہ روایت جامع ترمذی اور سنن ابن ماجہ میں آئی ہے۔ امام ترمذی نے اسے غریب کہا ہے اور محدثین کے نزدیک اس کی سند ضعیف ہے۔ اسی بنا پر بہت سے علماء اسے عام نفل نماز اور دعا کے طور پر پڑھنے کی اجازت دیتے ہیں، کیونکہ نفل نماز اور دعا بذاتِ خود قرآن و سنت سے ثابت ہیں — لیکن اسے مقررہ سنت، یا حاجت پوری ہونے کی ضمانت سمجھنا درست نہیں۔ جو شخص اس اختلاف کی وجہ سے اس مخصوص صورت کو چھوڑ کر عام نفل پڑھ کر دعا مانگے، وہ بھی درست عمل پر ہے۔ فیصلے میں رہنمائی درکار ہو تو اس کے لیے <a href="duas/istikhara.html">نمازِ استخارہ</a> الگ ہے۔</p>
<h2>اکثر پوچھے جانے والے سوالات</h2>
""" + faq_visible(FAQ_UR) + """
<h2>مزید دیکھیں</h2>
<div class="links"><a href="duas/istikhara.html">نمازِ استخارہ</a><a href="salat-ul-tasbih.html">نمازِ تسبیح</a><a href="tahajjud.html">نمازِ تہجد</a><a href="namaz-ka-tarika.html">نماز پڑھنے کا طریقہ</a><a href="index.html">آج کی نماز کے اوقات</a></div>
<p style="margin-top:14px;color:#5b6b63">نوٹ: یہ رہنمائی حنفی فقہ کے مطابق ہے، جو پاکستان میں عام ہے۔</p>"""
write(os.path.join(DOCS, 'salat-ul-hajat.html'), replace_card(t, card))

# --- EN page ---
tpl = open(os.path.join(DOCS, 'english', 'zakat-ul-fitr.html'), encoding='utf-8').read()
if '.ar{' not in tpl:
    tpl = add_css(tpl, AR_CSS_EN)
t = head_common(tpl,
    "Salat-ul-Hajat — How to Pray Two Rak'ahs for a Need, with Dua | Pakistan Islam Portal",
    "How to pray Salat-ul-Hajat: two rak'ahs of nafl, the dua for a need in Arabic with translation, suitable times, how it differs from Istikhara, and the status of its hadith — a complete guide.",
    "https://pakistanislam.tech/english/salat-ul-hajat.html",
    "https://pakistanislam.tech/english/salat-ul-hajat.html",
    "https://pakistanislam.tech/salat-ul-hajat.html")
t = set_faq_ld(t, FAQ_EN)
tilt = """<h1>🤲 Salat-ul-Hajat — Two Rak'ahs and the Dua for a Need</h1>
<p>Salat-ul-Hajat is a voluntary prayer offered at a time of need, difficulty or distress, to ask Allah to fulfil that need. It is narrated that whoever has a need with Allah or with any person should make wudu well, pray two rak'ahs, then praise Allah, send blessings on the Prophet ﷺ, and then recite this dua (Jami at-Tirmidhi 479, Sunan Ibn Majah 1384). What hadith scholars say about the chain of this narration is explained honestly below.</p>
<h2>Step by step</h2>
<p><b>1. Wudu:</b> make <a href="/english/wuzu.html">wudu</a> well and calmly.</p>
<p><b>2. Two rak'ahs of nafl:</b> intend Salat-ul-Hajat in the heart and pray two rak'ahs like any voluntary prayer — Surah Al-Fatiha followed by another surah in each rak'ah. No particular surah or fixed count is established; recite whichever surah you know.</p>
<p><b>3. Praise and blessings:</b> after the salam, first praise Allah and send <a href="/english/duas/durood-ibrahimi.html">blessings on the Prophet ﷺ</a> — this order is among the established etiquettes of dua.</p>
<p><b>4. The dua for the need:</b> then recite the dua below, and after it ask for your own need in your own words, with humility and certainty.</p>
<div class="ar">""" + DUA_AR + """</div>
<p class="tr">La ilaha illallahul Halimul Karim, Subhanallahi Rabbil 'Arshil 'Azim, Alhamdu lillahi Rabbil 'alamin. As'aluka mujibati rahmatika wa 'aza'ima maghfiratika, wal-ghanimata min kulli birr, was-salamata min kulli ithm. La tada' li dhanban illa ghafartah, wa la hamman illa farrajtah, wa la hajatan hiya laka ridan illa qadaytaha, ya Arhamar-rahimin.</p>
<p>Meaning: There is no god but Allah, the Forbearing, the Generous. Glory be to Allah, Lord of the Mighty Throne. All praise is for Allah, Lord of the worlds. O Allah, I ask You for the deeds that bring Your mercy and the firm means of Your forgiveness, a share in every good deed and safety from every sin. Leave no sin of mine unforgiven, no sorrow unrelieved, and no need of mine that pleases You unfulfilled — O Most Merciful of those who show mercy!</p>
<p class="src">Jami at-Tirmidhi 479, Sunan Ibn Majah 1384</p>
<h2>Time and occasion</h2>
<p>This prayer has no fixed time. Avoid the disliked times — sunrise, zawal (midday) and sunset; in the Hanafi school, voluntary prayers after Fajr and after Asr are also disliked. The last part of the night, when <a href="/english/tahajjud.html">Tahajjud</a> is prayed, is an especially blessed time for dua. People also pray it on the nights of Rajab, Sha'ban and Ramadan, but it is not specifically established for any particular night — it is a general voluntary prayer, to be prayed whenever a need arises.</p>
<h2>Etiquette of dua and what to expect</h2>
<p>The need should be lawful, the heart present, and one should never despair of Allah's mercy. Alongside dua, also take the outward means — for example, if the need is provision, keep up lawful effort as well. If the need is not fulfilled at once, do not assume the dua was rejected: it is established that a dua is either answered as asked, or a harm is turned away in its place, or it is stored for the Hereafter. If the need remains, the prayer may be repeated.</p>
<h2>The status of the hadith — an honest note</h2>
<p>The narration appears in Jami at-Tirmidhi and Sunan Ibn Majah. Imam at-Tirmidhi called it gharib, and hadith scholars regard its chain as weak. On that basis many scholars permit praying it as a general voluntary prayer followed by dua, because voluntary prayer and dua are themselves established in the Qur'an and Sunnah — but it should not be treated as a fixed Sunnah or as a guarantee that the need will be fulfilled. Someone who, because of this disagreement, simply prays ordinary nafl and makes dua is also acting correctly. For guidance in a decision, <a href="/english/duas/istikhara.html">Istikhara</a> is a separate prayer.</p>
<h2>Frequently asked questions</h2>
""" + faq_visible_en(FAQ_EN) + """
<h2>See also</h2>
<div class="links"><a href="/english/duas/istikhara.html">Istikhara Prayer</a><a href="/english/salat-ul-tasbih.html">Salat-ul-Tasbih</a><a href="/english/tahajjud.html">Tahajjud Prayer</a><a href="/english/namaz-ka-tarika.html">How to Pray Salah</a><a href="/english/">Today's Prayer Times</a></div>
<p style="margin-top:14px;color:#5b6b63">Note: This guide follows the Hanafi school, which is common in Pakistan.</p>"""
write(os.path.join(DOCS, 'english', 'salat-ul-hajat.html'), replace_tilt(t, tilt))

# --- hub links ---
patch_file(os.path.join(DOCS, 'namaz-ka-tarika.html'),
           '<a href="salat-ul-tasbih.html">نمازِ تسبیح</a>',
           '<a href="salat-ul-hajat.html">صلوۃ الحاجت</a>')
patch_file(os.path.join(DOCS, 'english', 'namaz-ka-tarika.html'),
           '<a href="/english/salat-ul-tasbih.html">Salat-ul-Tasbih</a>',
           '<a href="/english/salat-ul-hajat.html">Salat-ul-Hajat</a>')
patch_file(os.path.join(DOCS, 'duas', 'istikhara.html'),
           '<a href="durood-ibrahimi.html">درودِ ابراہیمی</a>',
           '<a href="../salat-ul-hajat.html">صلوۃ الحاجت</a>')
patch_file(os.path.join(DOCS, 'english', 'duas', 'istikhara.html'),
           '<a href="/english/duas/durood-ibrahimi.html">Durood-e-Ibrahimi</a>',
           '<a href="/english/salat-ul-hajat.html">Salat-ul-Hajat</a>')

# --- SITEMAP_STATIC ---
upd = os.path.join(ROOT, 'scripts', 'update.py')
s = open(upd, encoding='utf-8').read()
if '"salat-ul-hajat.html"' not in s:
    anchor = '    "english/salat-ul-tasbih.html",'
    assert s.count(anchor) == 1, 'sitemap anchor not found'
    s = s.replace(anchor, anchor + '\n    "salat-ul-hajat.html",\n    "english/salat-ul-hajat.html",', 1)
    write(upd, s)
else:
    print('SKIP (already present): scripts/update.py SITEMAP_STATIC')

# --- validation ---
NEW = {'salat-ul-hajat.html': FAQ_UR, 'english/salat-ul-hajat.html': FAQ_EN}
EDITED = ['namaz-ka-tarika.html', 'english/namaz-ka-tarika.html',
          'duas/istikhara.html', 'english/duas/istikhara.html']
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
