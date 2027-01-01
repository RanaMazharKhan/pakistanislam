# -*- coding: utf-8 -*-
"""JAN01 daily run: Ishraq/Chasht page pair UR+EN (competitor gap). Seasonal sweep clean; seasonal next 60 days covered. Original writing, hadith refs cited."""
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


FAQ_UR = [
    ("نمازِ اشراق کا وقت کب ہوتا ہے؟",
     "نمازِ اشراق کا وقت سورج نکلنے کے تقریباً پندرہ سے بیس منٹ بعد شروع ہوتا ہے، جب سورج اچھی طرح بلند ہو جائے، اور زوال سے پہلے تک رہتا ہے۔ افضل یہ ہے کہ فجر کے بعد مصلے پر بیٹھ کر ذکر و تلاوت میں مشغول رہیں اور سورج بلند ہوتے ہی دو یا چار رکعت اشراق پڑھ لیں۔ اپنے شہر کے طلوعِ آفتاب کا وقت شہر کے صفحے پر دیکھیں۔"),
    ("نمازِ چاشت کتنی رکعت ہے؟",
     "نمازِ چاشت (نمازِ ضحیٰ) کم از کم دو رکعت ہے؛ نبی کریم ﷺ سے چار اور آٹھ رکعت بھی ثابت ہیں اور علماء زیادہ سے زیادہ بارہ رکعت تک بیان کرتے ہیں۔ عام طور پر چار یا آٹھ رکعت دو دو کر کے پڑھی جاتی ہیں۔"),
    ("اشراق اور چاشت میں کیا فرق ہے؟",
     "دونوں کا وقت سورج نکلنے کے بعد سے زوال سے پہلے تک ہے، مگر افضل وقت الگ ہے: اشراق سورج بلند ہوتے ہی پڑھی جاتی ہے، جبکہ چاشت کا افضل وقت دن چڑھنے کے بعد ہے، جب گرمی محسوس ہونے لگے۔ حنفی کتابوں میں دونوں کو الگ الگ نمازیں شمار کیا جاتا ہے، اس لیے بہت سے لوگ اشراق کے وقت دو رکعت اشراق اور بعد میں چاشت پڑھتے ہیں؛ بعض اہلِ علم اشراق کو ضحیٰ ہی کی ابتدائی صورت کہتے ہیں۔"),
    ("نمازِ اشراق اور چاشت کی فضیلت کیا ہے؟",
     "جو شخص فجر جماعت سے پڑھ کر سورج نکلنے تک ذکر میں بیٹھا رہے، پھر دو رکعت پڑھے، اس کے لیے پورے حج اور عمرے کے برابر اجر کی بشارت ہے (جامع ترمذی: 586)۔ چاشت کی دو رکعت بدن کے تین سو ساٹھ جوڑوں کی طرف سے صدقے کے برابر قرار دی گئی ہیں (صحیح مسلم: 720)، اور حضرت ابوہریرہ رضی اللہ عنہ کو نبی کریم ﷺ نے چاشت کی دو رکعت کی خاص وصیت فرمائی تھی (صحیح بخاری: 1178)۔"),
]
FAQ_EN = [
    ("What time is the Ishraq prayer?",
     "The Ishraq prayer begins about fifteen to twenty minutes after sunrise, once the sun has risen well, and its time lasts until before zawal (midday). Best is to stay seated after Fajr in dhikr and recitation, then pray two or four rak'ahs of Ishraq as soon as the sun is up. See your city's page for today's sunrise time."),
    ("How many rak'ahs is the Chasht (Duha) prayer?",
     "The Chasht prayer, also called Salat ad-Duha, is at least two rak'ahs; four and eight rak'ahs are also reported from the Prophet ﷺ, and scholars mention up to twelve. It is commonly prayed as four or eight rak'ahs, in pairs of two."),
    ("What is the difference between Ishraq and Chasht?",
     "Both share the same window — after sunrise until before zawal — but their best times differ: Ishraq is prayed as soon as the sun has risen, while the best time for Chasht is later in the morning, when the day has warmed up. Hanafi books count them as two separate prayers, so many people pray two rak'ahs of Ishraq early and Chasht later; some scholars describe Ishraq as the early form of Duha itself."),
    ("What is the virtue of Ishraq and Chasht?",
     "Whoever prays Fajr in congregation, sits remembering Allah until the sun rises, and then prays two rak'ahs is promised a reward like that of a complete Hajj and Umrah (Jami at-Tirmidhi: 586). Two rak'ahs of Duha count as charity on behalf of all 360 joints of the body (Sahih Muslim: 720), and the Prophet ﷺ specially advised Abu Hurairah to pray two rak'ahs of Duha (Sahih al-Bukhari: 1178)."),
]

