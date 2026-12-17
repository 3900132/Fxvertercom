# -*- coding: utf-8 -*-
"""Per-language "about" paragraphs (专属介绍) for every currency page.

ABOUT_L10N[lang][code] = localized intro paragraph shown on
/<lang>/currencies/<code>/ pages. Chinese entries come from content/about_zh.py
(hand-written); every other language lives in a content/about_batch_*.py file
(ABOUT_BATCH dict, lang-keyed). A language/code pair with no entry falls back
to the localized template in CONTENT_UI["curAbout"], so missing blocks simply
degrade gracefully.
"""
import os
import importlib

from content.about_zh import ABOUT_ZH

ABOUT_L10N = {"zh": dict(ABOUT_ZH)}

_here = os.path.dirname(os.path.abspath(__file__))
for _fn in sorted(os.listdir(_here)):
    if _fn.startswith("about_batch_") and _fn.endswith(".py"):
        _mod = importlib.import_module("content." + _fn[:-3])
        for _lang, _d in getattr(_mod, "ABOUT_BATCH", {}).items():
            ABOUT_L10N.setdefault(_lang, {}).update(_d)

# Historical peg chronology: the lev was linked to the Deutsche Mark in 1997,
# then to the euro from 1999 until Bulgaria adopted the euro in 2026.
_BGN_ABOUT_HISTORY = {
    "ar": "ارتبط الليف البلغاري بالمارك الألماني في 1997، ثم باليورو منذ 1999 حتى اعتماد بلغاريا اليورو في 2026.",
    "bn": "বুলগেরীয় লেভ ১৯৯৭ সালে জার্মান মার্কের সঙ্গে এবং ১৯৯৯ সাল থেকে ২০২৬ সালে ইউরো গ্রহণের আগ পর্যন্ত ইউরোর সঙ্গে যুক্ত ছিল।",
    "cs": "Bulharský lev byl od roku 1997 navázán na německou marku a od roku 1999 na euro až do přijetí eura Bulharskem v roce 2026.",
    "da": "Den bulgarske lev var knyttet til D-marken fra 1997 og til euroen fra 1999, indtil Bulgarien indførte euroen i 2026.",
    "de": "Der bulgarische Lew war ab 1997 an die Deutsche Mark und ab 1999 bis zur Euroeinführung Bulgariens 2026 an den Euro gebunden.",
    "el": "Το βουλγαρικό λεβ συνδέθηκε με το γερμανικό μάρκο το 1997 και με το ευρώ από το 1999 έως την υιοθέτηση του ευρώ από τη Βουλγαρία το 2026.",
    "es": "El lev búlgaro estuvo vinculado al marco alemán desde 1997 y al euro desde 1999 hasta la adopción del euro por Bulgaria en 2026.",
    "fa": "لِو بلغارستان از ۱۹۹۷ به مارک آلمان و از ۱۹۹۹ تا پیوستن بلغارستان به یورو در ۲۰۲۶ به یورو پیوند داشت.",
    "fr": "Le lev bulgare a été lié au deutschemark à partir de 1997, puis à l'euro dès 1999 jusqu'à l'adoption de l'euro par la Bulgarie en 2026.",
    "hi": "बुल्गारियाई लेव 1997 में जर्मन मार्क से और 1999 से 2026 में यूरो अपनाने तक यूरो से जुड़ा था।",
    "id": "Lev Bulgaria pernah dipatok ke mark Jerman sejak 1997, lalu ke euro sejak 1999 hingga Bulgaria mengadopsi euro pada 2026.",
    "it": "Il lev bulgaro è stato ancorato al marco tedesco dal 1997 e all'euro dal 1999 fino all'adozione dell'euro da parte della Bulgaria nel 2026.",
    "ja": "ブルガリアレフは1997年にドイツマルクに連動し、1999年から2026年のユーロ導入まではユーロに連動していました。",
    "ko": "불가리아 레프는 1997년 독일 마르크에 연동되었고, 1999년부터 2026년 유로 도입 전까지는 유로에 연동되었습니다.",
    "lo": "ເງິນເລວາບັງກາລີເຄີຍຜູກກັບມາກເຢຍລະມັນໃນປີ 1997 ແລະຜູກກັບເງິນຢູໂຣຕັ້ງແຕ່ປີ 1999 ຈົນເຖິງການນຳໃຊ້ເງິນຢູໂຣໃນປີ 2026.",
    "ms": "Lev Bulgaria pernah dipautkan kepada Deutsche Mark pada 1997 dan kepada euro mulai 1999 sehingga Bulgaria menerima euro pada 2026.",
    "nl": "De Bulgaarse lev was vanaf 1997 aan de Duitse mark gekoppeld en vanaf 1999 aan de euro, tot Bulgarije in 2026 de euro invoerde.",
    "pl": "Lew bułgarski był powiązany z marką niemiecką od 1997 roku, a od 1999 roku z euro aż do przyjęcia euro przez Bułgarię w 2026 roku.",
    "pt": "O lev búlgaro esteve ligado ao marco alemão desde 1997 e ao euro desde 1999 até a adoção do euro pela Bulgária em 2026.",
    "ro": "Leva bulgară a fost legată de marca germană din 1997, apoi de euro din 1999 până la adoptarea euro de către Bulgaria în 2026.",
    "ru": "Болгарский лев был привязан к немецкой марке с 1997 года, а с 1999 года — к евро, вплоть до перехода Болгарии на евро в 2026 году.",
    "sv": "Den bulgariska leven var knuten till D-marken från 1997 och till euron från 1999 fram till Bulgariens euroinförande 2026.",
    "th": "เลฟบัลแกเรียเคยผูกกับมาร์กเยอรมันในปี 1997 และผูกกับยูโรตั้งแต่ปี 1999 จนบัลแกเรียเปลี่ยนมาใช้ยูโรในปี 2026",
    "tl": "Nakatali ang Bulgarian lev sa Deutsche Mark mula 1997 at sa euro mula 1999 hanggang gamitin ng Bulgaria ang euro noong 2026.",
    "tr": "Bulgar levası 1997'de Alman Markı'na, 1999'dan Bulgaristan'ın 2026'da euroya geçmesine kadar euroya sabitlenmişti.",
    "uk": "Болгарський лев був прив'язаний до німецької марки з 1997 року, а з 1999 року — до євро, аж до переходу Болгарії на євро у 2026 році.",
    "vi": "Đồng lev Bulgaria từng neo vào đồng mark Đức từ năm 1997, rồi vào euro từ năm 1999 cho đến khi Bulgaria dùng euro năm 2026.",
    "zh": "保加利亚列弗于 1997 年先与德国马克挂钩，1999 年起改与欧元挂钩，直至保加利亚于 2026 年采用欧元。",
}
for _lang, _text in _BGN_ABOUT_HISTORY.items():
    if "BGN" in ABOUT_L10N.get(_lang, {}):
        ABOUT_L10N[_lang]["BGN"] = _text
