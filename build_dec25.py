# -*- coding: utf-8 -*-
"""DEC25 daily run: Safar ki Namaz / Qasr (سفر کی نماز — نمازِ قصر) page pair UR+EN
(competitor gap queued 23-24 Dec). Competitor check 25 Dec 2026: rotation/Cluster P
complete, no new GSC export; qasr is a standard heavily-searched topic (search
surfaced dedicated qasr guides; UrduPoint/HamariWeb/Darsaal own pages did not
surface) and our site had no dedicated page. Seasonal next 60 days covered
(Ayyam-e-Beed last day 25 Dec, Shab-e-Meraj night 5-6 Jan, Shaban, Shab-e-Barat
expected late Jan, Ramadan 8/9 Feb). All content original; Hanafi main line with
honest note on school differences; Quran 4:101."""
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

AYAH_AR = "وَإِذَا ضَرَبْتُمْ فِي الْأَرْضِ فَلَيْسَ عَلَيْكُمْ جُنَاحٌ أَن تَقْصُرُوا مِنَ الصَّلَاةِ"

FAQ_UR = [
    ("قصر نماز کتنے کلومیٹر کے سفر پر ہوتی ہے؟",
     "پاکستان میں عام حنفی تعلیم کے مطابق شرعی سفر تقریباً ساڑھے ستاون میل یعنی لگ بھگ 92 کلومیٹر کا ہے — اتنے یا اس سے زیادہ فاصلے کے ارادے سے اپنے شہر یا گاؤں کی آبادی سے باہر نکلتے ہی مسافر قصر شروع کر دیتا ہے۔ بعض علما اس مسافت کا حساب کچھ کم (تقریباً 77 تا 88 کلومیٹر) بھی لگاتے ہیں، اس لیے سرحدی صورت میں اپنے مقامی عالم سے پوچھ لینا بہتر ہے۔ قصر گھر سے نکلنے سے پہلے نہیں، آبادی سے باہر نکلنے کے بعد شروع ہوتی ہے۔"),
    ("مسافر کتنے دن تک قصر پڑھ سکتا ہے؟",
     "حنفی فقہ کے مطابق اگر کسی جگہ پورے پندرہ دن یا اس سے زیادہ ٹھہرنے کی نیت کر لی جائے تو وہاں پوری نماز پڑھنی ہوگی۔ پندرہ دن سے کم ٹھہرنے کی نیت ہو، یا یہ معلوم ہی نہ ہو کہ کب واپسی ہوگی، تو مسافر قصر ہی پڑھتا رہے گا — چاہے قیام لمبا ہی کیوں نہ ہو جائے۔ دوسرے مسالک میں یہ حد تقریباً چار دن ہے، اس لیے اپنے مسلک کے مطابق عمل کریں۔"),
    ("سفر میں سنتیں اور وتر پڑھنے کا کیا حکم ہے؟",
     "وتر سفر میں بھی تین رکعت ہی پڑھے جاتے ہیں، ان میں قصر نہیں ہوتا۔ فجر کی دو سنتیں سفر میں بھی پڑھنا مؤکد ہے۔ باقی سنتیں اگر وقت اور اطمینان ہو تو پڑھ لینا بہتر ہے، اور جلدی یا تھکن ہو تو چھوڑنے میں کوئی گناہ نہیں — نبی کریم ﷺ سفر میں عموماً فرض اور وتر پر اکتفا فرماتے تھے۔ نوافل بھی پڑھے جا سکتے ہیں، ان میں بھی قصر نہیں ہوتا۔"),
    ("اگر مسافر مقیم امام کے پیچھے نماز پڑھے تو کتنی رکعت پڑھے؟",
     "مقیم امام کے پیچھے مسافر پوری چار رکعت پڑھے گا، کیونکہ امام کی پیروی لازم ہے۔ اس کے برعکس اگر امام مسافر ہو اور مقتدی مقیم ہوں تو امام دو رکعت پر سلام پھیرے گا اور مقیم مقتدی کھڑے ہو کر اپنی باقی دو رکعت پوری کریں گے۔ بہتر ہے کہ مسافر امام نماز سے پہلے بتا دے کہ وہ مسافر ہے۔"),
]
FAQ_EN = [
    ("At what distance does qasr prayer begin?",
     "In the Hanafi teaching commonly followed in Pakistan, a legal journey is about 57.5 miles, roughly 92 kilometres. Once you leave the built-up area of your town or village intending to travel that distance or more, you begin shortening. Some scholars calculate the distance a little lower, around 77 to 88 kilometres, so in a borderline case it is better to ask a local scholar. Qasr does not begin before leaving home; it begins after leaving the built-up area."),
    ("For how many days can a traveller keep praying qasr?",
     "In Hanafi fiqh, if you intend to stay a full fifteen days or more in one place, you pray the full prayer there. If the intended stay is less than fifteen days, or you simply do not know when you will return, you remain a traveller and keep shortening, however long the stay becomes. In the other schools this limit is about four days, so follow your own school."),
    ("What about sunnah prayers and witr while travelling?",
     "Witr is still prayed as three rak'ahs on a journey; it is never shortened. The two sunnah rak'ahs before Fajr remain emphasised while travelling. The other sunnah prayers may be prayed if there is time and ease, and there is no sin in leaving them when in a hurry or tired — on journeys the Prophet ﷺ generally sufficed with the fard and witr. Voluntary (nafl) prayers may also be prayed and are not shortened."),
    ("How many rak'ahs does a traveller pray behind a resident imam?",
     "Behind a resident imam, a traveller prays the full four rak'ahs, because following the imam is required. Conversely, if the imam is a traveller and the followers are residents, the imam ends with salam after two rak'ahs and the resident followers stand and complete their remaining two rak'ahs. It is better for a traveller imam to tell the congregation beforehand that he is travelling."),
]

