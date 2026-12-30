# -*- coding: utf-8 -*-
"""DEC30 daily run: Chhe Kalme (چھ کلمے) page pair UR+EN (competitor gap).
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
    ("چھ کلمے کون سے ہیں؟",
     "چھ کلمے یہ ہیں: پہلا کلمہ طیب، دوسرا کلمہ شہادت، تیسرا کلمہ تمجید، چوتھا کلمہ توحید، پانچواں کلمہ استغفار اور چھٹا کلمہ ردِ کفر۔ یہ برصغیر میں بچوں اور نئے مسلمانوں کو ایمان کی بنیادی باتیں سکھانے کے لیے ترتیب دیے گئے ہیں۔"),
    ("پہلا کلمہ کیا ہے؟",
     "پہلا کلمہ طیب ہے: لَا إِلَٰهَ إِلَّا اللَّهُ مُحَمَّدٌ رَّسُولُ اللَّهِ — اللہ کے سوا کوئی معبود نہیں، محمد ﷺ اللہ کے رسول ہیں۔ یہی کلمہ اسلام کی بنیاد ہے۔"),
    ("کیا چھ کلمے قرآن یا حدیث میں ایک ساتھ آئے ہیں؟",
     "نہیں، چھ کلمے اسی ترتیب اور فہرست کی صورت میں قرآن یا کسی ایک حدیث میں نہیں آئے۔ ان کے الفاظ اور مفاہیم قرآن و حدیث سے لیے گئے ہیں اور برصغیر کے علماء نے انہیں تعلیمی ترتیب میں جمع کیا ہے؛ پانچویں اور چھٹے کلمے کے الفاظ مختلف دعاؤں سے مرتب ہیں، اس لیے کتابوں میں معمولی فرق مل سکتا ہے۔"),
    ("چھٹے کلمے (ردِ کفر) کا مطلب کیا ہے؟",
     "چھٹے کلمے میں بندہ اللہ کی پناہ مانگتا ہے کہ وہ جانتے بوجھتے اس کے ساتھ کسی کو شریک کرے، انجانے میں ہونے والے شرک و گناہ کی معافی چاہتا ہے، کفر، شرک اور تمام گناہوں سے بیزاری ظاہر کرتا ہے اور اسلام و ایمان کا اقرار کرتا ہے۔"),
]
FAQ_EN = [
    ("What are the six kalmas?",
     "The six kalmas are: the first, Kalma Tayyab; the second, Kalma Shahadat; the third, Kalma Tamjeed; the fourth, Kalma Tauheed; the fifth, Kalma Astaghfar; and the sixth, Kalma Radd-e-Kufr. They were arranged in South Asia to teach children and new Muslims the basics of faith."),
    ("What is the first kalma?",
     "The first kalma is Kalma Tayyab: La ilaha illallahu Muhammadur Rasulullah — there is no god but Allah, and Muhammad ﷺ is the Messenger of Allah. This declaration is the foundation of Islam."),
    ("Are the six kalmas found together in the Quran or Hadith?",
     "No — the six kalmas do not appear as one list, in this order, in the Quran or in any single hadith. Their words and meanings are taken from the Quran and Hadith, and scholars in South Asia gathered them into this teaching order; the wording of the fifth and sixth is compiled from several duas, so small variations can be found between books."),
    ("What does the sixth kalma (Radd-e-Kufr) mean?",
     "In the sixth kalma a person seeks Allah's refuge from knowingly associating anything with Him, asks forgiveness for any shirk or sin committed unknowingly, declares himself free of disbelief, shirk and all sins, and affirms Islam and faith."),
]

# --- UR page ---
tpl = open(os.path.join(DOCS, 'zakat-ul-fitr.html'), encoding='utf-8').read()
if 'table{' not in tpl:
    tpl = add_css(tpl, TABLE_CSS_UR)
t = head_common(tpl,
    "چھ کلمے — عربی متن، اردو ترجمہ اور مفہوم | پاکستان اسلام پورٹل",
    "چھ کلمے مکمل عربی متن اور اردو ترجمے کے ساتھ: کلمہ طیب، کلمہ شہادت، کلمہ تمجید، کلمہ توحید، کلمہ استغفار اور کلمہ ردِ کفر — ہر کلمے کا نام، مطلب اور آسان وضاحت۔",
    "https://pakistanislam.tech/chhe-kalme.html",
    "https://pakistanislam.tech/english/chhe-kalme.html",
    "https://pakistanislam.tech/chhe-kalme.html")
t = set_faq_ld(t, FAQ_UR)
card = """<h1>📿 چھ کلمے — عربی متن، اردو ترجمہ اور مفہوم</h1>
<p>برصغیر کے مسلمان بچوں کو سب سے پہلے <b>چھ کلمے</b> یاد کرائے جاتے ہیں۔ ان مختصر جملوں میں توحید، رسالت، اللہ کی حمد و ثنا، استغفار اور کفر و شرک سے بیزاری — ایمان کی بنیادی باتیں — سمٹ آتی ہیں۔ اس صفحے پر ہر کلمہ عربی متن اور اردو ترجمے کے ساتھ دیا گیا ہے تاکہ یاد کرنے کے ساتھ اس کا مطلب بھی سمجھ آئے۔</p>
<table><tr><th>نمبر</th><th>نام</th><th>مفہوم</th></tr>
<tr><td>1</td><td>کلمہ طیب</td><td>اللہ کے سوا کوئی معبود نہیں، محمد ﷺ اللہ کے رسول ہیں</td></tr>
<tr><td>2</td><td>کلمہ شہادت</td><td>اسی بات کی گواہی دینا</td></tr>
<tr><td>3</td><td>کلمہ تمجید</td><td>اللہ کی پاکی، حمد، توحید اور بڑائی کا بیان</td></tr>
<tr><td>4</td><td>کلمہ توحید</td><td>اللہ اکیلا ہے، بادشاہی و حمد اسی کی ہے، زندگی و موت اسی کے ہاتھ میں ہے</td></tr>
<tr><td>5</td><td>کلمہ استغفار</td><td>ہر معلوم و نامعلوم گناہ کی معافی مانگنا</td></tr>
<tr><td>6</td><td>کلمہ ردِ کفر</td><td>کفر، شرک اور گناہوں سے بیزاری اور اسلام کا اقرار</td></tr></table>
<h2>پہلا کلمہ — کلمہ طیب</h2>
<p class="arabic" dir="rtl" lang="ar">لَا إِلَٰهَ إِلَّا اللَّهُ مُحَمَّدٌ رَّسُولُ اللَّهِ</p>
<p><b>ترجمہ:</b> اللہ کے سوا کوئی معبود نہیں، محمد ﷺ اللہ کے رسول ہیں۔ اس کلمے کے دونوں حصے قرآن کے الفاظ ہیں — ”لَا إِلَٰهَ إِلَّا اللَّهُ“ سورۃ محمد (47:19) میں اور ”مُحَمَّدٌ رَّسُولُ اللَّهِ“ سورۃ الفتح (48:29) میں آیا ہے۔ یہی جملہ اسلام میں داخلے اور ایمان کی بنیاد ہے۔</p>
<h2>دوسرا کلمہ — کلمہ شہادت</h2>
<p class="arabic" dir="rtl" lang="ar">أَشْهَدُ أَنْ لَا إِلَٰهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ وَأَشْهَدُ أَنَّ مُحَمَّدًا عَبْدُهُ وَرَسُولُهُ</p>
<p><b>ترجمہ:</b> میں گواہی دیتا ہوں کہ اللہ کے سوا کوئی معبود نہیں، وہ اکیلا ہے، اس کا کوئی شریک نہیں، اور میں گواہی دیتا ہوں کہ محمد ﷺ اس کے بندے اور رسول ہیں۔ یہی الفاظ وضو کے بعد پڑھنے کی حدیث میں آئے ہیں (صحیح مسلم: 234)۔</p>
<h2>تیسرا کلمہ — کلمہ تمجید</h2>
<p class="arabic" dir="rtl" lang="ar">سُبْحَانَ اللَّهِ وَالْحَمْدُ لِلَّهِ وَلَا إِلَٰهَ إِلَّا اللَّهُ وَاللَّهُ أَكْبَرُ وَلَا حَوْلَ وَلَا قُوَّةَ إِلَّا بِاللَّهِ الْعَلِيِّ الْعَظِيمِ</p>
<p><b>ترجمہ:</b> اللہ پاک ہے، اور سب تعریفیں اللہ کے لیے ہیں، اور اللہ کے سوا کوئی معبود نہیں، اور اللہ سب سے بڑا ہے، اور گناہ سے بچنے کی طاقت اور نیکی کی توفیق صرف اللہ کی طرف سے ہے جو بلند اور عظمت والا ہے۔</p>
<h2>چوتھا کلمہ — کلمہ توحید</h2>
<p class="arabic" dir="rtl" lang="ar">لَا إِلَٰهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ، لَهُ الْمُلْكُ وَلَهُ الْحَمْدُ، يُحْيِي وَيُمِيتُ وَهُوَ حَيٌّ لَا يَمُوتُ أَبَدًا أَبَدًا، ذُو الْجَلَالِ وَالْإِكْرَامِ، بِيَدِهِ الْخَيْرُ وَهُوَ عَلَىٰ كُلِّ شَيْءٍ قَدِيرٌ</p>
<p><b>ترجمہ:</b> اللہ کے سوا کوئی معبود نہیں، وہ اکیلا ہے، اس کا کوئی شریک نہیں؛ بادشاہی اسی کی ہے اور حمد اسی کے لیے ہے؛ وہ زندگی دیتا ہے اور موت دیتا ہے اور وہ زندہ ہے، کبھی نہیں مرے گا؛ وہ جلال و اکرام والا ہے، بھلائی اسی کے ہاتھ میں ہے اور وہ ہر چیز پر قادر ہے۔</p>
<h2>پانچواں کلمہ — کلمہ استغفار</h2>
<p class="arabic" dir="rtl" lang="ar">أَسْتَغْفِرُ اللَّهَ رَبِّي مِنْ كُلِّ ذَنْبٍ أَذْنَبْتُهُ عَمَدًا أَوْ خَطَأً سِرًّا أَوْ عَلَانِيَةً وَأَتُوبُ إِلَيْهِ مِنَ الذَّنْبِ الَّذِي أَعْلَمُ وَمِنَ الذَّنْبِ الَّذِي لَا أَعْلَمُ، إِنَّكَ أَنْتَ عَلَّامُ الْغُيُوبِ وَسَتَّارُ الْعُيُوبِ وَغَفَّارُ الذُّنُوبِ، وَلَا حَوْلَ وَلَا قُوَّةَ إِلَّا بِاللَّهِ الْعَلِيِّ الْعَظِيمِ</p>
<p><b>ترجمہ:</b> میں اللہ سے، جو میرا رب ہے، ہر اس گناہ کی معافی مانگتا ہوں جو میں نے جان بوجھ کر یا بھول کر، چھپ کر یا کھلم کھلا کیا، اور اس گناہ سے توبہ کرتا ہوں جو مجھے معلوم ہے اور جو معلوم نہیں۔ بے شک تو ہی غیبوں کو خوب جاننے والا، عیبوں کو چھپانے والا اور گناہوں کو بخشنے والا ہے، اور گناہ سے بچنے کی طاقت اور نیکی کی توفیق صرف اللہ کی طرف سے ہے جو بلند اور عظمت والا ہے۔</p>
<h2>چھٹا کلمہ — کلمہ ردِ کفر</h2>
<p class="arabic" dir="rtl" lang="ar">اللَّهُمَّ إِنِّي أَعُوذُ بِكَ مِنْ أَنْ أُشْرِكَ بِكَ شَيْئًا وَأَنَا أَعْلَمُ بِهِ وَأَسْتَغْفِرُكَ لِمَا لَا أَعْلَمُ بِهِ، تُبْتُ عَنْهُ وَتَبَرَّأْتُ مِنَ الْكُفْرِ وَالشِّرْكِ وَالْكَذِبِ وَالْغِيبَةِ وَالْبِدْعَةِ وَالنَّمِيمَةِ وَالْفَوَاحِشِ وَالْبُهْتَانِ وَالْمَعَاصِي كُلِّهَا وَأَسْلَمْتُ وَأَقُولُ لَا إِلَٰهَ إِلَّا اللَّهُ مُحَمَّدٌ رَّسُولُ اللَّهِ</p>
<p><b>ترجمہ:</b> اے اللہ! میں تیری پناہ مانگتا ہوں اس سے کہ جانتے بوجھتے تیرے ساتھ کسی کو شریک کروں، اور جو (شرک) مجھے معلوم نہیں اس کی معافی چاہتا ہوں؛ میں اس سے توبہ کرتا ہوں اور کفر، شرک، جھوٹ، غیبت، بدعت، چغلی، بے حیائی، بہتان اور تمام گناہوں سے بیزار ہوتا ہوں، اسلام لاتا ہوں اور کہتا ہوں: اللہ کے سوا کوئی معبود نہیں، محمد ﷺ اللہ کے رسول ہیں۔</p>
<h2>چھ کلموں کی اصل — ایک دیانت دارانہ نوٹ</h2>
<p>چھ کلمے اسی فہرست اور ترتیب کی صورت میں <b>قرآن یا کسی ایک حدیث میں نہیں آئے</b>۔ ان کے الفاظ اور مفاہیم قرآن و حدیث سے لیے گئے ہیں اور برصغیر کے علماء نے انہیں بچوں اور نئے مسلمانوں کی تعلیم کے لیے اس ترتیب میں جمع کیا ہے۔ پانچویں اور چھٹے کلمے کے الفاظ مختلف دعاؤں سے مرتب ہیں، اس لیے مختلف کتابوں میں معمولی لفظی فرق مل سکتا ہے — مفہوم ایک ہی رہتا ہے۔ ان کلموں کو یاد کرنا اور ان کے مطلب پر عمل کرنا ایمان کی مضبوط بنیاد ہے؛ کسی مقررہ تعداد یا خاص فضیلت کا دعویٰ اسی صورت میں قبول کریں جب اس کی صحیح حدیث موجود ہو۔</p>
<h2>اکثر پوچھے جانے والے سوالات</h2>
""" + faq_visible(FAQ_UR) + """
<h2>مزید دیکھیں</h2>
<div class="links"><a href="ayatul-kursi.html">آیت الکرسی</a><a href="namaz-ka-tarika.html">نماز پڑھنے کا طریقہ</a><a href="namaz-ke-baad-azkar.html">نماز کے بعد کے اذکار</a><a href="duas/index.html">مسنون دعائیں</a><a href="surah/fatiha.html">سورۃ الفاتحہ — مکمل ترجمہ</a><a href="index.html">آج کی نماز کے اوقات</a></div>
<p style="margin-top:14px;color:#5b6b63">نوٹ: عربی متن معیاری کلموں کے الفاظ ہیں اور ترجمہ و وضاحت اسی ویب سائٹ کی اپنی تحریر ہے۔ اپنی خاص صورت کے لیے معتبر عالم سے رجوع کریں۔</p>"""
write(os.path.join(DOCS, 'chhe-kalme.html'), replace_card(t, card))

# --- EN page ---
tpl = open(os.path.join(DOCS, 'english', 'zakat-ul-fitr.html'), encoding='utf-8').read()
if 'table{' not in tpl:
    tpl = add_css(tpl, TABLE_CSS_EN)
t = head_common(tpl,
    "Six Kalmas — Arabic Text, Transliteration and Meaning | Pakistan Islam Portal",
    "The six kalmas with full Arabic text and English meaning: Kalma Tayyab, Shahadat, Tamjeed, Tauheed, Astaghfar and Radd-e-Kufr — each kalma's name, meaning and a simple explanation.",
    "https://pakistanislam.tech/english/chhe-kalme.html",
    "https://pakistanislam.tech/english/chhe-kalme.html",
    "https://pakistanislam.tech/chhe-kalme.html")
t = set_faq_ld(t, FAQ_EN)
tilt = """<h1>📿 Six Kalmas — Arabic Text, Transliteration and Meaning</h1>
<p>Muslim children in South Asia are usually taught the <b>six kalmas</b> before anything else. In these short sentences the basics of faith are gathered together: the oneness of Allah, the messengership of Muhammad ﷺ, praise of Allah, seeking forgiveness, and turning away from disbelief and shirk. On this page each kalma is given with its Arabic text, transliteration and meaning, so it can be memorised with understanding.</p>
<table><tr><th>No.</th><th>Name</th><th>Meaning in brief</th></tr>
<tr><td>1</td><td>Kalma Tayyab</td><td>There is no god but Allah; Muhammad ﷺ is the Messenger of Allah</td></tr>
<tr><td>2</td><td>Kalma Shahadat</td><td>Bearing witness to the same</td></tr>
<tr><td>3</td><td>Kalma Tamjeed</td><td>Declaring Allah's purity, praise, oneness and greatness</td></tr>
<tr><td>4</td><td>Kalma Tauheed</td><td>Allah is One; sovereignty and praise are His; life and death are in His hand</td></tr>
<tr><td>5</td><td>Kalma Astaghfar</td><td>Seeking forgiveness for every sin, known and unknown</td></tr>
<tr><td>6</td><td>Kalma Radd-e-Kufr</td><td>Rejecting disbelief, shirk and sins, and affirming Islam</td></tr></table>
<h2>First Kalma — Kalma Tayyab</h2>
<p class="ar" dir="rtl" lang="ar">لَا إِلَٰهَ إِلَّا اللَّهُ مُحَمَّدٌ رَّسُولُ اللَّهِ</p>
<p><b>Transliteration:</b> La ilaha illallahu Muhammadur Rasulullah. <b>Meaning:</b> There is no god but Allah, and Muhammad ﷺ is the Messenger of Allah. Both halves are Quranic words — "La ilaha illallah" appears in Surah Muhammad (47:19) and "Muhammadur Rasulullah" in Surah Al-Fath (48:29). This declaration is the foundation of Islam and faith.</p>
<h2>Second Kalma — Kalma Shahadat</h2>
<p class="ar" dir="rtl" lang="ar">أَشْهَدُ أَنْ لَا إِلَٰهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ وَأَشْهَدُ أَنَّ مُحَمَّدًا عَبْدُهُ وَرَسُولُهُ</p>
<p><b>Transliteration:</b> Ashhadu an la ilaha illallahu wahdahu la sharika lahu, wa ashhadu anna Muhammadan abduhu wa rasuluh. <b>Meaning:</b> I bear witness that there is no god but Allah, alone, with no partner, and I bear witness that Muhammad ﷺ is His servant and Messenger. These same words appear in the hadith about what to say after wudu (Sahih Muslim: 234).</p>
<h2>Third Kalma — Kalma Tamjeed</h2>
<p class="ar" dir="rtl" lang="ar">سُبْحَانَ اللَّهِ وَالْحَمْدُ لِلَّهِ وَلَا إِلَٰهَ إِلَّا اللَّهُ وَاللَّهُ أَكْبَرُ وَلَا حَوْلَ وَلَا قُوَّةَ إِلَّا بِاللَّهِ الْعَلِيِّ الْعَظِيمِ</p>
<p><b>Transliteration:</b> Subhanallahi wal-hamdu lillahi wa la ilaha illallahu wallahu akbar, wa la hawla wa la quwwata illa billahil-aliyyil-azeem. <b>Meaning:</b> Glory be to Allah, and all praise belongs to Allah, and there is no god but Allah, and Allah is the Greatest; and there is no power to avoid sin and no strength to do good except through Allah, the Most High, the Most Great.</p>
<h2>Fourth Kalma — Kalma Tauheed</h2>
<p class="ar" dir="rtl" lang="ar">لَا إِلَٰهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ، لَهُ الْمُلْكُ وَلَهُ الْحَمْدُ، يُحْيِي وَيُمِيتُ وَهُوَ حَيٌّ لَا يَمُوتُ أَبَدًا أَبَدًا، ذُو الْجَلَالِ وَالْإِكْرَامِ، بِيَدِهِ الْخَيْرُ وَهُوَ عَلَىٰ كُلِّ شَيْءٍ قَدِيرٌ</p>
<p><b>Transliteration:</b> La ilaha illallahu wahdahu la sharika lahu, lahul-mulku wa lahul-hamdu, yuhyi wa yumeetu wa huwa hayyun la yamootu abadan abada, dhul-jalali wal-ikram, bi-yadihil-khayru wa huwa ala kulli shay'in qadeer. <b>Meaning:</b> There is no god but Allah, alone, with no partner; sovereignty is His and praise belongs to Him; He gives life and causes death, and He is alive and never dies; He is full of majesty and honour, all good is in His hand, and He has power over everything.</p>
<h2>Fifth Kalma — Kalma Astaghfar</h2>
<p class="ar" dir="rtl" lang="ar">أَسْتَغْفِرُ اللَّهَ رَبِّي مِنْ كُلِّ ذَنْبٍ أَذْنَبْتُهُ عَمَدًا أَوْ خَطَأً سِرًّا أَوْ عَلَانِيَةً وَأَتُوبُ إِلَيْهِ مِنَ الذَّنْبِ الَّذِي أَعْلَمُ وَمِنَ الذَّنْبِ الَّذِي لَا أَعْلَمُ، إِنَّكَ أَنْتَ عَلَّامُ الْغُيُوبِ وَسَتَّارُ الْعُيُوبِ وَغَفَّارُ الذُّنُوبِ، وَلَا حَوْلَ وَلَا قُوَّةَ إِلَّا بِاللَّهِ الْعَلِيِّ الْعَظِيمِ</p>
<p><b>Transliteration:</b> Astaghfirullaha rabbi min kulli dhanbin adhnabtuhu amadan aw khata'an sirran aw alaniyatan wa atoobu ilayhi minadh-dhanbil-ladhi a'lamu wa minadh-dhanbil-ladhi la a'lam, innaka anta allamul-ghuyoobi wa sattarul-uyoobi wa ghaffarudh-dhunoob, wa la hawla wa la quwwata illa billahil-aliyyil-azeem. <b>Meaning:</b> I seek forgiveness from Allah, my Lord, for every sin I committed knowingly or by mistake, secretly or openly, and I repent to Him from the sin I know and the sin I do not know. Truly You are the Knower of the unseen, the Concealer of faults and the Forgiver of sins; and there is no power to avoid sin and no strength to do good except through Allah, the Most High, the Most Great.</p>
<h2>Sixth Kalma — Kalma Radd-e-Kufr</h2>
<p class="ar" dir="rtl" lang="ar">اللَّهُمَّ إِنِّي أَعُوذُ بِكَ مِنْ أَنْ أُشْرِكَ بِكَ شَيْئًا وَأَنَا أَعْلَمُ بِهِ وَأَسْتَغْفِرُكَ لِمَا لَا أَعْلَمُ بِهِ، تُبْتُ عَنْهُ وَتَبَرَّأْتُ مِنَ الْكُفْرِ وَالشِّرْكِ وَالْكَذِبِ وَالْغِيبَةِ وَالْبِدْعَةِ وَالنَّمِيمَةِ وَالْفَوَاحِشِ وَالْبُهْتَانِ وَالْمَعَاصِي كُلِّهَا وَأَسْلَمْتُ وَأَقُولُ لَا إِلَٰهَ إِلَّا اللَّهُ مُحَمَّدٌ رَّسُولُ اللَّهِ</p>
<p><b>Transliteration:</b> Allahumma inni a'oodhu bika min an ushrika bika shay'an wa ana a'lamu bihi wa astaghfiruka lima la a'lamu bihi, tubtu anhu wa tabarra'tu minal-kufri wash-shirki wal-kadhibi wal-gheebati wal-bid'ati wan-nameemati wal-fawahishi wal-buhtani wal-ma'asi kulliha wa aslamtu wa aqoolu la ilaha illallahu Muhammadur Rasulullah. <b>Meaning:</b> O Allah, I seek Your refuge from knowingly associating anything with You, and I ask Your forgiveness for what I do not know; I repent of it and declare myself free of disbelief, shirk, lying, backbiting, innovation, tale-bearing, indecency, slander and all sins; I submit to Islam and I say: there is no god but Allah, and Muhammad ﷺ is the Messenger of Allah.</p>
<h2>Where do the six kalmas come from? An honest note</h2>
<p>The six kalmas do <b>not appear as one list, in this order, in the Quran or in any single hadith</b>. Their words and meanings are taken from the Quran and Hadith, and scholars in South Asia gathered them into this order to teach children and new Muslims. The wording of the fifth and sixth is compiled from several duas, so small variations in wording can be found between books — the meaning stays the same. Learning these kalmas and living by their meaning is a firm foundation of faith; accept a claim of a fixed count or a special reward only where an authentic hadith supports it.</p>
<h2>Frequently asked questions</h2>
""" + faq_visible_en(FAQ_EN) + """
<h2>See also</h2>
<div class="links"><a href="/english/ayatul-kursi.html">Ayatul Kursi</a><a href="/english/namaz-ka-tarika.html">How to Pray Salah</a><a href="/english/namaz-ke-baad-azkar.html">Adhkar After Prayer</a><a href="/english/duas/index.html">Masnoon Duas</a><a href="/english/surah/fatiha.html">Surah Al-Fatiha — Full Translation</a><a href="/english/">Today's Prayer Times</a></div>
<p style="margin-top:14px;color:#5b6b63">Note: The Arabic is the standard wording of the kalmas; the translation and explanation are this website's own writing. For your specific situation, consult a reliable scholar.</p>"""
write(os.path.join(DOCS, 'english', 'chhe-kalme.html'), replace_tilt(t, tilt))

