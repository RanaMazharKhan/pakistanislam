# -*- coding: utf-8 -*-
"""DEC24 daily run: Namaz ke baad ke Azkar (نماز کے بعد کے اذکار) page pair UR+EN
(competitor gap). Competitor check 24 Dec 2026: rotation/Cluster P complete, no new
GSC export; azkar-after-prayer is a standard, heavily searched topic on competitor
Islam sections (UrduPoint/HamariWeb/Darsaal pattern; search surfaced islamqa/azkar
sites with the same topic) and our site had no dedicated page. Seasonal next 60 days
covered (Ayyam-e-Beed 23-25 Dec, Shab-e-Meraj night 5-6 Jan, Shaban, Shab-e-Barat
expected late Jan, Ramadan 8/9 Feb). All content original; adhkar texts standard
(Muslim 591/593/597, Bukhari 844); grading notes honest; Hanafi note."""
import json, os, re

ROOT = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(ROOT, 'docs')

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



ISTIGHFAR_AR = "أَسْتَغْفِرُ اللَّهَ، أَسْتَغْفِرُ اللَّهَ، أَسْتَغْفِرُ اللَّهَ، اللَّهُمَّ أَنْتَ السَّلَامُ وَمِنْكَ السَّلَامُ، تَبَارَكْتَ يَا ذَا الْجَلَالِ وَالْإِكْرَامِ"
TAHLIL_AR = "لَا إِلَهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ، لَهُ الْمُلْكُ وَلَهُ الْحَمْدُ وَهُوَ عَلَى كُلِّ شَيْءٍ قَدِيرٌ، اللَّهُمَّ لَا مَانِعَ لِمَا أَعْطَيْتَ، وَلَا مُعْطِيَ لِمَا مَنَعْتَ، وَلَا يَنْفَعُ ذَا الْجَدِّ مِنْكَ الْجَدُّ"
TASBIH_AR = "سُبْحَانَ اللَّهِ (33) — الْحَمْدُ لِلَّهِ (33) — اللَّهُ أَكْبَرُ (33)"
AYNI_AR = "اللَّهُمَّ أَعِنِّي عَلَى ذِكْرِكَ وَشُكْرِكَ وَحُسْنِ عِبَادَتِكَ"
FAJR_DUA_AR = "اللَّهُمَّ إِنِّي أَسْأَلُكَ عِلْمًا نَافِعًا، وَرِزْقًا طَيِّبًا، وَعَمَلًا مُتَقَبَّلًا"

