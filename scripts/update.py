#!/usr/bin/env python3
"""Daily update script v2 for the Islamic portal (premium edition).

Kaam:
  1. Har sheher ke liye Aladhan API (free) se data lata hai:
     - Hanafi timings: method 1 = University of Islamic Sciences, Karachi, school 1 = Hanafi Asr.
     - Jafria timings: method 0 = Shia Ithna-Ashari.
     - Kal ki Hijri date: taake Maghrib ke baad homepage par nayi Hijri date dikhai ja sake
       (Islamic din Maghrib se shuru hota hai — yehi woh gap hai jo aksar websites miss karti hain).
  2. docs/data/<slug>.json me save karta hai.
  3. templates/ se docs/index.html aur docs/<slug>.html banata hai.
  4. Koi sheher ya koi method fail ho jaye to purana data rehne deta hai,
     poora run fail nahi karta. Choti tehsil API par na mile to usay skip kar
     ke warning deta hai (qareebi district ka page phir bhi kaam karta hai).

Sirf Python standard library use hoti hai (koi pip install nahi).
"""

import hashlib
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKT = timezone(timedelta(hours=5))

UR_MONTHS = ["جنوری", "فروری", "مارچ", "اپریل", "مئی", "جون", "جولائی",
             "اگست", "ستمبر", "اکتوبر", "نومبر", "دسمبر"]
UR_WEEKDAYS = {"Monday": "پیر", "Tuesday": "منگل", "Wednesday": "بدھ",
               "Thursday": "جمعرات", "Friday": "جمعہ", "Saturday": "ہفتہ",
               "Sunday": "اتوار"}
EN_MONTHS = ["January", "February", "March", "April", "May", "June", "July",
             "August", "September", "October", "November", "December"]

# Kuch shehron ke liye Aladhan ka timingsByCity aik jesa dummy data deta hai
# (sab ke liye Fajr 05:01 / Maghrib 17:18, 2026-10-30 ko verify kiya) —
# un ke liye lat/long se timings li jati hain. Baqi sheher naam se theek hain.
CITY_COORDS = {
    "Karak": (33.1163, 71.0934),
    "Attock": (33.76953, 72.36109),
    "Layyah": (30.96810, 70.94338),
    "Jhang": (31.27288, 72.31031),
    "Wah Cantt": (33.75824, 72.79303),
    "Daska": (32.33223, 74.35123),
    "Gojra": (31.14824, 72.68591),
    "Fateh Jang": (33.56712, 72.64234),
    "Ghotki": (27.99407, 69.31342),
    "Jamshoro": (25.42972, 68.28173),
    "Sujawal": (24.60338, 68.07890),
    "Mardan": (34.19380, 72.04515),
    "Mingora": (34.77254, 72.36077),
    "Dir": (35.20801, 71.87798),
    "Buner": (34.49843, 72.46328),
    "Battagram": (34.67856, 73.02812),
    "Hangu": (33.52800, 71.05754),
    "Khar": (34.73500, 71.52506),
    "Havelian": (34.05191, 73.15345),
    "Ghizer": (36.38238, 73.81889),
    "Chilas": (35.41950, 74.09631),
    "Astore": (35.35662, 74.85698),
    "Shigar": (35.46395, 75.68319),
    "Muzaffarabad": (34.37348, 73.47024),
    "Bagh": (33.98001, 73.77379),
    "Bhimber": (32.97406, 74.07385),
    "Kotli": (33.51750, 73.90030),
    "Gilgit": (35.9208, 74.3089),
    "Skardu": (35.2971, 75.6333),
    "Pishin": (30.5818, 66.9980),
    "Kharan": (28.5856, 65.4150),
    "Chitral": (35.8513, 71.7864),
    "Hunza": (36.3167, 74.6500),
    "Harnai": (29.8933, 67.9397),
    # Qambar Shahdadkot: calendarByCity errors on the name, same pattern
    # as the 7 above — lat/long (Qambar, Sindh) verified 2026-10-30.
    "Qambar Shahdadkot": (27.58767, 67.99885),
    "Jatoi": (29.5167, 70.85),
    "Khanpur": (28.6333, 70.2333),
    "Jahanian": (30.05, 71.8167),
    "Yazman": (29.1167, 71.7333),
    "Kharian": (32.8167, 73.85),
    "Hazro": (33.9, 72.4833),
    "Muridke": (31.8, 74.25),
    "Sambrial": (32.4833, 74.35),
    "Ahmedpur Sial": (31.6167, 72.2667),
    "Khwazakhela": (34.9333, 72.4667),
    "Pabbi": (34.0167, 71.9),
    "Jehangira": (33.9833, 72.2167),
    "Mir Ali": (32.9833, 70.2667),
    "Drosh": (35.5667, 71.7833),
    "Dassu": (35.5833, 73.6167),
    "Gambat": (27.35, 68.5167),
    "Ratodero": (27.8, 68.9333),
    "Kunri": (25.1833, 69.5667),
    "Digri": (25.1667, 69.1167),
    "Ormara": (25.2167, 64.6333),
    "Bela": (26.1833, 66.3167),
    "Dhadar": (29.1833, 67.65),
    "Nokundi": (28.8333, 62.75),
    "Sohbatpur": (28.5167, 68.4333),
    "Khaplu": (35.15, 76.3333),
    "Pallandri": (33.7167, 73.6833),
    "Athmuqam": (34.5833, 73.9167),
    "Hattian Bala": (34.1667, 73.7333),
    "Daggar": (34.51058, 72.48491),
    "Dargai": (34.51486, 71.89470),
    "Faqirwali": (29.46749, 73.03608),
    "Farooqabad": (31.74214, 73.83179),
    "Firozabad": (35.02800, 76.08200),
    "Kotli Loharan": (32.58736, 74.49497),
    "Ladhewala Waraich": (32.31700, 74.18700),
    "Mohmand Agency": (34.32303, 71.39962),
    "Naudero": (27.66472, 68.36003),
    "Orakzai Agency": (33.74748, 70.96210),
    "Sakrand": (26.13691, 68.27520),
    "Adenzai": (34.73153, 72.02461),
    "Akora Khattak": (33.99468, 72.14715),
    "Ashret": (35.96600, 71.65800),
    "Babuzai": (34.72182, 72.42838),
    "Bakrani": (27.44681, 68.18494),
    "Balambat": (34.83286, 71.82881),
    "Banda Daudshah": (33.28543, 71.18038),
    "Barawal": (35.10941, 71.78658),
    "Barikot": (34.67800, 72.22377),
    "Bees Bagla": (34.02800, 73.78200),
    "Chamber": (25.29283, 68.81199),
    "Dokri": (27.37435, 68.09676),
    "Farooqa": (31.88579, 72.41666),
    "Fatehpur Thakiala": (33.48736, 74.10452),
    "Ferozewala": (31.65831, 74.28079),
    "Gaggo Mandi": (30.16300, 72.64300),
    "Gandawah": (28.61268, 67.48427),
    "Garhi Dupatta": (34.23031, 73.61418),
    "Gojal": (36.61764, 74.86320),
    "Golarchi": (24.65037, 68.53327),
    "Gomal": (32.05186, 69.75299),
    "Hujra Shah Muqeem": (30.73938, 73.82456),
    "Jam Nawaz Ali": (25.78526, 68.85782),
    "Jatlan": (33.03518, 73.84256),
    "Jhal Jhao": (26.33035, 65.59660),
    "Kalkot": (35.41752, 72.18109),
    "Kallar Kahar": (32.78178, 72.69941),
    "Kallar Syedan": (33.41455, 73.37828),
    "Kaloorkot": (32.14600, 71.26200),
    "Khal": (24.75217, 69.11184),
    "Khalid Abad": (29.97934, 70.58275),
    "Khipro": (25.82734, 69.37573),
    "Khuiratta": (33.35341, 74.02633),
    "Kosht": (36.23974, 72.15171),
    "Kot Hasan Khan": (31.96070, 73.71080),
    "Kot Islam": (30.30200, 71.92800),
    "Kot Radha Kishan": (31.17048, 74.10124),
    "Lal Qilla": (34.98145, 71.81518),
    "Laspur": (35.87420, 72.27734),
    "Lotkoh": (36.00205, 71.79193),
    "Marot": (29.21711, 72.85646),
    "Mashkai": (27.11360, 65.56340),
    "Mashkel": (28.27382, 63.59304),
    "Mastuj": (36.27697, 72.51528),
    "Mulkhow": (36.60296, 72.54173),
    "Narang Mandi": (31.90326, 74.51339),
    "Otalai": (34.82200, 72.38300),
    "Owir": (36.19783, 71.85855),
    "Razar": (34.07900, 72.30400),
    "Rehmanabad": (34.80218, 74.48477),
    "Samar Bagh": (35.08470, 72.44010),
    "Shagram": (36.02078, 71.58262),
    "Shahpur": (32.26914, 72.47173),
    "Shergarh": (34.39349, 71.89960),
    "Shishikoh": (35.58867, 71.81298),
    "Shoghore": (36.02116, 71.76510),
    "Sobhadero": (27.29700, 68.49700),
    "Swat Ranizai": (34.61406, 71.96101),
    "Tamboo": (28.24273, 67.92780),
    "Tangi": (33.59818, 70.30685),
    "Tarbela Ghazi": (34.03336, 72.67712),
    "Teric": (36.25786, 71.85045),
    "Thana Bulla Khan": (25.36126, 67.83567),
    "Wagah": (31.58994, 74.57651),
    "Yarkhun": (36.79442, 73.02483),
}