# --- UR page ---
tpl = open(os.path.join(DOCS, 'azan-ka-jawab.html'), encoding='utf-8').read()
t = head_common(tpl,
    "نمازِ اشراق اور چاشت — وقت، رکعات اور فضیلت | پاکستان اسلام پورٹل",
    "نمازِ اشراق اور نمازِ چاشت (ضحیٰ) کا وقت، رکعات، دونوں کا فرق اور فضیلت: اشراق سورج نکلنے کے 15–20 منٹ بعد، چاشت دن چڑھنے پر زوال سے پہلے؛ حوالوں کے ساتھ مکمل رہنمائی۔",
    "https://pakistanislam.tech/namaz-e-ishraq-chasht.html",
    "https://pakistanislam.tech/english/namaz-e-ishraq-chasht.html",
    "https://pakistanislam.tech/namaz-e-ishraq-chasht.html")
t = set_faq_ld(t, FAQ_UR)
card = """<h1>🌅 نمازِ اشراق اور نمازِ چاشت (ضحیٰ)</h1>
<p><b>نمازِ اشراق</b> سورج نکلنے کے تقریباً <b>پندرہ سے بیس منٹ بعد</b> پڑھی جاتی ہے اور <b>نمازِ چاشت</b>، جسے نمازِ ضحیٰ بھی کہتے ہیں، دن چڑھنے کے بعد <b>زوال سے پہلے</b> تک پڑھی جاتی ہے۔ اشراق دو یا چار رکعت اور چاشت کم از کم دو، عام طور پر چار یا آٹھ رکعت ہے۔ یہ دونوں نفل نمازیں صبح کے وقت کی بڑی فضیلت والی عبادتیں ہیں — اس صفحے پر دونوں کا وقت، رکعات، فرق اور فضیلت حوالوں کے ساتھ دی گئی ہے۔</p>
<h2>ایک نظر میں: اشراق اور چاشت</h2>
<table><tr><th>پہلو</th><th>نمازِ اشراق</th><th>نمازِ چاشت (ضحیٰ)</th></tr>
<tr><td>وقت</td><td>سورج نکلنے کے 15–20 منٹ بعد سے</td><td>دن چڑھنے کے بعد، زوال سے پہلے تک</td></tr>
<tr><td>افضل وقت</td><td>سورج بلند ہوتے ہی، فجر کے بعد ذکر کے بعد</td><td>چوتھائی دن گزرنے کے بعد، جب گرمی محسوس ہو</td></tr>
<tr><td>رکعات</td><td>2 یا 4 (بعض کے نزدیک 6 تک)</td><td>کم از کم 2؛ عام طور پر 4 یا 8؛ زیادہ سے زیادہ 12</td></tr>
<tr><td>خاص فضیلت</td><td>پورے حج و عمرے کے برابر اجر کی بشارت (ترمذی: 586)</td><td>بدن کے 360 جوڑوں کا صدقہ (مسلم: 720)</td></tr></table>
<h2>نمازِ اشراق کا وقت اور طریقہ</h2>
<p>اشراق کا وقت اس وقت شروع ہوتا ہے جب سورج نکل کر اچھی طرح بلند ہو جائے — عام طور پر طلوعِ آفتاب کے پندرہ سے بیس منٹ بعد — اور زوال سے پہلے تک رہتا ہے۔ سورج نکلتے وقت نماز پڑھنا مکروہ ہے، اس لیے جلدی نہ کریں۔ افضل صورت یہ ہے کہ فجر کی نماز کے بعد اپنی جگہ بیٹھے ذکر، تلاوت یا درود میں مشغول رہیں اور سورج بلند ہوتے ہی دو یا چار رکعت نفل پڑھ لیں۔ اگر کوئی گھر جا کر یا کام میں لگ کر بعد میں اشراق پڑھے تو نماز ادا ہو جائے گی، البتہ وہ خاص فضیلت اسی صورت میں ہے جو حدیث میں بیان ہوئی۔ اپنے شہر کے طلوعِ آفتاب اور اشراق کا وقت <a href="index.html">آج کے اوقات</a> میں اپنے شہر کے صفحے پر دیکھیں۔</p>
<h2>نمازِ چاشت (ضحیٰ) کا وقت اور رکعات</h2>
<p>چاشت کا وقت بھی سورج بلند ہونے کے بعد سے زوال سے پہلے تک ہے، مگر اس کا افضل وقت دن چڑھنے کے بعد ہے۔ نبی کریم ﷺ نے فرمایا:</p>
<p class="arabic" dir="rtl" lang="ar">صَلَاةُ الْأَوَّابِينَ حِينَ تَرْمَضُ الْفِصَالُ</p>
<p><b>ترجمہ:</b> اوابین (اللہ کی طرف رجوع کرنے والوں) کی نماز اس وقت ہے جب اونٹ کے بچوں کے پاؤں گرمی سے جلنے لگیں (صحیح مسلم: 748) — یعنی دن اچھی طرح چڑھ جائے۔ چاشت کم از کم دو رکعت ہے؛ چار اور آٹھ رکعت بھی ثابت ہیں اور علماء بارہ تک بیان کرتے ہیں۔ رکعتیں دو دو کر کے پڑھی جاتی ہیں، جیسے عام نفل نماز۔ زوال کے وقت نماز مکروہ ہے، اس لیے چاشت زوال سے کچھ پہلے ختم کر لیں۔</p>
<h2>اشراق اور چاشت: ایک نماز یا دو؟</h2>
<p>حنفی فقہ کی کتابوں میں اشراق اور چاشت دو الگ الگ نمازیں شمار ہوتی ہیں، کیونکہ دونوں کا افضل وقت الگ ہے — اسی لیے بہت سے لوگ صبح دو رکعت اشراق اور دن چڑھے چار یا آٹھ رکعت چاشت پڑھتے ہیں، اور وقت کی کمی ہو تو اشراق کے وقت ہی دونوں پڑھ لیتے ہیں۔ بعض اہلِ علم کے نزدیک اشراق ضحیٰ ہی کی ابتدائی صورت ہے۔ دونوں آراء معتبر ہیں؛ اصل بات یہ ہے کہ صبح کی اس نفل نماز کی پابندی کی جائے، چاہے دو رکعت ہی کیوں نہ ہوں۔</p>
<h2>اکثر پوچھے جانے والے سوالات</h2>
""" + faq_visible(FAQ_UR) + """
<h2>مزید دیکھیں</h2>
<div class="links"><a href="tahajjud.html">نمازِ تہجد</a><a href="namaz-ka-tarika.html">نماز پڑھنے کا طریقہ</a><a href="namaz-ke-baad-azkar.html">نماز کے بعد کے اذکار</a><a href="azan-ka-jawab.html">اذان کا جواب</a><a href="duas/index.html">مسنون دعائیں</a><a href="index.html">آج کی نماز کے اوقات</a></div>
<p style="margin-top:14px;color:#5b6b63">نوٹ: اوقات شہر کے طلوعِ آفتاب اور زوال سے جڑے ہیں، اس لیے ہر شہر میں الگ ہوتے ہیں — اپنے شہر کا وقت شہر کے صفحے پر دیکھیں اور مسجد کے وقت کی تصدیق کر لیں۔ یہ تحریر اسی ویب سائٹ کی اپنی ہے؛ اپنی خاص صورت کے لیے معتبر عالم سے رجوع کریں۔</p>"""
write(os.path.join(DOCS, 'namaz-e-ishraq-chasht.html'), replace_card(t, card))

