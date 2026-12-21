# -*- coding: utf-8 -*-
"""Dedicated 'Islamic Date Today' landing pages (UR + EN) — the niche's #1 daily
query cluster ('islamic date today in pakistan', 'aaj ki islami tareekh',
'chand ki tarikh'). Static shells cloned from the duas pages (same pattern as
build_new_pages.py); the live Hijri date is computed client-side in PKT via
Intl islamic-umalqura, with the Ruet-e-Hilal caveat stated on the page.
Also: link inserts on both calendar pages + sitemap registration in update.py.
Idempotent."""
import os, re, json

ROOT = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(ROOT, "docs")

def read(p):
    with open(os.path.join(DOCS, p), encoding="utf-8") as f:
        return f.read()

def write(p, text):
    with open(os.path.join(DOCS, p), "w", encoding="utf-8") as f:
        f.write(text)
    print("wrote", p, len(text))

def swap_meta(head, title, desc, canon):
    head = re.sub(r"<title>.*?</title>", "<title>" + title + "</title>", head, count=1, flags=re.S)
    head = re.sub(r'<meta name="description" content=".*?">',
                  '<meta name="description" content="' + desc + '">', head, count=1, flags=re.S)
    head = re.sub(r'<link rel="canonical" href=".*?">',
                  '<link rel="canonical" href="' + canon + '">', head, count=1)
    head = re.sub(r'<meta property="og:title" content=".*?">',
                  '<meta property="og:title" content="' + title + '">', head, count=1, flags=re.S)
    head = re.sub(r'<meta property="og:description" content=".*?">',
                  '<meta property="og:description" content="' + desc + '">', head, count=1, flags=re.S)
    head = re.sub(r'<meta property="og:url" content=".*?">',
                  '<meta property="og:url" content="' + canon + '">', head, count=1)
    head = re.sub(r'<meta name="twitter:title" content=".*?">',
                  '<meta name="twitter:title" content="' + title + '">', head, count=1, flags=re.S)
    head = re.sub(r'<meta name="twitter:description" content=".*?">',
                  '<meta name="twitter:description" content="' + desc + '">', head, count=1, flags=re.S)
    # hreflang pair must match this page, not the skeleton page it was cloned from
    if "/english/" in canon:
        en_url, ur_url = canon, canon.replace("/english/", "/", 1)
    else:
        ur_url = canon
        en_url = canon.replace("pakistanislam.tech/", "pakistanislam.tech/english/", 1)
    pair = ('<link rel="alternate" hreflang="en" href="' + en_url + '">\n'
            '<link rel="alternate" hreflang="ur" href="' + ur_url + '">')
    if 'hreflang=' in head:
        head = re.sub(r'(<link rel="alternate" hreflang[^>]*>\n?)+', pair + "\n", head, count=1)
    else:
        head = head.replace('<link rel="canonical" href="' + canon + '">',
                            '<link rel="canonical" href="' + canon + '">\n' + pair, 1)
    return head