FAMOUS_CITIES = {
    "karachi", "lahore", "islamabad", "rawalpindi", "faisalabad", "multan", "peshawar", "quetta", "hyderabad", "sialkot", "gujranwala", "bahawalpur", "sargodha", "sukkur", "abbottabad", "mardan", "mingora", "mirpur-khas", "larkana", "nawabshah", "dera-ghazi-khan", "rahim-yar-khan", "gujrat", "jhelum", "kasur", "sheikhupura", "okara", "sahiwal", "wah-cantt", "mirpur", "muzaffarabad", "gilgit", "skardu", "gwadar", "chitral", "kohat", "bannu", "dera-ismail-khan", "jacobabad", "vehari",
}


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def fetch_json(url, tries=3):
    last_err = None
    for i in range(tries):
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": "islamic-portal-daily-update"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.load(resp)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            last_err = e
            time.sleep(2 * (i + 1))
    raise last_err


def clean_time(t):
    # Aladhan "05:19 (PKT)" deta hai -> "05:19"
    return t.split(" ")[0] if t else ""


def clean_timings(timings):
    return {k: clean_time(v) for k, v in timings.items()}


def nice_date(dd_mm_yyyy):
    try:
        return datetime.strptime(dd_mm_yyyy, "%d-%m-%Y").strftime("%d %B %Y")
    except ValueError:
        return dd_mm_yyyy


def gregorian_en(dd_mm_yyyy):
    """'06-11-2026' -> 'Friday, 6 November 2026' (English pages ke liye)."""
    try:
        d = datetime.strptime(dd_mm_yyyy, "%d-%m-%Y")
        return d.strftime("%A") + ", " + str(d.day) + " " + d.strftime("%B %Y")
    except ValueError:
        return nice_date(dd_mm_yyyy)