FAQ_UR = [
    ("فرض نماز کے بعد سب سے پہلے کیا پڑھیں؟",
     "سلام پھیرنے کے بعد تین مرتبہ «أَسْتَغْفِرُ اللَّهَ» کہیں، پھر «اللَّهُمَّ أَنْتَ السَّلَامُ وَمِنْكَ السَّلَامُ، تَبَارَكْتَ يَا ذَا الْجَلَالِ وَالْإِكْرَامِ» پڑھیں۔ یہ نبی کریم ﷺ کا معمول تھا (صحیح مسلم 591)۔ اس کے بعد اس صفحے پر دیے گئے باقی اذکار ترتیب سے پڑھیں۔"),
    ("نماز کے بعد تسبیح کتنی مرتبہ پڑھی جاتی ہے؟",
     "سبحان اللہ 33 مرتبہ، الحمد للہ 33 مرتبہ اور اللہ اکبر 33 مرتبہ — یہ تسبیحِ فاطمہ کہلاتی ہے اور ہر فرض نماز کے بعد پڑھنا مسنون ہے (صحیح مسلم 597)۔ سو کی تعداد پوری کرنے کے لیے آخر میں ایک مرتبہ «لَا إِلَهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ، لَهُ الْمُلْكُ وَلَهُ الْحَمْدُ وَهُوَ عَلَى كُلِّ شَيْءٍ قَدِيرٌ» پڑھ لیا جاتا ہے۔ انگلیوں کے پوروں پر گننا بھی ثابت ہے اور تسبیح (دھاگے والی) استعمال کرنا بھی جائز سمجھا جاتا ہے۔"),
    ("فجر اور مغرب کے بعد کون سا اضافی ذکر ہے؟",
     "فجر اور مغرب کی فرض نماز کے بعد، بات کیے بغیر اپنی جگہ بیٹھے ہوئے، دس مرتبہ «لَا إِلَهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ، لَهُ الْمُلْكُ وَلَهُ الْحَمْدُ، يُحْيِي وَيُمِيتُ، وَهُوَ عَلَى كُلِّ شَيْءٍ قَدِيرٌ» پڑھنے کی فضیلت روایات میں آئی ہے (جامع ترمذی)۔ فجر کے بعد اس کے ساتھ علم، رزق اور قبول عمل کی دعا «اللَّهُمَّ إِنِّي أَسْأَلُكَ عِلْمًا نَافِعًا…» بھی ثابت ہے (سنن ابن ماجہ 925)۔"),
    ("کیا نماز کے بعد کے اذکار بلند آواز سے پڑھنا چاہیے؟",
     "اصل یہ ہے کہ ہر شخص اپنے طور پر، آہستہ آواز میں پڑھے — یہی نبی کریم ﷺ اور صحابہ کرام رضی اللہ عنہم کا عام معمول تھا۔ تعلیم کی غرض سے کبھی بلند آواز سے پڑھنے کی بھی روایت ملتی ہے، لیکن مستقل اجتماعی بلند آواز کو لازم سمجھنا درست نہیں۔ امام کے پیچھے نماز پڑھنے والا بھی اپنے اذکار خود پڑھے گا؛ دعا میں ہاتھ اٹھانا بھی ثابت ہے، البتہ اسے ہر نماز کے بعد فرض یا لازم نہ سمجھا جائے۔"),
]
FAQ_EN = [
    ("What should be recited first after the fard prayer?",
     "After the salam, say Astaghfirullah (I seek Allah's forgiveness) three times, then recite Allahumma antas-salam wa minkas-salam, tabarakta ya dhal-jalali wal-ikram — O Allah, You are Peace and from You comes all peace; blessed are You, O Possessor of majesty and honour. This was the regular practice of the Prophet ﷺ (Sahih Muslim 591). Then continue with the remaining adhkar on this page in order."),
    ("How many times is the tasbih recited after prayer?",
     "SubhanAllah 33 times, Alhamdulillah 33 times and Allahu Akbar 33 times — this is known as Tasbih-e-Fatimah and is a Sunnah after every fard prayer (Sahih Muslim 597). To complete one hundred, La ilaha illallahu wahdahu la sharika lah, lahul-mulku wa lahul-hamd, wa huwa 'ala kulli shay'in qadir is recited once at the end. Counting on the fingertips is established, and using prayer beads is also considered permissible."),
    ("What extra dhikr is there after Fajr and Maghrib?",
     "After the fard of Fajr and Maghrib, while still seated in one's place before speaking, reciting La ilaha illallahu wahdahu la sharika lah, lahul-mulku wa lahul-hamd, yuhyi wa yumit, wa huwa 'ala kulli shay'in qadir ten times carries a special virtue in the narrations (Jami at-Tirmidhi). After Fajr, the dua for beneficial knowledge, pure provision and accepted deeds — Allahumma inni as'aluka 'ilman nafi'an… — is also established (Sunan Ibn Majah 925)."),
    ("Should the adhkar after prayer be recited aloud?",
     "The basic practice is that each person recites quietly on their own — this was the general practice of the Prophet ﷺ and his Companions. Reciting aloud occasionally for teaching is also narrated, but treating a permanent collective loud recitation as obligatory is not correct. Someone praying behind an imam also recites their own adhkar; raising the hands in dua is established, though it should not be regarded as compulsory after every prayer."),
]

# --- UR page ---
tpl = open(os.path.join(DOCS, 'zakat-ul-fitr.html'), encoding='utf-8').read()
if '.dua{' not in tpl:
    tpl = add_css(tpl, DUA_CSS_UR)
t = head_common(tpl,
    "نماز کے بعد کے اذکار — مسنون ترتیب اور تسبیحِ فاطمہ | پاکستان اسلام پورٹل",
    "فرض نماز کے بعد کے مسنون اذکار مکمل ترتیب کے ساتھ: استغفار، اللہم انت السلام، تسبیحِ فاطمہ 33 مرتبہ، آیت الکرسی، معوذتین اور فجر و مغرب کے اضافی اذکار — عربی متن و اردو ترجمے کے ساتھ۔",
    "https://pakistanislam.tech/namaz-ke-baad-azkar.html",
    "https://pakistanislam.tech/english/namaz-ke-baad-azkar.html",
    "https://pakistanislam.tech/namaz-ke-baad-azkar.html")