# --- hub links ---
patch_file(os.path.join(DOCS, 'namaz-ka-tarika.html'),
           '<a href="namaz-e-juma.html">جمعہ کی نماز کا طریقہ</a>',
           '<a href="chhe-kalme.html">چھ کلمے</a>')
patch_file(os.path.join(DOCS, 'english', 'namaz-ka-tarika.html'),
           '<a href="/english/namaz-e-juma.html">How to Pray Jumu\'ah</a>',
           '<a href="/english/chhe-kalme.html">Six Kalmas</a>')
patch_file(os.path.join(DOCS, 'ayatul-kursi.html'),
           '<a href="namaz-ke-baad-azkar.html">نماز کے بعد کے اذکار</a>',
           '<a href="chhe-kalme.html">چھ کلمے</a>', must=False)
patch_file(os.path.join(DOCS, 'english', 'ayatul-kursi.html'),
           '<a href="/english/namaz-ke-baad-azkar.html">Adhkar After Prayer</a>',
           '<a href="/english/chhe-kalme.html">Six Kalmas</a>', must=False)

# --- SITEMAP_STATIC ---
upd = os.path.join(ROOT, 'scripts', 'update.py')
s = open(upd, encoding='utf-8').read()
if '"chhe-kalme.html"' not in s:
    anchor = '    "english/namaz-e-juma.html",'
    assert s.count(anchor) == 1, 'sitemap anchor not found'
    s = s.replace(anchor, anchor + '\n    "chhe-kalme.html",\n    "english/chhe-kalme.html",', 1)
    write(upd, s)
else:
    print('SKIP (already present): scripts/update.py SITEMAP_STATIC')

# --- validation ---
NEW = {'chhe-kalme.html': FAQ_UR, 'english/chhe-kalme.html': FAQ_EN}
EDITED = ['namaz-ka-tarika.html', 'english/namaz-ka-tarika.html',
          'ayatul-kursi.html', 'english/ayatul-kursi.html']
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