def hijri_offset_for(config, gregorian_date):
    """Ruet-e-Hilal ki confirmed date API (Umalqura) se farq ho to offset.

    config: hijri_offset_days (misal -1), hijri_offset_from / _until
    (YYYY-MM-DD, dono inclusive). Range ke bahir offset 0 hai — naya
    mahina chand ke elaan ke baghair auto-apply nahi hota.
    """
    try:
        offset = int(config.get("hijri_offset_days", 0) or 0)
    except (TypeError, ValueError):
        return 0
    if not offset:
        return 0
    day = gregorian_date.date().isoformat() \
        if hasattr(gregorian_date, "date") else str(gregorian_date)
    start = str(config.get("hijri_offset_from", "") or "")
    until = str(config.get("hijri_offset_until", "") or "")
    if start and day < start:
        return 0
    if until and day > until:
        return 0
    return offset


def hijri_strings(hij):
    """Aladhan hijri dict -> (English, Urdu) date strings."""
    en = hij["day"] + " " + hij["month"]["en"] + " " + hij["year"]
    ur = hij["day"] + " " + hij["month"].get("ar", hij["month"]["en"]) \
        + " " + hij["year"] + "ھ"
    return en, ur


def shift_hijri_day(text, offset):
    """Hijri date string ke din number par offset lagayein.

    Sirf tab jab naya din 1..30 ke andar rahe; warna text waisa hi.
    """
    if not text:
        return text
    parts = str(text).split(" ", 1)
    try:
        day = int(parts[0]) + offset
    except ValueError:
        return text
    if day < 1 or day > 30 or len(parts) < 2:
        return text
    return str(day) + " " + parts[1]


def render(template, values):
    out = template
    for key, val in values.items():
        out = out.replace("{{" + key + "}}", str(val))
    return out


def add_minutes(hhmm, mins):
    """'HH:MM' me minutes jod kar naya 'HH:MM' deta hai."""
    try:
        h, m = hhmm.split(":")
        total = (int(h) * 60 + int(m) + mins) % (24 * 60)
        return f"{total // 60:02d}:{total % 60:02d}"
    except Exception:
        return hhmm


def calendar_url(city, country, year, month, method, school):
    q = urllib.parse.urlencode({"city": city, "country": country,
                                "method": method, "school": school})
    return f"https://api.aladhan.com/v1/calendarByCity/{year}/{month}?" + q


def calendar_coords_url(lat, lon, year, month, method, school):
    q = urllib.parse.urlencode({"latitude": lat, "longitude": lon,
                                "method": method, "school": school})
    return f"https://api.aladhan.com/v1/calendar/{year}/{month}?" + q


def city_calendar_url(city_obj, country, year, month, method, school):
    """CITY_COORDS wale shehron ke liye calendar bhi coordinates se."""
    coords = CITY_COORDS.get(city_obj["name"])
    if coords:
        return calendar_coords_url(coords[0], coords[1], year, month, method, school)
    return calendar_url(city_obj["name"], country, year, month, method, school)


def timings_url(city, country, method, school=None, date=None):
    base = "https://api.aladhan.com/v1/timingsByCity"
    if date:
        base += "/" + date
    url = (base + "?city=" + urllib.parse.quote(city)
           + "&country=" + urllib.parse.quote(country)
           + "&method=" + str(method))
    if school is not None:
        url += "&school=" + str(school)
    return url


def coords_url(lat, lon, method, school=None, date=None):
    # Is endpoint ke liye date lazmi hai (DD-MM-YYYY); na mile to aaj ki PKT date.
    if not date:
        date = datetime.now(PKT).strftime("%d-%m-%Y")
    url = ("https://api.aladhan.com/v1/timings/" + date
           + "?latitude=" + str(lat) + "&longitude=" + str(lon)
           + "&method=" + str(method))
    if school is not None:
        url += "&school=" + str(school)
    return url


def city_url(city, country, method, school=None, date=None):
    # CITY_COORDS wale shehron ke liye lat/long, baqi ke liye sheher ke naam se.
    if city in CITY_COORDS:
        lat, lon = CITY_COORDS[city]
        return coords_url(lat, lon, method, school, date)
    return timings_url(city, country, method, school, date)


