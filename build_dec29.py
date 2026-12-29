# -*- coding: utf-8 -*-
"""DEC29 daily run: Namaz-e-Juma (جمعہ کی نماز کا طریقہ) page pair UR+EN (competitor gap).
Competitor check 29 Dec 2026: rotation/Cluster P complete, no new GSC export;
seasonal next 60 days covered; DEC28 final confirmed live (sitemap 3377 incl.
istisqa UR+EN, home ticker Shab-e-Barat expected wording, Karachi 29 Dec 07:07).
Seasonal sweep clean (Rajab Ayyam-e-Beed past-worded, Shab-e-Meraj 5-6 Jan
upcoming). Jumu'ah is a standard heavily-searched weekly topic (dedicated
guides surfaced in search; UrduPoint/HamariWeb/Darsaal own pages did not) and
our site had no dedicated page (only city/home FAQs). All content original;
Hanafi main line with honest note on school differences."""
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
    ("جمعہ کی نماز کتنی رکعتیں ہیں؟",
     "جمعہ کے فرض دو رکعت ہیں جو خطبے کے بعد جماعت کے ساتھ ادا کی جاتی ہیں۔ ان سے پہلے چار رکعت سنتِ مؤکدہ اور فرض کے بعد چار رکعت سنتِ مؤکدہ پھر دو رکعت سنت پڑھی جاتی ہیں — پاکستان کی مساجد میں یہی معمول ہے۔"),
    ("جمعہ کی نماز کا وقت کیا ہے؟",
     "جمعہ کا وقت وہی ہے جو ظہر کی نماز کا ہے — سورج ڈھلنے کے بعد سے عصر کا وقت شروع ہونے تک۔ اپنے شہر کا ظہر کا وقت اسی ویب سائٹ کے شہر والے صفحے پر دیکھیں؛ جمعہ عام طور پر اسی وقت کے آس پاس ادا کیا جاتا ہے جو مسجد مقرر کرتی ہے۔"),
    ("جمعہ کی نماز رہ جائے تو کیا کریں؟",
     "اگر جمعہ کی دونوں رکعتیں رہ جائیں تو اس کی جگہ ظہر کی چار رکعت فرض پڑھیں — جمعہ کی قضا نہیں ہوتی۔ اگر ایک رکعت مل جائے تو سلام کے بعد دوسری رکعت ملا کر جمعہ مکمل کر لیں۔"),
    ("خطبے کے دوران بات کرنا یا سنت پڑھنا کیسا ہے؟",
     "خطبہ خاموشی اور توجہ سے سننا واجب ہے؛ خطبے کے دوران بات کرنا، حتیٰ کہ کسی کو چپ کہنا بھی، حدیث میں لغو قرار دیا گیا ہے (صحیح بخاری: 934، صحیح مسلم: 851)۔ اس لیے سنتیں خطبہ شروع ہونے سے پہلے مکمل کر لیں اور خطبے کے دوران خاموش رہیں۔"),
]
FAQ_EN = [
    ("How many rakats is the Jumu'ah (Friday) prayer?",
     "The fard of Jumu'ah is two rakats, prayed in congregation after the khutbah. Before them four rakats of sunnah mu'akkadah are prayed, and after the fard four rakats of sunnah mu'akkadah and then two rakats of sunnah — this is the usual practice in mosques in Pakistan."),
    ("What is the time of the Jumu'ah prayer?",
     "The time of Jumu'ah is the same as the time of Zuhr — from after the sun passes its zenith until the Asr time begins. Check the Zuhr time for your city on its city page on this website; Jumu'ah is generally prayed at the time the mosque fixes within that window."),
    ("What should I do if I miss the Jumu'ah prayer?",
     "If both rakats of Jumu'ah are missed, pray the four fard rakats of Zuhr in its place — Jumu'ah has no qaza. If you catch one rakat, complete the second rakat after the imam's salam and your Jumu'ah is complete."),
    ("Can I talk or pray sunnah during the khutbah?",
     "Listening to the khutbah silently and attentively is obligatory; talking during the khutbah, even telling someone to be quiet, is described in the hadith as idle speech (Sahih al-Bukhari: 934, Sahih Muslim: 851). So finish your sunnah prayers before the khutbah begins and remain silent during it."),
]

