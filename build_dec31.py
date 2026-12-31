# -*- coding: utf-8 -*-
"""DEC31 daily run: Azan ka Jawab page pair UR+EN (competitor gap).
Competitor check 30 Dec 2026: rotation/Cluster P complete, no new GSC export;
seasonal next 60 days covered (Shab-e-Meraj 5-6 Jan, Shaban, Shab-e-Barat
expected 22/23 Jan evening, Ramadan 8/9 Feb). Seasonal sweep clean (Rajab
Ayyam-e-Beed past-worded in home templates). HamariWeb has a dedicated
'6 Kalimas' page; our site had no dedicated page. Arabic texts are the
standard kalma wordings; all translations/explanations original. Honest
note included: the six are not one list in Quran/hadith as a set."""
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
    ("اذان کا جواب کیسے دیا جاتا ہے؟",
     "اذان کا جواب یہ ہے کہ مؤذن جو کلمات کہے، سننے والا وہی کلمات آہستہ دہرائے؛ صرف حی علی الصلاۃ اور حی علی الفلاح کے جواب میں لا حول ولا قوۃ الا باللہ کہا جاتا ہے (صحیح مسلم: 385)۔ اذان ختم ہونے کے بعد نبی کریم ﷺ پر درود پڑھیں اور وسیلہ کی دعا مانگیں۔"),
    ("حی علی الصلاۃ کے جواب میں کیا کہا جاتا ہے؟",
     "حی علی الصلاۃ اور حی علی الفلاح دونوں کے جواب میں لا حول ولا قوۃ الا باللہ کہا جاتا ہے، یعنی گناہ سے بچنے کی طاقت اور نیکی کی توفیق صرف اللہ کی طرف سے ہے۔ باقی تمام کلمات مؤذن کے ساتھ وہی دہرائے جاتے ہیں۔"),
    ("اذان کے بعد کی دعا کیا ہے؟",
     "اذان کے بعد کی مسنون دعا یہ ہے: اللہم رب ھذہ الدعوۃ التامۃ والصلاۃ القائمۃ آت محمدا الوسیلۃ والفضیلۃ وابعثہ مقاما محمودا الذی وعدتہ — اے اللہ! اس کامل دعوت اور قائم ہونے والی نماز کے رب، محمد ﷺ کو وسیلہ اور فضیلت عطا فرما اور انہیں اس مقامِ محمود پر فائز فرما جس کا تو نے وعدہ کیا ہے (صحیح بخاری: 614)۔"),
    ("فجر کی اذان میں الصلاۃ خیر من النوم کا جواب کیا ہے؟",
     "فجر کی اذان میں جب مؤذن الصلاۃ خیر من النوم کہے تو حنفی فقہ کے مطابق جواب میں صدقت وبررت کہا جاتا ہے، یعنی تو نے سچ کہا اور نیکی کی بات کی۔ بعض اہلِ علم کے نزدیک یہی کلمات دہرانا بھی درست ہے۔"),
]
FAQ_EN = [
    ("How do you respond to the azan (adhan)?",
     "To respond to the azan, quietly repeat the same words the muazzin says; only at Hayya alas-salah and Hayya alal-falah do you say La hawla wa la quwwata illa billah instead (Sahih Muslim: 385). When the azan ends, send blessings (durood) upon the Prophet ﷺ and recite the dua for al-Wasilah."),
    ("What do you say at Hayya alas-salah?",
     "At both Hayya alas-salah (come to prayer) and Hayya alal-falah (come to success) you say La hawla wa la quwwata illa billah — there is no power to avoid sin and no strength to do good except through Allah. Every other phrase of the azan is repeated exactly as the muazzin says it."),
    ("What is the dua after the azan?",
     "The dua after the azan is: Allahumma Rabba hadhihid-da'watit-tammah was-salatil-qa'imah, ati Muhammadanil-wasilata wal-fadilah, wab'ath-hu maqaman mahmudanil-ladhi wa'adtah — O Allah, Lord of this perfect call and of the prayer about to be established, grant Muhammad ﷺ al-Wasilah and excellence, and raise him to the praised station You promised him (Sahih al-Bukhari: 614)."),
    ("What is the reply to As-salatu khayrun minan-nawm in the Fajr azan?",
     "In the Fajr azan, when the muazzin says As-salatu khayrun minan-nawm (prayer is better than sleep), the Hanafi reply is Sadaqta wa bararta — you have spoken the truth and said what is good. Some scholars also hold that repeating the same words is correct."),
]