SITEMAP_BASE = "https://pakistanislam.tech/"
SITEMAP_STATIC = [
    "",
    "about.html",
    "calendar.html",
    "articles/",
    "articles/islamic-date-kaise-maloom-hoti-hai.html",
    "articles/namaz-timings-kaise-nikali-jati-hain.html",
    "articles/ramadan-ki-tayyari-guide.html",
    "articles/shab-e-barat-aur-shab-e-miraj.html",
    "contact.html",
    "disclaimer.html",
    "events.html",
    "shab-e-meraj.html",
    "shab-e-barat.html",
    "laylatul-qadr.html", "islamic-date-today.html",
    "grahan.html",
    "english/",
    "urdu/",
    "privacy-policy.html",
    "ramadan.html",
    "zakat-ul-fitr.html",
    "ayatul-kursi.html",
    "ayyam-e-beed.html",
    "hajj/",
    "hajj/guide.html",
    "hajj/umrah.html",
    "hadith/",
    "hadith/muntakhab.html",
    "naats/",
    "names/",
    "names/asma-ul-husna.html",
    "duas/",
    "duas/rozmarra.html",
    "duas/khana-peena.html",
    "duas/masjid-namaz.html",
    "duas/safar-rizq.html",
    "duas/qunoot.html",
    "duas/istikhara.html",
    "duas/durood-ibrahimi.html",
    "wuzu.html",
    "namaz-e-janaza.html",
    "taraweeh.html",
    "itikaf.html",
    "ghusl.html",
    "aurat-ki-namaz.html",
    "qaza-namaz.html",
    "tahajjud.html",
    "witr-namaz.html",
    "salat-ul-tasbih.html",
    "english/salat-ul-tasbih.html",
    "salat-ul-hajat.html",
    "english/salat-ul-hajat.html",
    "namaz-ke-baad-azkar.html",
    "english/namaz-ke-baad-azkar.html",
    "safar-ki-namaz.html",
    "english/safar-ki-namaz.html",
    "sajdah-e-sahw.html",
    "english/sajdah-e-sahw.html",
    "tayammum.html",
    "english/tayammum.html",
    "namaz-e-istisqa.html",
    "english/namaz-e-istisqa.html",
    "namaz-e-juma.html",
    "english/namaz-e-juma.html",
    "chhe-kalme.html",
    "english/chhe-kalme.html",
    "azan-ka-jawab.html",
    "english/azan-ka-jawab.html",
    "namaz-e-ishraq-chasht.html",
    "english/namaz-e-ishraq-chasht.html",
    "roza-kin-cheezon-se-toot-jata-hai.html",
    "english/roza-kin-cheezon-se-toot-jata-hai.html",
    "jamat-ul-vida.html",
    "english/jamat-ul-vida.html",
    "roza-rakhne-ka-tarika.html",
    "english/roza-rakhne-ka-tarika.html",
    "zakat-ke-masail.html",
    "english/zakat-ke-masail.html",
    "iman-e-mufassal-mujmal.html",
    "english/iman-e-mufassal-mujmal.html",
    "sajdah-e-tilawat.html",
    "english/sajdah-e-tilawat.html",
    "40-rabbana-duain.html",
    "english/40-rabbana-duain.html",
    "namaz-ka-tarika.html",
    "rajab.html",
    "shaban.html",
    "zakat-calculator.html",
    "chand-raat.html",
    "eid-prayer-time.html",
    "duas/sehri-iftar.html",
    "ramadan/",
    "surah/",
    "surah/falaq.html",
    "surah/ikhlas.html",
    "surah/mulk.html",
    "surah/naas.html",
    "surah/asr.html",
    "surah/duha.html",
    "surah/fatiha.html",
    "surah/fil.html",
    "surah/kafirun.html",
    "surah/kawthar.html",
    "surah/maun.html",
    "surah/nasr.html",
    "surah/qadr.html",
    "surah/quraysh.html",
    "surah/sharh.html",
    "surah/zalzalah.html",
    "surah/adiyat.html",
    "surah/alaq.html",
    "surah/balad.html",
    "surah/bayyinah.html",
    "surah/fajr.html",
    "surah/humazah.html",
    "surah/lahab.html",
    "surah/layl.html",
    "surah/qariah.html",
    "surah/shams.html",
    "surah/takathur.html",
    "surah/tin.html",
    "surah/abasa.html",
    "surah/ala.html",
    "surah/buruj.html",
    "surah/infitar.html",
    "surah/inshiqaq.html",
    "surah/mursalat.html",
    "surah/mutaffifin.html",
    "surah/muzzammil.html",
    "surah/naba.html",
    "surah/naziat.html",
    "surah/takwir.html",
    "surah/tariq.html",
    "surah/ghashiyah.html",
    "surah/haqqah.html",
    "surah/insan.html",
    "surah/jinn.html",
    "surah/maarij.html",
    "surah/muddaththir.html",
    "surah/nuh.html",
    "surah/qalam.html",
    "surah/qiyamah.html",
    "surah/taghabun.html",
    "surah/tahrim.html",
    "surah/talaq.html",
    "surah/hadid.html",
    "surah/hashr.html",
    "surah/hujurat.html",
    "surah/jumuah.html",
    "surah/mujadila.html",
    "surah/mumtahanah.html",
    "surah/munafiqun.html",
    "surah/najm.html",
    "surah/qamar.html",
    "surah/saff.html",
    "surah/tur.html",
    "surah/zariyat.html",
    "surah/ahqaf.html",
    "surah/dukhan.html",
    "surah/fath.html",
    "surah/fussilat.html",
    "surah/ghafir.html",
    "surah/jathiyah.html",
    "surah/muhammad.html",
    "surah/qaf.html",
    "surah/sad.html",
    "surah/shura.html",
    "surah/zukhruf.html",
    "surah/zumar.html",
    "surah/ahzab.html",
    "surah/ankabut.html",
    "surah/fatir.html",
    "surah/furqan.html",
    "surah/luqman.html",
    "surah/naml.html",
    "surah/qasas.html",
    "surah/rum.html",
    "surah/saba.html",
    "surah/saffat.html",
    "surah/sajdah.html",
    "surah/shuara.html",
    "surah/anbiya.html",
    "surah/anfal.html",
    "surah/hajj.html",
    "surah/hijr.html",
    "surah/hud.html",
    "surah/ibrahim.html",
    "surah/isra.html",
    "surah/maryam.html",
    "surah/muminun.html",
    "surah/nur.html",
    "surah/rad.html",
    "surah/yusuf.html",
    "surah/maidah.html",
    "surah/nahl.html",
    "surah/taha.html",
    "surah/tawbah.html",
    "surah/yunus.html",
    "surah/anam.html",
    "surah/araf.html",
    "surah/baqarah.html",
    "surah/imran.html",
    "surah/nisa.html",
    "surah/kahf.html",
    "surah/rahman.html",
    "surah/waqiah.html",
    "surah/yaseen.html",
]