# --- UR page ---
tpl = open(os.path.join(DOCS, 'zakat-ul-fitr.html'), encoding='utf-8').read()
if 'table{' not in tpl:
    tpl = add_css(tpl, TABLE_CSS_UR)
t = head_common(tpl,
    "جمعہ کی نماز کا طریقہ — خطبہ، رکعتیں اور مسائل | پاکستان اسلام پورٹل",
    "جمعہ کی نماز کی مکمل رہنمائی: جمعہ کس پر فرض ہے، خطبے اور نماز کی ترتیب، پہلے اور بعد کی سنتیں، جمعہ کے آداب، اور جمعہ رہ جائے تو کیا کریں — قرآن و حدیث کی روشنی میں۔",
    "https://pakistanislam.tech/namaz-e-juma.html",
    "https://pakistanislam.tech/english/namaz-e-juma.html",
    "https://pakistanislam.tech/namaz-e-juma.html")
t = set_faq_ld(t, FAQ_UR)
card = """<h1>🕌 جمعہ کی نماز کا طریقہ — خطبہ، رکعتیں اور مسائل</h1>
<p>جمعہ ہفتے کا سب سے افضل دن ہے اور اس دن کی <b>نمازِ جمعہ</b> ظہر کی جگہ جماعت کے ساتھ ادا کی جاتی ہے — پہلے امام کا خطبہ ہوتا ہے، پھر دو رکعت فرض۔ یہ صفحہ جمعہ کے فرض ہونے، خطبے و نماز کی ترتیب، سنتوں اور آداب کی مکمل رہنمائی دیتا ہے۔</p>
<h2>جمعہ کی بنیاد قرآن و حدیث میں</h2>
<p>اللہ تعالیٰ کا ارشاد ہے:</p>
<p class="arabic" dir="rtl" lang="ar">يَا أَيُّهَا الَّذِينَ آمَنُوا إِذَا نُودِيَ لِلصَّلَاةِ مِن يَوْمِ الْجُمُعَةِ فَاسْعَوْا إِلَىٰ ذِكْرِ اللَّهِ وَذَرُوا الْبَيْعَ</p>
<p>”اے ایمان والو! جب جمعہ کے دن نماز کے لیے اذان دی جائے تو اللہ کے ذکر کی طرف دوڑو اور خرید و فروخت چھوڑ دو“ (سورۃ الجمعہ: 9)۔ نبی کریم ﷺ نے فرمایا کہ جو شخص بغیر عذر تین جمعے چھوڑ دے، اللہ اس کے دل پر مہر لگا دیتا ہے (سنن ابی داؤد: 1052، جامع ترمذی: 500)۔</p>
<h2>جمعہ کس پر فرض ہے؟</h2>
<p>جمعہ ہر <b>بالغ، عاقل، مقیم اور تندرست مرد</b> پر فرض ہے۔ عورت، نابالغ بچے، مسافر اور بیمار پر جمعہ فرض نہیں — وہ ظہر کی نماز پڑھیں؛ البتہ اگر یہ لوگ مسجد میں جمعہ پڑھ لیں تو ان کی نماز ہو جائے گی اور ظہر ساقط ہو جائے گی۔ شہر یا بڑے قصبے میں جمعہ قائم ہوتا ہے؛ چھوٹے گاؤں میں جہاں جمعہ کی شرائط پوری نہ ہوں وہاں ظہر پڑھی جاتی ہے — اپنے علاقے کے معتبر عالم سے تصدیق کر لیں۔</p>
<h2>جمعہ کی ترتیب — مرحلہ وار</h2>
<table><tr><th>مرحلہ</th><th>تفصیل</th></tr>
<tr><td>پہلی اذان</td><td>ظہر کا وقت داخل ہونے پر پہلی اذان دی جاتی ہے — اس کے بعد کاروبار چھوڑ کر مسجد کی طرف چلنا چاہیے</td></tr>
<tr><td>چار رکعت سنتِ مؤکدہ</td><td>خطبے سے پہلے چار رکعت سنتِ مؤکدہ پڑھی جاتی ہیں</td></tr>
<tr><td>دوسری اذان</td><td>امام منبر پر بیٹھتا ہے تو مؤذن دوسری اذان دیتا ہے</td></tr>
<tr><td>دو خطبے</td><td>امام کھڑے ہو کر دو خطبے دیتا ہے، درمیان میں مختصر بیٹھتا ہے؛ مقتدی خاموشی سے سنتے ہیں</td></tr>
<tr><td>دو رکعت فرض</td><td>خطبے کے فوراً بعد اقامت کہی جاتی ہے اور امام دو رکعت فرض جہری قرأت کے ساتھ پڑھاتا ہے؛ سورۃ الجمعہ اور سورۃ المنافقون پڑھنا سنت ہے (صحیح مسلم: 877)</td></tr>
<tr><td>بعد کی سنتیں</td><td>فرض کے بعد چار رکعت سنتِ مؤکدہ، پھر دو رکعت سنت پڑھی جاتی ہیں</td></tr></table>
<p>خطبہ نماز کا حصہ ہے، اس لیے خطبے کے دوران <b>بات کرنا، سلام کا جواب دینا یا سنت پڑھنا</b> درست نہیں — خاموشی سے سننا واجب ہے۔ اگر کوئی خطبے کے دوران آئے تو اسے چاہیے کہ بیٹھ کر خاموشی سے سنے؛ سنتیں خطبے سے پہلے مکمل کرنے کی کوشش کریں۔</p>
<h2>جمعہ کے آداب اور مستحب اعمال</h2>
<p>جمعہ کے دن <a href="ghusl.html">غسل</a> کرنا سنتِ مؤکدہ ہے (صحیح بخاری: 877، صحیح مسلم: 846)۔ اس کے ساتھ مسواک، خوشبو، صاف اور اچھے کپڑے، مسجد جلدی جانا اور اگلی صفوں میں بیٹھنا مستحب ہے۔ جمعہ کے دن <b>سورۃ الکہف</b> کی تلاوت اور نبی کریم ﷺ پر کثرت سے درود بھیجنا بھی مسنون ہے۔ جمعہ کے دن ایک ایسی گھڑی ہے جس میں دعا قبول ہوتی ہے (صحیح بخاری: 935، صحیح مسلم: 852) — اس کے تعیین میں اقوال مختلف ہیں، مشہور قول عصر کے بعد آخری وقت کا ہے، اس لیے اس وقت دعا کا خاص اہتمام کریں۔</p>
<h2>جمعہ رہ جائے یا ایک رکعت ملے تو؟</h2>
<p>اگر جمعہ کی دونوں رکعتیں رہ جائیں تو <b>ظہر کی چار رکعت فرض</b> پڑھیں — جمعہ کی قضا نہیں ہوتی۔ اگر ایک رکعت مل جائے تو امام کے سلام کے بعد دوسری رکعت ملا کر جمعہ مکمل کریں۔ تشہد میں ملنے کی صورت میں مسالک کا اختلاف ہے، اس لیے اپنے مسلک کے معتبر عالم سے رہنمائی لیں۔ جمعہ کا وقت ظہر کا وقت ہے — اپنے شہر کا ظہر کا وقت <a href="index.html">ہوم پیج کے شہر والے جدول</a> میں دیکھیں۔</p>
<h2>اکثر پوچھے جانے والے سوالات</h2>
""" + faq_visible(FAQ_UR) + """
<h2>مزید دیکھیں</h2>
<div class="links"><a href="namaz-ka-tarika.html">نماز پڑھنے کا طریقہ</a><a href="ghusl.html">غسل کا طریقہ</a><a href="wuzu.html">وضو کا طریقہ</a><a href="qaza-namaz.html">قضا نماز کا طریقہ</a><a href="safar-ki-namaz.html">سفر کی نماز (قصر)</a><a href="namaz-ke-baad-azkar.html">نماز کے بعد کے اذکار</a><a href="index.html">آج کی نماز کے اوقات</a></div>
<p style="margin-top:14px;color:#5b6b63">نوٹ: یہ رہنمائی حنفی فقہ کے مطابق ہے، جو پاکستان میں عام ہے۔ جہاں مسالک کا اختلاف ہے وہاں اس کی طرف اشارہ کر دیا گیا ہے؛ اپنی خاص صورت کے لیے معتبر عالم سے رجوع کریں۔</p>"""
write(os.path.join(DOCS, 'namaz-e-juma.html'), replace_card(t, card))