t = set_faq_ld(t, FAQ_UR)
card = """<h1>📿 نماز کے بعد کے اذکار — مسنون ترتیب</h1>
<p>فرض نماز کے سلام کے بعد کے چند منٹ ذکر و دعا کے لیے خاص وقت ہیں۔ نبی کریم ﷺ نماز سے فارغ ہو کر کچھ مقررہ اذکار پڑھتے تھے اور صحابہ کرام رضی اللہ عنہم کو بھی ان کی تعلیم دی۔ نیچے وہی اذکار آسان ترتیب میں دیے گئے ہیں — ہر ذکر کے ساتھ اس کا حوالہ بھی ہے تاکہ آپ اطمینان سے پڑھ سکیں۔ پورا معمول پانچ منٹ سے بھی کم میں مکمل ہو جاتا ہے۔</p>
<h2>1۔ استغفار اور «اللہم انت السلام»</h2>
<div class="dua"><h3>تین مرتبہ استغفار، پھر یہ دعا</h3><div class="arabic">""" + ISTIGHFAR_AR + """</div>
<div class="tarjuma">ترجمہ: میں اللہ سے بخشش مانگتا ہوں (تین مرتبہ)۔ اے اللہ! تو ہی سلامتی والا ہے اور تیری ہی طرف سے سلامتی ہے، تو بابرکت ہے، اے جلال اور عزت والے!</div>
<div class="src">صحیح مسلم 591</div></div>
<h2>2۔ کلمۂ توحید اور «اللہم لا مانع»</h2>
<div class="dua"><h3>ایک مرتبہ</h3><div class="arabic">""" + TAHLIL_AR + """</div>
<div class="tarjuma">ترجمہ: اللہ کے سوا کوئی معبود نہیں، وہ اکیلا ہے، اس کا کوئی شریک نہیں، بادشاہی اسی کی ہے اور تعریف اسی کے لیے ہے، اور وہ ہر چیز پر قادر ہے۔ اے اللہ! جو تو دے اسے کوئی روکنے والا نہیں، اور جو تو روک لے اسے کوئی دینے والا نہیں، اور کسی مالدار کی مالداری تیرے سامنے اسے کوئی فائدہ نہیں دیتی۔</div>
<div class="src">صحیح بخاری 844، صحیح مسلم 593</div></div>
<h2>3۔ تسبیحِ فاطمہ — 33، 33، 33</h2>
<div class="dua"><h3>ہر فرض نماز کے بعد</h3><div class="arabic">""" + TASBIH_AR + """</div>
<div class="tarjuma">سبحان اللہ (اللہ پاک ہے) 33 مرتبہ، الحمد للہ (تمام تعریف اللہ کے لیے ہے) 33 مرتبہ، اللہ اکبر (اللہ سب سے بڑا ہے) 33 مرتبہ۔ سو پورا کرنے کے لیے آخر میں ایک مرتبہ «لَا إِلَهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ، لَهُ الْمُلْكُ وَلَهُ الْحَمْدُ وَهُوَ عَلَى كُلِّ شَيْءٍ قَدِيرٌ» پڑھیں۔ یہ تسبیح نبی کریم ﷺ نے حضرت فاطمہ رضی اللہ عنہا کو سکھائی تھی، اسی لیے تسبیحِ فاطمہ کہلاتی ہے۔</div>
<div class="src">صحیح مسلم 597، صحیح بخاری (کتاب الدعوات)</div></div>
<h2>4۔ آیت الکرسی</h2>
<p>ہر فرض نماز کے بعد <a href="ayatul-kursi.html">آیت الکرسی</a> (سورۃ البقرہ، آیت 255) پڑھنے کی بڑی فضیلت آئی ہے — روایت میں ہے کہ ایسے شخص اور جنت کے درمیان صرف موت حائل رہتی ہے (سنن نسائی، عمل الیوم واللیلہ؛ اس روایت کو کئی محدثین نے صحیح کہا ہے)۔ آیت الکرسی کا مکمل عربی متن اور ترجمہ ہمارے الگ صفحے پر موجود ہے۔</p>
<h2>5۔ معوذتین — سورۃ الفلق اور سورۃ الناس</h2>
<p>ہر نماز کے بعد سورۃ الفلق اور سورۃ الناس پڑھنے کا حکم بھی روایت میں آیا ہے (سنن ابی داؤد، جامع ترمذی، سنن نسائی)۔ فجر اور مغرب کے بعد یہ تین تین مرتبہ پڑھی جاتی ہیں، باقی نمازوں کے بعد ایک ایک مرتبہ۔ ان کے ساتھ سورۃ الاخلاص بھی پڑھنا ثابت ہے۔</p>
<h2>6۔ فجر اور مغرب کے اضافی اذکار</h2>
<p>فجر اور مغرب کی فرض نماز کے بعد، کسی سے بات کیے بغیر اپنی جگہ بیٹھے ہوئے، دس مرتبہ یہ کلمہ پڑھنے کی فضیلت آئی ہے: «لَا إِلَهَ إِلَّا اللَّهُ وَحْدَهُ لَا شَرِيكَ لَهُ، لَهُ الْمُلْكُ وَلَهُ الْحَمْدُ، يُحْيِي وَيُمِيتُ، وَهُوَ عَلَى كُلِّ شَيْءٍ قَدِيرٌ» (جامع ترمذی)۔ فجر کے بعد یہ دعا بھی ثابت ہے:</p>
<div class="dua"><h3>فجر کے بعد کی دعا</h3><div class="arabic">""" + FAJR_DUA_AR + """</div>
<div class="tarjuma">ترجمہ: اے اللہ! میں تجھ سے نفع دینے والا علم، پاکیزہ رزق اور قبول ہونے والا عمل مانگتا ہوں۔</div>
<div class="src">سنن ابن ماجہ 925</div></div>
<h2>7۔ ہر نماز کے بعد کی جامع دعا</h2>
<div class="dua"><h3>حضرت معاذ رضی اللہ عنہ کو سکھائی گئی دعا</h3><div class="arabic">""" + AYNI_AR + """</div>
<div class="tarjuma">ترجمہ: اے اللہ! اپنے ذکر، اپنے شکر اور اپنی بہترین عبادت پر میری مدد فرما۔ نبی کریم ﷺ نے حضرت معاذ بن جبل رضی اللہ عنہ کو وصیت فرمائی تھی کہ ہر نماز کے بعد یہ دعا ضرور پڑھا کرو۔</div>
<div class="src">سنن ابی داؤد 1522</div></div>
<h2>طریقہ اور آداب</h2>
<p>یہ اذکار ہر شخص اپنے طور پر آہستہ آواز میں پڑھے — یہی اصل سنت ہے۔ انگلیوں کے پوروں پر گننا ثابت ہے؛ تسبیح استعمال کرنا بھی جائز سمجھا جاتا ہے۔ جماعت میں نماز پڑھی ہو تو امام کے سلام کے بعد اپنے اذکار خود پڑھیں؛ سنتیں پڑھنی ہوں تو اذکار مختصر کر کے سنتوں کے بعد مکمل کر سکتے ہیں۔ دعا کے لیے ہاتھ اٹھانا ثابت ہے، لیکن اسے ہر نماز کے بعد لازم یا فرض نہ سمجھا جائے۔ نماز کا مکمل طریقہ ہمارے <a href="namaz-ka-tarika.html">نماز پڑھنے کا طریقہ</a> صفحے پر دیکھیں، اور صبح و شام کے اذکار کے لیے <a href="duas/index.html">مسنون دعائیں</a> کا حصہ دیکھیں۔</p>
<h2>اکثر پوچھے جانے والے سوالات</h2>
""" + faq_visible(FAQ_UR) + """
<h2>مزید دیکھیں</h2>
<div class="links"><a href="namaz-ka-tarika.html">نماز پڑھنے کا طریقہ</a><a href="ayatul-kursi.html">آیت الکرسی</a><a href="salat-ul-tasbih.html">نمازِ تسبیح</a><a href="salat-ul-hajat.html">صلوۃ الحاجت</a><a href="index.html">آج کی نماز کے اوقات</a></div>
<p style="margin-top:14px;color:#5b6b63">نوٹ: یہ رہنمائی حنفی فقہ کے مطابق ہے، جو پاکستان میں عام ہے۔</p>"""
write(os.path.join(DOCS, 'namaz-ke-baad-azkar.html'), replace_card(t, card))