# --- EN page ---
tpl = open(os.path.join(DOCS, 'english', 'azan-ka-jawab.html'), encoding='utf-8').read()
t = head_common(tpl,
    "Ishraq and Chasht (Duha) Prayer — Time, Rak'ahs and Virtue | Pakistan Islam Portal",
    "The time, rak'ahs, difference and virtue of the Ishraq and Chasht (Salat ad-Duha) prayers: Ishraq 15–20 minutes after sunrise, Chasht mid-morning before zawal, with references.",
    "https://pakistanislam.tech/english/namaz-e-ishraq-chasht.html",
    "https://pakistanislam.tech/english/namaz-e-ishraq-chasht.html",
    "https://pakistanislam.tech/namaz-e-ishraq-chasht.html")
t = set_faq_ld(t, FAQ_EN)
tilt = """<h1>🌅 Ishraq and Chasht (Duha) Prayer</h1>
<p>The <b>Ishraq prayer</b> is prayed about <b>fifteen to twenty minutes after sunrise</b>, and the <b>Chasht prayer</b> — also called Salat ad-Duha — later in the morning, <b>before zawal</b> (midday). Ishraq is two or four rak'ahs; Chasht is at least two, commonly four or eight. These two voluntary morning prayers carry great virtue — this page gives the time, rak'ahs, difference and virtue of both, with references.</p>
<h2>At a glance: Ishraq and Chasht</h2>
<table><tr><th>Aspect</th><th>Ishraq</th><th>Chasht (Duha)</th></tr>
<tr><td>Time</td><td>From 15–20 minutes after sunrise</td><td>Later in the morning, until before zawal</td></tr>
<tr><td>Best time</td><td>As soon as the sun has risen, after dhikr following Fajr</td><td>After a quarter of the day, when the heat is felt</td></tr>
<tr><td>Rak'ahs</td><td>2 or 4 (up to 6 in some views)</td><td>At least 2; commonly 4 or 8; up to 12</td></tr>
<tr><td>Special virtue</td><td>Reward like a complete Hajj and Umrah (Tirmidhi: 586)</td><td>Charity for all 360 joints of the body (Muslim: 720)</td></tr></table>
<h2>Time and method of the Ishraq prayer</h2>
<p>Ishraq begins once the sun has risen well — usually fifteen to twenty minutes after sunrise — and lasts until before zawal. Praying while the sun is actually rising is makruh (disliked), so do not rush. The best way is to remain seated after Fajr in dhikr, recitation or durood, and pray two or four rak'ahs as soon as the sun is up. If someone goes home or gets busy and prays Ishraq later, the prayer is still valid, though the special virtue belongs to the way described in the hadith. See your city's page from <a href="/english/">today's prayer times</a> for your sunrise and Ishraq time.</p>
<h2>Time and rak'ahs of the Chasht (Duha) prayer</h2>
<p>The window for Chasht is the same — after the sun has risen until before zawal — but its best time is later in the morning. The Prophet ﷺ said:</p>
<p class="ar" dir="rtl" lang="ar">صَلَاةُ الْأَوَّابِينَ حِينَ تَرْمَضُ الْفِصَالُ</p>
<p><b>Meaning:</b> The prayer of the awwabin (those who constantly turn back to Allah) is when the young camels' feet burn from the heat (Sahih Muslim: 748) — that is, when the morning has well advanced. Chasht is at least two rak'ahs; four and eight are also reported, and scholars mention up to twelve. The rak'ahs are prayed in pairs of two, like any voluntary prayer. Prayer at zawal itself is makruh, so finish Chasht a little before it.</p>
<h2>Ishraq and Chasht: one prayer or two?</h2>
<p>Hanafi books count Ishraq and Chasht as two separate prayers, because their best times differ — so many people pray two rak'ahs of Ishraq early and four or eight of Chasht later, or combine both in the Ishraq time when busy. Some scholars regard Ishraq as simply the early form of Duha. Both views are respected; what matters is keeping up this morning voluntary prayer, even if it is only two rak'ahs.</p>
<h2>Frequently asked questions</h2>
""" + faq_visible_en(FAQ_EN) + """
<h2>See also</h2>
<div class="links"><a href="/english/tahajjud.html">Tahajjud Prayer</a><a href="/english/namaz-ka-tarika.html">How to Pray Salah</a><a href="/english/namaz-ke-baad-azkar.html">Adhkar After Prayer</a><a href="/english/azan-ka-jawab.html">How to Respond to the Azan</a><a href="/english/duas/index.html">Masnoon Duas</a><a href="/english/">Today's Prayer Times</a></div>
<p style="margin-top:14px;color:#5b6b63">Note: These times follow your city's sunrise and zawal, so they differ from city to city — check your city's page and confirm with your local masjid. This page is this website's own writing; for your specific situation, consult a reliable scholar.</p>"""
write(os.path.join(DOCS, 'english', 'namaz-e-ishraq-chasht.html'), replace_tilt(t, tilt))