# --- EN page ---
tpl = open(os.path.join(DOCS, 'english', 'zakat-ul-fitr.html'), encoding='utf-8').read()
if 'table{' not in tpl:
    tpl = add_css(tpl, TABLE_CSS_EN)
t = head_common(tpl,
    "How to Pray Jumu'ah — Khutbah, Rakats and Rules | Pakistan Islam Portal",
    "A complete guide to the Friday (Jumu'ah) prayer: on whom it is obligatory, the order of the khutbah and prayer, the sunnahs before and after, the etiquettes of Friday, and what to do if you miss it — in the light of the Quran and Hadith.",
    "https://pakistanislam.tech/english/namaz-e-juma.html",
    "https://pakistanislam.tech/english/namaz-e-juma.html",
    "https://pakistanislam.tech/namaz-e-juma.html")
t = set_faq_ld(t, FAQ_EN)
tilt = """<h1>🕌 How to Pray Jumu'ah — Khutbah, Rakats and Rules</h1>
<p>Friday is the most virtuous day of the week, and on it the <b>Jumu'ah prayer</b> is prayed in congregation in place of Zuhr — first the imam's khutbah (sermon), then two fard rakats. This page gives complete guidance on who must attend, the order of the khutbah and prayer, the sunnahs, and the etiquettes of the day.</p>
<h2>The basis of Jumu'ah in the Quran and Hadith</h2>
<p>Allah Almighty says:</p>
<p class="ar" dir="rtl" lang="ar">يَا أَيُّهَا الَّذِينَ آمَنُوا إِذَا نُودِيَ لِلصَّلَاةِ مِن يَوْمِ الْجُمُعَةِ فَاسْعَوْا إِلَىٰ ذِكْرِ اللَّهِ وَذَرُوا الْبَيْعَ</p>
<p>"O you who believe! When the call is made for prayer on Friday, hasten to the remembrance of Allah and leave trade" (Surah Al-Jumu'ah: 9). The Prophet ﷺ said that whoever leaves three Jumu'ahs without an excuse, Allah seals his heart (Sunan Abi Dawud: 1052, Jami' at-Tirmidhi: 500).</p>
<h2>On whom is Jumu'ah obligatory?</h2>
<p>Jumu'ah is obligatory on every <b>adult, sane, resident and healthy man</b>. It is not obligatory on women, children below puberty, travellers or the sick — they pray Zuhr; but if they pray Jumu'ah in the mosque, their prayer is valid and Zuhr is lifted from them. Jumu'ah is established in a city or large town; in a small village where its conditions are not met, Zuhr is prayed — confirm with a reliable scholar in your area.</p>
<h2>The order of Jumu'ah — step by step</h2>
<table><tr><th>Stage</th><th>Detail</th></tr>
<tr><td>First adhan</td><td>When the Zuhr time enters, the first adhan is called — after it, trade should be left and one should head to the mosque</td></tr>
<tr><td>Four rakats sunnah mu'akkadah</td><td>Four rakats of sunnah mu'akkadah are prayed before the khutbah</td></tr>
<tr><td>Second adhan</td><td>When the imam sits on the minbar, the mu'adhdhin calls the second adhan</td></tr>
<tr><td>Two khutbahs</td><td>The imam delivers two khutbahs standing, sitting briefly between them; the congregation listens in silence</td></tr>
<tr><td>Two fard rakats</td><td>Immediately after the khutbah the iqamah is called and the imam leads two fard rakats with loud recitation; reciting Surah Al-Jumu'ah and Surah Al-Munafiqun is sunnah (Sahih Muslim: 877)</td></tr>
<tr><td>Sunnahs afterwards</td><td>After the fard, four rakats of sunnah mu'akkadah and then two rakats of sunnah are prayed</td></tr></table>
<p>The khutbah is part of the prayer, so during it <b>talking, returning a salam, or praying sunnah</b> is not correct — listening silently is obligatory. If someone arrives during the khutbah, he should sit and listen quietly; try to complete the sunnahs before the khutbah begins.</p>
<h2>Etiquettes and recommended acts of Friday</h2>
<p>Performing <a href="/english/ghusl.html">ghusl</a> on Friday is sunnah mu'akkadah (Sahih al-Bukhari: 877, Sahih Muslim: 846). Along with it, using the miswak, applying perfume, wearing clean and good clothes, going to the mosque early and sitting in the front rows are recommended. Reciting <b>Surah Al-Kahf</b> on Friday and sending abundant blessings on the Prophet ﷺ are also sunnah. There is an hour on Friday in which supplication is accepted (Sahih al-Bukhari: 935, Sahih Muslim: 852) — opinions differ on exactly when it is; a well-known view is the last part of the day after Asr, so take special care to make dua then.</p>
<h2>If you miss Jumu'ah or catch one rakat</h2>
<p>If both rakats of Jumu'ah are missed, pray the <b>four fard rakats of Zuhr</b> — Jumu'ah has no qaza. If you catch one rakat, complete the second rakat after the imam's salam and your Jumu'ah is complete. The schools differ on joining during the tashahhud, so take guidance from a reliable scholar of your school. The time of Jumu'ah is the Zuhr time — check the Zuhr time for your city in the <a href="/english/">city table on the home page</a>.</p>
<h2>Frequently asked questions</h2>
""" + faq_visible_en(FAQ_EN) + """
<h2>See also</h2>
<div class="links"><a href="/english/namaz-ka-tarika.html">How to Pray Salah</a><a href="/english/ghusl.html">How to Perform Ghusl</a><a href="/english/wuzu.html">How to Perform Wudu</a><a href="/english/qaza-namaz.html">Qaza Prayer</a><a href="/english/safar-ki-namaz.html">Qasr Prayer (Travel)</a><a href="/english/namaz-ke-baad-azkar.html">Adhkar After Prayer</a><a href="/english/">Today's Prayer Times</a></div>
<p style="margin-top:14px;color:#5b6b63">Note: This guide follows the Hanafi school, which is common in Pakistan. Where the schools differ, that is pointed out; for your specific situation, consult a reliable scholar.</p>"""
write(os.path.join(DOCS, 'english', 'namaz-e-juma.html'), replace_tilt(t, tilt))