def write_sitemap(done_slugs):
    # Sitemap: hreflang alternates (xhtml:link) har UR/EN jode par, taake
    # surah/hadith pages (jin ke HTML me hreflang nahi) bhi cover hon.
    # lastmod sirf un pages par jo rozana regenerate hote hain (home + city);
    # baqi par jhoota rozana lastmod Google ignore kar deta hai.
    today = datetime.now(PKT).strftime("%Y-%m-%d")
    month_start = today[:8] + "01"
    paths, seen, lastmod = [], set(), {}

    def add(path, lm=None):
        if path not in seen:
            seen.add(path)
            paths.append(path)
            if lm:
                lastmod[path] = lm

    for p in SITEMAP_STATIC:
        add(p, today if p in ("", "english/") else None)
    # Hadith books: hub + har kitab ke tamam abwab pages khud shamil karen
    hadith_dir = os.path.join(ROOT, "docs", "hadith")
    for dirpath, _dirnames, filenames in os.walk(hadith_dir):
        for fn in sorted(filenames):
            if fn.endswith(".html"):
                rel = os.path.relpath(os.path.join(dirpath, fn),
                                      os.path.join(ROOT, "docs"))
                add(rel.replace(os.sep, "/"))
    # Urdu surah pages (pehle sirf chand SITEMAP_STATIC me the)
    surah_dir = os.path.join(ROOT, "docs", "surah")
    if os.path.isdir(surah_dir):
        for fn in sorted(os.listdir(surah_dir)):
            if fn.endswith(".html"):
                add("surah/" + fn)
    for slug in done_slugs:
        add(slug + ".html", today)
    for slug in done_slugs:
        if os.path.exists(os.path.join(ROOT, "docs", "ramadan", slug + ".html")):
            add("ramadan/" + slug + ".html")
    for slug in done_slugs:
        if os.path.exists(os.path.join(ROOT, "docs", "monthly", slug + ".html")):
            add("monthly/" + slug + ".html", month_start)
    # English version: docs/english/ ke tamam pages jo asal me maujood hon
    en_dir = os.path.join(ROOT, "docs", "english")
    for dirpath, _dirnames, filenames in os.walk(en_dir):
        for fn in sorted(filenames):
            if fn.endswith(".html"):
                rel = os.path.relpath(os.path.join(dirpath, fn),
                                      os.path.join(ROOT, "docs"))
                rel = rel.replace(os.sep, "/")
                lm = None
                if rel.startswith("english/monthly/"):
                    lm = month_start
                elif rel[len("english/"):-len(".html")] in done_slugs:
                    lm = today  # EN city pages rozana regenerate hote hain
                add(rel, lm)

    def pair(path):
        """(ur_path, en_path) agar dono sitemap me hon, warna None."""
        if path == "urdu/" or path.startswith("urdu/"):
            return None
        if path.startswith("english/"):
            ur, en = path[len("english/"):], path
        else:
            ur, en = path, "english/" + path
        if ur in seen and en in seen:
            return ur, en
        return None

    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
             'xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for path in paths:
        parts = ["<url><loc>" + SITEMAP_BASE + path + "</loc>"]
        pr = pair(path)
        if pr:
            ur, en = pr
            for lang, alt in (("ur", ur), ("en", en), ("x-default", ur)):
                parts.append('<xhtml:link rel="alternate" hreflang="' + lang +
                             '" href="' + SITEMAP_BASE + alt + '"/>')
        if path in lastmod:
            parts.append("<lastmod>" + lastmod[path] + "</lastmod>")
        parts.append("</url>")
        lines.append("".join(parts))
    lines.append("</urlset>")
    out = os.path.join(ROOT, "docs", "sitemap.xml")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("Sitemap update hua: " + str(len(paths)) + " URLs")

