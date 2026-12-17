# -*- coding: utf-8 -*-
"""Currency-pair pages ("USD to EUR") — pair list, English content, and UI
scaffold strings.

Structure:
  PAIRS          — (from, to) tuples, one page per pair per indexed language.
                   Page URL: /currencies/<from>-to-<to>/ (lowercase codes).
  PAIR_UI        — per-language scaffold strings shared by all pair pages.
  PAIR_CONTENT   — per-language, per-pair copy. Key "USD-EUR" = (from, to).
                   Every language that has a complete entry gets pair pages
                   rendered; languages without entries get none (same policy
                   as guide translations).

Translations live in content/pair_pages_l10n_<lang>.py, each defining
PAIR_CONTENT_L10N and PAIR_UI_L10N; build-lang-pages.py merges them here.
"""

PAIRS = [
    ("USD", "EUR"), ("USD", "GBP"), ("USD", "JPY"), ("USD", "CNY"), ("USD", "INR"),
    ("USD", "CAD"), ("USD", "AUD"), ("USD", "CHF"), ("USD", "MXN"), ("USD", "PHP"),
    ("EUR", "GBP"), ("EUR", "CHF"), ("EUR", "PLN"), ("GBP", "JPY"), ("AUD", "JPY"),
]

# Scaffold strings, shared by every pair page in a language.
PAIR_UI = {
    "en": {
        "pairConvert": "Reference-rate converter",
        "pairRateHead": "Reference exchange rate",
        "pairAsOf": "Reference rate as of {d}. The converter fetches a rate from an available data provider; the tables below are a build-time snapshot for orientation.",
        "pairAmounts": "Common amounts: {f} to {t}",
        "pairReverse": "Common amounts: {t} to {f}",
        "pairMore": "More {f} conversions",
        "pairMorePairs": "More currency pairs",
        "pairIntroHead": "About the {f} to {t} exchange rate",
        "pairCurLinks": "Currency pages",
        "pairMetaTmpl": ("Convert {f} to {t} using a published reference rate, a free calculator, "
                         "common amount tables and an overview of factors that can affect this currency pair."),
    },
}