# --- EN page ---
tpl = open(os.path.join(DOCS, 'english', 'zakat-ul-fitr.html'), encoding='utf-8').read()
if '.ar{' not in tpl:
    tpl = add_css(tpl, AR_CSS_EN)
t = head_common(tpl,
    "Adhkar After Prayer — The Sunnah Order and Tasbih-e-Fatimah | Pakistan Islam Portal",
    "The masnoon adhkar after every fard prayer in order: istighfar, Allahumma antas-salam, Tasbih-e-Fatimah 33 times each, Ayatul Kursi, the Mu'awwidhat, and the extra Fajr and Maghrib adhkar — Arabic with translation.",
    "https://pakistanislam.tech/english/namaz-ke-baad-azkar.html",
    "https://pakistanislam.tech/english/namaz-ke-baad-azkar.html",
    "https://pakistanislam.tech/namaz-ke-baad-azkar.html")
t = set_faq_ld(t, FAQ_EN)
tilt = """<h1>📿 Adhkar After Prayer — The Sunnah Order</h1>
<p>The few minutes after the salam of the fard prayer are a special time for dhikr and dua. The Prophet ﷺ would recite certain adhkar after finishing prayer and taught them to his Companions. They are given below in a simple order, each with its reference so you can recite with confidence. The whole routine takes less than five minutes.</p>
<h2>1. Istighfar and Allahumma antas-salam</h2>
<div class="ar">""" + ISTIGHFAR_AR + """</div>
<p class="tr">Astaghfirullah, Astaghfirullah, Astaghfirullah. Allahumma antas-salam wa minkas-salam, tabarakta ya dhal-jalali wal-ikram.</p>
<p>Meaning: I seek Allah's forgiveness (three times). O Allah, You are Peace and from You comes all peace; blessed are You, O Possessor of majesty and honour!</p>
<p class="src">Sahih Muslim 591</p>
<h2>2. The kalimah of tawhid and Allahumma la mani'a</h2>
<div class="ar">""" + TAHLIL_AR + """</div>
<p class="tr">La ilaha illallahu wahdahu la sharika lah, lahul-mulku wa lahul-hamd, wa huwa 'ala kulli shay'in qadir. Allahumma la mani'a lima a'tayt, wa la mu'tiya lima mana't, wa la yanfa'u dhal-jaddi minkal-jadd.</p>
<p>Meaning: There is no god but Allah, alone, with no partner; His is the dominion and His is the praise, and He has power over all things. O Allah, none can withhold what You give, and none can give what You withhold, and the wealth of the wealthy does not benefit them before You.</p>
<p class="src">Sahih al-Bukhari 844, Sahih Muslim 593</p>
<h2>3. Tasbih-e-Fatimah — 33, 33, 33</h2>
<div class="ar">""" + TASBIH_AR + """</div>
<p>SubhanAllah (Glory be to Allah) 33 times, Alhamdulillah (All praise is for Allah) 33 times, Allahu Akbar (Allah is the Greatest) 33 times. To complete one hundred, recite La ilaha illallahu wahdahu la sharika lah, lahul-mulku wa lahul-hamd, wa huwa 'ala kulli shay'in qadir once at the end. The Prophet ﷺ taught this tasbih to Fatimah (may Allah be pleased with her), which is why it is called Tasbih-e-Fatimah.</p>
<p class="src">Sahih Muslim 597; Sahih al-Bukhari, Book of Supplications</p>
<h2>4. Ayatul Kursi</h2>
<p>Reciting <a href="/english/ayatul-kursi.html">Ayatul Kursi</a> (Surah Al-Baqara, verse 255) after every fard prayer carries a great virtue — a narration says nothing stands between such a person and Paradise except death (Sunan an-Nasa'i, 'Amal al-Yawm wal-Laylah; several hadith scholars graded it sahih). The full Arabic text and translation are on our separate page.</p>
<h2>5. The Mu'awwidhat — Surah Al-Falaq and Surah An-Nas</h2>
<p>Reciting Surah Al-Falaq and Surah An-Nas after every prayer is also narrated (Sunan Abi Dawud, Jami at-Tirmidhi, Sunan an-Nasa'i). After Fajr and Maghrib they are recited three times each, and once after the other prayers. Reciting Surah Al-Ikhlas along with them is also established.</p>
<h2>6. Extra adhkar after Fajr and Maghrib</h2>
<p>After the fard of Fajr and Maghrib, while still seated in one's place before speaking to anyone, reciting La ilaha illallahu wahdahu la sharika lah, lahul-mulku wa lahul-hamd, yuhyi wa yumit, wa huwa 'ala kulli shay'in qadir ten times carries a special virtue (Jami at-Tirmidhi). After Fajr, this dua is also established:</p>
<div class="ar">""" + FAJR_DUA_AR + """</div>
<p class="tr">Allahumma inni as'aluka 'ilman nafi'an, wa rizqan tayyiban, wa 'amalan mutaqabbalan.</p>
<p>Meaning: O Allah, I ask You for beneficial knowledge, pure provision, and accepted deeds.</p>
<p class="src">Sunan Ibn Majah 925</p>
<h2>7. A comprehensive dua after every prayer</h2>
<div class="ar">""" + AYNI_AR + """</div>
<p class="tr">Allahumma a'inni 'ala dhikrika wa shukrika wa husni 'ibadatik.</p>
<p>Meaning: O Allah, help me to remember You, to thank You, and to worship You excellently. The Prophet ﷺ advised Mu'adh ibn Jabal (may Allah be pleased with him) never to leave this dua after every prayer.</p>
<p class="src">Sunan Abi Dawud 1522</p>
<h2>Method and etiquette</h2>
<p>Each person recites these adhkar quietly on their own — that is the original Sunnah. Counting on the fingertips is established; using prayer beads is also considered permissible. If you prayed in congregation, recite your own adhkar after the imam's salam; if you have sunnah prayers to offer, the adhkar may be shortened and completed after them. Raising the hands in dua is established, but it should not be treated as compulsory after every prayer. See our <a href="/english/namaz-ka-tarika.html">How to Pray Salah</a> page for the full method of prayer, and the <a href="/english/duas/">Masnoon Duas</a> section for morning and evening adhkar.</p>
<h2>Frequently asked questions</h2>
""" + faq_visible_en(FAQ_EN) + """
<h2>See also</h2>
<div class="links"><a href="/english/namaz-ka-tarika.html">How to Pray Salah</a><a href="/english/ayatul-kursi.html">Ayatul Kursi</a><a href="/english/salat-ul-tasbih.html">Salat-ul-Tasbih</a><a href="/english/salat-ul-hajat.html">Salat-ul-Hajat</a><a href="/english/">Today's Prayer Times</a></div>
<p style="margin-top:14px;color:#5b6b63">Note: This guide follows the Hanafi school, which is common in Pakistan.</p>"""
write(os.path.join(DOCS, 'english', 'namaz-ke-baad-azkar.html'), replace_tilt(t, tilt))