def write_monthly_pages(cities, config, site_name, updated_at, monthly_tpl,
                        english_monthly_tpl=None):
    """Har sheher ka current-month timetable page docs/monthly/<slug>.html
    aur English version docs/english/monthly/<slug>.html.
    Mahina badle baghair dobara generate nahi karta (marker file .month)."""
    now = datetime.now(PKT)
    # Hijri offset badle to monthly pages bhi dobara banein (marker tag me shamil)
    offset_tag = str(config.get("hijri_offset_days", 0)) + str(
        config.get("hijri_offset_from", "")) + str(
        config.get("hijri_offset_until", ""))
    tag = f"{now.year}-{now.month:02d}-" + hashlib.md5(
        (monthly_tpl + offset_tag).encode("utf-8")).hexdigest()[:8]
    mdir = os.path.join(ROOT, "docs", "monthly")
    os.makedirs(mdir, exist_ok=True)
    marker = os.path.join(mdir, ".month")
    ur_stale = True
    if os.path.exists(marker):
        with open(marker, encoding="utf-8") as f:
            if f.read().strip() == tag:
                ur_stale = False
    en_tag = en_marker = None
    en_stale = False
    edir = os.path.join(ROOT, "docs", "english", "monthly")
    if english_monthly_tpl:
        en_tag = f"{now.year}-{now.month:02d}-" + hashlib.md5(
            (english_monthly_tpl + offset_tag).encode("utf-8")).hexdigest()[:8]
        os.makedirs(edir, exist_ok=True)
        en_marker = os.path.join(edir, ".month")
        en_stale = True
        if os.path.exists(en_marker):
            with open(en_marker, encoding="utf-8") as f:
                if f.read().strip() == en_tag:
                    en_stale = False
    if not ur_stale and not en_stale:
        print("Monthly pages pehle se current hain (" + tag + ") — skip.")
        return
    method = config.get("method", 1)
    school = config.get("school_hanafi", 1)
    country = config.get("country", "Pakistan")
    month_name = UR_MONTHS[now.month - 1]
    ok = 0
    ok_en = 0
    for city in cities:
        try:
            payload = fetch_json(city_calendar_url(city, country, now.year,
                                                   now.month, method, school))
            rows = []
            rows_en = []
            for idx_day, day in enumerate(payload["data"]):
                g, h = day["date"]["gregorian"], day["date"]["hijri"]
                # Pakistan ki confirmed date API se peeche ho (offset -1)
                # to is din ki Hijri date pichle din wali hai.
                try:
                    g_date = datetime.strptime(
                        g["date"], "%d-%m-%Y").date()
                except (KeyError, ValueError):
                    g_date = None
                if g_date is not None and hijri_offset_for(
                        config, g_date) == -1:
                    if idx_day > 0:
                        h = payload["data"][idx_day - 1]["date"]["hijri"]
                    elif int(h["day"]) > 1:
                        h = dict(h, day=str(int(h["day"]) - 1))
                tt = clean_timings(day["timings"])
                cells = ("<td>" + tt["Fajr"] + "</td><td>" + tt["Sunrise"] + "</td><td>"
                         + tt["Dhuhr"] + "</td><td>" + tt["Asr"] + "</td><td>"
                         + tt["Maghrib"] + "</td><td>" + tt["Isha"] + "</td></tr>")
                rows.append(
                    "<tr><td>" + str(g["day"]) + " " + UR_MONTHS[int(g["month"]["number"]) - 1]
                    + " (" + UR_WEEKDAYS.get(g["weekday"]["en"], "") + ")</td><td>"
                    + str(h["day"]) + " " + str(h["month"].get("ar", h["month"]["en"])) + "</td>"
                    + cells)
                rows_en.append(
                    "<tr><td>" + str(int(g["day"])) + " " + EN_MONTHS[int(g["month"]["number"]) - 1]
                    + " (" + g["weekday"]["en"] + ")</td><td>"
                    + str(h["day"]) + " " + str(h["month"]["en"]) + " " + str(h["year"]) + "</td>"
                    + cells)
            if ur_stale:
                page = render(monthly_tpl, {
                    "SITE_NAME": site_name, "CITY_UR": city.get("name_ur", city["name"]),
                    "CITY_EN": city["name"],
                    "CITY_SLUG": city["slug"], "MONTH_NAME": month_name,
                    "MONTH_EN": now.strftime("%B"),
                    "YEAR": str(now.year), "MONTH_ROWS": "\n".join(rows),
                    "UPDATED_AT": updated_at})
                with open(os.path.join(mdir, city["slug"] + ".html"), "w",
                          encoding="utf-8") as f:
                    f.write(page)
                ok += 1
            if en_stale:
                page_en = render(english_monthly_tpl, {
                    "SITE_NAME": site_name,
                    "CITY_EN": city["name"],
                    "CITY_SLUG": city["slug"],
                    "MONTH_EN": now.strftime("%B"),
                    "YEAR": str(now.year), "MONTH_ROWS": "\n".join(rows_en),
                    "UPDATED_AT": updated_at})
                with open(os.path.join(edir, city["slug"] + ".html"), "w",
                          encoding="utf-8") as f:
                    f.write(page_en)
                ok_en += 1
        except Exception as e:
            print("Monthly skip:", city["name"], "-", e)
        time.sleep(0.35)
    print("Monthly pages tayyar: UR " + str(ok) + ", EN " + str(ok_en)
          + "/" + str(len(cities)))
    if ur_stale and ok >= len(cities) * 0.9:
        with open(marker, "w", encoding="utf-8") as f:
            f.write(tag)
    if en_stale and ok_en >= len(cities) * 0.9:
        with open(en_marker, "w", encoding="utf-8") as f:
            f.write(en_tag)