# --- UR page ---
tpl = open(os.path.join(DOCS, 'zakat-ul-fitr.html'), encoding='utf-8').read()
if 'table{' not in tpl:
    tpl = add_css(tpl, TABLE_CSS_UR)
t = head_common(tpl,
    "سفر کی نماز — نمازِ قصر کا طریقہ، مسافت اور رکعتیں | پاکستان اسلام پورٹل",
    "مسافر کی نماز (قصر) کی مکمل رہنمائی: قصر کتنے کلومیٹر پر ہوتی ہے، کون سی نمازیں دو رکعت ہوتی ہیں، کتنے دن قصر پڑھ سکتے ہیں، سنتیں و وتر، جمعہ اور مقیم امام کے پیچھے نماز — حنفی فقہ کے مطابق۔",
    "https://pakistanislam.tech/safar-ki-namaz.html",
    "https://pakistanislam.tech/english/safar-ki-namaz.html",
    "https://pakistanislam.tech/safar-ki-namaz.html")
t = set_faq_ld(t, FAQ_UR)
card = """<h1>🧳 سفر کی نماز — نمازِ قصر کا طریقہ</h1>
<p>سفر میں بھی نماز معاف نہیں ہوتی، البتہ اللہ تعالیٰ نے مسافر کے لیے آسانی رکھی ہے کہ چار رکعت والے فرض دو رکعت پڑھے جائیں۔ اسی آسانی کو <b>قصر</b> کہتے ہیں۔ یہ صفحہ حنفی فقہ کے مطابق بتاتا ہے کہ مسافر کب بنتا ہے، کون سی نمازیں قصر ہوتی ہیں اور روزمرہ سفر میں کن باتوں کا خیال رکھنا چاہیے۔</p>
<h2>قرآن و سنت سے قصر کا ثبوت</h2>
<div class="arabic">""" + AYAH_AR + """</div>
<p>ترجمہ: «اور جب تم زمین میں سفر کرو تو تم پر کوئی گناہ نہیں کہ نماز کو قصر کرو» (سورۃ النساء، آیت 101)۔ حضرت عائشہ رضی اللہ عنہا فرماتی ہیں کہ نماز پہلے دو رکعت فرض ہوئی تھی، پھر اقامت کی نماز میں اضافہ کر دیا گیا اور سفر کی نماز اسی دو رکعت پر باقی رکھی گئی (صحیح بخاری و صحیح مسلم)۔ نبی کریم ﷺ نے اپنے تمام سفروں میں قصر ہی فرمایا۔ حنفی فقہ میں مسافر کے لیے قصر واجب ہے — یعنی اس کا فرض ہی دو رکعت ہے۔</p>
<h2>کون سی نمازیں قصر ہوتی ہیں؟</h2>
<table><tr><th>نماز</th><th>گھر پر فرض</th><th>سفر میں فرض</th></tr>
<tr><td>فجر</td><td>2 رکعت</td><td>2 رکعت (قصر نہیں)</td></tr>
<tr><td>ظہر</td><td>4 رکعت</td><td>2 رکعت</td></tr>
<tr><td>عصر</td><td>4 رکعت</td><td>2 رکعت</td></tr>
<tr><td>مغرب</td><td>3 رکعت</td><td>3 رکعت (قصر نہیں)</td></tr>
<tr><td>عشاء</td><td>4 رکعت</td><td>2 رکعت</td></tr></table>
<p>قصر صرف فرض نماز میں ہوتا ہے۔ قصر نماز پڑھنے کا طریقہ وہی ہے جو فجر کی دو رکعت کا ہے: نیت دل میں کریں، تکبیرِ تحریمہ، قراءت، رکوع و سجود، دوسری رکعت کے بعد تشہد، درود و دعا اور سلام۔ نماز کا مکمل طریقہ ہمارے <a href="namaz-ka-tarika.html">نماز پڑھنے کا طریقہ</a> صفحے پر موجود ہے۔</p>
<h2>شرعی مسافر کب بنتا ہے؟</h2>
<p>پاکستان میں عام حنفی تعلیم کے مطابق شرعی سفر تقریباً ساڑھے ستاون میل یعنی لگ بھگ 92 کلومیٹر کا ہے۔ اتنے فاصلے کے ارادے سے اپنے شہر یا گاؤں کی آبادی سے باہر نکلتے ہی آدمی مسافر ہو جاتا ہے اور قصر شروع کر دیتا ہے؛ گھر یا شہر کے اندر قصر نہیں ہوتی۔ بعض علما اس مسافت کا حساب تقریباً 77 تا 88 کلومیٹر بھی لگاتے ہیں، اس لیے اگر فاصلہ اس حد کے آس پاس ہو تو اپنے مقامی عالم سے پوچھ لینا بہتر ہے۔ واپسی پر اپنے شہر کی آبادی میں داخل ہوتے ہی پوری نماز پڑھی جائے گی۔</p>
<h2>کتنے دن ٹھہرنے پر پوری نماز ہوگی؟</h2>
<p>اگر کسی جگہ پورے پندرہ دن یا اس سے زیادہ ٹھہرنے کی نیت کر لی جائے تو وہاں مقیم کا حکم ہوگا اور پوری نماز پڑھنی ہوگی۔ پندرہ دن سے کم کی نیت ہو یا واپسی کا وقت معلوم نہ ہو تو قصر جاری رہے گی، چاہے قیام مہینوں تک بڑھ جائے۔ یہ حنفی حد ہے؛ دوسرے مسالک میں تقریباً چار دن کی حد ہے۔</p>
<h2>سنتیں، وتر اور نوافل</h2>
<p>وتر سفر میں بھی تین رکعت ہیں، ان میں قصر نہیں۔ فجر کی سنتیں سفر میں بھی مؤکد ہیں۔ باقی سنتوں کا حکم یہ ہے کہ اطمینان اور وقت ہو تو پڑھ لیں، جلدی ہو تو چھوڑنے میں گناہ نہیں۔ نوافل پڑھنا چاہیں تو پوری رکعتوں کے ساتھ پڑھے جائیں گے۔</p>
<h2>جماعت، جمعہ اور قضا</h2>
<p>مقیم امام کے پیچھے مسافر چار رکعت پوری پڑھے گا۔ مسافر امام دو رکعت پر سلام پھیرے گا اور مقیم مقتدی اپنی باقی رکعتیں پوری کریں گے۔ جمعہ مسافر پر فرض نہیں؛ اگر جمعہ پڑھ لے تو ظہر کی جگہ کافی ہو جائے گا، ورنہ ظہر کی قصر دو رکعت پڑھے گا۔ قضا کا اصول یہ ہے کہ سفر میں چھوٹی ہوئی چار رکعت والی نماز دو رکعت ہی قضا ہوگی، چاہے گھر آ کر پڑھیں؛ اور گھر پر چھوٹی ہوئی نماز سفر میں بھی چار رکعت قضا ہوگی۔ قضا کی تفصیل <a href="qaza-namaz.html">قضا نماز</a> کے صفحے پر دیکھیں۔</p>
<h2>دو نمازیں جمع کرنا</h2>
<p>حنفی فقہ میں سفر میں ظہر و عصر یا مغرب و عشاء کو ایک وقت میں جمع کرنا جائز نہیں، سوائے حج میں عرفات اور مزدلفہ کے۔ البتہ یہ صورت اختیار کی جا سکتی ہے کہ پہلی نماز اس کے وقت کے آخر میں اور دوسری اس کے وقت کے شروع میں پڑھ لی جائے — اسے جمعِ صوری کہتے ہیں۔ دوسرے مسالک میں سفر میں جمع کی اجازت ہے؛ اپنے مسلک کے مطابق عمل کریں۔</p>
<h2>جہاز، ٹرین اور بس میں نماز</h2>
<p>کوشش کریں کہ نماز اپنے وقت میں، کھڑے ہو کر اور قبلہ رخ ہو کر ادا ہو۔ جہاز یا ٹرین میں جگہ ملے تو کھڑے ہو کر پڑھیں؛ ممکن نہ ہو تو سیٹ پر بیٹھ کر اشاروں سے پڑھ لیں اور قبلے کی سمت کا جتنا ممکن ہو خیال رکھیں۔ نماز کو وقت سے مؤخر کرنا درست نہیں۔ ایسی صورتوں میں دہرائی کے بارے میں علما کی آراء مختلف ہیں، اس لیے اپنے عالم سے رہنمائی لے لینا بہتر ہے۔ سفر شروع کرنے سے پہلے <a href="duas/index.html">سفر کی دعائیں</a> بھی پڑھ لیں، اور منزل کے شہر کے اوقات ہمارے <a href="index.html">نماز کے اوقات</a> کے صفحے پر دیکھیں۔</p>
<h2>اکثر پوچھے جانے والے سوالات</h2>
""" + faq_visible(FAQ_UR) + """
<h2>مزید دیکھیں</h2>
<div class="links"><a href="namaz-ka-tarika.html">نماز پڑھنے کا طریقہ</a><a href="qaza-namaz.html">قضا نماز</a><a href="witr-namaz.html">وتر کی نماز</a><a href="namaz-ke-baad-azkar.html">نماز کے بعد کے اذکار</a><a href="index.html">آج کی نماز کے اوقات</a></div>
<p style="margin-top:14px;color:#5b6b63">نوٹ: یہ رہنمائی حنفی فقہ کے مطابق ہے، جو پاکستان میں عام ہے۔ جہاں مسالک کا اختلاف ہے وہاں اس کی نشاندہی کر دی گئی ہے؛ اپنی خاص صورت کے لیے مستند عالم سے رجوع کریں۔</p>"""
write(os.path.join(DOCS, 'safar-ki-namaz.html'), replace_card(t, card))