# --- UR page ---
tpl = open(os.path.join(DOCS, 'chhe-kalme.html'), encoding='utf-8').read()
t = head_common(tpl,
    "اذان کا جواب اور اذان کے بعد کی دعا — مکمل طریقہ | پاکستان اسلام پورٹل",
    "اذان کا جواب دینے کا مسنون طریقہ: مؤذن کے کلمات دہرانا، حی علی الصلاۃ کا جواب، فجر کی اذان کا جواب، اقامت کا جواب اور اذان کے بعد درود و وسیلہ کی دعا عربی متن اور ترجمے کے ساتھ۔",
    "https://pakistanislam.tech/azan-ka-jawab.html",
    "https://pakistanislam.tech/english/azan-ka-jawab.html",
    "https://pakistanislam.tech/azan-ka-jawab.html")
t = set_faq_ld(t, FAQ_UR)
card = """<h1>🕌 اذان کا جواب اور اذان کے بعد کی دعا</h1>
<p>دن میں پانچ بار اذان سنائی دیتی ہے، مگر بہت سے لوگ اس کا <b>مسنون جواب</b> نہیں جانتے۔ نبی کریم ﷺ نے فرمایا کہ جب مؤذن کو سنو تو وہی کہو جو وہ کہتا ہے، پھر مجھ پر درود بھیجو، پھر اللہ سے میرے لیے وسیلہ مانگو (صحیح مسلم: 384)۔ اس صفحے پر اذان کے ہر جملے کا جواب، فجر کی اذان اور اقامت کا جواب، اور اذان کے بعد کی دعا آسان ترتیب سے دی گئی ہے۔</p>
<h2>اذان کے ہر جملے کا جواب</h2>
<table><tr><th>مؤذن کہتا ہے</th><th>آپ جواب میں کہیں</th></tr>
<tr><td>اَللّٰهُ أَكْبَرُ، اَللّٰهُ أَكْبَرُ</td><td>اَللّٰهُ أَكْبَرُ، اَللّٰهُ أَكْبَرُ</td></tr>
<tr><td>أَشْهَدُ أَنْ لَا إِلَٰهَ إِلَّا اللَّهُ</td><td>أَشْهَدُ أَنْ لَا إِلَٰهَ إِلَّا اللَّهُ</td></tr>
<tr><td>أَشْهَدُ أَنَّ مُحَمَّدًا رَّسُولُ اللَّهِ</td><td>أَشْهَدُ أَنَّ مُحَمَّدًا رَّسُولُ اللَّهِ</td></tr>
<tr><td>حَيَّ عَلَى الصَّلَاةِ</td><td>لَا حَوْلَ وَلَا قُوَّةَ إِلَّا بِاللَّهِ</td></tr>
<tr><td>حَيَّ عَلَى الْفَلَاحِ</td><td>لَا حَوْلَ وَلَا قُوَّةَ إِلَّا بِاللَّهِ</td></tr>
<tr><td>اَللّٰهُ أَكْبَرُ، اَللّٰهُ أَكْبَرُ</td><td>اَللّٰهُ أَكْبَرُ، اَللّٰهُ أَكْبَرُ</td></tr>
<tr><td>لَا إِلَٰهَ إِلَّا اللَّهُ</td><td>لَا إِلَٰهَ إِلَّا اللَّهُ</td></tr></table>
<p>یعنی صرف <b>حی علی الصلاۃ</b> اور <b>حی علی الفلاح</b> کے جواب میں <b>لا حول ولا قوۃ الا باللہ</b> کہا جاتا ہے؛ باقی تمام کلمات وہی دہرائے جاتے ہیں جو مؤذن کہتا ہے۔ یہ تفصیل حضرت عمر بن خطاب رضی اللہ عنہ کی روایت میں آئی ہے (صحیح مسلم: 385)۔ اذان کے دوران بات چیت روک کر جواب دینا بہتر ہے، اور اصل مقصد یہ ہے کہ اذان سن کر نماز کی تیاری کی جائے۔</p>
<h2>فجر کی اذان کا خاص جواب</h2>
<p class="arabic" dir="rtl" lang="ar">اَلصَّلَاةُ خَيْرٌ مِّنَ النَّوْمِ</p>
<p>فجر کی اذان میں مؤذن یہ کلمات کہتا ہے، یعنی نماز نیند سے بہتر ہے۔ حنفی فقہ کے مطابق اس کے جواب میں <b>صَدَقْتَ وَبَرَرْتَ</b> کہا جاتا ہے — تو نے سچ کہا اور نیکی کی بات کی۔ بعض اہلِ علم کے نزدیک یہی کلمات دہرانا بھی درست ہے، اس لیے دونوں صورتوں میں سے جو بھی اختیار کریں، اس پر اعتراض نہ کریں۔</p>
<h2>اذان کے بعد درود اور وسیلہ کی دعا</h2>
<p>اذان ختم ہو تو پہلے نبی کریم ﷺ پر درود پڑھیں — جو ایک بار درود بھیجتا ہے اللہ اس پر دس رحمتیں نازل فرماتا ہے (صحیح مسلم: 384) — پھر یہ دعا پڑھیں:</p>
<p class="arabic" dir="rtl" lang="ar">اللَّهُمَّ رَبَّ هَٰذِهِ الدَّعْوَةِ التَّامَّةِ وَالصَّلَاةِ الْقَائِمَةِ آتِ مُحَمَّدًا الْوَسِيلَةَ وَالْفَضِيلَةَ وَابْعَثْهُ مَقَامًا مَّحْمُودًا الَّذِي وَعَدْتَهُ</p>
<p><b>ترجمہ:</b> اے اللہ! اس کامل دعوت اور قائم ہونے والی نماز کے رب، محمد ﷺ کو وسیلہ اور فضیلت عطا فرما اور انہیں اس مقامِ محمود پر فائز فرما جس کا تو نے وعدہ کیا ہے۔ نبی کریم ﷺ نے فرمایا کہ جو شخص اذان سن کر یہ دعا پڑھے، قیامت کے دن اس کے لیے میری شفاعت حلال ہو جائے گی (صحیح بخاری: 614)۔</p>
<h2>اقامت کا جواب</h2>
<p>اقامت کا جواب بھی اذان کی طرح دیا جاتا ہے؛ جب مؤذن <b>قَدْ قَامَتِ الصَّلَاةُ</b> کہے تو جواب میں <b>أَقَامَهَا اللَّهُ وَأَدَامَهَا</b> کہا جاتا ہے — اللہ اسے قائم رکھے اور ہمیشہ باقی رکھے۔ اقامت کے بعد درود اور وسیلہ کی دعا نہیں پڑھی جاتی، کیونکہ نماز شروع ہونے والی ہوتی ہے۔</p>
<h2>اکثر پوچھے جانے والے سوالات</h2>
""" + faq_visible(FAQ_UR) + """
<h2>مزید دیکھیں</h2>
<div class="links"><a href="namaz-ka-tarika.html">نماز پڑھنے کا طریقہ</a><a href="chhe-kalme.html">چھ کلمے</a><a href="namaz-ke-baad-azkar.html">نماز کے بعد کے اذکار</a><a href="duas/index.html">مسنون دعائیں</a><a href="duas/durood-ibrahimi.html">درودِ ابراہیمی</a><a href="index.html">آج کی نماز کے اوقات</a></div>
<p style="margin-top:14px;color:#5b6b63">نوٹ: عربی کلمات معیاری اذان و دعا کے الفاظ ہیں اور ترجمہ و وضاحت اسی ویب سائٹ کی اپنی تحریر ہے۔ اپنی خاص صورت کے لیے معتبر عالم سے رجوع کریں۔</p>"""
write(os.path.join(DOCS, 'azan-ka-jawab.html'), replace_card(t, card))

