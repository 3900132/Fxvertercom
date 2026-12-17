#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate per-language static pages (<code>/index.html) from index.html.

The root index.html is the canonical English entry; it auto-redirects
visitors by browser language (http/https only). Each generated page bakes
the translated UI strings into the static HTML so search engines and AI
crawlers see the target language without executing JavaScript.

Run from the repo root:  python build-lang-pages.py
Root edits (UI, FAQ, styles) should be made in index.html, then re-run.
"""
import os, re, json, datetime, sys, time, html as html_lib

from page_content import CONTENT
from content.ui_strings import UI, SUPPORT_LABEL
from content.content_ui import CONTENT_UI
from content.supporters import SUPPORTERS
from content.currencies import CURRENCY_INFO
from content.currency_names import CURRENCY_NAME_L10N, REGION_NAME_L10N, COUNTRY_OVERRIDES
from content.currency_sources import CENTRAL_BANKS, SOURCES_L10N
from content.currency_articles import CURRENCY_ARTICLES
from content.currency_articles_l10n import ARTICLES_L10N
from content.pair_pages import PAIRS, PAIR_UI, PAIR_CONTENT
from content.guide_articles_l10n import GUIDE_L10N
from content.guide_articles_de import GUIDE_L10N as GUIDE_DE
from content.guide_articles_fr import GUIDE_L10N as GUIDE_FR
from content.guide_articles_es import GUIDE_L10N as GUIDE_ES
from content.guide_articles_pt import GUIDE_L10N as GUIDE_PT
from content.guide_articles_ja import GUIDE_L10N as GUIDE_JA

for _guide_lang, _guide_data in (("de", GUIDE_DE), ("fr", GUIDE_FR), ("es", GUIDE_ES), ("pt", GUIDE_PT), ("ja", GUIDE_JA)):
    GUIDE_L10N[_guide_lang] = _guide_data
from content.about_l10n import ABOUT_L10N
from content.sub_l10n import SUB_L10N
from content.page_meta import PAGE_META
from content.site_config import INDEXED_LANGS, INDEXED_CURRENCIES, ECB_SET, TRUST_PAGES
from content.trust_l10n import TRUST, TRUST_LABELS, TRUST_OVERRIDES

# These localized trust pages remain available to visitors, but are not indexed
# until a qualified language review confirms the legal and privacy wording.
TRUST_REVIEW_PENDING_LANGS = {"bn", "fa", "lo", "th", "tl"}
TRUST_INDEXED_LANGS = [lang for lang in INDEXED_LANGS if lang not in TRUST_REVIEW_PENDING_LANGS]

# per-language trust/guide extensions (22 additional languages beyond the
# seven fully-translated ones); a missing module keeps that language on its
# previous fallback
for _trust_lang in ("tr", "ru", "ko", "ar", "hi", "id", "ms", "tl", "it",
                    "nl", "pl", "uk", "sv", "th", "lo", "vi", "el", "bn",
                    "fa", "cs", "ro", "da"):
    try:
        _tm = __import__("content.trust_l10n_" + _trust_lang, fromlist=["TRUST_LANG", "LABELS"])
        TRUST[_trust_lang] = _tm.TRUST_LANG
        # some modules ship only the four nav chips; the feedback chip label
        # falls back to the UI string (TRUST_PAGES includes "feedback")
        _labels = dict(_tm.LABELS)
        _labels.setdefault("feedback", UI.get(_trust_lang, UI["en"])["feedback"])
        TRUST_LABELS[_trust_lang] = _labels
    except ImportError:
        pass
for _guide_lang in ("tr", "ru", "ko", "ar", "hi", "id", "ms", "tl", "it",
                    "nl", "pl", "uk", "sv", "th", "lo", "vi", "el", "bn",
                    "fa", "cs", "ro", "da"):
    try:
        _gm = __import__("content.guide_articles_" + _guide_lang, fromlist=["GUIDE_L10N"])
        GUIDE_L10N[_guide_lang] = _gm.GUIDE_L10N
    except ImportError:
        pass

# second content batch: 15 additional currencies (articles + translations),
# their pair-page copy and the new guides — every module is optional so the
# build works before a language's translations land
try:
    from content.currency_articles_b2_en import ARTICLES_B2 as _ART_B2_EN
    CURRENCY_ARTICLES.update(_ART_B2_EN)
except ImportError:
    pass
# article translations for promoted languages: batch-1 (41 flagship
# currencies, split over two files per language), batch-2 (15 additional
# currencies) — every module is optional so the build works while a
# language's translations are still being written
_L10N_ART_LANGS = ("zh", "de", "fr", "es", "pt", "ja", "ko", "ru", "hi", "ar", "it", "th", "tr", "id", "ms", "tl", "nl", "pl", "uk", "sv", "lo", "vi", "el", "bn", "fa", "cs", "ro", "da")
# auto-discover article translation batches: any content/currency_articles_*_<lang>.py
# file contributes ARTICLES_B1 (b1* batches) or ARTICLES_B2 to that language;
# drop in new batch files (b1c, b1d, ...) without touching this script
import glob as _glob
for _art_path in sorted(_glob.glob(os.path.join(os.path.dirname(__file__), "content", "currency_articles_*.py"))):
    _art_name = os.path.basename(_art_path)[:-3]
    if _art_name in ("currency_articles", "currency_articles_l10n"):
        continue
    _art_lang = _art_name.rsplit("_", 1)[-1]
    if _art_lang not in _L10N_ART_LANGS:
        continue
    if _art_name.startswith("currency_articles_b2_"):
        _art_vars = ("ARTICLES_B2",)
    elif _art_name.count("_") == 2:  # currency_articles_<lang>: the oldest files
        _art_vars = ("ARTICLES_L10N",)
    else:
        _art_vars = ("ARTICLES_B1",)
    try:
        _m2 = __import__("content." + _art_name, fromlist=_art_vars)
        for _art_var in _art_vars:
            _data = getattr(_m2, _art_var, None)
            if _data:
                ARTICLES_L10N.setdefault(_art_lang, {}).update(_data)
    except ImportError:
        pass
_L10N_LANGS = ("zh", "de", "fr", "es", "pt", "ja", "ko", "ru", "hi", "ar", "it", "th", "tr", "id", "ms", "tl", "nl", "pl", "uk", "sv", "lo", "vi", "el", "bn", "fa", "cs", "ro", "da")
for _b2_lang in _L10N_LANGS:
    try:
        _gm2 = __import__("content.guide_articles_b2_" + _b2_lang, fromlist=["GUIDE_L10N_B2"])
        GUIDE_L10N.setdefault(_b2_lang, {}).update(_gm2.GUIDE_L10N_B2)
    except ImportError:
        pass
for _pp_lang in _L10N_LANGS:
    try:
        _pm = __import__("content.pair_pages_l10n_" + _pp_lang, fromlist=["PAIR_CONTENT_L10N", "PAIR_UI_L10N"])
        PAIR_CONTENT.setdefault(_pp_lang, {}).update(_pm.PAIR_CONTENT_L10N)
        PAIR_UI.setdefault(_pp_lang, {}).update(_pm.PAIR_UI_L10N)
    except ImportError:
        pass

# per-language <title>/<meta description> templates for secondary pages
for _l, _m in PAGE_META.items():
    CONTENT_UI.setdefault(_l, {}).update(_m)

BASE = "https://fxverter.com/"

BUILD_DATE = datetime.date.today().isoformat()


def _has_text(value):
    return isinstance(value, str) and bool(value.strip())


def currency_article_for(lang, code):
    if lang == "en":
        return CURRENCY_ARTICLES.get(code)
    return ARTICLES_L10N.get(lang, {}).get(code)


def currency_article_is_complete(article):
    """Require a real article structure before promoting a currency page."""
    if not isinstance(article, dict):
        return False
    sections = article.get("sections")
    faqs = article.get("faq")
    if not isinstance(sections, list) or not isinstance(faqs, list):
        return False
    headings = sum(1 for item in sections if isinstance(item, (tuple, list)) and len(item) == 2 and item[0] == "h" and _has_text(item[1]))
    paragraphs = sum(1 for item in sections if isinstance(item, (tuple, list)) and len(item) == 2 and item[0] == "p" and _has_text(item[1]))
    complete_faqs = sum(1 for item in faqs if isinstance(item, (tuple, list)) and len(item) == 2 and _has_text(item[0]) and _has_text(item[1]))
    return headings >= 3 and paragraphs >= 5 and complete_faqs >= 2


def currency_profile_is_complete(lang, code):
    if lang == "en":
        return _has_text(CURRENCY_INFO.get(code, {}).get("about"))
    return _has_text(ABOUT_L10N.get(lang, {}).get(code))


def currency_page_is_indexable(lang, code):
    # Bulgarian Lev translations still contain pre-adoption market guidance in
    # some locales. Keep those pages available, but do not index them until
    # every localized article has been reviewed for the 2026 euro transition.
    if code == "BGN" and lang != "en":
        return False
    return (lang in INDEXED_LANGS and code in INDEXED_CURRENCIES
            and currency_profile_is_complete(lang, code)
            and currency_article_is_complete(currency_article_for(lang, code)))


def indexed_currency_codes(lang):
    """Return configured currencies with a specific profile and complete article."""
    return [code for code in INDEXED_CURRENCIES if currency_page_is_indexable(lang, code)]


def currency_index_is_complete(lang):
    return lang in INDEXED_LANGS and len(indexed_currency_codes(lang)) == len(INDEXED_CURRENCIES)


def pair_content_is_complete(content):
    """Do not index pair pages that have only scaffold or partial copy."""
    if not isinstance(content, dict):
        return False
    intro = content.get("intro")
    faqs = content.get("faq")
    return bool(
        _has_text(content.get("title"))
        and _has_text(content.get("description"))
        and _has_text(content.get("h1"))
        and isinstance(intro, list)
        and sum(1 for paragraph in intro if _has_text(paragraph)) >= 2
        and isinstance(faqs, list)
        and sum(1 for item in faqs if isinstance(item, (tuple, list)) and len(item) == 2
                and _has_text(item[0]) and _has_text(item[1])) >= 2
    )


def pair_page_is_indexable(lang, key):
    return lang in INDEXED_LANGS and pair_content_is_complete(PAIR_CONTENT.get(lang, {}).get(key))


def breadcrumb_schema(items):
    """BreadcrumbList JSON-LD. items: (name, url_or_None) from the root."""
    els = []
    for i, (name, url) in enumerate(items, 1):
        el = {"@type": "ListItem", "position": i, "name": name}
        if url:
            el["item"] = url
        els.append(el)
    return ('<script type="application/ld+json">\n'
            + json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList",
                          "itemListElement": els}, ensure_ascii=False)
            + '\n</script>')

CF_BEACON = ('<script type="module" src="https://static.cloudflareinsights.com/beacon.min.js" '
             "data-cf-beacon='{\"token\": \"c616c0616b1341d6b1e4930665891a63\"}'></script>")

# Support page: create products in your Creem.io dashboard, paste the checkout
# links into content/trust_l10n.py (TRUST_OVERRIDES["support"][lang]["tiers"]),
# and re-run this script. Leave empty to show a "coming soon" note.
SUPPORT_TIERS = [
    # ("Buy me a coffee", "$3", "https://www.creem.io/checkout/your-product-1"),
    # ("Supporter", "$10", "https://www.creem.io/checkout/your-product-2"),
    # ("Hero", "$25", "https://www.creem.io/checkout/your-product-3"),
]

# Optional: public JSON endpoint listing supporters — deploy creem-worker.js
# (repo root) to Cloudflare Workers and put its /supporters URL here. When set,
# the supporters wall renders from this API at runtime (payments show up
# automatically after the buyer claims their listing) and a claim form appears
# on the support page. Leave empty to keep the static wall from supporters.py.
SUPPORTERS_API = ""

# Localized <title> / <meta description> per language.
META = {
 "en": ('Currency Converter – Indicative Reference Rates for 140+ Currencies | Fxverter',
        'Free online currency converter with indicative reference rates published by data providers and updated when they publish new rates. No API key, no sign-up. 29 languages, mobile-friendly.'),
 "tr": ('Döviz Çevirici – Gösterge Niteliğinde Referans Kurlar | Fxverter',
        'Veri sağlayıcıların yayımladığı ve yeni kur yayımladıklarında güncellenen gösterge niteliğindeki referans kurlarıyla ücretsiz çevrimiçi döviz çevirici. API anahtarı ve kayıt gerekmez. 29 dil, mobil uyumlu.'),
 "de": ('Währungsrechner – Indikative Referenzkurse | Fxverter',
        'Kostenloser Online-Währungsrechner mit indikativen Referenzkursen, die von Datenanbietern veröffentlicht und bei neuen Veröffentlichungen aktualisiert werden. Kein API-Schlüssel und keine Anmeldung erforderlich. 29 Sprachen, mobilfreundlich.'),
 "fr": ('Convertisseur de devises – Taux indicatifs de référence | Fxverter',
        'Convertisseur de devises gratuit avec des taux indicatifs de référence publiés par les fournisseurs de données et actualisés lors de leurs nouvelles publications. Sans clé API ni inscription. 29 langues, adapté aux mobiles.'),
 "es": ('Conversor de divisas – Tipos de referencia indicativos | Fxverter',
        'Conversor de divisas gratuito con tipos de referencia indicativos publicados por proveedores de datos y actualizados cuando publican nuevos tipos. Sin clave API ni registro. 29 idiomas, compatible con móviles.'),
 "pt": ('Conversor de moedas – Taxas de referência indicativas | Fxverter',
        'Conversor de moedas gratuito com taxas de referência indicativas publicadas por provedores de dados e atualizadas quando eles publicam novas taxas. Sem chave API nem cadastro. 29 idiomas, compatível com dispositivos móveis.'),
 "ru": ('Конвертер валют – Ориентировочные справочные курсы | Fxverter',
        'Бесплатный онлайн-конвертер валют с ориентировочными справочными курсами, публикуемыми поставщиками данных и обновляемыми по мере выхода новых данных. Без API-ключа и регистрации. 29 языков, адаптация для мобильных устройств.'),
 "zh": ('货币换算器 – 指示性参考汇率 | Fxverter',
        '免费在线货币换算器，提供数据源发布的指示性参考汇率，并在数据源发布新汇率时更新。无需 API 密钥或注册。支持 29 种语言，适配移动设备。'),
 "ja": ('通貨コンバーター – 参考為替レート | Fxverter',
        'データ提供元が公表する参考レートを使った無料オンライン通貨コンバーター。新しいレートの公表に合わせて更新されます。APIキー・登録不要。29言語対応、モバイルでも使えます。'),
 "ko": ('환율 계산기 – 참고용 환율 | Fxverter',
        '데이터 제공업체가 발표하고 새 데이터가 게시될 때 갱신되는 참고용 환율을 제공하는 무료 온라인 환율 계산기입니다. API 키와 가입이 필요 없습니다. 29개 언어, 모바일 지원.'),
 "ar": ('محول العملات – أسعار صرف مرجعية إرشادية | Fxverter',
        'محول عملات مجاني عبر الإنترنت يعرض أسعارًا مرجعية إرشادية تنشرها مزودات البيانات وتُحدَّث عند نشر أسعار جديدة. لا يلزم مفتاح API أو تسجيل. 29 لغة، ملائم للهواتف المحمولة.'),
 "hi": ('मुद्रा परिवर्तक – संकेतात्मक संदर्भ दरें | Fxverter',
        'डेटा प्रदाताओं द्वारा प्रकाशित संकेतात्मक संदर्भ दरों वाला मुफ़्त ऑनलाइन मुद्रा परिवर्तक; नई दरें प्रकाशित होने पर अपडेट होता है। API कुंजी और साइन-अप की आवश्यकता नहीं। 29 भाषाएँ, मोबाइल के अनुकूल।'),
 "id": ('Konverter Mata Uang – Kurs Referensi Indikatif | Fxverter',
        'Konverter mata uang online gratis dengan kurs referensi indikatif yang diterbitkan penyedia data dan diperbarui saat mereka menerbitkan kurs baru. Tanpa kunci API atau pendaftaran. 29 bahasa, ramah seluler.'),
 "ms": ('Penukar Mata Wang – Kadar Rujukan Indikatif | Fxverter',
        'Penukar mata wang dalam talian percuma dengan kadar rujukan indikatif yang diterbitkan oleh penyedia data dan dikemas kini apabila kadar baharu diterbitkan. Tanpa kunci API atau pendaftaran. 29 bahasa, mesra mudah alih.'),
 "tl": ('Tagapagpalit ng Pera – Mga Indikatibong Reference Rate | Fxverter',
        'Libreng online na currency converter na may mga indikatibong reference rate na inilalathala ng mga data provider at ina-update kapag may bagong inilathalang rate. Walang API key o sign-up. 29 na wika, para sa mobile.'),
 "it": ('Convertitore di valute – Tassi di riferimento indicativi | Fxverter',
        'Convertitore di valute online gratuito con tassi di riferimento indicativi pubblicati dai fornitori di dati e aggiornati quando vengono pubblicati nuovi valori. Senza chiave API né registrazione. 29 lingue, ottimizzato per dispositivi mobili.'),
 "nl": ('Valutaomrekenaar – Indicatieve referentiekoersen | Fxverter',
        'Gratis online valutaomrekenaar met indicatieve referentiekoersen die door gegevensproviders worden gepubliceerd en bij nieuwe publicaties worden bijgewerkt. Geen API-sleutel of registratie nodig. 29 talen, mobielvriendelijk.'),
 "pl": ('Przelicznik walut – Orientacyjne kursy referencyjne | Fxverter',
        'Darmowy przelicznik walut online z orientacyjnymi kursami referencyjnymi publikowanymi przez dostawców danych i aktualizowanymi po opublikowaniu nowych wartości. Bez klucza API i rejestracji. 29 języków, wersja mobilna.'),
 "uk": ('Конвертер валют – Орієнтовні довідкові курси | Fxverter',
        'Безкоштовний онлайн-конвертер валют з орієнтовними довідковими курсами, які публікують постачальники даних і оновлюють після появи нових значень. Без API-ключа та реєстрації. 29 мов, підтримка мобільних пристроїв.'),
 "sv": ('Valutaomvandlare – Vägledande referenskurser | Fxverter',
        'Gratis valutaomvandlare online med vägledande referenskurser som publiceras av dataleverantörer och uppdateras när nya kurser publiceras. Ingen API-nyckel eller registrering krävs. 29 språk, mobilanpassad.'),
 "th": ('แปลงสกุลเงิน – อัตราอ้างอิงโดยประมาณ | Fxverter',
        'เครื่องแปลงสกุลเงินออนไลน์ฟรี พร้อมอัตราอ้างอิงโดยประมาณที่ผู้ให้บริการข้อมูลเผยแพร่และอัปเดตเมื่อมีการเผยแพร่อัตราใหม่ ไม่ต้องใช้ API Key หรือสมัครสมาชิก รองรับ 29 ภาษาและมือถือ'),
 "lo": ('ເຄື່ອງແປງສະກຸນເງິນ – ອັດຕາອ້າງອີງໂດຍປະມານ | Fxverter',
        'ເຄື່ອງແປງສະກຸນເງິນອອນລາຍຟຣີ ພ້ອມອັດຕາອ້າງອີງໂດຍປະມານທີ່ຜູ້ໃຫ້ຂໍ້ມູນເຜີຍແຜ່ ແລະອັບເດດເມື່ອມີການເຜີຍແຜ່ອັດຕາໃໝ່. ບໍ່ຕ້ອງໃຊ້ API key ຫຼືລົງທະບຽນ. ຮອງຮັບ 29 ພາສາ ແລະມືຖື.'),
 "vi": ('Chuyển đổi tiền tệ – Tỷ giá tham khảo mang tính chỉ dẫn | Fxverter',
        'Công cụ chuyển đổi tiền tệ trực tuyến miễn phí với tỷ giá tham khảo mang tính chỉ dẫn do nhà cung cấp dữ liệu công bố và cập nhật khi có tỷ giá mới. Không cần API key hay đăng ký. 29 ngôn ngữ, thân thiện với thiết bị di động.'),
 "el": ('Μετατροπέας νομισμάτων – Ενδεικτικές ισοτιμίες αναφοράς | Fxverter',
        'Δωρεάν online μετατροπέας νομισμάτων με ενδεικτικές ισοτιμίες αναφοράς που δημοσιεύονται από παρόχους δεδομένων και ενημερώνονται όταν δημοσιεύονται νέες τιμές. Χωρίς κλειδί API ή εγγραφή. 29 γλώσσες, φιλικό για κινητά.'),
 "bn": ('মুদ্রা রূপান্তরকারী – নির্দেশক রেফারেন্স হার | Fxverter',
        'ডেটা প্রদানকারীদের প্রকাশিত নির্দেশক রেফারেন্স হারসহ ফ্রি অনলাইন মুদ্রা রূপান্তরকারী; নতুন হার প্রকাশিত হলে আপডেট হয়। API কী বা সাইন-আপ লাগে না। ২৯টি ভাষা, মোবাইল-উপযোগী।'),
 "fa": ('تبدیل ارز – نرخ\u200cهای مرجع راهنما | Fxverter',
        'مبدل ارز آنلاین رایگان با نرخ\u200cهای مرجعِ راهنمایی که ارائه\u200cدهندگان داده منتشر می\u200cکنند و با انتشار نرخ\u200cهای جدید به\u200cروزرسانی می\u200cشوند. بدون کلید API یا ثبت\u200cنام. ۲۹ زبان، سازگار با موبایل.'),
 "cs": ('Převodník měn – Orientační referenční kurzy | Fxverter',
        'Bezplatný online převodník měn s orientačními referenčními kurzy zveřejňovanými poskytovateli dat a aktualizovanými při zveřejnění nových hodnot. Bez klíče API a registrace. 29 jazyků, vhodný pro mobily.'),
 "ro": ('Convertor valutar – Cursuri de referință orientative | Fxverter',
        'Convertor valutar online gratuit cu cursuri de referință orientative publicate de furnizorii de date și actualizate când apar valori noi. Fără cheie API sau înregistrare. 29 de limbi, adaptat pentru mobil.'),
 "da": ('Valutaomregner – Vejledende referencekurser | Fxverter',
        'Gratis online valutaomregner med vejledende referencekurser, der offentliggøres af dataleverandører og opdateres, når nye kurser offentliggøres. Ingen API-nøgle eller registrering nødvendig. 29 sprog, mobilvenlig.'),
}

# brand the description of every language entry (meta/og/twitter all read from META)
for _k, _v in META.items():
    if not _v[1].startswith("Fxverter"):
        META[_k] = (_v[0], "Fxverter — " + _v[1])

OG_LOCALE = {"en":"en_US","tr":"tr_TR","de":"de_DE","fr":"fr_FR","es":"es_ES","pt":"pt_BR",
 "ru":"ru_RU","zh":"zh_CN","ja":"ja_JP","ko":"ko_KR","ar":"ar_AR","hi":"hi_IN","id":"id_ID",
 "ms":"ms_MY","tl":"tl_PH","it":"it_IT","nl":"nl_NL","pl":"pl_PL","uk":"uk_UA","sv":"sv_SE",
 "th":"th_TH","lo":"lo_LA","vi":"vi_VN","el":"el_GR","bn":"bn_IN","fa":"fa_IR","cs":"cs_CZ",
 "ro":"ro_RO","da":"da_DK"}

FIELDS = ("name","dir","appTitle","appSub","liveBadge","labelApiSource","labelAmount",
          "labelFrom","labelTo","btnText","resultLabel","footer","fsLabel")

def unesc(s):
    return s.replace("\\'", "'")

def write_text(path, text):
    """Write with retry. Two environment quirks on this machine:
    - truncate-writes (open 'w'/'wb', os.O_TRUNC) are intermittently rejected
      with OSError 22 by a file-system filter, while remove+append always work
      — so the write goes through "remove, then append";
    - freshly written files get briefly locked by AV / Windows Search — hence
      the retry loop."""
    for attempt in range(30):
        try:
            try:
                os.remove(path)
            except FileNotFoundError:
                pass
            with open(path, "a", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
            return
        except OSError:
            if attempt == 29:
                raise
            time.sleep(3)

def sub1(text, pattern, repl):
    if callable(repl):
        return re.sub(pattern, repl, text, count=1)
    return re.sub(pattern, lambda m: repl, text, count=1)

html = open("index.html", encoding="utf-8").read()
block = re.search(r"const LANGS = \{(.*?)\n\};", html, re.S).group(1)

# shared crawlable lists for the per-language sections
nat_block = re.search(r"const NATIVE_NAMES = \{(.*?)\};", html, re.S).group(1)
NATIVE = {k: v.replace("\\'", "'") for k, v in re.findall(r"(\w{2}):'((?:\\.|[^'])*)'", nat_block)}
cur_block = re.search(r"const CURRENCIES=\[(.*?)\n\];", html, re.S).group(1)
CURRENCIES = [(c, n.replace("\\'", "'").replace("&", "&amp;"))
              for c, n in re.findall(r"\{code:'([A-Z]{3})',name:'((?:\\.|[^'])*)'\}", cur_block)]

_groups = {}
for _c, _n in CURRENCIES:
    _groups.setdefault(_c[0], []).append(f"{_c} — {_n}")
CUR_HTML = "".join(f"\n    <p><strong>{L}</strong> — " + " · ".join(items) + "</p>"
                   for L, items in sorted(_groups.items()))


def cur_name(code, lang="en"):
    """Localized display name for a currency code.

    Non-English names come from CLDR (content/currency_names.py), generated
    at build time; English keeps the hand-written names in currencies.py.
    Falls back to the English name if CLDR has no entry for the code.
    """
    if lang != "en":
        name = CURRENCY_NAME_L10N.get(lang, {}).get(code)
        if name:
            return name
    return CURRENCY_INFO.get(code, {}).get("name", code)


def cap_first(text):
    """Uppercase the first letter, leaving leading punctuation/ZWSP intact.

    CLDR lower-cases currency names in several languages (fr, es, it, ru, …).
    That is correct mid-sentence but wrong at the start of a title/H1.
    """
    for i, ch in enumerate(text):
        if ch.isalpha():
            return text[:i] + ch.upper() + text[i + 1:]
    return text


def cur_list_html(lang="en"):
    """Crawlable currency directory for one language page: `CODE — name`."""
    groups = {}
    for c, _n in CURRENCIES:
        groups.setdefault(c[0], []).append(f"{c} — {html_lib.escape(cur_name(c, lang))}")
    return "".join(f"\n    <p><strong>{L}</strong> — " + " · ".join(items) + "</p>"
                   for L, items in sorted(groups.items()))


def flag_region(flag):
    """ISO 3166 alpha-2 region encoded in a flag emoji, or None."""
    offs = [ord(ch) - 0x1F1E6 for ch in flag if 0x1F1E6 <= ord(ch) <= 0x1F1FF]
    if len(offs) != 2 or any(o < 0 or o > 25 for o in offs):
        return None
    return "".join(chr(65 + o) for o in offs)


def cur_country(code, lang="en"):
    """Localized country/region label for the currency facts block."""
    info = CURRENCY_INFO.get(code, {})
    country = info.get("country", "")
    if lang == "en":
        return country
    override = COUNTRY_OVERRIDES.get(code)
    if override and override.get(lang):
        return override[lang]
    region = flag_region(info.get("flag", ""))
    return (REGION_NAME_L10N.get(lang, {}).get(region) if region else None) or country



LINK_F = '<a href="https://frankfurter.dev/" rel="noopener">Frankfurter</a>'
LINK_E = '<a href="https://www.exchangerate-api.com/" rel="noopener">ExchangeRate-API</a>'
LINK_W = '<a href="https://github.com/fawazahmed0/exchange-api" rel="noopener">Fawaz Currency API</a>'


# ═══════════════════════════════════════════════════════
# LANG PAGES
# ═══════════════════════════════════════════════════════
UI_JSON = json.dumps(UI, ensure_ascii=False, separators=(",", ":"))
UI_INJECT = "const UI_STR = window.UI_STR = " + UI_JSON + ";\n"

def inject_ui(page):
    """Refresh the template's baked-in UI_STR with the fresh build-time copy.

    index.html carries an inline UI_STR snapshot for the root entry page; it
    must be replaced (not skipped) so generated pages always use the current
    ui_strings.py content."""
    if "const UI_STR" in page:
        return re.sub(r'^const UI_STR = window\.UI_STR = .+$',
                      lambda m: UI_INJECT.rstrip("\n"), page, count=1, flags=re.M)
    return page.replace("const LANGS = {", UI_INJECT + "const LANGS = {", 1)


def build_section(code):
    """Localized, crawlable About/FAQ section for one language page."""
    c = CONTENT[code]
    faq_items = "".join(
        f"\n  <details>\n    <summary>{q}</summary>\n    <p>{a}</p>\n  </details>"
        for q, a in c["faqs"]
    )
    p2 = c["p2"].replace("{F}", LINK_F).replace("{E}", LINK_E).replace("{W}", LINK_W)
    return (
        '<section class="seo-section" aria-labelledby="aboutTitle">\n'
        f'  <h2 id="aboutTitle">{c["h2"]}</h2>\n'
        f'  <p>{c["p1"]}</p>\n'
        f'  <p>{p2}</p>\n'
        f'\n  <h3>{c["lh"]}</h3>\n'
        f'  <p><a href="{BASE}{code}/currencies/">{UI[code]["curLink"]}</a> · <a href="{BASE}{code}/guides/">{UI[code]["guideLink"]}</a></p>\n'
        f'  <p>{c["cur_intro"]}</p>\n'
        f'  <details id="curList">\n    <summary>{c["cur_summary"]}</summary>{cur_list_html(code)}\n  </details>\n'
        f'\n  <h3 id="faqTitle">{c["faq_h"]}</h3>{faq_items}\n'
        # crawlable privacy line; build_lang_page swaps in the localized /
        # advertising-aware version via id="privacyNote"
        '\n  <p class="seo-disclaimer" id="privacyNote">Privacy details are available in the policy page.</p>\n'
        "</section>"
    )
langs, order = {}, []
for part in re.split(r"\n  (?=[a-z]{2}:\{)", block):
    m = re.match(r"([a-z]{2}):\{", part)
    if not m:
        continue
    code = m.group(1)
    def f(name, part=part):
        mm = re.search(name + r":'((?:\\.|[^'])*)'", part)
        return unesc(mm.group(1)) if mm else None
    langs[code] = {k: f(k) for k in FIELDS}
    order.append(code)

LANG_LIST = " · ".join(f"<strong>{c.upper()}</strong> {NATIVE[c]}" for c in order if c in NATIVE)

def trust_links_html(lang, prefix=""):
    """Localized About/Privacy/Terms/Contact/Feedback/Support chips."""
    if lang not in TRUST_LABELS:
        return ""
    L = TRUST_LABELS[lang]
    dirpart = "" if lang == "en" else f"{lang}/"
    sup = UI.get(lang, {}).get("supportLabel", "Support")
    items = "".join(
        f'<a href="{BASE}{dirpart}{page}/">{L[page]}</a>' for page in TRUST_PAGES)
    return f'\n  <p class="trust-links">{items}<a href="{BASE}{dirpart}support/">♥ {sup}</a></p>'


def trust_foot_html(lang, dirpart=""):
    """Centered footer trust-links chips for secondary pages."""
    if lang not in TRUST_LABELS:
        return ""
    TL = TRUST_LABELS[lang]
    sup = UI.get(lang, {}).get("supportLabel", "Support")
    items = "".join(f'<a href="{BASE}{dirpart}{p}/">{TL[p]}</a>' for p in TRUST_PAGES)
    return f'<p class="trust-links">{items}<a href="{BASE}{dirpart}support/">♥ {sup}</a></p>'


def robots_meta(indexed):
    return ('<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">'
            if indexed else '<meta name="robots" content="noindex, follow">')


def hreflang_block():
    lines = [f'<link rel="alternate" hreflang="en" href="{BASE}">']
    for c in INDEXED_LANGS:
        if c != "en":
            lines.append(f'<link rel="alternate" hreflang="{c}" href="{BASE}{c}/">')
    lines.append(f'<link rel="alternate" hreflang="x-default" href="{BASE}">')
    return "\n".join(lines)

generated = []
for code, t in langs.items():
    if code == "en":
        continue
    page = html
    title, desc = META[code]

    # root-only redirect must not appear on language pages
    page = re.sub(r'<script id="lang-redirect">.*?</script>\s*', "", page, count=1, flags=re.S)

    rtl = ' dir="rtl"' if t["dir"] == "rtl" else ""
    page = page.replace('<html lang="en">', f'<html lang="{code}"{rtl}>', 1)
    page = sub1(page, r"<title>.*?</title>", f"<title>{title}</title>")
    page = sub1(page, r'(<meta name="description" content=")[^"]*(">)', lambda m: m.group(1) + desc + m.group(2))
    page = sub1(page, r'(<meta property="og:title" content=")[^"]*(">)', lambda m: m.group(1) + title + m.group(2))
    page = sub1(page, r'(<meta property="og:description" content=")[^"]*(">)', lambda m: m.group(1) + desc + m.group(2))
    page = sub1(page, r'(<meta name="twitter:title" content=")[^"]*(">)', lambda m: m.group(1) + title + m.group(2))
    page = sub1(page, r'(<meta name="twitter:description" content=")[^"]*(">)', lambda m: m.group(1) + desc + m.group(2))
    page = sub1(page, r'(<meta property="og:locale" content=")[^"]*(">)', lambda m: m.group(1) + OG_LOCALE[code] + m.group(2))

    # structured data: self-canonical per language, English FAQ markup stays (FAQ text is visible in English)
    page = page.replace('"url": "' + BASE + '",', '"' + "url" + '": "' + BASE + code + '/",', 1)
    page = page.replace('"@id": "' + BASE + '#app"', '"@id": "' + BASE + code + '/#app"', 1)
    page = page.replace('"@id": "' + BASE + '#faq"', '"@id": "' + BASE + code + '/#faq"', 1)
    page = page.replace('"name": "Fxverter",', '"name": "' + t["appTitle"] + '",', 1)
    page = sub1(page, r'("description": ")[^"]*(",\n      "inLanguage")', lambda m: m.group(1) + desc + m.group(2))
    page = sub1(page, r'"inLanguage": \[[^\]]*\]', f'"inLanguage": ["{code}"]')

    # canonical + hreflang set (indexed languages only); non-indexed
    # languages are noindexed and declare no alternates
    page = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">\n?', "", page)
    indexed = code in INDEXED_LANGS
    canon = f'<link rel="canonical" href="{BASE}{code}/">'
    page = sub1(page, r'<link rel="canonical" href="[^"]*">',
                canon + ("\n" + hreflang_block() if indexed else ""))
    page = sub1(page, r'<meta name="robots" content="[^"]*">', robots_meta(indexed))

    # bake translated UI strings into the static HTML
    page = sub1(page, r'(<h1 id="appTitle">).*?(</h1>)', lambda m: m.group(1) + t["appTitle"] + m.group(2))
    page = sub1(page, r'(<span id="appSub">).*?(</span>)', lambda m: m.group(1) + t["appSub"] + m.group(2))
    page = sub1(page, r'(<span id="liveBadge">).*?(</span>)', lambda m: m.group(1) + t["liveBadge"] + m.group(2))
    for fid in ("labelApiSource", "labelAmount", "labelFrom", "labelTo"):
        page = sub1(page, r'(id="' + fid + r'">).*?(</span>)', lambda m, v=t[fid]: m.group(1) + v + m.group(2))
    page = sub1(page, r'(<span id="btnText">).*?(</span>)', lambda m: m.group(1) + t["btnText"] + m.group(2))
    page = sub1(page, r'(id="resultLabel">).*?(</div>)', lambda m: m.group(1) + t["resultLabel"] + m.group(2))
    page = sub1(page, r'(<div class="footer" id="footerText">).*?(</div>)', lambda m: m.group(1) + t["footer"] + m.group(2))
    page = sub1(page, r'(<span class="fs-label" id="fsLabel">).*?(</span>)', lambda m: m.group(1) + t["fsLabel"] + m.group(2))
    # saved-pairs label + feedback submit button (runtime also sets these)
    page = sub1(page, r'(id="favLabel">).*?(</span>)', lambda m, v=UI[code]["favLabel"]: m.group(1) + v + m.group(2))
    page = sub1(page, r'(id="fbSend">).*?(</button>)', lambda m, v=UI[code]["fbSend"]: m.group(1) + v + m.group(2))
    # feedback form placeholders + control tooltips, baked for crawlers/no-JS
    page = sub1(page, r'(id="fbName"[^>]*placeholder=")[^"]*(")',
                lambda m, v=UI[code]["fbNameLabel"]: m.group(1) + v + m.group(2))
    page = sub1(page, r'(id="fbEmail"[^>]*placeholder=")[^"]*(")',
                lambda m, v=UI[code]["fbEmailLabel"]: m.group(1) + v + m.group(2))
    page = sub1(page, r'(id="fbMsg"[^>]*placeholder=")[^"]*(")',
                lambda m, v=UI[code]["fbPlaceholder"]: m.group(1) + v + m.group(2))
    # icon-button tooltips (runtime re-sets these; bake for no-JS/crawlers)
    page = sub1(page, r'(id="copyBtn"[^>]*title=")[^"]*(")',
                lambda m, v=UI[code]["copy"]: m.group(1) + v + m.group(2))
    page = sub1(page, r'(id="favBtn"[^>]*title=")[^"]*(")',
                lambda m, v=UI[code]["save"]: m.group(1) + v + m.group(2))
    page = sub1(page, r'(id="themeBtn"[^>]*title=")[^"]*(")',
                lambda m, v=UI[code]["themeAuto"]: m.group(1) + v + m.group(2))
    page = sub1(page, r'(id="shareBtn"[^>]*title=")[^"]*(")',
                lambda m, v=UI[code]["share"]: m.group(1) + v + m.group(2))
    page = sub1(page, r'(id="feedbackBtn"[^>]*title=")[^"]*(")',
                lambda m, v=UI[code]["feedback"]: m.group(1) + v + m.group(2))
    page = sub1(page, r'(id="installBtn"[^>]*title=")[^"]*(")',
                lambda m, v=UI[code]["install"]: m.group(1) + v + m.group(2))
    page = sub1(page, r'(id="swapBtn" onclick="swapCurrencies\(\)" title=")[^"]*(">)',
                lambda m, v=UI[code]["swapTitle"]: m.group(1) + v + m.group(2))
    page = sub1(page, r'(id="refreshBtn" onclick="refreshRates\(\)" title=")[^"]*(">)',
                lambda m, v=UI[code]["refreshTitle"]: m.group(1) + v + m.group(2))
    # noscript notice, localized — JS-less visitors otherwise see English on
    # every language page
    _ns = UI.get(code, {}).get("noscript")
    if _ns:
        page = sub1(page, r'(<noscript>\s*<p[^>]*>).*?(</p>)',
                    lambda m: m.group(1) + html_lib.escape(_ns) + m.group(2))

    # fixed language for the page runtime; select navigates between directories
    page = page.replace("applyLang(detectLang());", f"applyLang('{code}');", 1)
    page = page.replace('<script id="langGo" data-base="./">', '<script id="langGo" data-base="../">', 1)
    # PWA paths resolve one directory up from language pages
    page = page.replace('<link rel="manifest" href="manifest.webmanifest">', '<link rel="manifest" href="../manifest.webmanifest">', 1)
    page = page.replace('<link rel="apple-touch-icon" href="apple-touch-icon.png">', '<link rel="apple-touch-icon" href="../apple-touch-icon.png">', 1)
    page = page.replace('<script id="swReg" data-base="./">', '<script id="swReg" data-base="../">', 1)

    # fully localized About/FAQ section + localized FAQ structured data
    page = re.sub(r'<section class="seo-section".*?</section>',
                  lambda m: build_section(code), page, count=1, flags=re.S)
    # Keep the crawlable note factual: reviewed locales use the matching policy
    # summary; pending locales receive only a link until that copy is reviewed.
    privacy = TRUST.get(code, {}).get("privacy", {})
    privacy_title = html_lib.escape(privacy.get("title", "Privacy Policy"), quote=False)
    privacy_url = f'{BASE}{"" if code == "en" else code + "/"}privacy/'
    if code in TRUST_REVIEW_PENDING_LANGS:
        note = f'<a href="{privacy_url}">{privacy_title}</a>'
    else:
        summary = html_lib.escape(privacy.get("desc", ""), quote=False)
        note = f'{summary} <a href="{privacy_url}">{privacy_title}</a>'
    page = re.sub(r'<p class="seo-disclaimer" id="privacyNote">.*?</p>',
                  lambda m: f'<p class="seo-disclaimer" id="privacyNote">{note}</p>',
                  page, count=1, flags=re.S)
    mainentity = '"mainEntity": ' + json.dumps(
        [{"@type": "Question", "name": q,
          "acceptedAnswer": {"@type": "Answer", "text": a}}
         for q, a in CONTENT[code]["faqs"]],
        ensure_ascii=False)
    page = re.sub(r'"mainEntity": \[.*?\]', lambda m: mainentity, page, count=1, flags=re.S)

    page = inject_ui(page)

    # localize the JS currency array too — the dropdown used to fall back to
    # English names until the CLDR swap ran
    _cur_arr = json.dumps([{"code": c, "name": cur_name(c, code)} for c, _n in CURRENCIES],
                          ensure_ascii=False)
    page = re.sub(r"const CURRENCIES=\[.*?\n\];",
                  lambda m: "const CURRENCIES=" + _cur_arr + ";",
                  page, count=1, flags=re.S)

    # footer support link: localized label + depth-correct href
    sup_label = SUPPORT_LABEL.get(code, "Support")
    # trust chips: localized for indexed languages (EN fallback keeps static)
    if code in TRUST_LABELS:
        page = re.sub(r'<p id="trustNavLinks" class="trust-links">.*?</p>',
                      lambda m: trust_foot_html(code, "" if code == "en" else code + "/").replace('<p class="trust-links">', '<p id="trustNavLinks" class="trust-links">'),
                      page, count=1, flags=re.S)
    page = page.replace('<a id="supportLink" href="support/">♥ <span id="supportLabel">Support</span></a>',
                        f'<a id="supportLink" href="{BASE}{code}/support/">♥ <span id="supportLabel">{sup_label}</span></a>', 1)
    # feedback link + about-section nav links: localize text, fix depth
    fb_label = UI[code]["feedback"]
    page = page.replace('<a id="feedbackLink" href="#" onclick="openFeedback(); return false;"><span id="feedbackLabel">Feedback</span></a>',
                        f'<a id="feedbackLink" href="#" onclick="openFeedback(); return false;"><span id="feedbackLabel">{fb_label}</span></a>', 1)
    page = page.replace('<a href="currencies/" id="curNavLink">Browse all currencies</a>',
                        f'<a href="{BASE}{code}/currencies/" id="curNavLink">{UI[code]["curLink"]}</a>', 1)
    page = page.replace('<a href="guides/" id="guideNavLink">Exchange-rate guides</a>',
                        f'<a href="{BASE}{code}/guides/" id="guideNavLink">{UI[code]["guideLink"]}</a>', 1)
    # install banner: localize the built-in English texts, insert after the footer
    page = page.replace(
        '<div class="inst-banner" id="instBanner" role="dialog" aria-labelledby="instTitleText" aria-describedby="instDescText" hidden>',
        '<div class="inst-banner" id="instBanner" role="dialog" aria-labelledby="instTitleText" aria-describedby="instDescText" hidden>', 1)
    tstr = UI[code]
    page = page.replace('<div class="inst-title" id="instTitleText">Install Fxverter</div>',
                        f'<div class="inst-title" id="instTitleText">{tstr["instTitle"]}</div>', 1)
    page = page.replace('<div class="inst-desc" id="instDescText">Add to home screen for quick access — works offline.</div>',
                        f'<div class="inst-desc" id="instDescText">{tstr["instDesc"]}</div>', 1)
    page = page.replace('<div class="inst-ios" id="instIosHint">Tap the <span class="ios-tap">Share</span> button, then choose “Add to Home Screen”.</div>',
                        f'<div class="inst-ios" id="instIosHint">{tstr["instIos"]}</div>', 1)
    page = page.replace('<button class="inst-go" id="instGoBtn" type="button" onclick="instGo()">Install</button>',
                        f'<button class="inst-go" id="instGoBtn" type="button" onclick="instGo()">{tstr["instBtn"]}</button>', 1)
    page = page.replace('<button class="inst-later" id="instLaterBtn" type="button" onclick="instLater()">Not now</button>',
                        f'<button class="inst-later" id="instLaterBtn" type="button" onclick="instLater()">{tstr["instLater"]}</button>', 1)

    # Explore-more lead text lives in the localized section built from CONTENT; the root
    # paragraph is replaced wholesale by build_section, so patch the nav links there instead.

    os.makedirs(code, exist_ok=True)
    write_text(os.path.join(code, "index.html"), page)
    generated.append(code)

# ═══════════════════════════════════════════════════════
# CURRENCY PAGES (/currencies/<code>/) — data-driven, edit
# content/currencies.py to add info, then re-run this script.
# ═══════════════════════════════════════════════════════
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "."))

MAJOR = ["USD", "EUR", "GBP", "JPY", "CNY", "CHF", "TRY", "INR", "KRW", "AUD",
         "CAD", "MXN", "BRL", "ZAR", "SEK", "NOK", "NZD", "SGD", "HKD", "THB"]

CUR_PAGE_CSS = """<style>
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
:root{--bg:#0d0d14;--surface:#16161f;--surface2:#1e1e2a;--border:rgba(255,255,255,0.08);--border2:rgba(255,255,255,0.14);--text:#eeeef5;--muted:#6868a0;--muted2:#9898c0;--teal:#5ecfb0;--syne:'Syne',sans-serif;--dm:'DM Sans',sans-serif;--shadow:0 24px 60px rgba(0,0,0,0.45)}
html.theme-light{--bg:#f4f6fa;--surface:#ffffff;--surface2:#eef1f6;--border:rgba(13,13,20,0.10);--border2:rgba(13,13,20,0.18);--text:#1a1c26;--muted:#6b7192;--muted2:#4a5170;--teal:#14967a;--shadow:0 18px 44px rgba(13,20,40,0.14)}
@media (prefers-color-scheme: light){:root:not(.theme-force-dark){--bg:#f4f6fa;--surface:#ffffff;--surface2:#eef1f6;--border:rgba(13,13,20,0.10);--border2:rgba(13,13,20,0.18);--text:#1a1c26;--muted:#6b7192;--muted2:#4a5170;--teal:#14967a;--shadow:0 18px 44px rgba(13,20,40,0.14)}}
body{background:var(--bg);font-family:var(--dm);color:var(--text);min-height:100vh;display:flex;flex-direction:column;align-items:center;padding:1rem 1rem 3rem;font-size:1rem}
a{color:var(--teal);text-decoration:none}a:hover{text-decoration:underline}
.home{color:var(--muted2);font-size:0.75rem;margin-bottom:1rem}
.home a{color:var(--muted2)}
.cur-card{width:100%;max-width:560px;background:var(--surface);border:1px solid var(--border);border-radius:20px;padding:1.6rem 1.7rem;box-shadow:0 24px 60px rgba(0,0,0,0.45)}
.cur-head{display:flex;align-items:center;gap:0.9rem;margin-bottom:1rem}
.cur-flag{font-size:2.6rem;line-height:1}
.cur-head h1{font-family:var(--syne);font-size:1.6rem;font-weight:700;line-height:1.15}
.cur-head .sub{color:var(--muted);font-size:0.82rem;margin-top:0.2rem}
.facts{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:0.6rem;margin:1rem 0 1.2rem}
.fact{background:var(--surface2);border:1px solid var(--border);border-radius:12px;padding:0.7rem 0.9rem}
.fact .k{font-size:0.6rem;letter-spacing:0.1em;text-transform:uppercase;color:var(--muted);font-family:var(--syne)}
.fact .v{font-size:0.92rem;margin-top:0.15rem}
.about{color:var(--muted2);font-size:0.86rem;line-height:1.65;margin-bottom:1.3rem}
h2{font-family:var(--syne);font-size:1rem;font-weight:700;margin:1.3rem 0 0.6rem}
.ratebox{background:var(--surface2);border:1px solid var(--border);border-radius:14px;padding:1rem 1.1rem;margin-bottom:1.2rem}
.ratebox input{width:100%;background:var(--surface);border:1px solid var(--border);border-radius:10px;color:var(--text);font-family:var(--syne);font-size:1.15em;font-weight:700;padding:0.6rem 0.8rem;outline:none}
.ratebox input:focus{border-color:rgba(94,207,176,0.4)}
.ratebox .out{font-family:var(--syne);font-size:1.3em;font-weight:700;color:var(--teal);margin-top:0.7rem;min-height:1.5em}
.ratebox .err{color:#e87a9a;font-size:0.8rem;margin-top:0.5rem;display:none}
table{width:100%;border-collapse:collapse;font-size:0.82rem}
td,th{padding:0.45rem 0.5rem;border-bottom:1px solid var(--border);text-align:left}
th{color:var(--muted);font-size:0.65rem;letter-spacing:0.08em;text-transform:uppercase;font-family:var(--syne)}
td.r,th.r{text-align:right}
.status{color:var(--muted);font-size:0.72rem;margin-top:0.6rem}
.links{display:flex;flex-wrap:wrap;gap:0.35rem;margin-top:1rem}
.links a{background:var(--surface2);border:1px solid var(--border);border-radius:100px;padding:0.28rem 0.75rem;font-size:0.72rem;color:var(--muted2)}
.links a:hover{border-color:var(--teal);color:var(--teal);text-decoration:none}
.disc{color:var(--muted);font-size:0.68rem;margin-top:1.4rem;max-width:560px;text-align:center}
.trust-links{display:flex;flex-wrap:wrap;gap:0.3rem;justify-content:center;margin:1.1rem auto 0;max-width:560px;padding:0}
.trust-links a{background:var(--surface2);border:1px solid var(--border);border-radius:100px;padding:0.28rem 0.65rem;font-size:0.7rem;color:var(--muted2);text-decoration:none}
.trust-links a:hover{border-color:var(--teal);color:var(--teal);text-decoration:none}
.cur-article{margin-top:1.6rem;border-top:1px solid var(--border);padding-top:1.2rem;text-align:left}
.cur-article p{color:var(--muted2);font-size:0.85rem;line-height:1.75;margin-bottom:0.7rem}
.updstamp{color:var(--muted);font-size:0.72rem;margin-top:1rem}
.cur-article ul{padding-left:1.15rem;margin:0 0 0.8rem}
.cur-article li{color:var(--muted2);font-size:0.84rem;line-height:1.8}
.cur-article details{border:1px solid var(--border);border-radius:10px;background:var(--surface2);margin-bottom:0.45rem}
.cur-article summary{cursor:pointer;padding:0.55rem 0.8rem;font-weight:500;color:var(--text);font-size:0.82rem;list-style:none}
.cur-article summary::-webkit-details-marker{display:none}
.cur-article details p{padding:0 0.8rem 0.7rem;margin:0}
.chart-box{background:var(--surface2);border:1px solid var(--border);border-radius:14px;padding:1rem 1.1rem;margin-bottom:1.2rem}
.chart-head{display:flex;justify-content:space-between;align-items:baseline;flex-wrap:wrap;gap:0.25rem 0.5rem;margin-bottom:0.5rem}
.chart-head .t{font-family:var(--syne);font-size:0.8rem;font-weight:700}
.chart-head .d{font-size:0.68rem;color:var(--muted);margin-top:0.35rem}
.chart-head .chg{font-size:0.75rem;font-weight:500}
.chg.up{color:#e87a9a}.chg.down{color:#5ecfb0}
html.theme-light .chg.up{color:#c74e70}html.theme-light .chg.down{color:#14967a}
@media(prefers-color-scheme:light){:root:not(.theme-force-dark) .chg.up{color:#c74e70}:root:not(.theme-force-dark) .chg.down{color:#14967a}}
.spark{width:100%;height:110px;display:block}
.spark .ln{fill:none;stroke:var(--teal);stroke-width:2}
.spark .area{fill:var(--teal);opacity:0.10;stroke:none}
.spark text{fill:var(--muted);font-size:9px;font-family:'DM Sans',sans-serif}
.rng{display:flex;gap:0.25rem;flex-shrink:0}
.rngbtn{background:var(--surface);border:1px solid var(--border);border-radius:100px;padding:0.14rem 0.5rem;font-family:var(--dm);font-size:0.65rem;color:var(--muted2);cursor:pointer;line-height:1.2}
.rngbtn:hover{border-color:var(--teal);color:var(--teal)}
.rngbtn.active{background:var(--teal);border-color:var(--teal);color:#fff}
.trend-none{color:var(--muted);font-size:0.78rem;margin:0 0 1rem}
.fxtheme{position:fixed;top:0.8rem;right:0.9rem;z-index:50;background:var(--surface2);border:1px solid var(--border);border-radius:8px;padding:0.3rem 0.55rem;color:var(--muted2);cursor:pointer;font-size:0.85rem;line-height:1}
.fxtheme:hover{border-color:var(--teal);color:var(--teal)}
@media(max-width:480px){.facts{grid-template-columns:1fr}}
</style>"""

# Shared tools bar (theme / share / feedback / install / language) appended to
# every secondary page: currency pages, currency index, guides, support.
TOOLS_CSS = """<style>
.tools-bar{width:100%;max-width:560px;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:0.4rem 0.5rem;margin-bottom:1rem}
.tools-left{display:flex;gap:0.3rem;min-width:0}
.tool-btn{background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:0.3rem 0.55rem;font-family:var(--dm);font-weight:500;color:var(--muted2);cursor:pointer;transition:all 0.15s;line-height:1;font-size:0.85rem}
.tool-btn:hover{border-color:var(--border2);color:var(--text)}
.tool-btn.ok{border-color:var(--teal);color:var(--teal)}
.lang-sel{appearance:none;background:var(--surface);border:1px solid var(--border);border-radius:8px;padding:0.32rem 0.7rem;font-family:var(--dm);font-size:0.72rem;font-weight:500;color:var(--muted2);outline:none;cursor:pointer;max-width:150px;min-width:0;margin-inline-start:auto}
.lang-sel:hover{border-color:var(--border2);color:var(--text)}
.lang-sel option{background:#1e1e2a;color:#eeeef5}
html.theme-light .lang-sel option{background:#ffffff;color:#1a1c26}
@media (prefers-color-scheme: light){:root:not(.theme-force-dark) .lang-sel option{background:#ffffff;color:#1a1c26}}
.fb-panel{display:none;width:100%;max-width:560px;margin:0 0 1rem;background:var(--surface);border:1px solid var(--border2);border-radius:14px;padding:1rem;box-shadow:0 18px 44px rgba(0,0,0,0.35)}
.fb-panel.open{display:block}
.fb-panel input[type="text"],.fb-panel input[type="email"],.fb-panel textarea{width:100%;background:var(--surface2);border:1px solid var(--border);border-radius:10px;color:var(--text);font-family:var(--dm);font-size:0.85rem;padding:0.55rem 0.8rem;margin-bottom:0.55rem;outline:none}
.fb-panel input:focus,.fb-panel textarea:focus{border-color:var(--teal)}
.fb-panel textarea{resize:vertical;min-height:70px}
.fb-err{display:none;color:#e87a9a;font-size:0.78rem;margin-bottom:0.4rem}
.fb-err a{color:#e87a9a;font-weight:600}
.fb-panel button[type="submit"]{width:100%;background:var(--teal);border:none;border-radius:10px;color:#fff;font-family:var(--syne);font-weight:700;font-size:0.85rem;padding:0.6rem;cursor:pointer}
.fb-panel button[type="submit"]:disabled{opacity:0.6;cursor:default}
.fb-ok{display:none;text-align:center;color:var(--teal);font-family:var(--syne);font-weight:700;font-size:1rem;padding:0.8rem 0}
.inst-banner{position:fixed;left:50%;bottom:1.1rem;transform:translate(-50%,130%);width:min(94vw,430px);display:flex;align-items:center;gap:0.9rem;background:var(--surface2);border:1px solid var(--border);border-radius:16px;padding:0.9rem 1rem;box-shadow:0 18px 44px rgba(0,0,0,0.35);z-index:80;transition:transform 0.35s ease,opacity 0.35s ease;opacity:0}
html.theme-light .inst-banner{box-shadow:0 18px 44px rgba(13,20,40,0.14)}
@media(prefers-color-scheme:light){:root:not(.theme-force-dark) .inst-banner{box-shadow:0 18px 44px rgba(13,20,40,0.14)}}
.inst-banner.show{transform:translate(-50%,0);opacity:1}
.inst-icon{flex-shrink:0;width:44px;height:44px;border-radius:12px;background:linear-gradient(135deg,var(--teal),#2e8f78);display:flex;align-items:center;justify-content:center;font-size:1.4rem}
.inst-body{flex:1;min-width:0}
.inst-title{font-family:var(--syne);font-weight:700;font-size:0.85rem;color:var(--text)}
.inst-desc{color:var(--muted2);font-size:0.72rem;line-height:1.4;margin-top:0.15rem}
.inst-actions{flex-shrink:0;display:flex;flex-direction:column;gap:0.4rem;align-items:stretch}
.inst-go{background:var(--teal);border:none;border-radius:9px;padding:0.42rem 0.9rem;font-family:var(--syne);font-weight:700;font-size:0.72rem;color:#fff;cursor:pointer;white-space:nowrap}
.inst-go:hover{filter:brightness(1.08)}
.inst-go:disabled{opacity:0.6;cursor:default}
.inst-later{background:none;border:none;padding:0.1rem;font-family:var(--dm);font-size:0.68rem;color:var(--muted);cursor:pointer}
.inst-later:hover{color:var(--muted2)}
.inst-ios{display:none;margin-top:0.45rem;color:var(--muted2);font-size:0.72rem;line-height:1.5}
.inst-ios.show{display:block}
.inst-ios .ios-tap{color:var(--teal);font-weight:600}
@media(max-width:400px){.inst-icon{width:38px;height:38px;font-size:1.2rem}}
</style>"""
CUR_PAGE_CSS = CUR_PAGE_CSS + TOOLS_CSS

THEME_HELPERS = """<script>
(function () {
  var mode = 'auto';
  try { mode = localStorage.getItem('fxTheme') || 'auto'; } catch (e) {}
  if (mode === 'light') document.documentElement.classList.add('theme-light');
  if (mode === 'dark')  document.documentElement.classList.add('theme-force-dark');
  window.__fxTheme = mode;
})();
</script>
<script>
function fxToggleTheme() {
  var order = ['auto', 'light', 'dark'];
  var next = order[(order.indexOf(window.__fxTheme || 'auto') + 1) % 3];
  window.__fxTheme = next;
  try { localStorage.setItem('fxTheme', next); } catch (e) {}
  var root = document.documentElement;
  root.classList.remove('theme-light', 'theme-force-dark');
  if (next === 'light') root.classList.add('theme-light');
  if (next === 'dark')  root.classList.add('theme-force-dark');
  var btn = document.getElementById('fxThemeBtn');
  if (btn) btn.textContent = next === 'light' ? '☀' : next === 'dark' ? '☾' : '◐';
}
</script>"""

CUR_PAGE_JS = """<script>
const CODE = "{code}";
const SYMBOL = {sym_js};
const HAS_CHART = {has_chart};
const TREND_TPL = {trend_tpl};
async function rates(){
  try {
    const r = await fetch('https://api.frankfurter.dev/v1/latest?from=' + CODE);
    if (r.ok) {
      const data = await r.json();
      if (data && data.rates) return {rates:data.rates, source:'Frankfurter', date:data.date || ''};
    }
  } catch (e) {}
  try {
    const r = await fetch('https://api.exchangerate-api.com/v4/latest/' + CODE);
    if (r.ok) {
      const data = await r.json();
      if (data && data.rates) {
        const date = data.time_last_updated ? new Date(data.time_last_updated * 1000).toISOString().slice(0, 10) : '';
        return {rates:data.rates, source:'ExchangeRate-API', date:date};
      }
    }
  } catch (e) {}
  return null;
}
let R = null;
(async () => {
  const data = await rates();
  R = data && data.rates;
  const s = document.getElementById('st');
  if (!R) { s.textContent = {fail}; return; }
  s.textContent = {loaded} + ' · ' + data.source + (data.date ? ' · ' + data.date : '');
  const tb = document.getElementById('rt');
  for (const t of {targets_js}) {
    if (R[t] === undefined) continue;
    const tr = document.createElement('tr');
    tr.innerHTML = '<td><a href="{sib}' + t.toLowerCase() + '/">1 ' + CODE + '</a></td><td class="r">' + R[t].toLocaleString(undefined,{maximumFractionDigits: R[t] >= 1000 ? 2 : 4}) + ' ' + t + '</td>';
    tb.appendChild(tr);
  }
})();
function calc(v){
  const out = document.getElementById('out'), err = document.getElementById('err');
  if (!R) { err.style.display = 'block'; return; }
  err.style.display = 'none';
  const amt = parseFloat(String(v).replace(',', '.'));
  if (isNaN(amt)) { out.textContent = ''; return; }
  const to = {to_js};
  const r = R[to];
  if (r === undefined) { err.style.display = 'block'; return; }
  out.textContent = (amt * r).toLocaleString(undefined, {maximumFractionDigits:2}) + ' ' + to + (SYMBOL ? ' (' + SYMBOL + ')' : '');
}
(async () => {
  // trend chart: 1 CODE → QUOTE (USD pages chart against EUR), 30/90-day toggle
  if (!HAS_CHART) return; // no ECB reference history for this currency
  const QUOTE = CODE === 'USD' ? 'EUR' : 'USD';
  const seriesCache = {};
  function noTrend() {
    var el = document.getElementById('trendNone');
    if (el) el.hidden = false;
  }
  window.drawChart = async function (days) {
    try {
      if (seriesCache[days]) return renderChart(seriesCache[days], days);
      const end = new Date(), start = new Date(Date.now() - days * 864e5);
      const iso = d => d.toISOString().slice(0, 10);
      const r = await fetch('https://api.frankfurter.dev/v1/' + iso(start) + '..' + iso(end) + '?from=' + CODE + '&to=' + QUOTE);
      if (!r.ok) return noTrend();
      const d = await r.json();
      const keys = Object.keys(d.rates || {}).sort();
      if (keys.length < 3) return noTrend();
      seriesCache[days] = keys.map(k => ({date: k, v: d.rates[k][QUOTE]}));
      renderChart(seriesCache[days], days);
    } catch (e) { noTrend(); }
  };
  function renderChart(pts, days) {
    const W = 500, H = 110, PAD = 8;
    const vs = pts.map(p => p.v);
    const min = Math.min(...vs), max = Math.max(...vs), span = (max - min) || 1;
    const x = i => PAD + i * (W - 2 * PAD) / (pts.length - 1);
    const y = v => H - PAD - (v - min) / span * (H - 2 * PAD - 14);
    let path = pts.map((p, i) => (i ? 'L' : 'M') + x(i).toFixed(1) + ' ' + y(p.v).toFixed(1)).join(' ');
    const area = path + ' L' + x(pts.length - 1).toFixed(1) + ' ' + (H - 2) + ' L' + x(0).toFixed(1) + ' ' + (H - 2) + ' Z';
    const svg = document.getElementById('spark');
    svg.innerHTML = '<path class="area" d="' + area + '"/><path class="ln" d="' + path + '"/>' +
      '<text x="' + PAD + '" y="12">' + min.toPrecision(4) + '</text>' +
      '<text x="' + (W - PAD) + '" y="12" text-anchor="end">' + max.toPrecision(4) + '</text>';
    document.getElementById('chartBox').hidden = false;
    const chg = ((vs[vs.length - 1] - vs[0]) / vs[0]) * 100;
    const el = document.getElementById('chg');
    el.textContent = (chg >= 0 ? '▲ +' : '▼ ') + chg.toFixed(2) + '%';
    el.classList.add(chg >= 0 ? 'up' : 'down');
    document.getElementById('chartRange').textContent = pts[0].date + ' → ' + pts[pts.length - 1].date + ' · ' + TREND_TPL.replace('{days}', days);
    document.querySelectorAll('.rngbtn').forEach(b => b.classList.toggle('active', +b.dataset.days === days));
  }
  drawChart(30);
})();
</script>"""


# ═══════════════════════════════════════════════════════
# SHARED TOOLS BAR — theme / share / feedback / PWA install / language switch
# present on every secondary page (currency pages, guides, support).
# ═══════════════════════════════════════════════════════
TOOLS_JS_BODY = """const FX_PAGE = __FX_PAGE__;
const FX_T = __FX_T__;
const FX_MAIL = {u: "hello", d: "fxverter.com"};
function fxShare() {
  const url = location.href.split('#')[0];
  const done = () => { const b = document.getElementById('shareBtn'); if (!b) return; b.classList.add('ok'); b.title = FX_T.shared; setTimeout(() => { b.classList.remove('ok'); b.title = FX_T.share; }, 1400); };
  if (navigator.share) { navigator.share({ title: document.title, url: url }).catch(() => {}); return; }
  if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url).then(done).catch(() => fxCopyFallback(url, done));
  else fxCopyFallback(url, done);
}
function fxCopyFallback(text, done) {
  const ta = document.createElement('textarea');
  ta.value = text; ta.style.position = 'fixed'; ta.style.opacity = '0';
  document.body.appendChild(ta); ta.select();
  try { document.execCommand('copy'); done(); } catch (e) {}
  document.body.removeChild(ta);
}
function fxOpenFeedback() {
  const panel = document.getElementById('fbPanel');
  if (!panel) return;
  panel.classList.toggle('open');
  if (panel.classList.contains('open')) {
    const m = document.getElementById('fbMsg');
    if (m) { m.placeholder = FX_T.fbPlaceholder; m.focus(); }
  }
}
function fxSendFeedback() {
  const name = document.getElementById('fbName').value.trim();
  const email = document.getElementById('fbEmail').value.trim();
  const message = document.getElementById('fbMsg').value.trim();
  const err = document.getElementById('fbErr');
  if (!message) { err.style.display = 'block'; err.textContent = FX_T.fbEmpty; return; }
  err.style.display = 'none';
  const btn = document.getElementById('fbSendBtn');
  btn.disabled = true;
  fetch('https://splitforms.com/api/submit', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
    body: JSON.stringify({
      access_key: '99f9b5e09c4b43b3a7eef1f22ff09722',
      subject: 'Fxverter feedback',
      name: name || 'anonymous',
      email: email || '',
      message: message
    })
  }).then(r => {
    if (!r.ok) throw new Error('HTTP ' + r.status);
    document.getElementById('fbForm').style.display = 'none';
    document.getElementById('fbOk').style.display = 'block';
    setTimeout(() => {
      document.getElementById('fbPanel').classList.remove('open');
      document.getElementById('fbForm').style.display = '';
      document.getElementById('fbOk').style.display = 'none';
      document.getElementById('fbMsg').value = '';
    }, 2500);
  }).catch(() => {
    err.style.display = 'block';
    // plain-text message + a JS-assembled mailto (keeps the address out of static HTML)
    var m = document.createElement('span');
    var a = document.createElement('a');
    a.href = 'mailto:' + FX_MAIL.u + '@' + FX_MAIL.d;
    a.textContent = FX_MAIL.u + '@' + FX_MAIL.d;
    m.textContent = FX_T.fbFail + ' ';
    err.textContent = '';
    err.appendChild(m); err.appendChild(a);
  }).finally(() => { btn.disabled = false; });
}
function fxLangGo(c) {
  if (c === FX_PAGE.cur) return;
  try { sessionStorage.setItem('fxLangUI', c); } catch (e) {}
  if (location.protocol.indexOf('http') !== 0) return; // offline use: nothing to switch
  // same page in the chosen language, relative to the current origin;
  // pages without a localized variant fall back to that language's home page
  location.assign(location.origin + '/' + (c === 'en' ? '' : c + '/') + (FX_PAGE.sub || ''));
}
(function () {
  // PWA install banner: shown on a 12h cycle for visitors who haven't
  // installed the app. Browsers only fire beforeinstallprompt on their own
  // heuristics (and iOS never fires it), so the banner is shown by us.
  if (location.protocol.indexOf('http') !== 0) return;
  var LS_KEY = 'fxInstLast', INTERVAL = 12 * 60 * 60 * 1000;
  function isStandalone() {
    return window.matchMedia('(display-mode: standalone)').matches || window.navigator.standalone === true;
  }
  var deferred = null;
  var btn = document.getElementById('installBtn');
  var banner = document.getElementById('instBanner');
  var iosShow = /iphone|ipad|ipod/i.test(navigator.userAgent) &&
                /applewebkit/i.test(navigator.userAgent) && !/crios|fxios|edgios|opr[//]/i.test(navigator.userAgent);
  window.addEventListener('beforeinstallprompt', function (e) {
    e.preventDefault();
    deferred = e;
    if (btn) { btn.hidden = false; btn.title = FX_T.install; }
  });
  function applyTexts() {
    if (!banner) return;
    banner.querySelector('#instTitleText').textContent = FX_T.instTitle;
    banner.querySelector('#instDescText').textContent = FX_T.instDesc;
    banner.querySelector('#instGoBtn').textContent = FX_T.instBtn;
    banner.querySelector('#instLaterBtn').textContent = FX_T.instLater;
    var h = banner.querySelector('#instIosHint');
    h.textContent = '';
    var i = FX_T.instIos.indexOf('Share');
    if (i < 0) { h.textContent = FX_T.instIos; }
    else {
      h.appendChild(document.createTextNode(FX_T.instIos.slice(0, i)));
      var s = document.createElement('span'); s.className = 'ios-tap'; s.textContent = 'Share';
      h.appendChild(s);
      h.appendChild(document.createTextNode(FX_T.instIos.slice(i + 5)));
    }
  }
  function markShown() {
    try { localStorage.setItem(LS_KEY, String(Date.now())); } catch (e) {}
  }
  function due() {
    try { return Date.now() - Number(localStorage.getItem(LS_KEY) || 0) >= INTERVAL; } catch (e) { return false; }
  }
  function showBanner() {
    if (!banner) return;
    applyTexts();
    banner.hidden = false;
    requestAnimationFrame(function () { banner.classList.add('show'); });
  }
  window.fxHideInst = function () {
    if (!banner) return;
    banner.classList.remove('show');
    setTimeout(function () { banner.hidden = true; }, 400);
  };
  window.fxInstLater = function () { window.fxHideInst(); markShown(); };
  window.fxInstall = function () {
    if (!deferred && !banner) return; // non-installable browser, nothing to offer
    if (deferred) { showBanner(); return; } // native prompt available: open the banner
    markShown();
    showBanner();
  };
  window.instGo = function () {
    markShown();
    if (deferred) {
      deferred.prompt();
      deferred.userChoice.then(function (c) { deferred = null; if (c && c.outcome !== 'accepted') window.fxHideInst(); });
      return;
    }
    if (iosShow) { var h = banner.querySelector('#instIosHint'); if (h) h.classList.add('show'); return; }
    // no native prompt yet (e.g. fresh visit): wait briefly for beforeinstallprompt
    var go = banner.querySelector('#instGoBtn');
    if (go) { go.disabled = true; go.dataset.label = go.textContent; go.textContent = '…'; }
    var t = setTimeout(function () { if (go) { go.disabled = false; go.textContent = go.dataset.label || '…'; } window.fxHideInst(); }, 8000);
    var onEvt = function (e) {
      clearTimeout(t); window.removeEventListener('beforeinstallprompt', onEvt);
      e.preventDefault(); deferred = e;
      if (go) { go.disabled = false; go.textContent = go.dataset.label || '…'; }
      deferred.prompt();
      deferred.userChoice.then(function () { deferred = null; });
    };
    window.addEventListener('beforeinstallprompt', onEvt);
  };
  window.addEventListener('appinstalled', function () {
    deferred = null;
    if (btn) btn.hidden = true;
    window.fxHideInst();
    try { localStorage.setItem(LS_KEY, 'installed'); } catch (e) {}
  });
  if (isStandalone()) return;
  if (iosShow) { var h = banner && banner.querySelector('#instIosHint'); if (h) h.classList.add('show'); }
  if (due()) {
    setTimeout(function () {
      if (deferred && !btn) return; // browser's own install UI is already available
      showBanner(); markShown();
    }, 4000);
  }
})();
if ('serviceWorker' in navigator && location.protocol.indexOf('http') === 0) {
  window.addEventListener('load', function () {
    navigator.serviceWorker.register(FX_PAGE.root + 'sw.js').catch(function () {});
  });
}
(function () {
  var btn = document.getElementById('fxThemeBtn');
  if (btn && window.__fxTheme) btn.textContent = window.__fxTheme === 'light' ? '☀' : window.__fxTheme === 'dark' ? '☾' : '◐';
})();"""

LANG_ORDER = list(NATIVE.keys())

def tools_bar(lang, sub, root, lang_filter=None):
    """Toolbar HTML for secondary pages: theme, share, feedback, install, language.

    lang_filter: restrict the language dropdown to languages that actually
    have this page type (trust pages exist for indexed languages only)."""
    C = UI.get(lang, UI["en"])
    langs = lang_filter if lang_filter is not None else LANG_ORDER
    options = "".join(
        f'<option value="{c}"{" selected" if c == lang else ""}>{NATIVE.get(c, c.upper())}</option>'
        for c in langs if c in NATIVE or c == lang)
    fx_t = json.dumps({
        "share": C["share"], "shared": C["shared"], "feedback": C["feedback"],
        "fbPlaceholder": C["fbPlaceholder"], "fbSend": C["fbSend"], "fbOk": C["fbOk"],
        "fbEmpty": C["fbEmpty"], "fbFail": C["fbFail"], "install": C["install"],
        "instTitle": C["instTitle"], "instDesc": C["instDesc"], "instBtn": C["instBtn"],
        "instLater": C["instLater"], "instIos": C["instIos"],
    }, ensure_ascii=False)
    fx_page = json.dumps({"cur": lang, "sub": sub, "base": BASE, "root": root})
    return (
        '<div class="tools-bar">'
        '<div class="tools-left">'
        '<button type="button" class="tool-btn" id="fxThemeBtn" onclick="fxToggleTheme()" title="Theme">◐</button>'
        f'<button type="button" class="tool-btn" id="shareBtn" onclick="fxShare()" title="{C["share"]}">⤴</button>'
        f'<button type="button" class="tool-btn" id="feedbackBtn" onclick="fxOpenFeedback()" title="{C["feedback"]}">✎</button>'
        f'<button type="button" class="tool-btn" id="installBtn" onclick="fxInstall()" title="{C["install"]}" hidden>⤓</button>'
        '</div>'
        f'<select class="lang-sel" id="langSel" onchange="fxLangGo(this.value)" aria-label="Language">{options}</select>'
        '</div>\n'
        '<div class="fb-panel" id="fbPanel">'
        '<form id="fbForm" onsubmit="fxSendFeedback(); return false;">'
        f'<input type="text" id="fbName" maxlength="60" autocomplete="off" placeholder="{C["fbNameLabel"]}">'
        f'<input type="email" id="fbEmail" maxlength="80" placeholder="{C["fbEmailLabel"]}">'
        f'<textarea id="fbMsg" rows="4" maxlength="1000" placeholder="{C["fbPlaceholder"]}"></textarea>'
        '<input type="checkbox" style="display:none" tabindex="-1" autocomplete="off">'
        '<div class="fb-err" id="fbErr"></div>'
        f'<button type="submit" id="fbSendBtn">{C["fbSend"]}</button>'
        '</form>'
        f'<div class="fb-ok" id="fbOk" style="display:none">{C["fbOk"]}</div>'
        '</div>\n'
        '<div class="inst-banner" id="instBanner" role="dialog" aria-labelledby="instTitleText" aria-describedby="instDescText" hidden>'
        '<div class="inst-icon" aria-hidden="true">💱</div>'
        '<div class="inst-body">'
        f'<div class="inst-title" id="instTitleText">{C["instTitle"]}</div>'
        f'<div class="inst-desc" id="instDescText">{C["instDesc"]}</div>'
        f'<div class="inst-ios" id="instIosHint">{C["instIos"]}</div>'
        '</div>'
        '<div class="inst-actions">'
        f'<button class="inst-go" id="instGoBtn" type="button" onclick="instGo()">{C["instBtn"]}</button>'
        f'<button class="inst-later" id="instLaterBtn" type="button" onclick="fxInstLater()">{C["instLater"]}</button>'
        '</div>'
        '</div>\n'
        '<script>' + TOOLS_JS_BODY.replace("__FX_PAGE__", fx_page).replace("__FX_T__", fx_t) + '</script>'
    )


def build_currency_page(code, en_name, lang="en"):
    C = CONTENT_UI.get(lang, CONTENT_UI["en"])
    info = CURRENCY_INFO.get(code, {})
    # Static localized name for every language (CLDR data), not just at
    # runtime: titles, descriptions, H1, facts and the article now ship in the
    # target language for crawlers and no-JS visitors alike.
    name = cur_name(code, lang)
    name_head = cap_first(name)
    cur_title = C.get("curTitle", CONTENT_UI["en"]["curTitle"]).replace("{name}", name_head).replace("{code}", code)
    cur_desc = C.get("curDesc", CONTENT_UI["en"]["curDesc"]).replace("{name}", name).replace("{code}", code)
    cur_title_attr = html_lib.escape(cur_title, quote=True)
    cur_desc_attr = html_lib.escape(cur_desc, quote=True)
    country = info.get("country", "")
    symbol = info.get("symbol", "")
    sub = info.get("sub", "")
    flag = info.get("flag", "🏳️")
    about = info.get("about",
        f"The {name} is one of the world currencies supported by Fxverter, the free online currency converter. "
        f"Fxverter shows live reference exchange rates for the {name} and 140 other currencies, sourced from "
        f"public central-bank data.")
    targets = [c for c in MAJOR if c != code]
    default_to = "USD" if code != "USD" else "EUR"

    # language-aware paths: /currencies/try/ (en) vs /zh/currencies/try/
    at_root = (lang == "en")
    dirpart = "" if at_root else f"{lang}/"
    # index only when this language has a complete, currency-specific article;
    # missing or partial translations remain available to visitors but noindexed
    article_data = currency_article_for(lang, code)
    indexed = currency_page_is_indexable(lang, code)
    # about section: English pages keep the hand-written blurb (for crawlers
    # and English readers); every other language uses its per-currency intro
    # when one exists (ABOUT_L10N), otherwise a localized generic template with
    # the localized currency name baked in; the runtime CLDR swap is now only a
    # belt-and-braces fallback for older cached pages.
    if at_root:
        about_html = f'<p class="about" itemprop="description">{about}</p>'
    elif ABOUT_L10N.get(lang, {}).get(code):
        about_html = f'<p class="about" itemprop="description">{ABOUT_L10N[lang][code]}</p>'
    else:
        about_txt = C["curAbout"].replace("{name}", html_lib.escape(name_head)).replace("{code}", code)
        about_html = f'<p class="about" itemprop="description">{about_txt}</p>'
    # "All currencies" nav: one up from /currencies/try/ or two up from /zh/currencies/try/
    up = "../" if at_root else "../../"
    home = BASE if at_root else BASE + f"{lang}/"
    canon = f"{BASE}{dirpart}currencies/{code.lower()}/"
    # hreflang alternates only among the indexed languages, and only on
    # pages that are themselves indexable
    if indexed:
        hreflangs = "\n".join(
            f'<link rel="alternate" hreflang="{l}" href="{BASE}{"" if l == "en" else l + "/"}currencies/{code.lower()}/">'
            for l in INDEXED_LANGS if code in indexed_currency_codes(l))
        hreflangs += f'\n<link rel="alternate" hreflang="x-default" href="{BASE}currencies/{code.lower()}/">'
    else:
        hreflangs = ""

    # minor-unit fact: per-language translation when available (SUB_L10N),
    # otherwise the original English value
    sub_display = SUB_L10N.get(code, {}).get(lang, sub)
    fact_defs = [("ISO", code), ("♦", symbol or "—"), ("🌍", cur_country(code, lang) or "—"), ("¢", sub_display or "—")]
    facts = "".join(
        f'<div class="fact"><div class="k">{k}</div><div class="v">{html_lib.escape(v)}</div></div>'
        for k, v in fact_defs if v and v != "—")

    # links to sibling currency pages: page sits at /currencies/<code>/ so a
    # sibling is always exactly one level up: ../usd/ — true for every language
    major_links = " ".join(
        f'<a href="../{c.lower()}/">{c}</a>'
        for c in MAJOR if c != code)
    # localized About/Privacy/Terms/Contact links (indexed languages only)
    trust_foot = trust_foot_html(lang, dirpart)

    # long-form article + FAQ: English articles come from CURRENCY_ARTICLES,
    # translations from ARTICLES_L10N[lang]; rendered on any indexed language
    # page that has a complete entry for this currency.
    article_html = ""
    faq_schema = ""
    if currency_article_is_complete(article_data) and lang in INDEXED_LANGS:
        A = article_data
        body = []
        for kind, text in A["sections"]:
            if kind == "h":
                body.append(f"<h2>{text}</h2>")
            elif kind == "li":
                if body and body[-1].endswith("</ul>"):
                    body[-1] = body[-1][:-len("</ul>")] + f"<li>{text}</li></ul>"
                else:
                    body.append(f"<ul><li>{text}</li></ul>")
            else:
                body.append(f"<p>{text}</p>")
        faq_items = "".join(
            f'\n  <details><summary>{q}</summary><p>{a}</p></details>'
            for q, a in A["faq"])
        article_html = ('<section class="cur-article">\n' + "\n".join(body)
                        + f'\n<h2>{TRUST_OVERRIDES.get("curFaq", {}).get(lang, C.get("curFaq", "Frequently asked questions"))}</h2>{faq_items}\n</section>')
        faq_schema = ('<script type="application/ld+json">\n'
                      + json.dumps({"@context": "https://schema.org", "@type": "FAQPage",
                                    "mainEntity": [{"@type": "Question", "name": q,
                                                    "acceptedAnswer": {"@type": "Answer", "text": a}}
                                                   for q, a in A["faq"]]},
                                   ensure_ascii=False)
                      + '\n</script>')

    # Do not publish a build date as an editorial update date.
    updstamp = ""

    # citation block: the currency's monetary authority plus the two public
    # datasets the converter itself relies on. Rendered with the long-form
    # article, on pages that are actually indexed.
    sources_html = ""
    if article_html:
        S = SOURCES_L10N.get(lang, SOURCES_L10N["en"])
        _src = []
        bank = CENTRAL_BANKS.get(code)
        if bank:
            _src.append(f'<li><a href="{html_lib.escape(bank[1], quote=True)}" rel="noopener">'
                        f'{html_lib.escape(S["bank"])}: {html_lib.escape(bank[0])}</a></li>')
        _src.append('<li><a href="https://www.ecb.europa.eu/stats/policy_and_exchange_rates/'
                    'euro_reference_exchange_rates/html/index.en.html" rel="noopener">'
                    'ECB euro reference rates</a> · <a href="https://frankfurter.dev/" rel="noopener">Frankfurter</a></li>')
        _src.append('<li><a href="https://www.bis.org/statistics/rpfx22.htm" rel="noopener">'
                    'BIS Triennial Central Bank Survey</a></li>')
        _about_label = TRUST_LABELS.get(lang, TRUST_LABELS["en"]).get("about", "About")
        _src.append(f'<li><a href="{BASE}{dirpart}about/">'
                    f'{html_lib.escape(_about_label)}</a></li>')
        sources_html = (f'<section class="cur-article cur-sources">\n'
                        f'<h2>{html_lib.escape(S["head"])}</h2>\n<ul>' + "".join(_src) + '</ul>\n</section>')

    # links to this currency's pair pages (rendered only where pair content exists)
    pair_links = ""
    if lang in PAIR_CONTENT:
        _pl = " ".join(
            f'<a href="../{f.lower()}-to-{t.lower()}/">{f} → {t}</a>'
            for f, t in PAIRS if code in (f, t) and pair_page_is_indexable(lang, f"{f}-{t}"))
        if _pl:
            pair_links = f'<div class="links" aria-label="Popular conversions">{_pl}</div>'

    breadcrumb = breadcrumb_schema([
        (C["backHome"], home),
        (C["allCurrencies"], f"{BASE}{dirpart}currencies/"),
        (f"{name} ({code})", None),
    ])

    # relative path back to the site root (for sw.js registration)
    root_up = "../../" if at_root else "../../../"
    tools = tools_bar(lang, f"currencies/{code.lower()}/", root_up)
    robots_line = robots_meta(indexed)
    # USD pages chart "1 USD → EUR" instead of the default "1 {code} → USD"
    chart_label = C["chartHead"].replace("{code}", code)
    if code == "USD":
        chart_label = chart_label.replace("→ USD", "→ EUR", 1)

    # trend chart only where Frankfurter/ECB history exists — shipping the
    # module on other currencies means a fetch that fails and an empty box
    if code in ECB_SET:
        chart_html = f'''<div class="chart-box" id="chartBox" hidden>
    <div class="chart-head">
      <span class="t">{chart_label}</span>
      <span class="chg" id="chg"></span>
      <span class="rng">
        <button type="button" class="rngbtn active" data-days="30" onclick="drawChart(30)">30D</button>
        <button type="button" class="rngbtn" data-days="90" onclick="drawChart(90)">90D</button>
      </span>
    </div>
    <svg class="spark" id="spark" viewBox="0 0 500 110" preserveAspectRatio="none" role="img" aria-label="{code} {C["rateHead"]} trend"></svg>
    <div class="d" id="chartRange"></div>
  </div>'''
    else:
        chart_html = ""

    page = f"""<!DOCTYPE html>
<html lang="{lang}"{' dir="rtl"' if lang in ('ar', 'fa') else ''}>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{html_lib.escape(cur_title)}</title>
<meta name="description" content="{cur_desc_attr}">
<link rel="canonical" href="{canon}">
{hreflangs}
{robots_line}
<meta name="theme-color" content="#0d0d14">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Ctext y='.9em' font-size='90'%3E💱%3C/text%3E%3C/svg%3E">
<link rel="manifest" href="{BASE}manifest.webmanifest">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Fxverter">
<meta property="og:url" content="{canon}">
<meta property="og:title" content="{cur_title_attr}">
<meta property="og:description" content="{cur_desc_attr}">
<meta property="og:image" content="{BASE}og-image.png">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "WebPage",
  "@id": "{canon}#page",
  "url": "{canon}",
  "name": {json.dumps(cur_title, ensure_ascii=False)},
  "description": {json.dumps(cur_desc, ensure_ascii=False)},
  "inLanguage": "{lang}",
  "isPartOf": {{"@type": "WebSite", "name": "Fxverter", "url": "{BASE}"}},
  "about": {{"@type": "Thing", "name": {json.dumps(name_head, ensure_ascii=False)}}}
}}
</script>
{faq_schema}
{breadcrumb}
{CUR_PAGE_CSS}
{THEME_HELPERS}
</head>
<body>
{tools}
<div class="home"><a href="{home}">{C["backHome"]}</a> · <a href="{up}">{C["allCurrencies"]}</a></div>
<main class="cur-card" itemscope itemtype="https://schema.org/Thing">
  <div class="cur-head">
    <div class="cur-flag" aria-hidden="true">{flag}</div>
    <div>
      <h1 itemprop="name">{html_lib.escape(name_head)} ({code})</h1>
      <div class="sub">{META.get(lang, META["en"])[0].split("|")[0].strip()}</div>
    </div>
  </div>
  <div class="facts">{facts}</div>
  {about_html}
  <h2>{C["convert"]} {code}</h2>
  <div class="ratebox">
    <input type="text" inputmode="decimal" id="amt" placeholder="{C["calcPlaceholder"]} {code}" oninput="calc(this.value)">
    <div class="out" id="out"></div>
    <div class="err" id="err">{C["errBox"]}</div>
    <div class="status" id="st">{C["loading"]}</div>
  </div>
  <h2>1 {code} {C["rateHead"]}</h2>
  {chart_html}
  <table aria-label="{code} {C["rateHead"]}">
    <thead><tr><th>{code}</th><th class="r">{C["allCurrencies"]}</th></tr></thead>
    <tbody id="rt"></tbody>
  </table>
  <div class="links" aria-label="Other currencies">{major_links}</div>
  {pair_links}
  {article_html}
  {sources_html}
  {updstamp}
</main>
{trust_foot}
<p class="disc">{C["disclaimer"]} · <a href="{home}">Fxverter</a></p>
{CUR_PAGE_JS.replace("{code}", code).replace("{sib}", "../").replace("{sym_js}", json.dumps(symbol)).replace("{targets_js}", json.dumps(targets)).replace("{to_js}", json.dumps(default_to)).replace("{loading}", json.dumps(C["loading"], ensure_ascii=False)).replace("{loaded}", json.dumps(C["ratesLoaded"], ensure_ascii=False)).replace("{fail}", json.dumps(C["ratesFail"], ensure_ascii=False)).replace("{has_chart}", "true" if code in ECB_SET else "false").replace("{trend_tpl}", json.dumps(C["chartTrend"], ensure_ascii=False))}
</body>
</html>"""
    return page


cur_dir = os.path.join("currencies")
os.makedirs(cur_dir, exist_ok=True)

def build_cur_index(lang="en"):
    C = CONTENT_UI.get(lang, CONTENT_UI["en"])
    at_root = (lang == "en")
    idx_items = "".join(
        f'<li><a href="{c.lower()}/">{c} — {html_lib.escape(cur_name(c, lang))}</a></li>'
        for c, n in CURRENCIES)
    # popular-pair links: only where this language has pair-page content
    pair_block = ""
    if lang in PAIR_CONTENT:
        _pl = " ".join(
            f'<a href="{f.lower()}-to-{t.lower()}/">{f} → {t}</a>' for f, t in PAIRS)
        pair_block = (f'<h2 style="margin-top:1.6rem">{PAIR_UI.get(lang, PAIR_UI["en"])["pairMorePairs"]}</h2>'
                      f'<div class="links" aria-label="Popular conversions">{_pl}</div>')
    home = BASE if at_root else BASE + f"{lang}/"
    up = "../" if at_root else "../../"
    indexed = currency_index_is_complete(lang)
    trust_foot = trust_foot_html(lang, "" if at_root else lang + "/")
    if indexed:
        hreflangs = "\n".join(
            f'<link rel="alternate" hreflang="{l}" href="{BASE}{"" if l == "en" else l + "/"}currencies/">'
            for l in INDEXED_LANGS if currency_index_is_complete(l))
        hreflangs += f'\n<link rel="alternate" hreflang="x-default" href="{BASE}currencies/">'
    else:
        hreflangs = ""
    return f"""<!DOCTYPE html>
<html lang="{lang}"{' dir="rtl"' if lang in ('ar', 'fa') else ''}>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{C["allCurrencies"]} (141) | Fxverter</title>
<meta name="description" content="{C.get("curIdxDesc", CONTENT_UI["en"]["curIdxDesc"])}">
<link rel="canonical" href="{BASE}{"" if at_root else lang + "/"}currencies/">
{hreflangs}
{robots_meta(indexed)}
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Ctext y='.9em' font-size='90'%3E💱%3C/text%3E%3C/svg%3E">
<meta name="theme-color" content="#0d0d14">
{CUR_PAGE_CSS}
{THEME_HELPERS}
{CF_BEACON}
</head>
<body>
{tools_bar(lang, "currencies/", "../" if at_root else "../../")}
<div class="home"><a href="{home}">{C["backHome"]}</a></div>
<main class="cur-card">
<h1>{C["allCurrencies"]}</h1>
<p class="about">{C["curLangIntro"]}</p>
<ul style="columns:2;-webkit-columns:2;gap:1.5rem;padding-left:1.2rem;font-size:0.85rem;line-height:1.9" aria-label="Currency list">
{idx_items}
</ul>
{pair_block}
</main>
{trust_foot}
</body>
</html>"""

for _lang in CONTENT_UI:
    ld = cur_dir if _lang == "en" else os.path.join(_lang, "currencies")
    os.makedirs(ld, exist_ok=True)
    write_text(os.path.join(ld, "index.html"), build_cur_index(_lang))

cur_pages = 0
for lang in CONTENT_UI:
    for code, en_name in CURRENCIES:
        d = os.path.join("currencies", code.lower()) if lang == "en" else os.path.join(lang, "currencies", code.lower())
        os.makedirs(d, exist_ok=True)
        write_text(os.path.join(d, "index.html"), build_currency_page(code, en_name, lang))
        cur_pages += 1

# ═══════════════════════════════════════════════════════
# PAIR PAGES (/currencies/usd-to-eur/) — one page per pair per language
# that has PAIR_CONTENT. A build-time snapshot rate (ECB/Frankfurter) fills
# the amount tables for crawlers; the converter itself always fetches live.
# ═══════════════════════════════════════════════════════

def _fmt_rate(v):
    if v >= 100:
        return f"{v:,.2f}"
    if v >= 1:
        return f"{v:.4f}"
    return f"{v:.6f}"

def _fmt_amt(v):
    if v >= 1000:
        return f"{v:,.0f}"
    if v >= 1:
        return f"{v:,.2f}"
    return f"{v:.4f}"

def fetch_static_rates():
    """One build-time snapshot of every pair's base currency from Frankfurter.
    All pilot pairs are ECB currencies; a failed fetch simply means the
    snapshot tables are skipped and the page relies on the live converter."""
    import urllib.request
    rates = {}
    rate_dates = {}
    for f in sorted({f for f, _t in PAIRS}):
        tos = sorted({t for ff, t in PAIRS if ff == f})
        try:
            req = urllib.request.Request(
                f"https://api.frankfurter.dev/v1/latest?from={f}&to={','.join(tos)}",
                headers={"User-Agent": "fxverter-build/1.0"})
            with urllib.request.urlopen(req, timeout=15) as r:
                data = json.loads(r.read().decode())
            if data.get("date"):
                rate_dates[f] = data["date"]
            for t, v in (data.get("rates") or {}).items():
                rates[(f, t)] = v
        except Exception:
            continue
    return rates, rate_dates


STATIC_RATES, STATIC_RATE_DATES = fetch_static_rates()

PAIR_AMTS = [1, 5, 10, 25, 50, 100, 500, 1000, 5000]

def build_pair_page(f, t, lang):
    key = f"{f}-{t}"
    PC = PAIR_CONTENT[lang][key]
    U = PAIR_UI.get(lang, PAIR_UI["en"])
    C = CONTENT_UI.get(lang, CONTENT_UI["en"])
    fname = cur_name(f, lang)
    tname = cur_name(t, lang)
    f_flag = CURRENCY_INFO.get(f, {}).get("flag", "🏳️")
    t_flag = CURRENCY_INFO.get(t, {}).get("flag", "🏳️")

    at_root = (lang == "en")
    dirpart = "" if at_root else f"{lang}/"
    home = BASE if at_root else BASE + f"{lang}/"
    canon = f"{BASE}{dirpart}currencies/{f.lower()}-to-{t.lower()}/"
    slug = f"{f.lower()}-to-{t.lower()}"
    indexed = pair_page_is_indexable(lang, key)
    if indexed:
        pair_langs = [l for l in INDEXED_LANGS if pair_page_is_indexable(l, key)]
        hreflangs = "\n".join(
            f'<link rel="alternate" hreflang="{l}" href="{BASE}{"" if l == "en" else l + "/"}currencies/{slug}/">'
            for l in pair_langs)
        hreflangs += f'\n<link rel="alternate" hreflang="x-default" href="{BASE}currencies/{slug}/">'
    else:
        hreflangs = ""

    rate = STATIC_RATES.get((f, t))
    rate_date = STATIC_RATE_DATES.get(f)
    snap = ""
    tables = ""
    if rate and rate_date:
        snap = (f'<p class="updstamp" style="margin:-0.5rem 0 1.2rem">1 {f} = {_fmt_rate(rate)} {t} · '
                f'{html_lib.escape(U["pairAsOf"].replace("{d}", rate_date))} · '
                f'<a href="https://www.ecb.europa.eu/stats/policy_and_exchange_rates/'
                f'euro_reference_exchange_rates/html/index.en.html" rel="noopener">ECB</a> · '
                f'<a href="https://frankfurter.dev/" rel="noopener">Frankfurter</a></p>')
        rows_f = "".join(
            f'<tr><td>{_fmt_amt(a)} {f}</td><td class="r">{_fmt_amt(a * rate)} {t}</td></tr>'
            for a in PAIR_AMTS)
        rows_t = "".join(
            f'<tr><td>{_fmt_amt(a)} {t}</td><td class="r">{_fmt_amt(a / rate)} {f}</td></tr>'
            for a in PAIR_AMTS)
        tables = (f'<h2>{html_lib.escape(U["pairAmounts"].replace("{f}", f).replace("{t}", t))}</h2>\n'
                  f'<table aria-label="{f} to {t}"><thead><tr><th>{f}</th><th class="r">{t}</th></tr></thead>'
                  f'<tbody>{rows_f}</tbody></table>\n'
                  f'<h2>{html_lib.escape(U["pairReverse"].replace("{f}", f).replace("{t}", t))}</h2>\n'
                  f'<table aria-label="{t} to {f}"><thead><tr><th>{t}</th><th class="r">{f}</th></tr></thead>'
                  f'<tbody>{rows_t}</tbody></table>')

    intro = "\n".join(f"<p>{p}</p>" for p in PC["intro"])
    faq_items = "".join(
        f'\n  <details><summary>{html_lib.escape(q, quote=False)}</summary><p>{html_lib.escape(a, quote=False)}</p></details>'
        for q, a in PC["faq"])
    faq_schema = ('<script type="application/ld+json">\n'
                  + json.dumps({"@context": "https://schema.org", "@type": "FAQPage",
                                "mainEntity": [{"@type": "Question", "name": q,
                                                "acceptedAnswer": {"@type": "Answer", "text": a}}
                                               for q, a in PC["faq"]]}, ensure_ascii=False)
                  + '\n</script>')

    cur_links = " ".join(
        f'<a href="../{c.lower()}/">{c}</a>' for c in (f, t))
    other_pairs = " ".join(
        f'<a href="../{ff.lower()}-to-{tt.lower()}/">{ff} → {tt}</a>'
        for ff, tt in PAIRS if (ff, tt) != (f, t))
    intro_head = U["pairIntroHead"].replace("{f}", fname).replace("{t}", tname)
    more_head = U.get("pairMorePairs", "More currency pairs")

    breadcrumb = breadcrumb_schema([
        (C["backHome"], home),
        (C["allCurrencies"], f"{BASE}{dirpart}currencies/"),
        (f"{f} to {t}", None),
    ])

    root_up = "../../" if at_root else "../../../"
    tools = tools_bar(lang, f"currencies/{slug}/", root_up)
    trust_foot = trust_foot_html(lang, dirpart)

    page_js = f"""<script>
const PF = {json.dumps(f)}, PT = {json.dumps(t)};
const NF = new Intl.NumberFormat(document.documentElement.lang || 'en', {{maximumFractionDigits: 4}});
let RATE = null;
function fmt(v){{ try {{ return NF.format(v); }} catch(e){{ return String(v); }} }}
function pairCalc(v){{
  const a = parseFloat(String(v).replace(/,/g, '.'));
  const out = document.getElementById('out');
  if (!isFinite(a) || !RATE) {{ out.textContent = ''; return; }}
  out.textContent = fmt(a) + ' ' + PF + ' = ' + fmt(a * RATE) + ' ' + PT;
}}
function pairRateLoaded(v, provider, date){{
  RATE = v;
  const st = document.getElementById('st');
  st.textContent = {json.dumps(C.get("ratesLoaded", ""))} + ' · ' + provider + (date ? ' · ' + date : '');
  const inp = document.getElementById('amt');
  if (inp && inp.value) pairCalc(inp.value);
}}
async function pairRate(){{
  const st = document.getElementById('st');
  try {{
    const r = await fetch('https://api.frankfurter.dev/v1/latest?from=' + PF + '&to=' + PT);
    const j = await r.json();
    if (j && j.rates && j.rates[PT]) {{ pairRateLoaded(j.rates[PT], 'Frankfurter', j.date || ''); return; }}
    throw 0;
  }} catch(e) {{
    try {{
      const r2 = await fetch('https://cdn.jsdelivr.net/npm/@fawazahmed0/currency-api@latest/v1/currencies/' + PF.toLowerCase() + '.min.json');
      const j2 = await r2.json();
      const v2 = j2 && j2[PF.toLowerCase()] && j2[PF.toLowerCase()][PT.toLowerCase()];
      if (v2) {{ pairRateLoaded(v2, 'Currency API', j2.date || ''); return; }}
      throw 0;
    }} catch(e2) {{
      try {{
        const r3 = await fetch('https://api.exchangerate-api.com/v4/latest/' + PF);
        const j3 = await r3.json();
        const v3 = j3 && j3.rates && j3.rates[PT];
        const date3 = j3 && j3.time_last_updated ? new Date(j3.time_last_updated * 1000).toISOString().slice(0, 10) : '';
        if (v3) {{ pairRateLoaded(v3, 'ExchangeRate-API', date3); return; }}
        throw 0;
      }} catch(e3) {{ st.textContent = {json.dumps(C.get("ratesFail", ""))}; }}
    }}
  }}
}}
pairRate();
</script>"""

    return f"""<!DOCTYPE html>
<html lang="{lang}"{' dir="rtl"' if lang in ('ar', 'fa') else ''}>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{html_lib.escape(PC["title"], quote=True)} | Fxverter</title>
<meta name="description" content="{html_lib.escape(PC["description"], quote=True)}">
<link rel="canonical" href="{canon}">
{hreflangs}
{robots_meta(indexed)}
<meta name="theme-color" content="#0d0d14">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Ctext y='.9em' font-size='90'%3E💱%3C/text%3E%3C/svg%3E">
<link rel="manifest" href="{BASE}manifest.webmanifest">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Fxverter">
<meta property="og:url" content="{canon}">
<meta property="og:title" content="{html_lib.escape(PC["title"], quote=True)}">
<meta property="og:description" content="{html_lib.escape(PC["description"], quote=True)}">
<meta property="og:image" content="{BASE}og-image.png">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">
{{
  "@context": "https://schema.org",
  "@type": "WebPage",
  "@id": "{canon}#page",
  "url": "{canon}",
  "name": "{html_lib.escape(PC["title"], quote=True)}",
  "description": "{html_lib.escape(PC["description"], quote=True)}",
  "inLanguage": "{lang}",
  "isPartOf": {{"@type": "WebSite", "name": "Fxverter", "url": "{BASE}"}},
  "about": [
    {{"@type": "Thing", "name": "{html_lib.escape(fname, quote=True)}"}},
    {{"@type": "Thing", "name": "{html_lib.escape(tname, quote=True)}"}}
  ]
}}
</script>
{faq_schema}
{breadcrumb}
{CUR_PAGE_CSS}
{THEME_HELPERS}
{CF_BEACON}
</head>
<body>
{tools}
<div class="home"><a href="{home}">{C["backHome"]}</a> · <a href="../">{C["allCurrencies"]}</a></div>
<main class="cur-card">
  <div class="cur-head">
    <div class="cur-flag" aria-hidden="true">{f_flag}{t_flag}</div>
    <div>
      <h1>{html_lib.escape(PC["h1"], quote=False)}</h1>
      <div class="sub" data-pf="{f}" data-pt="{t}">{html_lib.escape(fname, quote=True)} ({f}) → {html_lib.escape(tname, quote=True)} ({t})</div>
    </div>
  </div>
  <h2>{html_lib.escape(U["pairConvert"], quote=False)}</h2>
  <div class="ratebox">
    <input type="text" inputmode="decimal" id="amt" placeholder="{C["calcPlaceholder"]} {f}" oninput="pairCalc(this.value)">
    <div class="out" id="out"></div>
    <div class="status" id="st">{C["loading"]}</div>
  </div>
  <h2>{html_lib.escape(U["pairRateHead"], quote=False)}</h2>
  {snap}
  {tables}
  <h2>{html_lib.escape(intro_head, quote=False)}</h2>
  <section class="cur-article" style="border-top:none;padding-top:0;margin-top:0.4rem">
  {intro}
  </section>
  <section class="cur-article">
  <h2>{TRUST_OVERRIDES.get("curFaq", {}).get(lang, C.get("curFaq", "Frequently asked questions"))}</h2>{faq_items}
  </section>
  <h2>{html_lib.escape(U["pairCurLinks"], quote=False)}</h2>
  <div class="links" aria-label="Currency pages">{cur_links}</div>
  <h2>{html_lib.escape(more_head, quote=False)}</h2>
  <div class="links" aria-label="Other pairs">{other_pairs}</div>
</main>
{trust_foot}
<p class="disc">{C["disclaimer"]} · <a href="{home}">Fxverter</a></p>
{page_js}
</body>
</html>"""


pair_pages_count = 0
for _plang in sorted(PAIR_CONTENT):
    for _pf, _pt in PAIRS:
        if f"{_pf}-{_pt}" not in PAIR_CONTENT[_plang]:
            continue
        _pd = os.path.join("currencies", f"{_pf.lower()}-to-{_pt.lower()}") if _plang == "en" \
            else os.path.join(_plang, "currencies", f"{_pf.lower()}-to-{_pt.lower()}")
        os.makedirs(_pd, exist_ok=True)
        write_text(os.path.join(_pd, "index.html"), build_pair_page(_pf, _pt, _plang))
        pair_pages_count += 1
print(f"generated {pair_pages_count} pair pages")

# ── guides: canonical English markdown + localized article modules ──
GUIDE_CSS = CUR_PAGE_CSS
guides_dir = "guides"
guide_entries = []
if os.path.isdir(guides_dir):
    md_files = sorted(f for f in os.listdir(guides_dir) if f.endswith(".md"))
    for mf in md_files:
        raw = open(os.path.join(guides_dir, mf), encoding="utf-8").read()
        parts = raw.split("---", 2)
        meta = {}
        body = raw
        if len(parts) == 3:
            for line in parts[1].strip().split("\n"):
                if ":" in line:
                    k, _, v = line.partition(":")
                    meta[k.strip()] = v.strip()
            body = parts[2]
        slug = meta.get("slug", os.path.splitext(mf)[0])
        title = meta.get("title", slug.replace("-", " ").title())
        desc = meta.get("description", body.strip()[:150])
        sections = []
        for block in re.split(r"\n\s*\n", body.strip()):
            lines = block.split("\n")
            if lines[0].startswith("## "):
                sections.append(("h", lines[0][3:].strip()))
                sections.extend(("p", line.strip()) for line in lines[1:] if line.strip())
            elif lines[0].startswith("- "):
                sections.extend(("li", line[2:].strip()) for line in lines if line.startswith("- "))
            else:
                text = "<br>".join(line.strip() for line in lines if line.strip())
                sections.append(("p", text))
        guide_entries.append({"slug": slug, "title": title, "description": desc, "sections": sections})


def guide_content_metrics(content):
    sections = content.get("sections") if isinstance(content, dict) else None
    if not isinstance(sections, list):
        return 0, 0, 0
    headings = sum(1 for item in sections if isinstance(item, (tuple, list)) and len(item) == 2
                   and item[0] == "h" and _has_text(item[1]))
    prose_items = [item[1] for item in sections if isinstance(item, (tuple, list)) and len(item) == 2
                   and item[0] in ("p", "li") and _has_text(item[1])]
    body_chars = sum(len(re.sub(r"\s+", "", text)) for text in prose_items)
    return headings, len(prose_items), body_chars


def guide_content_is_complete(content):
    if not isinstance(content, dict) or not content.get("title") or not content.get("description"):
        return False
    headings, prose, _body_chars = guide_content_metrics(content)
    return headings >= 3 and prose >= 5


def guide_translation_is_complete(lang, slug):
    if lang == "en":
        return any(entry["slug"] == slug and guide_content_is_complete(entry) for entry in guide_entries)
    translated = GUIDE_L10N.get(lang, {}).get(slug)
    if not guide_content_is_complete(translated):
        return False
    reference = next((entry for entry in guide_entries if entry["slug"] == slug), None)
    if not reference:
        return False
    ref_headings, ref_prose, ref_chars = guide_content_metrics(reference)
    headings, prose, body_chars = guide_content_metrics(translated)
    # Keep materially abbreviated translations available to visitors, but do
    # not signal them as complete indexed equivalents of the English guide.
    if headings < max(3, int(ref_headings * 0.75 + 0.999)):
        return False
    if prose < max(5, int(ref_prose * 0.6 + 0.999)):
        return False
    min_body_ratio = 0.3 if lang == "zh" else 0.45
    return body_chars >= max(500, int(ref_chars * min_body_ratio))


def guide_language_is_complete(lang):
    if lang not in INDEXED_LANGS or not guide_entries:
        return False
    return lang == "en" or all(guide_translation_is_complete(lang, entry["slug"]) for entry in guide_entries)


def _guide_html(sections):
    def inline(text):
        escaped = "<br>".join(html_lib.escape(part, quote=False) for part in text.split("<br>"))
        escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
        # markdown links, restricted to http(s) and site-relative targets so a
        # guide file can cite primary sources without allowing javascript: URLs
        def _link(m):
            label, href = m.group(1), m.group(2)
            if not (href.startswith("https://") or href.startswith("http://") or href.startswith("/")):
                return m.group(0)
            return f'<a href="{href}" rel="noopener">{label}</a>'
        return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", _link, escaped)

    rendered = []
    for kind, text in sections:
        content = inline(text)
        if kind == "h":
            rendered.append(f"<h2>{content}</h2>")
        elif kind == "li":
            if not rendered or not rendered[-1].startswith("<ul>"):
                rendered.append("<ul></ul>")
            rendered[-1] = rendered[-1][:-5] + f"<li>{content}</li></ul>"
        else:
            rendered.append(f"<p>{content}</p>")
    return "\n".join(rendered)


def _guide_page(slug, lang, title, desc, sections):
    localized = lang != "en"
    C = CONTENT_UI.get(lang, CONTENT_UI["en"])
    prefix = "" if lang == "en" else f"{lang}/"
    url = f"{BASE}{prefix}guides/{slug}/"
    home = BASE if lang == "en" else f"{BASE}{lang}/"
    all_guides = f"{BASE}{prefix}guides/"
    indexed = lang in INDEXED_LANGS and guide_translation_is_complete(lang, slug)
    title_attr = html_lib.escape(title, quote=True)
    desc_attr = html_lib.escape(desc, quote=True)
    article_data = json.dumps({
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": title,
        "description": desc,
        "author": {"@type": "Person", "name": "Seyyid Kadir"},
        "publisher": {"@type": "Organization", "name": "Fxverter", "url": BASE},
        "mainEntityOfPage": url,
    }, ensure_ascii=False).replace("</", "<\\\\/")
    lang_links = "\n".join(
        f'<link rel="alternate" hreflang="{l}" href="{BASE}{"" if l == "en" else l + "/"}guides/{slug}/">'
        for l in INDEXED_LANGS if guide_translation_is_complete(l, slug))
    if lang_links:
        lang_links += f'\n<link rel="alternate" hreflang="x-default" href="{BASE}guides/{slug}/">'
    breadcrumb = breadcrumb_schema([
        (C["backHome"], home),
        (C["allGuides"], all_guides),
        (title, None),
    ])
    return f"""<!DOCTYPE html>
<html lang="{lang}"{' dir="rtl"' if lang in ('ar', 'fa') else ''}>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title_attr} | Fxverter</title>
<meta name="description" content="{desc_attr}">
<link rel="canonical" href="{url}">
{lang_links}
{robots_meta(indexed)}
<script type="application/ld+json">{article_data}</script>
{breadcrumb}
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Ctext y='.9em' font-size='90'%3E💱%3C/text%3E%3C/svg%3E">
<meta name="theme-color" content="#0d0d14">
{GUIDE_CSS}
{THEME_HELPERS}
{CF_BEACON}
</head>
<body>
{tools_bar(lang, f"guides/{slug}/", "../../../" if localized else "../../", LANG_ORDER)}
<div class="home"><a href="{home}">{C["backHome"]}</a> · <a href="{all_guides}">{C["allGuides"]}</a></div>
<main class="cur-card">
<h1>{title_attr}</h1>
<article class="about" style="font-size:0.92rem;color:var(--text)">
{_guide_html(sections)}
</article>
</main>
<p class="disc">© 2026 Fxverter · <a href="{home}">{C["backHome"]}</a></p>
</body>
</html>"""


def build_guides_index(lang):
    C = CONTENT_UI.get(lang, CONTENT_UI["en"])
    prefix = "" if lang == "en" else f"{lang}/"
    home = BASE if lang == "en" else BASE + f"{lang}/"
    items = []
    for entry in guide_entries:
        translated = GUIDE_L10N.get(lang, {}).get(entry["slug"], {})
        title = translated.get("title", entry["title"])
        desc = translated.get("description", entry["description"])
        article_lang = lang if translated else "en"
        article_prefix = prefix if translated else ""
        items.append(
            f'<li><a href="{BASE}{article_prefix}guides/{entry["slug"]}/" lang="{article_lang}">{html_lib.escape(title)}</a><br>'
            f'<span style="color:var(--muted);font-size:0.75rem" lang="{article_lang}">{html_lib.escape(desc[:110])}</span></li>')
    items_html = "".join(items) or f'<li style="color:var(--muted)">{C["guidesEmpty"]}</li>'
    indexed = guide_language_is_complete(lang)
    if indexed:
        hreflangs = "\n".join(
            f'<link rel="alternate" hreflang="{l}" href="{BASE}{"" if l == "en" else l + "/"}guides/>'
            for l in INDEXED_LANGS if guide_language_is_complete(l))

        hreflangs += f'\n<link rel="alternate" hreflang="x-default" href="{BASE}guides/">'
    else:
        hreflangs = ""
    return f"""<!DOCTYPE html>
<html lang="{lang}"{' dir="rtl"' if lang in ('ar', 'fa') else ''}>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{C["allGuides"]} | Fxverter</title>
<meta name="description" content="{C["guidesIntro"]}">
<link rel="canonical" href="{BASE}{prefix}guides/">
{hreflangs}
{robots_meta(indexed)}
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Ctext y='.9em' font-size='90'%3E💱%3C/text%3E%3C/svg%3E">
<meta name="theme-color" content="#0d0d14">
{CUR_PAGE_CSS}
{THEME_HELPERS}
{CF_BEACON}
</head>
<body>
{tools_bar(lang, "guides/", "../" if lang == "en" else "../../")}
<div class="home"><a href="{home}">{C["backHome"]}</a></div>
<main class="cur-card">
<h1>{C["allGuides"]}</h1>
<p class="about">{C["guidesIntro"]}</p>
<ul style="padding-left:1.2rem;font-size:0.88rem;line-height:2.2">
{items_html}
</ul>
</main>
{trust_foot_html(lang, prefix)}
</body>
</html>"""


for _entry in guide_entries:
    # translated articles are generated for every language that has one;
    # English canonical pages exist for all slugs
    for _lang in ["en"] + LANG_ORDER:
        _translated = GUIDE_L10N.get(_lang, {}).get(_entry["slug"])
        if _lang != "en" and not _translated:
            continue
        _content = _translated or _entry
        _dir = os.path.join("guides", _entry["slug"]) if _lang == "en" else os.path.join(_lang, "guides", _entry["slug"])
        os.makedirs(_dir, exist_ok=True)
        write_text(os.path.join(_dir, "index.html"), _guide_page(_entry["slug"], _lang, _content["title"], _content["description"], _content["sections"]))

for _lang in CONTENT_UI:
    _dir = "guides" if _lang == "en" else os.path.join(_lang, "guides")
    os.makedirs(_dir, exist_ok=True)
    write_text(os.path.join(_dir, "index.html"), build_guides_index(_lang))

# ═══════════════════════════════════════════════════════
# SUPPORT PAGE (/support/) — Creem.io checkout tiers + supporters wall.
# ═══════════════════════════════════════════════════════

def build_support_page(lang="en"):
    C = CONTENT_UI.get(lang, CONTENT_UI["en"])
    at_root = (lang == "en")
    home = BASE if at_root else BASE + f"{lang}/"
    canon = f"{BASE}support/" if at_root else f"{BASE}{lang}/support/"
    indexed = lang in INDEXED_LANGS
    if indexed:
        hreflangs = "\n".join(
            f'<link rel="alternate" hreflang="{l}" href="{BASE}{"" if l == "en" else l + "/"}support/">'
            for l in INDEXED_LANGS)
        hreflangs += f'\n<link rel="alternate" hreflang="x-default" href="{BASE}support/">'
    else:
        hreflangs = ""
    # indexed languages drop the outdated "no ads" claim (advertising is
    # coming; the Privacy Policy now discloses it)
    intro = TRUST_OVERRIDES["supportIntro"].get(lang, C["supportIntro"]) if indexed else C["supportIntro"]
    sup_desc = TRUST_OVERRIDES["supportDesc"].get(lang, C.get("supportDesc", CONTENT_UI["en"]["supportDesc"])) if indexed \
        else C.get("supportDesc", CONTENT_UI["en"]["supportDesc"])
    # "Buy us a Coke" sponsorship theme for indexed languages; tier URLs stay
    # empty until the Creem checkout links are pasted into trust_l10n.py
    ov = TRUST_OVERRIDES.get("support", {}).get(lang) if indexed else None
    headline = ov["headline"] if ov else "♥ Fxverter"
    choose_label = ov["choose"] if ov else C["supportChoose"]
    perk_html = f'<p class="about" style="font-size:0.78rem">{ov["perk"]}</p>' if ov else ""
    tiers_def = ov["tiers"] if ov else SUPPORT_TIERS
    pending_note = ov["note"] if ov and any(not u for _n, _a, u in ov["tiers"]) else ""
    if tiers_def:
        tiers_html = "".join(
            (f'<a class="tier" href="{url}" target="_blank" rel="noopener"><span class="tier-name">{name}</span><span class="tier-amt">{amt}</span></a>'
             if url else
             f'<div class="tier"><span class="tier-name">{name}</span><span class="tier-amt">{amt}</span></div>')
            for name, amt, url in tiers_def)
    else:
        tiers_html = f'<p class="about" style="color:var(--muted)">{C["supportComing"]}</p>'
    if pending_note:
        tiers_html += f'<p class="about" style="color:var(--muted);font-size:0.78rem">{pending_note}</p>'
    if SUPPORTERS:
        wall = "".join(
            f'<div class="sup-card"><b>{s["name"]}</b><span class="tier-tag">{s.get("tier","")}</span>'
            + (f'<p class="sup-msg">“{s["message"]}”</p>' if s.get("message") else "")
            + '</div>'
            for s in SUPPORTERS)
        wall_html = f'<h2>{C["supportThanks"]}</h2><div class="sup-wall">{wall}</div>'
    elif SUPPORTERS_API:
        # live wall via API, no static supporters yet: empty container for JS
        wall_html = f'<h2>{C["supportThanks"]}</h2><div class="sup-wall" id="supWall"></div><p class="about">{C["supportFirst"]}</p>'
    else:
        wall_html = f'<p class="about">{C["supportFirst"]}</p>'
    # optional live supporters wall + claim form (see creem-worker.js):
    # payments reach the list automatically once SUPPORTERS_API is wired up
    api_js = ""
    claim_html = ""
    if SUPPORTERS_API and ov and ov.get("claim"):
        K = ov["claim"]
        wall_id_attr = ' id="supWall"'
        wall_html = wall_html.replace('<div class="sup-wall">', f'<div class="sup-wall"{wall_id_attr}>')
        api_js = f'''<script>
(function () {{
  var box = document.getElementById('supWall');
  if (!box) return;
  var ANON = {json.dumps(K["anonLabel"], ensure_ascii=False)};
  fetch({json.dumps(SUPPORTERS_API)}).then(function (r) {{ if (!r.ok) throw 0; return r.json(); }}).then(function (list) {{
    if (!Array.isArray(list) || !list.length) return;
    box.innerHTML = '';
    list.forEach(function (s) {{
      var card = document.createElement('div'); card.className = 'sup-card';
      var b = document.createElement('b'); b.textContent = s.name || ANON; card.appendChild(b);
      if (s.tier) {{ var t = document.createElement('span'); t.className = 'tier-tag'; t.textContent = s.tier; card.appendChild(t); }}
      if (s.message) {{ var p = document.createElement('p'); p.className = 'sup-msg'; p.textContent = '\\u201C' + s.message + '\\u201D'; card.appendChild(p); }}
      box.appendChild(card);
    }});
  }}).catch(function () {{}});
}})();
</script>'''
        claim_html = f'''
<h2 style="margin-top:1.2rem">{K["title"]}</h2>
<div class="fb-panel open" style="margin-bottom:0">
<form id="fxClaimForm" onsubmit="fxClaim(event); return false;">
  <input type="text" name="displayName" maxlength="40" autocomplete="off" placeholder="{K["name"]}">
  <input type="text" name="message" maxlength="120" autocomplete="off" placeholder="{K["message"]}">
  <input type="email" name="email" maxlength="80" placeholder="{K["email"]}">
  <label style="display:flex;gap:0.4rem;align-items:center;font-size:0.75rem;color:var(--muted2);margin-bottom:0.55rem"><input type="checkbox" name="anonymous" style="width:auto">{K["anon"]}</label>
  <div class="fb-err" id="fxClaimErr"></div>
  <button type="submit" id="fxClaimBtn">{K["send"]}</button>
</form>
<div class="fb-ok" id="fxClaimOk" style="display:none">{K["ok"]}</div>
</div>
<script>
function fxClaim(ev) {{
  ev.preventDefault();
  var f = document.getElementById('fxClaimForm');
  var err = document.getElementById('fxClaimErr');
  if (!f.email.value.trim()) {{ err.style.display = 'block'; err.textContent = {json.dumps(K["needEmail"], ensure_ascii=False)}; return false; }}
  err.style.display = 'none';
  var btn = document.getElementById('fxClaimBtn');
  btn.disabled = true;
  fetch({json.dumps(SUPPORTERS_API.rstrip("/") + "/claim")}, {{
    method: 'POST',
    headers: {{ 'Content-Type': 'application/json' }},
    body: JSON.stringify({{
      email: f.email.value.trim(),
      displayName: f.displayName.value.trim(),
      message: f.message.value.trim(),
      anonymous: f.anonymous.checked
    }})
  }}).then(function (r) {{
    return r.json().then(function (j) {{ if (!r.ok || !j.ok) throw new Error(j.error || 'fail'); }});
  }}).then(function () {{
    f.style.display = 'none';
    document.getElementById('fxClaimOk').style.display = 'block';
  }}).catch(function (e) {{
    err.style.display = 'block';
    err.textContent = (e && e.message === 'no-paid-order') ? {json.dumps(K["nopaid"], ensure_ascii=False)} : {json.dumps(K["fail"], ensure_ascii=False)};
    btn.disabled = false;
  }});
  return false;
}}
</script>'''
    return f"""<!DOCTYPE html>
<html lang="{lang}"{' dir="rtl"' if lang in ('ar', 'fa') else ''}>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{UI.get(lang, UI["en"])["supportTitle"]} | Fxverter</title>
<meta name="description" content="{sup_desc}">
<link rel="canonical" href="{canon}">
{hreflangs}
{robots_meta(indexed)}
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Ctext y='.9em' font-size='90'%3E💱%3C/text%3E%3C/svg%3E">
<meta name="theme-color" content="#0d0d14">
<meta property="og:title" content="Support Fxverter">
<meta property="og:description" content="{sup_desc}">
<meta property="og:image" content="{BASE}og-image.png">
{CUR_PAGE_CSS}
<style>
.tier{{display:flex;justify-content:space-between;align-items:center;gap:1rem;background:var(--surface2);border:1px solid var(--border);border-radius:14px;padding:0.9rem 1.1rem;margin-bottom:0.55rem;text-decoration:none;color:var(--text);transition:all .15s}}
.tier:hover{{border-color:var(--teal);color:var(--teal)}}
.tier-name{{font-family:var(--syne);font-weight:700}}
.tier-amt{{color:var(--teal);font-weight:700;font-family:var(--syne)}}
h2{{font-family:var(--syne);font-size:1rem;font-weight:700;margin:1.4rem 0 0.6rem}}
.sup-wall{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:0.55rem}}
.sup-card{{background:var(--surface2);border:1px solid var(--border);border-radius:12px;padding:0.7rem 0.9rem;font-size:0.82rem}}
.sup-card b{{color:var(--text)}}
.tier-tag{{margin-left:0.5rem;color:var(--teal);font-size:0.72rem}}
.sup-msg{{margin-top:0.35rem;color:var(--muted2);font-style:italic}}
.contact{{background:var(--surface2);border:1px solid var(--border);border-radius:14px;padding:0.9rem 1.1rem;margin-top:0.55rem;font-size:0.85rem;color:var(--muted2)}}
.contact a{{color:var(--teal);font-family:var(--syne);font-weight:700;text-decoration:none;word-break:break-all}}
.contact a:hover{{text-decoration:underline}}
@media(max-width:480px){{.sup-wall{{grid-template-columns:1fr}}}}
</style>
{THEME_HELPERS}
{CF_BEACON}
</head>
<body>
{tools_bar(lang, "support/", "../" if at_root else "../../")}
<div class="home"><a href="{home}">{C["backHome"]}</a></div>
<main class="cur-card">
<h1>{headline}</h1>
<p class="about">{intro}</p>
<h2>{choose_label}</h2>
{perk_html}
{tiers_html}
{wall_html}
{claim_html}
<h2>{C["contactTitle"]}</h2>
<div class="contact">
  <a id="fxMail" href="#" data-u="hello" data-d="fxverter.com" rel="noopener"></a>
  <script>document.getElementById('fxMail').href='mailto:'+document.getElementById('fxMail').dataset.u+'@'+document.getElementById('fxMail').dataset.d;document.getElementById('fxMail').textContent=document.getElementById('fxMail').dataset.u+'@'+document.getElementById('fxMail').dataset.d;</script>
</div>
<p class="disc" style="margin-top:1.2rem">{C["supportPrivacyNote"]}</p>
</main>
{trust_foot_html(lang, "" if at_root else lang + "/")}
</body>
</html>"""

for _lang in CONTENT_UI:
    d = "support" if _lang == "en" else os.path.join(_lang, "support")
    os.makedirs(d, exist_ok=True)
    write_text(os.path.join(d, "index.html"), build_support_page(_lang))

# ═══════════════════════════════════════════════════════
# TRUST PAGES (/about/ /privacy/ /terms/ /contact/) — built
# for the indexed languages; English lives at the site root.
# Content: content/trust_l10n.py.
# ═══════════════════════════════════════════════════════

def build_trust_page(lang, key):
    T = TRUST[lang][key]
    at_root = (lang == "en")
    dirpart = "" if at_root else f"{lang}/"
    home = BASE if at_root else BASE + f"{lang}/"
    canon = f"{BASE}{dirpart}{key}/"
    hreflangs = ""
    if key != "feedback" and lang in TRUST_INDEXED_LANGS:
        hreflangs = "\n".join(
            f'<link rel="alternate" hreflang="{l}" href="{BASE}{"" if l == "en" else l + "/"}{key}/">'
            for l in TRUST_INDEXED_LANGS)
        hreflangs += f'\n<link rel="alternate" hreflang="x-default" href="{BASE}{key}/">'
    body = []
    for kind, text in T["sections"]:
        if kind == "h":
            body.append(f"<h2>{text}</h2>")
        elif kind == "li":
            if body and body[-1].endswith("</ul>"):
                body[-1] = body[-1][:-len("</ul>")] + f"<li>{text}</li></ul>"
            else:
                body.append(f"<ul><li>{text}</li></ul>")
        else:
            body.append(f"<p>{text}</p>")
    content_html = "\n".join(body)
    # the feedback page renders a visible splitforms form below the intro
    form_html = ""
    if key == "feedback":
        F = T["form"]
        form_html = f'''
<div class="fb-panel open" style="margin-top:1.2rem">
<form id="fxFeedbackForm" onsubmit="fxSubmitFeedback(event); return false;">
  <input type="text" name="name" maxlength="60" autocomplete="off" placeholder="{F["name"]}">
  <input type="email" name="email" maxlength="80" placeholder="{F["email"]}">
  <textarea name="message" rows="5" maxlength="1000" placeholder="{F["message"]}"></textarea>
  <input type="checkbox" name="botcheck" style="display:none" tabindex="-1" autocomplete="off">
  <div class="fb-err" id="fxFbErr"></div>
  <button type="submit" id="fxFbBtn">{F["send"]}</button>
</form>
<div class="fb-ok" id="fxFbOk" style="display:none">{F["ok"]}</div>
</div>
<script>
function fxSubmitFeedback(ev) {{
  ev.preventDefault();
  var f = document.getElementById('fxFeedbackForm');
  var err = document.getElementById('fxFbErr');
  var msg = f.message.value.trim();
  if (!msg) {{ err.style.display = 'block'; err.textContent = {json.dumps(F["empty"], ensure_ascii=False)}; return false; }}
  err.style.display = 'none';
  var btn = document.getElementById('fxFbBtn');
  btn.disabled = true;
  fetch('https://splitforms.com/api/submit', {{
    method: 'POST',
    headers: {{ 'Content-Type': 'application/json', Accept: 'application/json' }},
    body: JSON.stringify({{
      access_key: '99f9b5e09c4b43b3a7eef1f22ff09722',
      subject: 'Fxverter feedback',
      name: f.name.value.trim() || 'anonymous',
      email: f.email.value.trim(),
      message: msg
    }})
  }}).then(function (r) {{
    if (!r.ok) throw new Error('HTTP ' + r.status);
    f.style.display = 'none';
    document.getElementById('fxFbOk').style.display = 'block';
  }}).catch(function () {{
    err.style.display = 'block';
    err.textContent = {json.dumps(F["fail"], ensure_ascii=False)};
    btn.disabled = false;
  }});
  return false;
}}
</script>'''
    L = TRUST_LABELS[lang]
    cross = "".join(
        f'<a href="{BASE}{dirpart}{p}/">{L[p]}</a>'
        for p in TRUST_PAGES if p != key)
    tools = tools_bar(lang, f"{key}/", "../" if at_root else "../../", lang_filter=LANG_ORDER)
    C = CONTENT_UI.get(lang, CONTENT_UI["en"])
    h1 = T["title"].split(" | ")[0]
    return f"""<!DOCTYPE html>
<html lang="{lang}"{' dir="rtl"' if lang in ('ar', 'fa') else ''}>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{T["title"]}</title>
<meta name="description" content="{T["desc"]}">
<link rel="canonical" href="{canon}">
{hreflangs}
{robots_meta(lang in TRUST_INDEXED_LANGS and key != "feedback")}
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Ctext y='.9em' font-size='90'%3E💱%3C/text%3E%3C/svg%3E">
<meta name="theme-color" content="#0d0d14">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Fxverter">
<meta property="og:url" content="{canon}">
<meta property="og:title" content="{T["title"]}">
<meta property="og:description" content="{T["desc"]}">
{CUR_PAGE_CSS}
{THEME_HELPERS}
{CF_BEACON}
</head>
<body>
{tools}
<div class="home"><a href="{home}">{C["backHome"]}</a></div>
<main class="cur-card">
<h1>{h1}</h1>
<article class="about" style="font-size:0.92rem;color:var(--text);line-height:1.75">
{content_html}
</article>
{form_html}
<p class="trust-links" style="margin-top:1.4rem">{cross}</p>
</main>
<p class="disc">© 2026 Fxverter · <a href="{home}">{C["backHome"]}</a></p>
</body>
</html>"""

# trust pages exist in every language that has translations (22 more via
# content/trust_l10n_<lang>.py); only the indexed languages are crawlable
for _lang in TRUST:
    for _key in TRUST_PAGES:
        d = _key if _lang == "en" else os.path.join(_lang, _key)
        os.makedirs(d, exist_ok=True)
        write_text(os.path.join(d, "index.html"), build_trust_page(_lang, _key))
print(f"generated trust pages for {len(TRUST)} languages x {len(TRUST_PAGES)}")

# inject the Cloudflare beacon into every generated currency / guide page
def add_beacon(path):
    p = os.path.join(path, "index.html")
    if not os.path.exists(p):
        return
    t = open(p, encoding="utf-8").read()
    if "cloudflareinsights" not in t:
        t = t.replace("</head>", CF_BEACON + "\n</head>", 1)
        write_text(p, t)

for code, _ in CURRENCIES:
    add_beacon(os.path.join("currencies", code.lower()))
add_beacon("currencies")
for _entry in guide_entries:
    add_beacon(os.path.join("guides", _entry["slug"]))
    for _lang in INDEXED_LANGS:
        if _lang != "en" and _entry["slug"] in GUIDE_L10N.get(_lang, {}):
            add_beacon(os.path.join(_lang, "guides", _entry["slug"]))
add_beacon("guides")
for _lang in CONTENT_UI:
    if _lang != "en":
        add_beacon(os.path.join(_lang, "guides"))

# sitemap: indexed pages only — root + indexed language homes + indexed
# currencies (in every indexed language) + pair pages + guides + support +
# trust pages. Everything else is served but noindexed and deliberately left
# out here. lastmod is derived from the mtime of the source files that feed
# each section, so it only moves when the content actually changed.

import glob as _glob

def _sec_date(*paths):
    ds = [datetime.date.fromtimestamp(os.path.getmtime(p)) for p in paths if os.path.exists(p)]
    return max(ds).isoformat() if ds else BUILD_DATE

_home_lastmod = _sec_date("index.html", "page_content.py",
                          os.path.join("content", "ui_strings.py"),
                          os.path.join("content", "content_ui.py"))
_cur_lastmod = _sec_date(os.path.join("content", "currencies.py"),
                         *_glob.glob(os.path.join("content", "currency_articles*.py")),
                         os.path.join("content", "about_l10n.py"),
                         os.path.join("content", "sub_l10n.py"))
_guide_lastmod = _sec_date(*_glob.glob(os.path.join("guides", "*.md")),
                           *_glob.glob(os.path.join("content", "guide_articles*.py")))
_pair_lastmod = _sec_date(*_glob.glob(os.path.join("content", "pair_pages*.py")))
_trust_lastmod = _sec_date(*_glob.glob(os.path.join("content", "trust_l10n*.py")),
                           os.path.join("content", "supporters.py"))

def _u(loc, priority, changefreq="weekly", lastmod=None):
    lm = lastmod or BUILD_DATE
    return f"""  <url>
    <loc>{loc}</loc>
    <lastmod>{lm}</lastmod>
    <changefreq>{changefreq}</changefreq>
    <priority>{priority}</priority>
  </url>"""

known_codes = {c for c, _n in CURRENCIES}
_missing = set(INDEXED_CURRENCIES) - known_codes
if _missing:
    raise SystemExit(f"INDEXED_CURRENCIES contains unknown codes: {sorted(_missing)}")
indexed_cur = [c for c, _n in CURRENCIES if c in INDEXED_CURRENCIES]

urls = [_u(BASE, "1.0", lastmod=_home_lastmod)]
for c in INDEXED_LANGS:
    if c != "en":
        urls.append(_u(f"{BASE}{c}/", "0.9", lastmod=_home_lastmod))
if currency_index_is_complete("en"):
    urls.append(_u(f"{BASE}currencies/", "0.8", lastmod=_cur_lastmod))
for code in indexed_currency_codes("en"):
    urls.append(_u(f"{BASE}currencies/{code.lower()}/", "0.7", lastmod=_cur_lastmod))
for l in INDEXED_LANGS:
    if l == "en":
        continue
    if currency_index_is_complete(l):
        urls.append(_u(f"{BASE}{l}/currencies/", "0.6", lastmod=_cur_lastmod))
    for code in indexed_currency_codes(l):
        urls.append(_u(f"{BASE}{l}/currencies/{code.lower()}/", "0.6", lastmod=_cur_lastmod))
# currency pair pages, English canonical + languages with complete translated content
for _pf, _pt in PAIRS:
    _pkey = f"{_pf}-{_pt}"
    if pair_page_is_indexable("en", _pkey):
        urls.append(_u(f"{BASE}currencies/{_pf.lower()}-to-{_pt.lower()}/", "0.6", "monthly", _pair_lastmod))
    for l in INDEXED_LANGS:
        if l != "en" and pair_page_is_indexable(l, _pkey):
            urls.append(_u(f"{BASE}{l}/currencies/{_pf.lower()}-to-{_pt.lower()}/", "0.5", "monthly", _pair_lastmod))
# localized guide indexes and translated articles + English canonical pages
for l in INDEXED_LANGS:
    if l != "en" and guide_language_is_complete(l):
        urls.append(_u(f"{BASE}{l}/guides/", "0.5", "monthly", _guide_lastmod))
if guide_language_is_complete("en"):
    urls.append(_u(f"{BASE}guides/", "0.5", "monthly", _guide_lastmod))
for _entry in guide_entries:
    slug = _entry["slug"]
    if guide_translation_is_complete("en", slug):
        urls.append(_u(f"{BASE}guides/{slug}/", "0.6", "monthly", _guide_lastmod))
    for l in INDEXED_LANGS:
        if l != "en" and guide_translation_is_complete(l, slug):
            urls.append(_u(f"{BASE}{l}/guides/{slug}/", "0.6", "monthly", _guide_lastmod))
# support pages are available in every indexed language; trust pages are
# submitted only for language versions that passed legal/privacy review.
for l in INDEXED_LANGS:
    if l != "en":
        urls.append(_u(f"{BASE}{l}/support/", "0.4", "monthly", _trust_lastmod))
for l in TRUST_INDEXED_LANGS:
    dp = "" if l == "en" else f"{l}/"
    for p in TRUST_PAGES:
        if p == "feedback":
            continue  # form-only page, kept out of the index (noindex, follow)
        urls.append(_u(f"{BASE}{dp}{p}/", "0.4", "monthly", _trust_lastmod))
urls.append(_u(f"{BASE}support/", "0.4", "monthly", _trust_lastmod))
write_text("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
             + "\n".join(urls) + "\n</urlset>\n")

print(f"generated {len(generated)} language pages: {' '.join(generated)}")
print(f"generated {cur_pages} currency pages + /currencies/ index")
print(f"generated {len(guide_entries)} guide articles and localized versions + guide indexes")
print("sitemap.xml rewritten with", len(urls), "urls")