def main():
    config = load_json(os.path.join(ROOT, "config.json"))
    cities = load_json(os.path.join(ROOT, "cities.json"))
    with open(os.path.join(ROOT, "templates", "index.html"), encoding="utf-8") as f:
        index_tpl = f.read()
    with open(os.path.join(ROOT, "templates", "city.html"), encoding="utf-8") as f:
        city_tpl = f.read()
    with open(os.path.join(ROOT, "templates", "monthly.html"), encoding="utf-8") as f:
        monthly_tpl = f.read()
    with open(os.path.join(ROOT, "templates", "english_index.html"), encoding="utf-8") as f:
        en_index_tpl = f.read()
    with open(os.path.join(ROOT, "templates", "english_city.html"), encoding="utf-8") as f:
        en_city_tpl = f.read()
    with open(os.path.join(ROOT, "templates", "english_monthly.html"), encoding="utf-8") as f:
        en_monthly_tpl = f.read()
    en_dir = os.path.join(ROOT, "docs", "english")
    os.makedirs(en_dir, exist_ok=True)

    now_pkt = datetime.now(PKT)
    tomorrow_pkt = now_pkt + timedelta(days=1)
    tomorrow_str = tomorrow_pkt.strftime("%d-%m-%Y")
    updated_at = now_pkt.strftime("%d %B %Y, %I:%M %p")
    month_name = UR_MONTHS[now_pkt.month - 1]
    site_name = config.get("site_name", "Pakistan Islam Portal")
    country = config.get("country", "Pakistan")
    hijri_override = config.get("hijri_date_override", "").strip()
    # Ruet-e-Hilal offset: API ki Hijri date Pakistan se aage/peeche ho to
    # shifted Gregorian date ki Hijri date aik dafa fetch kar ke sab pages
    # par wohi dikhayein (timings aaj ki hi rehti hain). Misal: 1 Rajab
    # 1448 Pakistan me 11 Dec 2026 confirm hua, API 10 Dec deta tha,
    # is liye 11 Dec 2026–8 Jan 2027 offset -1 hai.
    offset_today = hijri_offset_for(config, now_pkt)
    offset_tomorrow = hijri_offset_for(config, tomorrow_pkt)
    shifted_hijri = None        # (en, ur) aaj ke liye
    shifted_hijri_after = None  # (en, ur) Maghrib ke baad ke liye
    if offset_today or offset_tomorrow:
        try:
            for target, base in (("today", now_pkt),
                                 ("after", tomorrow_pkt)):
                off = offset_today if target == "today" else offset_tomorrow
                shifted_day = base + timedelta(days=off)
                payload = None
                for _attempt in range(3):
                    try:
                        payload = fetch_json(city_url(
                            "Lahore", country, config.get("method", 1),
                            config.get("school", 1),
                            date=shifted_day.strftime("%d-%m-%Y")))
                        break
                    except Exception:
                        if _attempt == 2:
                            raise
                pair = hijri_strings(payload["data"]["date"]["hijri"])
                if target == "today":
                    shifted_hijri = pair
                else:
                    shifted_hijri_after = pair
            print("Hijri offset active: today " + str(offset_today)
                  + " -> " + str(shifted_hijri)
                  + ", after Maghrib " + str(offset_tomorrow)
                  + " -> " + str(shifted_hijri_after))
        except Exception as e:
            print("WARNING: Hijri offset fetch fail, API date chalegi: "
                  + str(e), file=sys.stderr)
            shifted_hijri = shifted_hijri_after = None

    data_dir = os.path.join(ROOT, "docs", "data")
    os.makedirs(data_dir, exist_ok=True)

    rows = []
    en_rows = []
    home_gregorian_en = ""
    home_hijri_en = ""
    home_hijri_en_after = ""
    home_gregorian = ""
    home_hijri = ""
    home_hijri_after = ""
    home_maghrib = ""
    home_hijri_ur = ""
    home_hijri_after_ur = ""
    ok = 0
    done_slugs = []
    for idx, city in enumerate(cities):
        slug = city["slug"]
        name = city["name"]
        neighbours = cities[max(0, idx - 3):idx] + cities[idx + 1:idx + 4]
        nearby_links = "".join(
            '<a href="' + c["slug"] + '.html">' + c["name"] + "</a>"
            for c in neighbours)
        nearby_links_ur = "".join(
            '<a href="' + c["slug"] + '.html">' + c.get("name_ur", c["name"]) + "</a>"
            for c in neighbours)
        nearby_links_en = "".join(
            '<a href="/english/' + c["slug"] + '.html">' + c["name"] + "</a>"
            for c in neighbours)
        record = None
        try:
            payload = fetch_json(city_url(name, country, config.get("method", 1),
                                          config.get("school", 1)))
            d = payload["data"]
            hij = d["date"]["hijri"]
            record = {
                "city": name,
                "gregorian_date": d["date"]["gregorian"]["date"],
                "hijri_date": hij["day"] + " " + hij["month"]["en"] + " " + hij["year"],
                "hijri_date_ur": hij["day"] + " " + hij["month"].get("ar", hij["month"]["en"]) + " " + hij["year"] + "ھ",
                "timings": clean_timings(d["timings"]),
                "fetched_at": updated_at,
            }
            # Jafria timings (best-effort: fail ho to khaali rehne den)
            try:
                j_payload = fetch_json(city_url(name, country, 0))
                record["jafria"] = clean_timings(j_payload["data"]["timings"])
            except Exception as e:
                print("WARNING: " + name + " Jafria fail: " + str(e), file=sys.stderr)
                record["jafria"] = {}
            # Kal ki Hijri date (Maghrib rule ke liye, best-effort)
            try:
                t_payload = fetch_json(city_url(name, country, config.get("method", 1),
                                                config.get("school", 1),
                                                date=tomorrow_str))
                t_hij = t_payload["data"]["date"]["hijri"]
                record["hijri_date_after_maghrib"] = (
                    t_hij["day"] + " " + t_hij["month"]["en"] + " " + t_hij["year"])
                record["hijri_date_after_maghrib_ur"] = (
                    t_hij["day"] + " " + t_hij["month"].get("ar", t_hij["month"]["en"])
                    + " " + t_hij["year"] + "ھ")
            except Exception as e:
                print("WARNING: " + name + " kal ki date fail: " + str(e),
                      file=sys.stderr)
                record["hijri_date_after_maghrib"] = ""
            with open(os.path.join(data_dir, slug + ".json"), "w", encoding="utf-8") as f:
                json.dump(record, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print("WARNING: " + name + " fail ho gaya: " + str(e), file=sys.stderr)
            old = os.path.join(data_dir, slug + ".json")
            if not os.path.exists(old):
                continue
            record = load_json(old)
            record.setdefault("jafria", {})
            record.setdefault("hijri_date_after_maghrib", "")
            record.setdefault("hijri_date_ur", record["hijri_date"])
            record.setdefault("hijri_date_after_maghrib_ur", "")

        t = record["timings"]
        j = record.get("jafria", {})
        hijri_show = hijri_override if hijri_override else record["hijri_date"]
        hijri_after_show = hijri_override if hijri_override else record.get(
            "hijri_date_after_maghrib", "")
        hijri_ur_show = hijri_override if hijri_override else record.get(
            "hijri_date_ur", hijri_show)
        hijri_after_ur_show = hijri_override if hijri_override else record.get(
            "hijri_date_after_maghrib_ur", "")
        if not hijri_override and shifted_hijri:
            hijri_show, hijri_ur_show = shifted_hijri
        elif not hijri_override and offset_today:
            # Shifted fetch fail ho jaye to API date as-is dikhana ghalat
            # hai (28 Dec 2026 ko 19 Rajab live ho gaya tha jabke
            # Pakistan 18 Rajab tha) — din ka number offset se badal
            # dein; mahina badalne wali surat mein purani date rehti hai.
            hijri_show = shift_hijri_day(hijri_show, offset_today)
            hijri_ur_show = shift_hijri_day(hijri_ur_show, offset_today)
        if not hijri_override and shifted_hijri_after:
            hijri_after_show, hijri_after_ur_show = shifted_hijri_after
        elif not hijri_override and offset_tomorrow:
            hijri_after_show = shift_hijri_day(hijri_after_show,
                                               offset_tomorrow)
            hijri_after_ur_show = shift_hijri_day(hijri_after_ur_show,
                                                  offset_tomorrow)
        page = render(city_tpl, {
            "SITE_NAME": site_name,
            "CITY_UR": city.get("name_ur", name),
            "CITY_EN": name,
            "CITY_SLUG": slug,
            "GREGORIAN_DATE": nice_date(record["gregorian_date"]),
            "HIJRI_EN": hijri_show,
            "HIJRI_DATE": hijri_ur_show,
            "HIJRI_DATE_AFTER_MAGHRIB": hijri_after_ur_show,
            "MAGHRIB_TIME": t.get("Maghrib", ""),
            "FAJR": t.get("Fajr", ""),
            "SUNRISE": t.get("Sunrise", ""),
            "DHUHR": t.get("Dhuhr", ""),
            "ASR": t.get("Asr", ""),
            "MAGHRIB": t.get("Maghrib", ""),
            "ISHA": t.get("Isha", ""),
            "JAFRIA_FAJR": j.get("Fajr", "—"),
            "JAFRIA_MAGHRIB": j.get("Maghrib", "—"),
            "JAFRIA_ISHA": j.get("Isha", "—"),
            "ISHRAQ": add_minutes(t.get("Sunrise", ""), 20),
            "MONTH_NAME": month_name,
            "NEARBY_LINKS_UR": nearby_links_ur,
            "UPDATED_AT": updated_at,
        })
        with open(os.path.join(ROOT, "docs", slug + ".html"), "w", encoding="utf-8") as f:
            f.write(page)
        # English city page (docs/english/<slug>.html)
        page_en = render(en_city_tpl, {
            "SITE_NAME": site_name,
            "CITY_EN": name,
            "CITY_UR": city.get("name_ur", name),
            "CITY_SLUG": slug,
            "GREGORIAN_DATE_EN": gregorian_en(record["gregorian_date"]),
            "HIJRI_EN": hijri_show,
            "HIJRI_EN_AFTER": hijri_after_show,
            "MAGHRIB_TIME": t.get("Maghrib", ""),
            "FAJR": t.get("Fajr", ""),
            "SUNRISE": t.get("Sunrise", ""),
            "DHUHR": t.get("Dhuhr", ""),
            "ASR": t.get("Asr", ""),
            "MAGHRIB": t.get("Maghrib", ""),
            "ISHA": t.get("Isha", ""),
            "JAFRIA_FAJR": j.get("Fajr", "—"),
            "JAFRIA_MAGHRIB": j.get("Maghrib", "—"),
            "JAFRIA_ISHA": j.get("Isha", "—"),
            "ISHRAQ": add_minutes(t.get("Sunrise", ""), 20),
            "NEARBY_LINKS_EN": nearby_links_en,
            "UPDATED_AT": updated_at,
        })
        with open(os.path.join(en_dir, slug + ".html"), "w", encoding="utf-8") as f:
            f.write(page_en)
        done_slugs.append(slug)

        rows.append('<tr' + ('' if slug in FAMOUS_CITIES else ' class="more"') + ' data-city="' + city.get("name_ur", name) + " " + name.lower()
                    + '"><td>' + city.get("name_ur", name) + "</td><td>"
                    + t.get("Fajr", "") + "</td><td>" + t.get("Maghrib", "")
                    + "</td><td>" + j.get("Maghrib", "—") + '</td><td><a href="'
                    + slug + '.html">ٹائمنگ دیکھیں</a></td></tr>')
        en_rows.append('<tr' + ('' if slug in FAMOUS_CITIES else ' class="more"')
                       + ' data-city="' + name.lower() + " " + city.get("name_ur", name)
                       + '"><td>' + name + "</td><td>"
                       + t.get("Fajr", "") + "</td><td>" + t.get("Maghrib", "")
                       + "</td><td>" + j.get("Maghrib", "—") + '</td><td><a href="'
                       + slug + '.html">View timings</a></td></tr>')
        if not home_gregorian:
            home_gregorian = nice_date(record["gregorian_date"])
            home_hijri = hijri_show
            home_hijri_after = hijri_after_show
            home_hijri_ur = hijri_ur_show
            home_hijri_after_ur = hijri_after_ur_show
            home_maghrib = t.get("Maghrib", "")
            home_gregorian_en = gregorian_en(record["gregorian_date"])
            home_hijri_en = hijri_show
            home_hijri_en_after = hijri_after_show
        ok += 1

    if ok == 0:
        print("ERROR: kisi sheher ka data nahi mila, homepage update nahi hui.",
              file=sys.stderr)
        return 1

    index = render(index_tpl, {
        "SITE_NAME": site_name,
        "GREGORIAN_DATE": home_gregorian,
        "HIJRI_DATE": home_hijri_ur if home_hijri_ur else home_hijri,
        "HIJRI_DATE_AFTER_MAGHRIB": home_hijri_after_ur,
        "MAGHRIB_TIME": home_maghrib,
        "CITY_TABLE_ROWS": "\n".join(rows),
        "UPDATED_AT": updated_at,
    })
    with open(os.path.join(ROOT, "docs", "index.html"), "w", encoding="utf-8") as f:
        f.write(index)

    index_en = render(en_index_tpl, {
        "SITE_NAME": site_name,
        "GREGORIAN_DATE_EN": home_gregorian_en,
        "HIJRI_EN": home_hijri_en,
        "HIJRI_EN_AFTER": home_hijri_en_after,
        "MAGHRIB_TIME": home_maghrib,
        "CITY_TABLE_ROWS_EN": "\n".join(en_rows),
        "UPDATED_AT": updated_at,
    })
    with open(os.path.join(en_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(index_en)

    write_monthly_pages(cities, config, site_name, updated_at, monthly_tpl,
                        en_monthly_tpl)
    write_sitemap(done_slugs)

    print("Done: " + str(ok) + "/" + str(len(cities)) + " shehron ki update hui.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