# --- EN page ---
tpl = open(os.path.join(DOCS, 'english', 'chhe-kalme.html'), encoding='utf-8').read()
t = head_common(tpl,
    "How to Respond to the Azan (Adhan) and the Dua After It | Pakistan Islam Portal",
    "The Sunnah way to respond to the azan: repeating the muazzin's words, the reply at Hayya alas-salah, the Fajr azan reply, the iqamah reply, and the dua after azan with Arabic text and meaning.",
    "https://pakistanislam.tech/english/azan-ka-jawab.html",
    "https://pakistanislam.tech/english/azan-ka-jawab.html",
    "https://pakistanislam.tech/azan-ka-jawab.html")
t = set_faq_ld(t, FAQ_EN)
tilt = """<h1>🕌 How to Respond to the Azan and the Dua After It</h1>
<p>The azan (adhan) is heard five times a day, yet many people do not know its <b>Sunnah response</b>. The Prophet ﷺ taught: when you hear the muazzin, say what he says; then send blessings upon me; then ask Allah to grant me al-Wasilah (Sahih Muslim: 384). This page gives the reply to every phrase of the azan, the special Fajr and iqamah replies, and the dua to read when the azan ends.</p>
<h2>Reply to each phrase of the azan</h2>
<table><tr><th>The muazzin says</th><th>You reply</th></tr>
<tr><td>Allahu Akbar, Allahu Akbar</td><td>Allahu Akbar, Allahu Akbar</td></tr>
<tr><td>Ashhadu an la ilaha illallah</td><td>Ashhadu an la ilaha illallah</td></tr>
<tr><td>Ashhadu anna Muhammadan Rasulullah</td><td>Ashhadu anna Muhammadan Rasulullah</td></tr>
<tr><td>Hayya alas-salah (come to prayer)</td><td>La hawla wa la quwwata illa billah</td></tr>
<tr><td>Hayya alal-falah (come to success)</td><td>La hawla wa la quwwata illa billah</td></tr>
<tr><td>Allahu Akbar, Allahu Akbar</td><td>Allahu Akbar, Allahu Akbar</td></tr>
<tr><td>La ilaha illallah</td><td>La ilaha illallah</td></tr></table>
<p>Only at <b>Hayya alas-salah</b> and <b>Hayya alal-falah</b> is the reply different — <b>La hawla wa la quwwata illa billah</b> (there is no power to avoid sin and no strength to do good except through Allah); every other phrase is repeated exactly. This detail comes from the narration of Umar ibn al-Khattab (Sahih Muslim: 385). It is best to pause conversation while the azan is called, and its real purpose is that hearing it, you prepare for prayer.</p>
<h2>The special reply in the Fajr azan</h2>
<p class="ar" dir="rtl" lang="ar">اَلصَّلَاةُ خَيْرٌ مِّنَ النَّوْمِ</p>
<p>In the Fajr azan the muazzin says <b>As-salatu khayrun minan-nawm</b> — prayer is better than sleep. In Hanafi fiqh the reply is <b>Sadaqta wa bararta</b> — you have spoken the truth and said what is good. Some scholars also hold that repeating the same words is correct, so whichever you follow, do not object to the other.</p>
<h2>Durood and the dua for al-Wasilah after the azan</h2>
<p>When the azan ends, first send blessings (durood) upon the Prophet ﷺ — whoever sends one blessing upon him, Allah sends ten upon that person (Sahih Muslim: 384) — then recite this dua:</p>
<p class="ar" dir="rtl" lang="ar">اللَّهُمَّ رَبَّ هَٰذِهِ الدَّعْوَةِ التَّامَّةِ وَالصَّلَاةِ الْقَائِمَةِ آتِ مُحَمَّدًا الْوَسِيلَةَ وَالْفَضِيلَةَ وَابْعَثْهُ مَقَامًا مَّحْمُودًا الَّذِي وَعَدْتَهُ</p>
<p><b>Transliteration:</b> Allahumma Rabba hadhihid-da'watit-tammah was-salatil-qa'imah, ati Muhammadanil-wasilata wal-fadilah, wab'ath-hu maqaman mahmudanil-ladhi wa'adtah. <b>Meaning:</b> O Allah, Lord of this perfect call and of the prayer about to be established, grant Muhammad ﷺ al-Wasilah and excellence, and raise him to the praised station You promised him. The Prophet ﷺ said that whoever recites this upon hearing the azan, his intercession will be granted for that person on the Day of Resurrection (Sahih al-Bukhari: 614).</p>
<h2>Replying to the iqamah</h2>
<p>The iqamah is answered in the same way as the azan; when the muazzin says <b>Qad qamatis-salah</b> (the prayer is about to begin), the reply is <b>Aqamahallahu wa adamaha</b> — may Allah keep it established and lasting. The durood and the dua for al-Wasilah are not recited after the iqamah, because the prayer is about to start.</p>
<h2>Frequently asked questions</h2>
""" + faq_visible_en(FAQ_EN) + """
<h2>See also</h2>
<div class="links"><a href="/english/namaz-ka-tarika.html">How to Pray Salah</a><a href="/english/chhe-kalme.html">Six Kalmas</a><a href="/english/namaz-ke-baad-azkar.html">Adhkar After Prayer</a><a href="/english/duas/index.html">Masnoon Duas</a><a href="/english/duas/durood-ibrahimi.html">Durood-e-Ibrahimi</a><a href="/english/">Today's Prayer Times</a></div>
<p style="margin-top:14px;color:#5b6b63">Note: The Arabic is the standard wording of the azan and dua; the translation and explanation are this website's own writing. For your specific situation, consult a reliable scholar.</p>"""
write(os.path.join(DOCS, 'english', 'azan-ka-jawab.html'), replace_tilt(t, tilt))