PAIR_CONTENT = {
    "en": {
        # ───────────────────────── USD → EUR ─────────────────────────
        "USD-EUR": {
            "title": "USD to EUR — US Dollar to Euro Exchange Rate & Converter",
            "description": "Convert US Dollars to Euros using a published reference rate, a free calculator, common amount tables and an overview of factors that affect the pair.",
            "h1": "USD to EUR — convert US Dollars to Euros",
            "intro": [
                "USD/EUR is one of the most actively traded currency pairs in the global foreign-exchange market. Market turnover estimates vary by survey and pair convention. Its wholesale price reflects global trade, investment flows and interest-rate expectations for the Federal Reserve and European Central Bank; the rate shown here is a published reference rate, not a guaranteed transaction price.",
                "For everyday conversions, compare the provider's offered rate, fees and the amount delivered with the published reference rate. The difference can help with comparison, but does not by itself reveal every charge or determine whether a quote is fair.",
            ],
            "faq": [
                ("How is the USD to EUR exchange rate determined?",
                 "It floats freely — supply and demand for the two currencies set the price around the clock, influenced mainly by Fed and ECB interest-rate policy, inflation on both sides of the Atlantic, and global risk sentiment. There is no fixed or managed target."),
                ("When is the best time to convert USD to EUR?",
                 "Liquidity and spreads vary by trading venue and time. Short-term exchange-rate direction is difficult to predict. If you consider converting in stages, account for fees, deadlines and the possibility that later rates may be less favorable."),
            ],
        },
        # ───────────────────────── USD → GBP ─────────────────────────
        "USD-GBP": {
            "title": "USD to GBP — US Dollar to British Pound Exchange Rate & Converter",
            "description": "Convert US Dollars to British Pounds with reference rates: the USD/GBP reference rate, a free calculator, amount tables and what moves the pound.",
            "h1": "USD to GBP — convert US Dollars to British Pounds",
            "intro": [
                "The dollar–pound rate, nicknamed \"cable\" after the transatlantic telegraph cable that first carried it in the 1860s, is one of the oldest continuously quoted exchange rates in the world. Today it reflects the interest-rate gap between the Federal Reserve and the Bank of England, UK inflation, and the health of Britain's trade and fiscal position.",
                "Sterling trades actively during London hours, and the pair can move around UK economic data and fiscal announcements. Comparing a provider's rate and fees with a published reference rate can help assess the quote, but it does not show every transaction cost.",
            ],
            "faq": [
                ("Why is the British Pound worth more than the US Dollar?",
                 "A higher unit price does not mean a stronger economy — it reflects history and denominations. The pound was the world's dominant currency when the dollar did not yet exist; the number itself says nothing about relative economic strength or purchasing power."),
                ("What moves USD/GBP most?",
                 "Interest-rate decisions from the Fed and the Bank of England, UK inflation prints, and political or fiscal news from Westminster. During the 2016 Brexit vote the pound fell roughly 10% in a day — a reminder that sterling carries political risk most major currencies do not."),
            ],
        },
        # ───────────────────────── USD → JPY ─────────────────────────
        "USD-JPY": {
            "title": "USD to JPY — US Dollar to Japanese Yen Exchange Rate & Converter",
            "description": "Convert US Dollars to Japanese Yen with reference rates: the USD/JPY reference rate, a free calculator, amount tables and what moves the yen.",
            "h1": "USD to JPY — convert US Dollars to Japanese Yen",
            "intro": [
                "USD/JPY is a major currency pair and a widely watched gauge of interest-rate expectations in the United States and Japan. The yen has served as a funding currency during periods when Japanese rates were low relative to other markets, though policy and rate conditions change over time.",
                "Japanese authorities have intervened in currency markets at times when exchange-rate moves were judged disorderly. A published reference rate can help with comparisons, but retail quotes and fees vary by provider and transaction.",
            ],
            "faq": [
                ("Why does the yen sometimes fall so much against the dollar?",
                 "Interest-rate expectations are one factor. The yen has often faced downward pressure when Japanese rates were lower than US rates, but exchange rates also respond to policy expectations, risk sentiment and other market conditions."),
                ("Can the Japanese government change the USD/JPY rate?",
                 "It can lean against the market, not reverse it. Japan has intervened by buying or selling yen when moves became disorderly, sometimes with tens of billions of dollars in a single episode. Intervention smooths the path; it rarely changes the long-term direction set by fundamentals."),
            ],
        },
        # ───────────────────────── USD → CNY ─────────────────────────
        "USD-CNY": {
            "title": "USD to CNY — US Dollar to Chinese Yuan (RMB) Exchange Rate & Converter",
            "description": "Convert US Dollars to Chinese Yuan with reference rates: the USD/CNY reference rate, a free calculator, amount tables and how the managed rate works.",
            "h1": "USD to CNY — convert US Dollars to Chinese Yuan",
            "intro": [
                "The dollar–yuan rate is the largest currency pair managed by a central bank. Each morning the People's Bank of China sets a daily fixing, and the onshore rate (CNY) is allowed to move only within a band around it — which is why USD/CNY moves far less day to day than its economic importance would suggest.",
                "China's trade surplus, capital controls and policy goals all shape the rate. For conversions, note that onshore CNY and offshore CNH can differ slightly, and that individual currency conversion in China is subject to capital-control rules. Always compare quotes against the reference rate below.",
            ],
            "faq": [
                ("Is the Chinese Yuan freely convertible?",
                 "The relationship is affected by exchange-rate management, capital controls and different onshore and offshore markets. Rules vary by transaction type and can change; check current requirements with a bank or qualified adviser before making a transfer."),
                ("Why does USD/CNY barely move compared with other pairs?",
                 "Because the central bank manages it. The daily fixing and the trading band keep the rate stable relative to the dollar, in line with China's policy preference for predictability in trade. Managed does not mean fixed: the rate still trends with fundamentals over months and years."),
            ],
        },
        # ───────────────────────── USD → INR ─────────────────────────
        "USD-INR": {
            "title": "USD to INR — US Dollar to Indian Rupee Exchange Rate & Converter",
            "description": "Convert US Dollars to Indian Rupees with reference rates: the USD/INR reference rate, a free calculator, amount tables and what moves the rupee.",
            "h1": "USD to INR — convert US Dollars to Indian Rupees",
            "intro": [
                "USD/INR is an important exchange-rate pair, including for remittances to India, which is one of the largest recipient countries in recent reporting. The Reserve Bank of India manages volatility while allowing the rupee's level to respond to market conditions.",
                "Inflation, external balances, capital flows and policy expectations can all affect the rupee. For a remittance, compare providers using the exchange rate, fees and total amount the recipient receives; reference rates are only a comparison point.",
            ],
            "faq": [
                ("Why does the Indian Rupee depreciate over time?",
                 "Long-term USD/INR movements reflect many factors, including inflation differentials, trade and income flows, investment and monetary policy. India has often run a merchandise trade deficit, while services exports and capital flows also affect its external balance. The Reserve Bank of India manages volatility; no single factor explains the rupee's path."),
                ("How do I get the best rate sending money to India?",
                 "Compare the exchange rate, fees and amount received for the specific transfer. Prices vary by provider, amount and payment method, so no provider type is always cheapest."),
            ],
        },
        # ───────────────────────── USD → CAD ─────────────────────────
        "USD-CAD": {
            "title": "USD to CAD — US Dollar to Canadian Dollar Exchange Rate & Converter",
            "description": "Convert US Dollars to Canadian Dollars with reference rates: the USD/CAD reference rate, a free calculator, amount tables and what moves the loonie.",
            "h1": "USD to CAD — convert US Dollars to Canadian Dollars",
            "intro": [
                "USD/CAD is a heavily traded major pair, with market-rank estimates depending on survey and pair convention. Canada and the United States have deep trade links; US demand, energy prices and the rate gap between the Fed and the Bank of Canada can all influence the pair.",
                "When oil rises, CAD has sometimes strengthened, but the relationship varies with other economic factors. The pair's liquidity and the rates providers offer depend on venue, amount, time and payment method; compare the total cost of the specific transaction.",
            ],
            "faq": [
                ("Why is the Canadian Dollar called the loonie?",
                 "After the loon — the bird on the one-dollar coin introduced in 1987. The nickname stuck and now refers to the currency itself in FX slang, as in \"the loonie rallied today\"."),
                ("Does the oil price really affect USD/CAD?",
                 "Yes, visibly. Crude oil and related products are Canada's largest export category, so rising oil tends to bring more dollars into Canada and lift the CAD. Traders treat the pair as a rough play on energy markets as well as on the two countries' interest rates."),
            ],
        },
        # ───────────────────────── USD → AUD ─────────────────────────
        "USD-AUD": {
            "title": "USD to AUD — US Dollar to Australian Dollar Exchange Rate & Converter",
            "description": "Convert US Dollars to Australian Dollars with reference rates: the USD/AUD reference rate, a free calculator, amount tables and what moves the Aussie.",
            "h1": "USD to AUD — convert US Dollars to Australian Dollars",
            "intro": [
                "The Australian dollar is the classic commodity currency: its fortunes track iron ore, coal and gas exports, and above all Chinese demand for them. USD/AUD is therefore one of the cleanest real-time indicators of global risk appetite — the Aussie strengthens when world trade is booming and weakens in risk-off episodes.",
                "Interest-rate policy from the Reserve Bank of Australia and the Fed drives the shorter-term swings. Australia's working-holiday and student populations make USD→AUD (and back) a common recurring conversion, where even a 1% rate margin compounds quickly.",
            ],
            "faq": [
                ("Why is the Australian Dollar so sensitive to China?",
                 "China is Australia's largest export market by a wide margin, especially for iron ore used in steelmaking. When Chinese construction slows, commodity prices and the AUD usually fall together — the currency acts as a real-time barometer of Chinese heavy industry."),
                ("Is AUD a safe haven?",
                 "AUD is often described as sensitive to global growth and risk appetite, but it does not behave the same way in every episode. Currency moves also reflect interest rates, commodity prices and domestic conditions."),
            ],
        },
        # ───────────────────────── USD → CHF ─────────────────────────
        "USD-CHF": {
            "title": "USD to CHF — US Dollar to Swiss Franc Exchange Rate & Converter",
            "description": "Convert US Dollars to Swiss Francs with reference rates: the USD/CHF reference rate, a free calculator, amount tables and what moves the franc.",
            "h1": "USD to CHF — convert US Dollars to Swiss Francs",
            "intro": [
                "The Swiss franc is often viewed as a safe-haven currency, but it does not strengthen in every period of market stress. USD/CHF reflects policy, interest-rate expectations and demand for both currencies; retail quotes and fees vary by provider and location.",
                "The Swiss National Bank has influenced the rate, including through its 2011–2015 euro floor and later interventions. Retail exchange rates and fees vary by provider and location, so compare the total cost before converting.",
            ],
            "faq": [
                ("Why is the Swiss Franc considered a safe haven?",
                 "The franc has a safe-haven reputation supported by Switzerland's institutions, financial markets and history of relatively low inflation. That label describes a tendency in some conditions, not a guarantee of appreciation or preserved purchasing power."),
                ("What did the SNB do in January 2015?",
                 "It abruptly abandoned its cap on the franc's strength against the euro. USD/CHF and EUR/CHF collapsed about 20–30% within minutes — one of the largest intra-day moves ever in a major pair, and the reason traders still respect the phrase \"SNB risk\"."),
            ],
        },
        # ───────────────────────── USD → MXN ─────────────────────────
        "USD-MXN": {
            "title": "USD to MXN — US Dollar to Mexican Peso Exchange Rate & Converter",
            "description": "Convert US Dollars to Mexican Pesos with reference rates: the USD/MXN reference rate, a free calculator, amount tables and what moves the peso.",
            "h1": "USD to MXN — convert US Dollars to Mexican Pesos",
            "intro": [
                "USD/MXN is the most traded emerging-market currency pair in the Americas and one of the most liquid in the world. The peso trades on everything that moves the US economy — trade policy, growth, interest-rate gaps between the Fed and Banxico — plus oil prices and the enormous remittance corridor from the United States.",
                "Because it is actively traded, USD/MXN is sensitive to global risk sentiment, interest-rate expectations and economic news in both countries. For travellers and remittance senders, compare the offered rate, fees and amount received; costs vary by location and provider.",
            ],
            "faq": [
                ("Why is USD/MXN so volatile?",
                 "High interest rates in Mexico attract short-term carry money that leaves quickly in stress; the peso is also the reference asset for all US–Mexico trade and political news. The combination makes it liquid but jumpy — big daily moves are normal, not a malfunction."),
                ("What is the cheapest way to send dollars to Mexico?",
                 "Compare the exchange rate, fees and total amount received from each provider. Costs vary by amount, payment method, delivery option and location; no provider is always the cheapest."),
            ],
        },
        # ───────────────────────── USD → PHP ─────────────────────────
        "USD-PHP": {
            "title": "USD to PHP — US Dollar to Philippine Peso Exchange Rate & Converter",
            "description": "Convert US Dollars to Philippine Pesos with reference rates: the USD/PHP reference rate, a free calculator, amount tables and what moves the peso.",
            "h1": "USD to PHP — convert US Dollars to Philippine Pesos",
            "intro": [
                "The Philippine peso is influenced by remittances from overseas Filipino workers, alongside trade, investment, oil prices and policy from Bangko Sentral ng Pilipinas. The scale and effect of these flows can vary over time.",
                "The official rate is managed with a light hand — the central bank allows gradual adjustment while smoothing spikes. For OFW families and travellers, provider prices vary; compare the offered rate, stated fees and total amount received. A published mid-market rate is a benchmark, not a guaranteed quote.",
            ],
            "faq": [
                ("How do remittances affect the Philippine Peso?",
                 "Steady dollar inflows from overseas workers support the peso and the country's balance of payments — several percent of GDP every year. When global risk rises or host economies weaken, remittances soften and the peso tends to follow."),
                ("Is it better to convert USD to PHP in the US or in the Philippines?",
                 "It depends on the provider, not the country. Both sides of the corridor have cheap and expensive options; the deciding number is how many pesos the recipient actually receives. Compare quotes against the mid-market rate rather than trusting whichever storefront is closest."),
            ],
        },
        # ───────────────────────── EUR → GBP ────────────────────────
        "EUR-GBP": {
            "title": "EUR to GBP — Euro to British Pound Exchange Rate & Converter",
            "description": "Convert Euros to British Pounds with reference rates: the EUR/GBP reference rate, a free calculator, amount tables and what moves this pair.",
            "h1": "EUR to GBP — convert Euros to British Pounds",
            "intro": [
                "EUR/GBP is a major European currency pair linking the euro area and the United Kingdom. Trade ties and financial flows matter, but their size and direction vary by measure; the pair also responds to relative growth, monetary policy and political developments.",
                "The interest-rate gap between the ECB and the Bank of England is one influence, alongside growth data, inflation and political or fiscal developments. For cross-channel workers, pensioners and businesses, compare the provider's rate, fees and received amount for each transfer.",
            ],
            "faq": [
                ("Why is EUR/GBP quieter than EUR/USD?",
                 "EUR/GBP has often shown lower volatility than EUR/USD over some periods, but relative volatility changes with market conditions. The pair reflects UK–EU economic links, monetary policy and political developments, and it can move sharply around major news."),
                ("How does Brexit still affect EUR/GBP?",
                 "Brexit changed the UK's trading relationship with the EU, but its lasting effects on growth and sterling are debated and difficult to isolate. The pair can respond to new policy developments alongside interest rates, inflation and broader economic data."),
            ],
        },
        # ───────────────────────── EUR → CHF ────────────────────────
        "EUR-CHF": {
            "title": "EUR to CHF — Euro to Swiss Franc Exchange Rate & Converter",
            "description": "Convert Euros to Swiss Francs with reference rates: the EUR/CHF reference rate, a free calculator, amount tables and the SNB's role in this pair.",
            "h1": "EUR to CHF — convert Euros to Swiss Francs",
            "intro": [
                "EUR/CHF is influenced by euro-area and Swiss economic conditions, interest-rate expectations, policy choices and periods of market stress. The Swiss National Bank has intervened in currency markets, including during the former 1.20 floor against the euro from 2011 to 2015; past actions do not guarantee future intervention or a particular rate.",
                "The pair's modern history includes a floor at 1.20 from 2011 until January 2015, when the SNB removed it and EUR/CHF moved sharply. Since then the pair has continued to respond to market conditions and policy; the franc's safe-haven reputation does not make its future direction predictable.",
            ],
            "faq": [
                ("Why does the Swiss National Bank care so much about EUR/CHF?",
                 "The euro area is an important trading partner for Switzerland, so exchange-rate movements can affect exporters and prices. The SNB has used interest rates and foreign-exchange interventions as part of monetary policy; its actions and priorities can change with economic conditions."),
                ("Is EUR/CHF a stable pair to hold?",
                 "Exchange-rate stability depends on the period and what you are comparing. The SNB's removal of the 1.20 floor in 2015 showed that policy frameworks can change; the episode does not establish how the pair will behave in the future."),
            ],
        },
        # ───────────────────────── EUR → PLN ────────────────────────
        "EUR-PLN": {
            "title": "EUR to PLN — Euro to Polish Złoty Exchange Rate & Converter",
            "description": "Convert Euros to Polish Złoty with reference rates: the EUR/PLN reference rate, a free calculator, amount tables and what moves the zloty.",
            "h1": "EUR to PLN — convert Euros to Polish Złoty",
            "intro": [
                "Poland is the European Union's sixth-largest economy that still uses its own currency, and the złoty is the most traded of the EU's non-euro currencies. EUR/PLN trades on the interest-rate gap with the National Bank of Poland, EU funds flowing east, German factory orders for Polish industry, and regional geopolitical risk.",
                "Since Poland joined the EU in 2004, the złoty has both strengthened in booms and fallen hard in crises — 2008 and 2022 pushed the pair to historic extremes. With Poland's eventual euro adoption still undecided, the pair remains a structural feature of European finance for years to come.",
            ],
            "faq": [
                ("Will Poland adopt the Euro and remove the złoty?",
                 "Poland is legally obliged to join the euro eventually but has no target date and wide public scepticism. Until a credible adoption timeline exists, EUR/PLN remains an actively traded pair — political statements about the timetable can move it by themselves."),
                ("Why did EUR/PLN spike in 2022?",
                 "The war in neighbouring Ukraine made Poland a frontline economy overnight: refugee inflows, defence spending and energy shocks hit the currency hard. The National Bank of Poland intervened to support the złoty — the pair's sharpest moves in two decades."),
            ],
        },
        # ───────────────────────── GBP → JPY ────────────────────────
        "GBP-JPY": {
            "title": "GBP to JPY — British Pound to Japanese Yen Exchange Rate & Converter",
            "description": "Convert British Pounds to Japanese Yen with reference rates: the GBP/JPY reference rate, a free calculator, amount tables and what moves this volatile pair.",
            "h1": "GBP to JPY — convert British Pounds to Japanese Yen",
            "intro": [
                "GBP/JPY can experience sharp moves as sterling and yen respond to different economic and policy factors. UK political and fiscal news can affect sterling, while Japanese rates and market conditions can affect the yen.",
                "The pair is used by some carry-trade strategies when interest-rate differentials make them attractive. Borrowing costs, yields and market conditions change, and such strategies can lose value when exchange rates move or positions are unwound.",
            ],
            "faq": [
                ("Why is GBP/JPY more volatile than USD/JPY?",
                 "It combines movements in both sterling and yen, which respond to different economic and policy factors. This can lead to large moves, but volatility varies over time and is not simply the sum or product of the two currencies' volatility."),
                ("What is the carry trade in GBP/JPY?",
                 "Borrowing a currency and investing in another can produce gains or losses as interest rates and exchange rates change. A carry trade is not guaranteed to be profitable; movements in either currency and financing costs can outweigh the interest-rate difference."),
            ],
        },
        # ───────────────────────── AUD → JPY ────────────────────────
        "AUD-JPY": {
            "title": "AUD to JPY — Australian Dollar to Japanese Yen Exchange Rate & Converter",
            "description": "Convert Australian Dollars to Japanese Yen with reference rates: the AUD/JPY reference rate, a free calculator, amount tables and what moves this risk barometer.",
            "h1": "AUD to JPY — convert Australian Dollars to Japanese Yen",
            "intro": [
                "AUD/JPY is sometimes used as an indicator of risk appetite because the Australian dollar and yen have responded differently to some global cycles. The relationship is not consistent in every period: commodity prices, interest-rate expectations and domestic conditions also affect both currencies.",
                "AUD/JPY has been used in carry-trade strategies when interest-rate differentials made them attractive. Differentials and market conditions change, and such strategies can lose value if exchange rates move or positions are unwound. In 2008 the pair fell sharply, illustrating that historical episodes do not predict future moves.",
            ],
            "faq": [
                ("Why do traders call AUD/JPY a risk barometer?",
                 "Because each currency sits at an opposite pole: the Aussie rises with global growth and commodity demand, the yen rises with fear. The pair therefore moves with world equity markets to a degree few other crosses match — when it falls hard, risk-off is real."),
                ("What happened to AUD/JPY in the 2008 crisis?",
                 "It roughly halved. The carry trade unwound as global credit froze: investors sold Australian dollars to repay borrowed yen, and the pair collapsed from above 100 to the low 50s within months. It remains the standard example of how quickly carry strategies reverse."),
            ],
        },
    },
}