# --- hub links ---
patch_file(os.path.join(DOCS, 'namaz-ka-tarika.html'),
           '<a href="salat-ul-hajat.html">صلوۃ الحاجت</a>',
           '<a href="namaz-ke-baad-azkar.html">نماز کے بعد کے اذکار</a>')
patch_file(os.path.join(DOCS, 'english', 'namaz-ka-tarika.html'),
           '<a href="/english/salat-ul-hajat.html">Salat-ul-Hajat</a>',
           '<a href="/english/namaz-ke-baad-azkar.html">Adhkar After Prayer</a>')
patch_file(os.path.join(DOCS, 'ayatul-kursi.html'),
           '<a href="duas/index.html">مسنون دعائیں</a><a href="calendar.html">اسلامی کیلنڈر</a>',
           '<a href="namaz-ke-baad-azkar.html">نماز کے بعد کے اذکار</a>')
patch_file(os.path.join(DOCS, 'english', 'ayatul-kursi.html'),
           '<a href="/english/duas/">Masnoon Duas</a>',
           '<a href="/english/namaz-ke-baad-azkar.html">Adhkar After Prayer</a>')

# --- SITEMAP_STATIC ---
upd = os.path.join(ROOT, 'scripts', 'update.py')
s = open(upd, encoding='utf-8').read()
if '"namaz-ke-baad-azkar.html"' not in s:
    anchor = '    "english/salat-ul-hajat.html",'
    assert s.count(anchor) == 1, 'sitemap anchor not found'
    s = s.replace(anchor, anchor + '\n    "namaz-ke-baad-azkar.html",\n    "english/namaz-ke-baad-azkar.html",', 1)
    write(upd, s)
else:
    print('SKIP (already present): scripts/update.py SITEMAP_STATIC')

# --- validation ---
NEW = {'namaz-ke-baad-azkar.html': FAQ_UR, 'english/namaz-ke-baad-azkar.html': FAQ_EN}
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