# --- hub links ---
patch_file(os.path.join(DOCS, 'namaz-ka-tarika.html'),
           '<a href="tahajjud.html">نمازِ تہجد</a>',
           '<a href="namaz-e-ishraq-chasht.html">نمازِ اشراق و چاشت</a>')
patch_file(os.path.join(DOCS, 'english', 'namaz-ka-tarika.html'),
           '<a href="/english/tahajjud.html">Tahajjud Prayer</a>',
           '<a href="/english/namaz-e-ishraq-chasht.html">Ishraq and Chasht Prayer</a>')
patch_file(os.path.join(DOCS, 'tahajjud.html'),
           '<div class="links"><a href="witr-namaz.html">وتر کی نماز</a>',
           '<a href="namaz-e-ishraq-chasht.html">نمازِ اشراق و چاشت</a>')
patch_file(os.path.join(DOCS, 'english', 'tahajjud.html'),
           '<div class="links"><a href="/english/witr-namaz.html">Witr Prayer</a>',
           '<a href="/english/namaz-e-ishraq-chasht.html">Ishraq and Chasht Prayer</a>')

# --- SITEMAP_STATIC ---
upd = os.path.join(ROOT, 'scripts', 'update.py')
s = open(upd, encoding='utf-8').read()
if '"namaz-e-ishraq-chasht.html"' not in s:
    anchor = '    "english/azan-ka-jawab.html",'
    assert s.count(anchor) == 1, 'sitemap anchor not found'
    s = s.replace(anchor, anchor + '\n    "namaz-e-ishraq-chasht.html",\n    "english/namaz-e-ishraq-chasht.html",', 1)
    write(upd, s)
else:
    print('SKIP (already present): scripts/update.py SITEMAP_STATIC')

# --- validation ---
NEW = {'namaz-e-ishraq-chasht.html': FAQ_UR, 'english/namaz-e-ishraq-chasht.html': FAQ_EN}
EDITED = ['namaz-ka-tarika.html', 'english/namaz-ka-tarika.html',
          'tahajjud.html', 'english/tahajjud.html']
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