# --- hub links ---
patch_file(os.path.join(DOCS, 'namaz-ka-tarika.html'),
           '<a href="chhe-kalme.html">چھ کلمے</a>',
           '<a href="azan-ka-jawab.html">اذان کا جواب</a>')
patch_file(os.path.join(DOCS, 'english', 'namaz-ka-tarika.html'),
           '<a href="/english/chhe-kalme.html">Six Kalmas</a>',
           '<a href="/english/azan-ka-jawab.html">How to Respond to the Azan</a>')
patch_file(os.path.join(DOCS, 'chhe-kalme.html'),
           '<a href="namaz-ke-baad-azkar.html">نماز کے بعد کے اذکار</a>',
           '<a href="azan-ka-jawab.html">اذان کا جواب</a>', must=False)
patch_file(os.path.join(DOCS, 'english', 'chhe-kalme.html'),
           '<a href="/english/namaz-ke-baad-azkar.html">Adhkar After Prayer</a>',
           '<a href="/english/azan-ka-jawab.html">How to Respond to the Azan</a>', must=False)

# --- SITEMAP_STATIC ---
upd = os.path.join(ROOT, 'scripts', 'update.py')
s = open(upd, encoding='utf-8').read()
if '"azan-ka-jawab.html"' not in s:
    anchor = '    "english/chhe-kalme.html",'
    assert s.count(anchor) == 1, 'sitemap anchor not found'
    s = s.replace(anchor, anchor + '\n    "azan-ka-jawab.html",\n    "english/azan-ka-jawab.html",', 1)
    write(upd, s)
else:
    print('SKIP (already present): scripts/update.py SITEMAP_STATIC')

# --- validation ---
NEW = {'azan-ka-jawab.html': FAQ_UR, 'english/azan-ka-jawab.html': FAQ_EN}
EDITED = ['namaz-ka-tarika.html', 'english/namaz-ka-tarika.html',
          'chhe-kalme.html', 'english/chhe-kalme.html']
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
        errs.append(rel + ': Naskh Arabic font missing for Arabic blocks')
print('VALIDATION ERRORS:', errs if errs else 'NONE — 2 new + 4 edited pages OK')