# --- EN page ---
tpl = open(os.path.join(DOCS, 'english', 'zakat-ul-fitr.html'), encoding='utf-8').read()
if 'table{' not in tpl:
    tpl = add_css(tpl, TABLE_CSS_EN)
t = head_common(tpl,
    "Safar ki Namaz — Qasr Prayer While Travelling: Distance and Rak'ahs | Pakistan Islam Portal",
    "A complete guide to the traveller's prayer (qasr): at what distance qasr begins, which prayers are shortened to two rak'ahs, how many days you may shorten, sunnah and witr, Jumu'ah, and praying behind a resident imam — according to Hanafi fiqh.",
    "https://pakistanislam.tech/english/safar-ki-namaz.html",
    "https://pakistanislam.tech/english/safar-ki-namaz.html",
    "https://pakistanislam.tech/safar-ki-namaz.html")
t = set_faq_ld(t, FAQ_EN)
tilt = """<h1>🧳 Safar ki Namaz — The Qasr Prayer While Travelling</h1>
<p>Prayer is not lifted on a journey, but Allah has given the traveller an ease: the four-rak'ah obligatory prayers are prayed as two rak'ahs. This shortening is called <b>qasr</b>. This page explains, according to Hanafi fiqh, when a person becomes a traveller, which prayers are shortened, and what to keep in mind on an everyday journey.</p>
<h2>Qasr in the Quran and Sunnah</h2>
<div class="ar">""" + AYAH_AR + """</div>
<p>Meaning: "And when you travel through the land, there is no blame on you for shortening the prayer" (Surah An-Nisa, verse 101). Aisha (may Allah be pleased with her) narrated that prayer was first enjoined as two rak'ahs; then the resident prayer was increased, while the travel prayer remained two (Sahih al-Bukhari and Sahih Muslim). The Prophet ﷺ shortened on all his journeys. In Hanafi fiqh qasr is wajib for the traveller — two rak'ahs are his actual obligation.</p>
<h2>Which prayers are shortened?</h2>
<table><tr><th>Prayer</th><th>Fard at home</th><th>Fard while travelling</th></tr>
<tr><td>Fajr</td><td>2 rak'ahs</td><td>2 rak'ahs (not shortened)</td></tr>
<tr><td>Dhuhr</td><td>4 rak'ahs</td><td>2 rak'ahs</td></tr>
<tr><td>Asr</td><td>4 rak'ahs</td><td>2 rak'ahs</td></tr>
<tr><td>Maghrib</td><td>3 rak'ahs</td><td>3 rak'ahs (not shortened)</td></tr>
<tr><td>Isha</td><td>4 rak'ahs</td><td>2 rak'ahs</td></tr></table>
<p>Only the fard prayer is shortened. A qasr prayer is prayed exactly like the two rak'ahs of Fajr: intention in the heart, the opening takbir, recitation, bowing and prostration, then after the second rak'ah the tashahhud, blessings and dua, and the salam. The full method of prayer is on our <a href="/english/namaz-ka-tarika.html">How to Pray Salah</a> page.</p>
<h2>When does a person become a traveller?</h2>
<p>In the Hanafi teaching commonly followed in Pakistan, a legal journey is about 57.5 miles, roughly 92 kilometres. As soon as you leave the built-up area of your town or village intending to travel that distance, you become a traveller and begin shortening; there is no qasr at home or within your town. Some scholars calculate the distance at around 77 to 88 kilometres, so if your journey is near that boundary, ask a local scholar. On return, once you enter your town's built-up area, you pray in full again.</p>
<h2>How long a stay ends traveller status?</h2>
<p>If you intend to stay a full fifteen days or more in one place, you take the ruling of a resident there and pray in full. If the intended stay is shorter, or the return date is unknown, qasr continues even if the stay stretches to months. This is the Hanafi limit; in the other schools it is about four days.</p>
<h2>Sunnah, witr and voluntary prayers</h2>
<p>Witr remains three rak'ahs while travelling and is not shortened. The sunnah before Fajr remains emphasised on a journey. For the other sunnah prayers: pray them if there is time and ease, and there is no sin in leaving them when in a hurry. Voluntary prayers, if prayed, are prayed with their full rak'ahs.</p>
<h2>Congregation, Jumu'ah and qaza</h2>
<p>Behind a resident imam, a traveller prays the full four rak'ahs. A traveller imam ends with salam after two rak'ahs, and resident followers complete their remaining rak'ahs. Jumu'ah is not obligatory on a traveller; if he prays it, it suffices in place of Dhuhr, otherwise he prays Dhuhr as two rak'ahs qasr. For qaza: a four-rak'ah prayer missed while travelling is made up as two rak'ahs even at home, while a prayer missed at home is made up as four even while travelling. See our <a href="/english/qaza-namaz.html">Qaza Prayer</a> page for details.</p>
<h2>Combining two prayers</h2>
<p>In Hanafi fiqh, combining Dhuhr with Asr or Maghrib with Isha in one time while travelling is not permitted, except at Arafat and Muzdalifah during Hajj. What may be done is to pray the first prayer at the end of its time and the second at the start of its time — this is called apparent combining (jam' suri). The other schools permit combining on a journey; follow your own school.</p>
<h2>Praying on a plane, train or bus</h2>
<p>Try to pray within the time, standing and facing the qibla. On a plane or train, stand if there is space; if that is not possible, pray seated with gestures, keeping the qibla direction as much as you can. Delaying the prayer beyond its time is not correct. Scholars differ on repeating such a prayer, so taking guidance from your own scholar is better. Before setting out, read the <a href="/english/duas/">travel duas</a>, and check prayer times for your destination city on our <a href="/english/">prayer times</a> page.</p>
<h2>Frequently asked questions</h2>
""" + faq_visible_en(FAQ_EN) + """
<h2>See also</h2>
<div class="links"><a href="/english/namaz-ka-tarika.html">How to Pray Salah</a><a href="/english/qaza-namaz.html">Qaza Prayer</a><a href="/english/witr-namaz.html">Witr Prayer</a><a href="/english/namaz-ke-baad-azkar.html">Adhkar After Prayer</a><a href="/english/">Today's Prayer Times</a></div>
<p style="margin-top:14px;color:#5b6b63">Note: This guide follows the Hanafi school, which is common in Pakistan. Where the schools differ, that is pointed out; for your specific situation, consult a qualified scholar.</p>"""
write(os.path.join(DOCS, 'english', 'safar-ki-namaz.html'), replace_tilt(t, tilt))