def faq_schema(faqs):
    items = [{"@type": "Question", "name": q,
              "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]
    data = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": items}
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script>\n"

JS = """
<script>
(function(){
  var DAY = 86400000;
  function parts(fmt, d){ var p = {}; fmt.formatToParts(d).forEach(function(x){ p[x.type] = x.value; }); return p; }
  try {
    var pkt = new Intl.DateTimeFormat("en-CA", {timeZone: "Asia/Karachi", year: "numeric", month: "numeric", day: "numeric"});
    var pp = parts(pkt, new Date());
    var base = Date.UTC(+pp.year, +pp.month - 1, +pp.day);
    var hBig = new Intl.DateTimeFormat("__HLOC_BIG__", {timeZone: "UTC", day: "numeric", month: "long", year: "numeric"});
    var hTxt = new Intl.DateTimeFormat("__HLOC_TXT__", {timeZone: "UTC", day: "numeric", month: "long", year: "numeric"});
    var hMY  = new Intl.DateTimeFormat("__HLOC_BIG__", {timeZone: "UTC", month: "long", year: "numeric"});
    var gFmt = new Intl.DateTimeFormat("__GLOC__", {timeZone: "UTC", day: "numeric", month: "long", year: "numeric"});
    var wFmt = new Intl.DateTimeFormat("__GLOC__", {timeZone: "UTC", weekday: "long"});
    // Rajab 1448: Ruet-e-Hilal confirmed 1 Rajab = Fri 11 Dec 2026 in Pakistan,
    // one day behind Umm al-Qura. While the PKT date is 11 Dec 2026 - 8 Jan 2027,
    // show Pakistan's official date (the Hijri date of the previous day). From
    // 9 Jan 2027 (Sha'ban) no offset applies until the next announcement.
    function hDate(ms){
      return new Date(ms - ((ms >= Date.UTC(2026, 11, 11) && ms <= Date.UTC(2027, 0, 8)) ? DAY : 0));
    }
    var today = new Date(base), tomorrow = new Date(base + DAY);
    document.getElementById("hijriToday").textContent = hBig.format(hDate(base));
    document.getElementById("gregToday").textContent = "__GREG_PRE__" + gFmt.format(today) + "__GREG_SUF__" + wFmt.format(today);
    document.getElementById("hijriTomorrow").textContent = hBig.format(hDate(base + DAY));
    document.getElementById("monthYear").textContent = hMY.format(hDate(base));
    document.getElementById("afterMaghrib").textContent = hTxt.format(hDate(base + DAY));
    var dt = document.querySelectorAll(".dToday");
    for (var i = 0; i < dt.length; i++) dt[i].textContent = hTxt.format(hDate(base));
    var dm = document.querySelectorAll(".dTomorrow");
    for (var j = 0; j < dm.length; j++) dm[j].textContent = hTxt.format(hDate(base + DAY));
    var rows = "";
    for (var k = 0; k < 7; k++) {
      var d = new Date(base + k * DAY);
      rows += "<tr><td>" + gFmt.format(d) + "</td><td>" + hTxt.format(hDate(base + k * DAY)) + "</td><td>" + wFmt.format(d) + "</td></tr>";
    }
    document.getElementById("weekBody").innerHTML = rows;
  } catch (e) {
    document.getElementById("hijriToday").textContent = "__FALLBACK__";
  }
})();
</script>
"""

# ------------------------------------------------------------------ URDU page
UR_FAQS = [
 ("آج پاکستان میں اسلامی تاریخ کیا ہے؟",
  "آج کی اسلامی (ہجری) تاریخ اس صفحے کے آغاز میں بڑے خانے میں دی گئی ہے اور یہ روزانہ پاکستان کے وقت کے مطابق خودکار طور پر تازہ ہوتی ہے۔ یہ حسابی تاریخ ہے؛ مہینے کے آغاز کا سرکاری اعلان مرکزی رویتِ ہلال کمیٹی کرتی ہے، اس لیے ایک دن کا فرق ممکن ہے۔"),
 ("آج چاند کی کتنی تاریخ ہے؟",
  "چاند کی تاریخ سے مراد ہی اسلامی (ہجری) تاریخ ہے، کیونکہ اسلامی مہینہ چاند نظر آنے سے شروع ہوتا ہے۔ آج کی چاند کی تاریخ اس صفحے کے اوپر والے خانے میں دی گئی ہے۔"),
 ("اسلامی تاریخ کب بدلتی ہے — آدھی رات کو یا مغرب پر؟",
  "شرعی طور پر اسلامی دن مغرب (غروبِ آفتاب) سے شروع ہوتا ہے، اس لیے مغرب کے بعد اگلی اسلامی تاریخ شروع ہو جاتی ہے۔ عام حسابی کیلنڈر میں تاریخ آدھی رات کو بدلتی ہے؛ اس صفحے کی تاریخ پاکستان کے سرکاری دن (آدھی رات) کے حساب سے ہے۔"),
 ("پاکستان اور سعودی عرب کی اسلامی تاریخ میں فرق کیوں ہوتا ہے؟",
  "پاکستان میں ہر مہینے کا آغاز مرکزی رویتِ ہلال کمیٹی چاند دیکھ کر اعلان کرتی ہے، جبکہ سعودی عرب میں ام القریٰ حسابی کیلنڈر چلتا ہے۔ چاند بعض اوقات ایک دن بعد نظر آتا ہے، اس لیے دونوں ملکوں کی تاریخ میں ایک دن کا فرق عام ہے۔"),
 ("کل کی اسلامی تاریخ کیا ہوگی؟",
  "کل کی اسلامی تاریخ اس صفحے پر «کل کی اسلامی تاریخ» والے خانے میں دی گئی ہے، اور اگلے سات دنوں کی تاریخیں نیچے جدول میں بھی موجود ہیں۔"),
 ("اسلامی مہینے کی تاریخ کیسے معلوم ہوتی ہے؟",
  "اسلامی مہینے کی تاریخ اس صفحے کے اوپر والے خانے میں ہر روز خودکار طور پر تازہ ہوتی ہے — آج کی تاریخ کے ساتھ نیچے کے جدول میں اگلے سات دنوں کی تاریخیں بھی دی گئی ہیں۔ یاد رہے کہ پاکستان میں نئے مہینے کا حتمی آغاز مرکزی رویتِ ہلال کمیٹی کے اعلان سے ہوتا ہے، اس لیے حسابی تاریخ میں ایک دن کا فرق ممکن ہے۔"),
 ("آج کی عربی تاریخ کیا ہے؟",
  "عام بول چال میں «عربی تاریخ» سے مراد بھی اسلامی (ہجری) تاریخ ہی ہوتی ہے، کیونکہ یہی تاریخ عرب ممالک میں بھی رائج ہے۔ آج کی عربی تاریخ اس صفحے کے اوپر والے خانے میں دی گئی ہے؛ یہ حسابی تاریخ ہے اور رویتِ ہلال کے اعلان کے بعد ایک دن کا فرق ممکن ہے۔"),
 ("آج کتنا روزہ ہے؟",
  "فرض روزے صرف رمضان کے مہینے میں ہوتے ہیں؛ رمضان کے باہر کوئی فرض روزہ نہیں ہوتا۔ نفلی روزے ایامِ بیض (ہر ہجری مہینے کی 13، 14 اور 15 تاریخ) اور پیر و جمعرات کو رکھے جاتے ہیں۔ آج کی ہجری تاریخ اس صفحے کے اوپر والے خانے میں دیکھیں؛ ایامِ بیض کی تفصیل /ayyam-e-beed.html پر موجود ہے۔"),
 ("آج کے روزے کے اوقات (سحری و افطار) کیا ہیں؟",
  "روزے کے اوقات (سحری کا اختتام اور افطار) ہر شہر کے حساب سے الگ ہوتے ہیں — سحری فجر سے پہلے ختم ہوتی ہے اور افطار مغرب پر ہوتا ہے۔ اپنے شہر کے صفحے پر آج کی فجر اور مغرب کی ٹائمنگ دیکھیں، یا رمضان کے مہینے میں اپنے شہر کے رمضان ٹائم ٹیبل پر سحری و افطار کے مکمل اوقات دیکھیں۔ رمضان کے باہر فرض روزے نہیں ہوتے؛ نفلی روزے ایامِ بیض اور پیر و جمعرات کو رکھے جاتے ہیں۔"),
 ("islamic date today in pakistan in urdu",
  "آج کی اسلامی تاریخ اردو میں اس صفحے کے اوپر والے بڑے خانے میں دی گئی ہے — یہ روزانہ پاکستان کے وقت کے مطابق تازہ ہوتی ہے، اور نیچے کے جدول میں اگلے سات دنوں کی تاریخیں بھی موجود ہیں۔ پاکستان میں مہینے کے آغاز کا سرکاری اعلان مرکزی رویتِ ہلال کمیٹی کرتی ہے، اس لیے حسابی تاریخ سے ایک دن کا فرق ممکن ہے۔"),
]

def build_ur():
    src = read("duas/safar-rizq.html")
    head = src[:src.index('<div class="card">') + len('<div class="card">')]
    head = swap_meta(
        head,
        "Islamic Date Today in Pakistan | آج کی اسلامی تاریخ — آج چاند کی کتنی تاریخ ہے؟",
        "Islamic date today in Pakistan: آج کی اسلامی (ہجری) تاریخ، آج چاند کی تاریخ، کل کی اسلامی تاریخ اور اگلے 7 دن کی ہجری تاریخیں — رویتِ ہلال کے نوٹ کے ساتھ۔",
        "https://pakistanislam.tech/islamic-date-today.html")
    head = head.replace('href="/english/duas/safar-rizq.html"', 'href="/english/islamic-date-today.html"')
    head = head.replace('href="../', 'href="')
    head = head.replace("</style>", "</style>\n" + faq_schema(UR_FAQS))
    js = (JS.replace("__HLOC_BIG__", "ur-PK-u-ca-islamic-umalqura-nu-arab")
            .replace("__HLOC_TXT__", "ur-PK-u-ca-islamic-umalqura-nu-latn")
            .replace("__GLOC__", "ur-PK-u-ca-gregory-nu-latn")
            .replace("__GREG_PRE__", "بمطابق ").replace("__GREG_SUF__", "، بروز ")
            .replace("__FALLBACK__", "تاریخ لوڈ نہیں ہو سکی — اسلامی کیلنڈر کا صفحہ دیکھیں"))
    body = """
<h1>📅 آج کی اسلامی تاریخ — Islamic Date Today in Pakistan</h1>
<img class="heroimg" src="/images/crescent.jpg" alt="ہلال — چاند کی تاریخ" loading="lazy" style="height:240px">
<p class="imgcap">ہلال — تصویر: Wikimedia Commons (Creative Commons)</p>
<div style="text-align:center;background:#eef7f1;border:2px solid #b98a1e;border-radius:14px;padding:20px 12px;margin:16px 0">
<div style="font-size:15px;color:#0a4d3a">آج کی اسلامی (ہجری) تاریخ — پاکستان</div>
<div id="hijriToday" style="font-size:34px;line-height:2;color:#0a4d3a;font-weight:bold">لوڈ ہو رہا ہے…</div>
<div id="gregToday" style="font-size:16px;color:#444"></div>
</div>
<p style="text-align:center;color:#0a4d3a;margin:8px 0">نوٹ: مرکزی رویتِ ہلال کمیٹی نے یکم رجب 1448 جمعہ 11 دسمبر 2026 کا اعلان کیا ہے، اس لیے اس صفحے پر پاکستان کی سرکاری اسلامی تاریخ دکھائی جا رہی ہے۔</p>
<div style="display:flex;gap:10px;flex-wrap:wrap;margin:14px 0">
<div style="flex:1;min-width:180px;background:#fbf8ef;border:1px solid #e7d9ae;border-radius:12px;padding:12px">
<b>کل کی اسلامی تاریخ</b><br><span id="hijriTomorrow">—</span>
</div>
<div style="flex:1;min-width:180px;background:#fbf8ef;border:1px solid #e7d9ae;border-radius:12px;padding:12px">
<b>مغرب کے بعد</b><br>اسلامی دن مغرب سے شروع ہوتا ہے — آج مغرب کے بعد تاریخ <span id="afterMaghrib">—</span> ہو جائے گی۔
</div>
<div style="flex:1;min-width:180px;background:#fbf8ef;border:1px solid #e7d9ae;border-radius:12px;padding:12px">
<b>موجودہ ہجری مہینہ و سال</b><br><span id="monthYear">—</span>
</div>
</div>
<h2>اگلے 7 دن کی اسلامی تاریخیں</h2>
<table style="width:100%;border-collapse:collapse" dir="rtl">
<thead><tr><th style="border:1px solid #ddd;padding:8px;text-align:right">عیسوی تاریخ</th><th style="border:1px solid #ddd;padding:8px;text-align:right">اسلامی تاریخ</th><th style="border:1px solid #ddd;padding:8px;text-align:right">دن</th></tr></thead>
<tbody id="weekBody"></tbody>
</table>
<h2>اسے «چاند کی تاریخ» کیوں کہتے ہیں؟</h2>
<p>اسلامی کیلنڈر قمری ہے — ہر مہینہ نئے چاند کے نظر آنے سے شروع ہوتا ہے، اسی لیے عام بول چال میں ہجری تاریخ کو «چاند کی تاریخ» کہا جاتا ہے۔ جب کوئی پوچھتا ہے کہ آج اسلامی تاریخ کیا ہے، تو اس کا جواب یہی ہجری تاریخ ہے جو اس صفحے کے اوپر والے خانے میں بڑے حروف میں دی گئی ہے۔ پاکستان میں ہر مہینے کے آغاز کا سرکاری اعلان مرکزی رویتِ ہلال کمیٹی چاند دیکھنے کے بعد کرتی ہے۔ اس صفحے کی تاریخ حسابی (ام القریٰ) کیلنڈر سے لی گئی ہے جو عام طور پر پاکستان کی سرکاری تاریخ سے ملتی ہے، تاہم چاند کے اعلان کے بعد ایک دن کا فرق ممکن ہے — رمضان، عیدین اور دیگر اہم موقعوں پر ہمیشہ رویتِ ہلال کمیٹی کے اعلان اور اپنی مقامی مسجد کی اطلاع کو حتمی سمجھیں۔ پورا ہجری کیلنڈر اور تاریخ بدلنے کے لیے ہمارا <a href="calendar.html">اسلامی کیلنڈر و کنورٹر</a> دیکھیں۔</p>
<h2>اکثر پوچھے جانے والے سوالات</h2>
<p><b>آج پاکستان میں اسلامی تاریخ کیا ہے؟</b><br>آج کی اسلامی (ہجری) تاریخ اس صفحے کے آغاز میں بڑے خانے میں دی گئی ہے اور یہ روزانہ پاکستان کے وقت کے مطابق خودکار طور پر تازہ ہوتی ہے۔ یہ حسابی تاریخ ہے؛ مہینے کے آغاز کا سرکاری اعلان مرکزی رویتِ ہلال کمیٹی کرتی ہے، اس لیے ایک دن کا فرق ممکن ہے۔</p>
<p><b>آج چاند کی کتنی تاریخ ہے؟</b><br>چاند کی تاریخ سے مراد ہی اسلامی (ہجری) تاریخ ہے، کیونکہ اسلامی مہینہ چاند نظر آنے سے شروع ہوتا ہے۔ آج کی چاند کی تاریخ اس صفحے کے اوپر والے خانے میں دی گئی ہے۔</p>
<p><b>اسلامی تاریخ کب بدلتی ہے — آدھی رات کو یا مغرب پر؟</b><br>شرعی طور پر اسلامی دن مغرب (غروبِ آفتاب) سے شروع ہوتا ہے، اس لیے مغرب کے بعد اگلی اسلامی تاریخ شروع ہو جاتی ہے۔ عام حسابی کیلنڈر میں تاریخ آدھی رات کو بدلتی ہے؛ اس صفحے کی تاریخ پاکستان کے سرکاری دن (آدھی رات) کے حساب سے ہے۔</p>
<p><b>پاکستان اور سعودی عرب کی اسلامی تاریخ میں فرق کیوں ہوتا ہے؟</b><br>پاکستان میں ہر مہینے کا آغاز مرکزی رویتِ ہلال کمیٹی چاند دیکھ کر اعلان کرتی ہے، جبکہ سعودی عرب میں ام القریٰ حسابی کیلنڈر چلتا ہے۔ چاند بعض اوقات ایک دن بعد نظر آتا ہے، اس لیے دونوں ملکوں کی تاریخ میں ایک دن کا فرق عام ہے۔</p>
<p><b>کل کی اسلامی تاریخ کیا ہوگی؟</b><br>کل کی اسلامی تاریخ اس صفحے پر «کل کی اسلامی تاریخ» والے خانے میں دی گئی ہے، اور اگلے سات دنوں کی تاریخیں نیچے جدول میں بھی موجود ہیں۔</p>
<p><b>اسلامی مہینے کی تاریخ کیسے معلوم ہوتی ہے؟</b><br>اسلامی مہینے کی تاریخ اس صفحے کے اوپر والے خانے میں ہر روز خودکار طور پر تازہ ہوتی ہے — آج کی تاریخ کے ساتھ نیچے کے جدول میں اگلے سات دنوں کی تاریخیں بھی دی گئی ہیں۔ یاد رہے کہ پاکستان میں نئے مہینے کا حتمی آغاز مرکزی رویتِ ہلال کمیٹی کے اعلان سے ہوتا ہے، اس لیے حسابی تاریخ میں ایک دن کا فرق ممکن ہے۔</p>
<p><b>آج کی عربی تاریخ کیا ہے؟</b><br>عام بول چال میں «عربی تاریخ» سے مراد بھی اسلامی (ہجری) تاریخ ہی ہوتی ہے، کیونکہ یہی تاریخ عرب ممالک میں بھی رائج ہے۔ آج کی عربی تاریخ اس صفحے کے اوپر والے خانے میں دی گئی ہے؛ یہ حسابی تاریخ ہے اور رویتِ ہلال کے اعلان کے بعد ایک دن کا فرق ممکن ہے۔</p>
<p><b>آج کتنا روزہ ہے؟</b><br>فرض روزے صرف رمضان کے مہینے میں ہوتے ہیں؛ رمضان کے باہر کوئی فرض روزہ نہیں ہوتا۔ نفلی روزے ایامِ بیض (ہر ہجری مہینے کی 13، 14 اور 15 تاریخ) اور پیر و جمعرات کو رکھے جاتے ہیں۔ آج کی ہجری تاریخ اس صفحے کے اوپر والے خانے میں دیکھیں؛ ایامِ بیض کی تفصیل <a href="ayyam-e-beed.html">/ayyam-e-beed.html</a> پر موجود ہے۔</p>
<p><b>آج کے روزے کے اوقات (سحری و افطار) کیا ہیں؟</b><br>روزے کے اوقات (سحری کا اختتام اور افطار) ہر شہر کے حساب سے الگ ہوتے ہیں — سحری فجر سے پہلے ختم ہوتی ہے اور افطار مغرب پر ہوتا ہے۔ اپنے شہر کے صفحے پر آج کی فجر اور مغرب کی ٹائمنگ دیکھیں، یا رمضان کے مہینے میں اپنے شہر کے رمضان ٹائم ٹیبل پر سحری و افطار کے مکمل اوقات دیکھیں۔ رمضان کے باہر فرض روزے نہیں ہوتے؛ نفلی روزے ایامِ بیض اور پیر و جمعرات کو رکھے جاتے ہیں۔</p>
<p><b>islamic date today in pakistan in urdu</b><br>آج کی اسلامی تاریخ اردو میں اس صفحے کے اوپر والے بڑے خانے میں دی گئی ہے — یہ روزانہ پاکستان کے وقت کے مطابق تازہ ہوتی ہے، اور نیچے کے جدول میں اگلے سات دنوں کی تاریخیں بھی موجود ہیں۔ پاکستان میں مہینے کے آغاز کا سرکاری اعلان مرکزی رویتِ ہلال کمیٹی کرتی ہے، اس لیے حسابی تاریخ سے ایک دن کا فرق ممکن ہے۔</p>
<h2>مزید دیکھیں</h2>
<div class="links"><a href="calendar.html">اسلامی کیلنڈر و کنورٹر</a><a href="events.html">اسلامی تقریبات 2027</a><a href="ramadan.html">رمضان 2027</a><a href="index.html">آج کی نماز کے اوقات</a></div>
""" + js
    tail = "\n</div>\n</div>\n" + src[src.rfind("<script>"):]
    write("islamic-date-today.html", head + body + tail)

# ---------------------------------------------------------------- English page
EN_FAQS = [
 ("What is the Islamic date today in Pakistan?",
  "Today's Islamic (Hijri) date is shown in the large box at the top of this page and refreshes automatically every day on Pakistan time. It is a calculated date; the official start of each month in Pakistan is announced by the Central Ruet-e-Hilal Committee, so a one-day difference is possible."),
 ("What is today's Hijri date?",
  "Today's Hijri date is the same as the Islamic date shown at the top of this page. The Hijri calendar is a lunar calendar of 12 months and about 354 days, counted from the Hijrah of the Prophet Muhammad (peace be upon him) to Madinah."),
 ("When does the Islamic date change — at midnight or at Maghrib?",
  "In Islamic practice the new day begins at Maghrib (sunset), so after Maghrib the next Hijri date has already begun. Civil calendars roll the date over at midnight; the date on this page follows the Pakistan civil day (midnight, PKT)."),
 ("Why is Pakistan's Islamic date sometimes different from Saudi Arabia's?",
  "Pakistan begins each month on the moon-sighting announcement of its Central Ruet-e-Hilal Committee, while Saudi Arabia follows the calculated Umm al-Qura calendar. Because a crescent is sometimes sighted a day later, a one-day difference between the two countries is common."),
 ("What will the Islamic date be tomorrow?",
  "Tomorrow's Islamic date is shown in the 'Tomorrow's Islamic Date' card on this page, and the table below lists the Hijri dates for the next seven days."),
 ("How many fasts are there today?",
  "Fard (obligatory) fasts are only in the month of Ramadan; outside Ramadan there is no obligatory fast. Voluntary (nafl) fasts are kept on Ayyam-e-Beed — the 13th, 14th and 15th of every Hijri month — and on Mondays and Thursdays. Today's Hijri date is shown in the box at the top of this page; see /english/ayyam-e-beed.html for Ayyam-e-Beed details."),
 ("What are the fasting times for today?",
  "Fasting times (the end of Sehri and Iftar) are different in every city — Sehri ends just before Fajr and Iftar is at Maghrib. Check your city page for today's Fajr and Maghrib times, or during Ramadan see your city's Ramadan timetable for the full Sehri and Iftar schedule. Outside Ramadan there are no obligatory fasts; voluntary fasts are kept on Ayyam-e-Beed and on Mondays and Thursdays."),
]

def build_en():
    src = read("english/duas/safar-rizq.html")
    head = src[:src.index('<div class="tilt">') + len('<div class="tilt">')]
    head = swap_meta(
        head,
        "Islamic Date Today in Pakistan | Hijri Date Today — Chand Ki Tarikh",
        "Islamic date today in Pakistan: today's Hijri date, tomorrow's Islamic date and the Hijri dates for the next 7 days, with the Ruet-e-Hilal note for Pakistan.",
        "https://pakistanislam.tech/english/islamic-date-today.html")
    head = head.replace('<link rel="alternate" hreflang="ur" href="https://pakistanislam.tech/duas/safar-rizq.html">',
                        '<link rel="alternate" hreflang="ur" href="https://pakistanislam.tech/islamic-date-today.html">')
    head = head.replace('href="/duas/safar-rizq.html"', 'href="/islamic-date-today.html"')
    head = head.replace("</style>", "</style>\n" + faq_schema(EN_FAQS))
    js = (JS.replace("__HLOC_BIG__", "en-u-ca-islamic-umalqura")
            .replace("__HLOC_TXT__", "en-u-ca-islamic-umalqura")
            .replace("__GLOC__", "en-GB-u-ca-gregory")
            .replace("__GREG_PRE__", "").replace("__GREG_SUF__", " — ")
            .replace("__FALLBACK__", "The date could not be loaded — please see the Islamic Calendar page"))
    body = """<h1>📅 Islamic Date Today in Pakistan — <span>Hijri Date Today</span></h1>
<img class="heroimg" src="/images/crescent.jpg" alt="The crescent moon — chand ki tarikh" loading="lazy" style="height:240px">
<p class="imgcap">The crescent moon — photo: Wikimedia Commons (Creative Commons)</p>
<div style="text-align:center;background:#eef7f1;border:2px solid #b98a1e;border-radius:14px;padding:20px 12px;margin:16px 0">
<div style="font-size:15px;color:#0a4d3a">Islamic (Hijri) Date Today — Pakistan</div>
<div id="hijriToday" style="font-size:32px;line-height:1.5;color:#0a4d3a;font-weight:bold">Loading…</div>
<div id="gregToday" style="font-size:16px;color:#444"></div>
</div>
<p style="text-align:center;color:#0a4d3a;margin:8px 0">Note: The Central Ruet-e-Hilal Committee announced 1 Rajab 1448 on Friday 11 December 2026, so this page shows Pakistan's official Islamic date.</p>
<div style="display:flex;gap:10px;flex-wrap:wrap;margin:14px 0">
<div style="flex:1;min-width:180px;background:#fbf8ef;border:1px solid #e7d9ae;border-radius:12px;padding:12px">
<b>Tomorrow's Islamic Date</b><br><span id="hijriTomorrow">—</span>
</div>
<div style="flex:1;min-width:180px;background:#fbf8ef;border:1px solid #e7d9ae;border-radius:12px;padding:12px">
<b>After Maghrib</b><br>The Islamic day begins at Maghrib — after sunset today the date becomes <span id="afterMaghrib">—</span>.
</div>
<div style="flex:1;min-width:180px;background:#fbf8ef;border:1px solid #e7d9ae;border-radius:12px;padding:12px">
<b>Current Hijri Month &amp; Year</b><br><span id="monthYear">—</span>
</div>
</div>
<h2>Islamic Dates for the Next 7 Days</h2>
<table style="width:100%;border-collapse:collapse">
<thead><tr><th style="border:1px solid #ddd;padding:8px;text-align:left">Gregorian Date</th><th style="border:1px solid #ddd;padding:8px;text-align:left">Islamic Date</th><th style="border:1px solid #ddd;padding:8px;text-align:left">Day</th></tr></thead>
<tbody id="weekBody"></tbody>
</table>
<h2>Why is it called "Chand Ki Tarikh"?</h2>
<p>The Islamic calendar is lunar — every month begins with the sighting of the new crescent, which is why the Hijri date is commonly called <i>chand ki tarikh</i> (also written Chand ki tareekh), "the date of the moon". In Pakistan the official start of each month is announced by the Central Ruet-e-Hilal Committee after the crescent is sighted. The date on this page is calculated (Umm al-Qura) and normally matches Pakistan's official date, but a one-day difference is possible after a moon-sighting announcement — for Ramadan, the Eids and other major occasions, always treat the Ruet-e-Hilal announcement and your local masjid's notice as final. For the full Hijri year and a date converter, see our <a href="/english/calendar.html">Islamic Calendar &amp; Converter</a>.</p>
<h2>Common Questions</h2>
<div class="faq"><b>What is the Islamic date today in Pakistan?</b><p>Today's Islamic (Hijri) date is shown in the large box at the top of this page and refreshes automatically every day on Pakistan time. It is a calculated date; the official start of each month in Pakistan is announced by the Central Ruet-e-Hilal Committee, so a one-day difference is possible.</p></div>
<div class="faq"><b>What is today's Hijri date?</b><p>Today's Hijri date is the same as the Islamic date shown at the top of this page. The Hijri calendar is a lunar calendar of 12 months and about 354 days, counted from the Hijrah of the Prophet Muhammad (peace be upon him) to Madinah.</p></div>
<div class="faq"><b>When does the Islamic date change — at midnight or at Maghrib?</b><p>In Islamic practice the new day begins at Maghrib (sunset), so after Maghrib the next Hijri date has already begun. Civil calendars roll the date over at midnight; the date on this page follows the Pakistan civil day (midnight, PKT).</p></div>
<div class="faq"><b>Why is Pakistan's Islamic date sometimes different from Saudi Arabia's?</b><p>Pakistan begins each month on the moon-sighting announcement of its Central Ruet-e-Hilal Committee, while Saudi Arabia follows the calculated Umm al-Qura calendar. Because a crescent is sometimes sighted a day later, a one-day difference between the two countries is common.</p></div>
<div class="faq"><b>What will the Islamic date be tomorrow?</b><p>Tomorrow's Islamic date is shown in the 'Tomorrow's Islamic Date' card on this page, and the table below lists the Hijri dates for the next seven days.</p></div>
<div class="faq"><b>How many fasts are there today?</b><p>Fard (obligatory) fasts are only in the month of Ramadan; outside Ramadan there is no obligatory fast. Voluntary (nafl) fasts are kept on Ayyam-e-Beed — the 13th, 14th and 15th of every Hijri month — and on Mondays and Thursdays. Today's Hijri date is shown in the box at the top of this page; see <a href="/english/ayyam-e-beed.html">/english/ayyam-e-beed.html</a> for Ayyam-e-Beed details.</p></div>
<div class="faq"><b>What are the fasting times for today?</b><p>Fasting times (the end of Sehri and Iftar) are different in every city — Sehri ends just before Fajr and Iftar is at Maghrib. Check your city page for today's Fajr and Maghrib times, or during Ramadan see your city's Ramadan timetable for the full Sehri and Iftar schedule. Outside Ramadan there are no obligatory fasts; voluntary fasts are kept on Ayyam-e-Beed and on Mondays and Thursdays.</p></div>
<div class="links"><a href="/english/calendar.html">Islamic Calendar &amp; Converter</a><a href="/english/events.html">Islamic Events 2027</a><a href="/english/ramadan.html">Ramadan 2027</a><a href="/english/">Prayer Times Today</a></div>
""" + js + "\n"
    tail = src[src.rfind("<footer>"):]
    write("english/islamic-date-today.html", head + body + tail)

build_ur()
build_en()

# ------------------------------------------------------- calendar link inserts
def insert_after_imgcap(path, snippet, marker):
    t = read(path)
    if marker in t:
        print("already linked:", path)
        return
    t2, n = re.subn(r'(<p class="imgcap">.*?</p>)', r'\1\n' + snippet, t, count=1, flags=re.S)
    assert n == 1, path
    write(path, t2)

insert_after_imgcap("calendar.html",
    '<p style="text-align:center;font-size:17px">صرف آج کی تاریخ چاہیے؟ 👉 <a href="islamic-date-today.html"><b>آج کی اسلامی تاریخ — مکمل صفحہ</b></a> (کل اور اگلے 7 دن کی تاریخوں کے ساتھ)</p>',
    "islamic-date-today.html")
insert_after_imgcap("english/calendar.html",
    '<p style="text-align:center;font-size:16px">Just want today\'s date? 👉 <a href="/english/islamic-date-today.html"><b>Islamic Date Today — full page</b></a> (with tomorrow and the next 7 days)</p>',
    "/english/islamic-date-today.html")

# ------------------------------------------------------- sitemap registration
up = os.path.join(ROOT, "scripts", "update.py")
with open(up, encoding="utf-8") as f:
    s = f.read()
if '"islamic-date-today.html"' not in s:
    s = s.replace('"laylatul-qadr.html",', '"laylatul-qadr.html", "islamic-date-today.html",', 1)
    with open(up, "w", encoding="utf-8") as f:
        f.write(s)
    print("update.py: sitemap +islamic-date-today.html")
else:
    print("update.py: already registered")
print("done")