# --- hub links ---
patch_file(os.path.join(DOCS, 'namaz-ka-tarika.html'),
           '<a href="namaz-e-istisqa.html">نمازِ استسقاء</a>',
           '<a href="namaz-e-juma.html">جمعہ کی نماز کا طریقہ</a>')
patch_file(os.path.join(DOCS, 'english', 'namaz-ka-tarika.html'),
           '<a href="/english/namaz-e-istisqa.html">Namaz-e-Istisqa (Prayer for Rain)</a>',
           '<a href="/english/namaz-e-juma.html">How to Pray Jumu\'ah</a>')
patch_file(os.path.join(DOCS, 'ghusl.html'),
           '<a href="tayammum.html">تیمم کا طریقہ</a>',
           '<a href="namaz-e-juma.html">جمعہ کی نماز کا طریقہ</a>', must=False)
patch_file(os.path.join(DOCS, 'english', 'ghusl.html'),
           '<a href="/english/tayammum.html">How to Perform Tayammum</a>',
           '<a href="/english/namaz-e-juma.html">How to Pray Jumu\'ah</a>', must=False)

# --- SITEMAP_STATIC ---
upd = os.path.join(ROOT, 'scripts', 'update.py')
s = open(upd, encoding='utf-8').read()
if '"namaz-e-juma.html"' not in s:
    anchor = '    "english/namaz-e-istisqa.html",'
    assert s.count(anchor) == 1, 'sitemap anchor not found'
    s = s.replace(anchor, anchor + '\n    "namaz-e-juma.html",\n    "english/namaz-e-juma.html",', 1)
    write(upd, s)
else:
    print('SKIP (already present): scripts/update.py SITEMAP_STATIC')

# --- validation ---
NEW = {'namaz-e-juma.html': FAQ_UR, 'english/namaz-e-juma.html': FAQ_EN}
EDITED = ['namaz-ka-tarika.html', 'english/namaz-ka-tarika.html',
          'ghusl.html', 'english/ghusl.html']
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
print('VALIDATION ERRORS:', errs if errs else 'NONE — 2 new + 4 edited pages OK')