# --- hub links ---
patch_file(os.path.join(DOCS, 'namaz-ka-tarika.html'),
           '<a href="namaz-ke-baad-azkar.html">نماز کے بعد کے اذکار</a>',
           '<a href="safar-ki-namaz.html">سفر کی نماز (قصر)</a>')
patch_file(os.path.join(DOCS, 'english', 'namaz-ka-tarika.html'),
           '<a href="/english/namaz-ke-baad-azkar.html">Adhkar After Prayer</a>',
           '<a href="/english/safar-ki-namaz.html">Qasr Prayer (Travel)</a>')
patch_file(os.path.join(DOCS, 'qaza-namaz.html'),
           '<a href="namaz-ka-tarika.html">نماز پڑھنے کا طریقہ</a>',
           '<a href="safar-ki-namaz.html">سفر کی نماز (قصر)</a>')
patch_file(os.path.join(DOCS, 'english', 'qaza-namaz.html'),
           '<a href="/english/namaz-ka-tarika.html">How to Pray Salah</a>',
           '<a href="/english/safar-ki-namaz.html">Qasr Prayer (Travel)</a>')

# --- SITEMAP_STATIC ---
upd = os.path.join(ROOT, 'scripts', 'update.py')
s = open(upd, encoding='utf-8').read()
if '"safar-ki-namaz.html"' not in s:
    anchor = '    "english/namaz-ke-baad-azkar.html",'
    assert s.count(anchor) == 1, 'sitemap anchor not found'
    s = s.replace(anchor, anchor + '\n    "safar-ki-namaz.html",\n    "english/safar-ki-namaz.html",', 1)
    write(upd, s)
else:
    print('SKIP (already present): scripts/update.py SITEMAP_STATIC')

# --- validation ---
NEW = {'safar-ki-namaz.html': FAQ_UR, 'english/safar-ki-namaz.html': FAQ_EN}
EDITED = ['namaz-ka-tarika.html', 'english/namaz-ka-tarika.html',
          'qaza-namaz.html', 'english/qaza-namaz.html']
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
print('VALIDATION ERRORS:', errs if errs else 'NONE — 2 new + 4 edited pages OK')
