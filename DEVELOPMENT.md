# Fxverter — 开发与内容维护指南

> **当前状态（2026-12：29 语内容审校与索引收口）**：收录语言保持 **29**；141 个币种档案完整，56 个币种进入收录清单，15 个货币对页面和 13 篇指南按语言完整度生成。非英语 BGN 页面在 2026 年欧元过渡文案完成持续复核前保持 `noindex`；`bn/fa/lo/th/tl` 的 About / Privacy / Terms / Contact 信任页保持可访问但 `noindex`，并排除 sitemap 与 hreflang。
> **本轮人工审校（2026-12）**：修正 BGN 采用欧元后的正文、FAQ 和历史换算口径；28 个语言配对模块完成英文残句、FAQ 错配、费用数字、无依据保证和参考汇率表述审校；配对页统一使用“参考汇率 + 数据源日期/构建快照”说明；隐私、条款、来源和索引策略按实际代码行为复核。
> **最终构建快照**：隔离构建生成 435 个配对页、29 语言 × 5 个信任页、4089 个币种页、13 篇指南及本地化版本，sitemap 含 2510 条 URL。源文件 AST、配对结构/占位符、sitemap 文件存在性/canonical/noindex 一致性均已验证。
> **上线前修复（2026-11）**：根页 hreflang 补齐至 29 语 + x-default（此前漏 22 语）；`TRUST_OVERRIDES["curFaq"]` 补 16 语，16 语 × 71 页的 FAQ 标题英文残留清零；el 信任页"七种语言"→29 与 browser 借词；tl 统一 "bangko sentral"（29 处）；30 个 .pyc 与 `_refresh_root_uistr.py` 移出 git 追踪（.gitignore 补 `_tmp_*`/`_refresh_*`）。sw v12。
> **此前轮次**：收录币种 40 → **56**（新增 UAH/QAR/KWD/MAD/BDT/LKR/KZT/GEL/AZN/ETB/GHS/KES/TZS/XOF/XAF，全部有深度文章）、新增 **15 个货币对页面**（含构建时 ECB 快照汇率表）、指南 9 → **13 篇**、全站页面补 **BreadcrumbList 结构化数据**、sitemap `lastmod` 按源文件真实修改时间生成、noscript 提示语 29 语言本地化。
> **下一步**：部署后提交 sitemap，观察抓取与收录，再根据 Search Console 的实际反馈继续审校；广告代码应在内容和隐私披露稳定后再启用。
> ⚠️ 大改动记得把 `sw.js` 缓存版本号 +1。改任何源文件后，先在隔离副本运行 `python build-lang-pages.py`，确认生成结果后再同步受影响的 HTML 和 sitemap；不要直接在有大量既有改动的工作树覆盖生成。

Fxverter 是一个纯静态多语言换汇工具站：首页（29 语言页）+ 141 个币种页（56 个收录，BGN 非英语页在完成 2026 欧元过渡复核前暂不索引）+ 15 个货币对页 × 29 语言 + 13 篇指南按完整度生成 + 信任页（关于/隐私/条款/联系/反馈 × 29 语言；其中 5 种语言待法律与隐私文案复核）+ 支持页，共约 5162 个生成页面。**你日常只编辑源文件，其余页面全部由构建脚本自动生成。**

---

## 一、核心工作流（最重要的一张表）

```
你编辑的源文件                              生成的页面（不要手动碰）
────────────────────────────                ─────────────────────────────
index.html              ─┐                  /  +  tr/ zh/ ja/ … 28 个语言页
page_content.py          ├─ python         currencies/ ×141 + 索引页（收录规则见 site_config.py）
content/ui_strings.py    │  build-         guides/ 文章页 + 索引
content/currencies.py    │  lang-          support/ 支持页（文案覆盖在 trust_l10n.py）
content/currency_*.py    │  pages.py       about/ privacy/ terms/ contact/ feedback/ ×29 语言
guides/*.md             ─┘                 sitemap.xml（只含收录页）
```

**唯一要记住的命令**（在本目录下运行）：

```bash
python build-lang-pages.py
```

改完源文件后，不要直接在有大量既有改动的主工作树运行会重写整站的构建。先复制到临时隔离副本运行 `python build-lang-pages.py`，检查生成数量、sitemap、robots、canonical 和 hreflang，再只同步本轮受影响的 HTML 与 `sitemap.xml`；确认工作树差异后再提交/推送。大改动（新页面类型/新语言/内容大改）记得把 `sw.js` 里的缓存版本号 +1。没有服务器端代码——Python 只在你电脑上跑，GitHub Pages 只托管生成的 HTML。

**索引完整性门槛**：`build-lang-pages.py` 只把有专属币种介绍和完整长文的币种页、有至少两段专属介绍和两组 FAQ 的配对页、以及完整翻译的指南页标为可索引并加入 sitemap。缺内容的页面仍可供访客使用，但会 `noindex`。这些结构检查只防止缺稿和回退文案误入索引，不代替人工事实核查与语言质量审阅。

---

## 二、五个源文件分别管什么

### 1. `index.html` — 网站主模板

首页本身 + 所有语言页的母版。改**界面样式、功能逻辑、FAQ 结构、head 里的 meta** 都在这里改。注意：

- head 里每个 `<meta>`/`og:` 标签会被复制到全部语言页；语言相关文本（标题、描述）由构建脚本替换
- `<script>` 里的 `LANGS`（界面翻译）和 `UI_STR`（按钮/提示翻译）是自动注入的，不要手动编辑，改翻译请去 `content/ui_strings.py`
- 域名相关的 URL 都来自构建脚本的 `BASE` 常量

### 2. `page_content.py` — 28 种语言的正文翻译

About/FAQ 区块的翻译（h2 标题、两段简介、FAQ 问答、免责声明）。每个语言一个 dict，想改某语言的措辞，找到对应语言键改文本即可。`{F}` `{E}` `{W}` 是三个数据源链接的占位符，保留即可。

### 3. `content/ui_strings.py` — 按钮/提示的翻译

主题按钮、收藏、复制、分享、反馈、支持、页脚链接等 UI 文案（29 语言 × 16 字段）。同上，按键改文本。`SUPPORT_LABEL` 单独一行管理页脚"♥ 支持"的各语言说法。

**邮箱 hello@fxverter.com 出现的两处**（均为 JS 拼接，静态 HTML 里不出现完整地址，防爬虫收割）：
- `/support/` 及 29 个语言版支持页的联系区块——标题在 `content/content_ui.py` 的 `contactTitle` 键（29 语言），地址在 `build-lang-pages.py` 的 `build_support_page()` 模板里（`data-u`/`data-d` 拆开存）
- 反馈面板发送失败提示（根页 `index.html` 的 `sendFeedback` catch；二级页在 `build-lang-pages.py` 的 `TOOLS_JS_BODY`，常量 `FX_MAIL`）——失败文案 `fbFail` 后面追加可点击的 mailto

### 4. `content/currencies.py` — 币种档案数据

141 个币种**全部**有基础档案（国旗、国家、符号、辅币单位），其中 57 个（38 主要 + 19 收录批次）另有英文 `about` 介绍段。想充实某个币种页，照格式加一段即可；没写 `about` 的币种自动用模板生成的通用介绍。

```python
"USD": {"name": "US Dollar", "country": "United States",
        "symbol": "$", "sub": "100 cents", "flag": "🇺🇸",
        "about": "一两句介绍……"},
```

非英语页面的币种名/国家名不再靠运行时 JS 替换，而是构建时从 `content/currency_names.py` 读取 CLDR 数据（28 语言 × 141 币种 + 地区名；多国货币在 `COUNTRY_OVERRIDES` 里手写）。新增币种后如果 CLDR 里没有该代码，构建会回退到英文名；要补全就重新生成该文件。币种文章底部的“来源与延伸阅读”来自 `content/currency_sources.py`（央行 + ECB + BIS），改链接只动这一个文件。

### 5. `guides/*.md` — 汇率指南文章

**写文章就看这里**。每篇文章一个 Markdown 文件，格式：

```markdown
---
slug: how-exchange-rates-work      ← 决定 URL（/guides/how-exchange-rates-work/）
title: How Exchange Rates Are Set  ← 页面标题（也是 <title> 和 JSON-LD）
description: 一句话摘要             ← meta description
---

正文随便写。支持的结构：
## 二级标题      → 变成 <h2>
- 列表项         → 变成 <ul><li>
**加粗**        → 变成 <strong>
普通段落        → 变成 <p>
```

当前共 13 篇。翻译放在 `content/guide_articles_<lang>.py`（前 9 篇的老文件）和 `content/guide_articles_b2_<lang>.py`（后 4 篇新指南：paypal-wise-vs-bank-rates / paying-tuition-abroad / historical-exchange-rates / hyperinflation-and-your-money，字典名 `GUIDE_L10N_B2`），构建脚本自动合并；某语言缺某篇翻译时，该语言不生成那一篇（索引页会指到英文版）。只有收录语言才有翻译版进 sitemap。

### 6. `content/site_config.py` — 收录策略（谁进搜索引擎）

`INDEXED_LANGS` 当前包含 29 个语言首页及可审校的内容页；`INDEXED_CURRENCIES` 当前包含 56 个收录币种，`ECB_SET` 控制趋势图数据，`TRUST_PAGES` 控制 About / Privacy / Terms / Contact / Feedback 页面，信任页实际收录语言由单独的 `TRUST_INDEXED_LANGS` 控制。`bn/fa/lo/th/tl` 的 About / Privacy / Terms / Contact 页面保留访问，但必须同时满足 `noindex, follow`、不输出 hreflang、不进 sitemap；其中仅 `feedback` 表单页按既有规则排除。非英语 BGN 页面也继续 noindex，英文 BGN 历史介绍可索引。待相关语言通过人工法律/隐私审校后，再更新 `TRUST_REVIEW_PENDING_LANGS`，重新隔离构建并逐项验证 robots、canonical、hreflang 和 sitemap。完整度检查只拦截缺稿和回退文案，不代替人工事实核查与语言质量审阅。

### 7. `content/trust_l10n.py` — 信任页内容（About/隐私/条款/联系）

四个信任页的正文——本体 7 种收录语言 + 22 个 drop-in 扩展文件 `content/trust_l10n_<lang>.py`（共 29 种语言），以及两个覆盖文案：`privacyNote`（页脚隐私注记，含广告披露和隐私政策链接）和 `supportIntro`/`supportDesc`（支持页开头与描述——去掉了过时的"无广告"说法）。给新增收录语言写信任页内容时，照现有语言的 dict 结构补一个语言键即可；没写的语言构建时自动跳过。

### 8. `content/currency_articles.py` — 币种深度文章

旗舰币种页的长文（简史/驱动因素/实用场景/热门兑换对 + 3 条 FAQ，FAQ 同时输出 FAQPage 结构化数据）。**英文原文写在这里**（41 个币种），第二批 15 个币种在 `content/currency_articles_b2_en.py`（UAH/QAR/KWD/MAD/BDT/LKR/KZT/GEL/AZN/ETB/GHS/KES/TZS/XOF/XAF）——构建脚本把两个文件合并，文件里统一用 `ARTICLES_B2` 字典名（b2 文件）或 `CURRENCY_ARTICLES`（主文件）。给新币种写文章照 USD 的结构抄即可；只做英文、暂不做翻译时，不用动构建脚本。

### 9. `content/currency_articles_l10n.py` — 币种文章翻译

`ARTICLES_L10N[lang][code]` 镜像英文条目的结构（sections + faq）。**全部 29 种语言均有 56 篇全译**。加载器按文件名自动发现 `content/currency_articles_*_<lang>.py`（b1a/b1b/b1c…/b2 批次文件随意命名投放，b1* 读 `ARTICLES_B1`、b2 读 `ARTICLES_B2`、最老的 `currency_articles_<lang>.py` 读 `ARTICLES_L10N`），不用改构建逻辑。注意：内容字符串里的内嵌引号用弯引号“”，不要用 ASCII `"`（会破坏 Python 字符串）。

### 9+. 货币对页面（/currencies/usd-to-eur/）— `content/pair_pages.py`

"USD to EUR" 这类搜索意图的落地页，是全站最大的长尾流量来源。结构：

- `PAIRS`：15 组配对列表（USD→EUR/GBP/JPY/CNY/INR/CAD/AUD/CHF/MXN/PHP、EUR→GBP/CHF/PLN、GBP→JPY、AUD→JPY），每对每种有翻译的语言各生成一页，URL `/currencies/usd-to-eur/`（语言版 `/zh/currencies/usd-to-eur/`）
- `PAIR_UI`：每语言一组脚手架文案（换算器标签、快照说明、金额表头等）
- `PAIR_CONTENT`：每语言 × 每配对的 title/description/h1/intro×2 段/FAQ×2；翻译按语言放 `content/pair_pages_l10n_<lang>.py`（字典 `PAIR_CONTENT_L10N` + `PAIR_UI_L10N`），没有翻译的语言自动不生成该语言版本，币种页上的配对链接也自动不出现
- `build-lang-pages.py` 构建时抓取可用参考汇率数据源生成日期标记快照表；页面换算器从可用服务商请求汇率，成功时显示数据源/日期，回退源按代码顺序尝试，失败则显示加载失败。任何用户可见文字应称为“参考汇率/指示性汇率”，不得保证实时、最新或可成交。完整度检查能拦截缺稿和回退内容，但不能代替事实核查、语言审校或专业法律审查。

页面上已带 WebPage + FAQPage + BreadcrumbList 结构化数据；币种页的"Popular conversions"链接区会自动挂上本币种参与的所有配对页链接（内部互链）。**扩配对**：往 `PAIRS` 加一组 (from, to)，再在 `PAIR_CONTENT` 补各收录语言的文案即可（全部 29 语）（注意 from/to 必须都在 ECB_SET 里，否则没有快照数据）。

保存 → 跑 `python build-lang-pages.py` → 文章自动出现在 /guides/ 索引和 sitemap。删除 .md 文件即删除文章（记得重跑构建并删除已生成的对应目录，或直接留着也无害，但建议删干净）。

**写作建议**：围绕一个明确搜索意图，先完整回答读者的问题；600–900 词只是可选参考，不是收录门槛，也不要为达到字数重复扩写。内容应有可核实的来源、例子和可操作步骤；结尾自然带回主工具页的链接（生成模板已自动带）。

---

## 三、专项任务速查

| 想做什么 | 改哪里 | 然后做什么 |
|---------|--------|-----------|
| 加/改一种界面语言 | index.html 的 `LANGS` + page_content.py + ui_strings.py + 构建脚本 META | 重跑构建 |
| 加/改币种辅币单位翻译 | `content/sub_languages_*.py`（每种语言一个文件，字典里改词） | 重跑构建 |
| 加/改币种专属介绍（其他语言） | `content/about_batch_*.py`（文件内 `ABOUT_BATCH[语言][币种]`），或 `content/about_zh.py`（中文） | 重跑构建 |
| 加一个币种 | index.html 的 `CURRENCIES` 数组（按字母序） | 重跑构建（全站计数不会自动变，需同步改正文里的数字） |
| 改汇率数据源 | index.html 的 `fetchRates()` | 无需构建（但语言页要同步就重跑） |
| 上线捐赠档位 | 构建脚本顶部 `SUPPORT_TIERS` 填 Creem 的 checkout 链接 | 重跑构建 |
| 添加致谢名单 | `content/supporters.py` 加一条 | 重跑构建 |
| 换反馈渠道 | 全局搜索 `splitforms.com` 替换 | 重跑构建 |
| 强制用户刷新缓存 | `sw.js` 里缓存版本号 +1（当前 `fxcc-v12`） | 推送即可 |

---

## 三+、多语言币种数据（sub_l10n / about_l10n）

币种详情页上有两段本地化文本：**辅币事实行**（"100 Cents / 100 센트 / 100 центов"）和**每币种介绍段**（发行机构 + 显著事实）。它们都不在 `index.html` 里，而是由两套数据文件 + 一个自动加载器提供，每个语言一个独立 drop-in 文件，方便补齐和替换。

### 1. 辅币单位（sub fact）

**`content/sub_l10n.py`** — 引擎。

中文 38 句保留手写（如「1美元 = 100美分」）。其他语言的句子是构建时由以下几张小表自动拼成的：

- `CUR_UNIT`：每个币种用哪个「规范单位键」（如 `"EUR": "eur"`、`"PLN": "groszy"`）
- `UNIT_L10N`（来自所有 `sub_languages_*.py`）：把规范键翻成该语言的本地写法
- `STRUCTURAL = {"CNY": ("jiao", "fen"), "VND": ("hao", "xu")}`：两级结构币种
- `RARE = {"JPY": "sen", "KRW": "jeon", "LAK": "att"}` + `RARE_NOTE`：停用币种的本地化注记

缺值时会回退到 `CURRENCY_INFO[code]["sub"]` 里的英文原文，所以「未翻译」和「改前行为」完全一致，不会产生空白或乱码。

**`content/sub_languages_<lang>.py`** — 每种语言一个 drop-in 文件，文件名以 `sub_languages_` 开头即可被自动加载。结构：

```python
VOCAB = {
 "<lang>": {
  "cents": "Cent",        # 美元/澳元/加元/纽元/港元/南非兰特等的「分」
  "eur": "Cent",          # 欧元的「分」，若该语言对欧分有专属说法（如 es 的 céntimos），单独写这里
  "pence": "Pence",       # 英镑便士
  "sen": "Sen",           # 日元、印尼盾、马来西亚林吉特的 sen
  "kurus": "Kuruş", "jiao": "Jiao", "fen": "Fen",
  "jeon": "Jeon", "rappen": "Rappen", "paisa": "Paise",
  "centavo": "Centavos", "kopek": "Kopeken", "kopiyok": "Kopeken",
  "halala": "Halala", "fils": "Fils", "ore": "Öre",
  "satang": "Satang", "hao": "Hào", "xu": "Xu", "att": "Att",
  "poisha": "Poisha", "kobo": "Kobo", "piastre": "Piaster",
  "groszy": "Groszy", "haler": "Haléřů", "agora": "Agorot",
  "dirham": "Dirham",
 },
}
RARENOTES = {"<lang>": "nicht mehr geprägt"}  # 用于 JPY/KRW/LAK 的「已停用」短语
```

要新增/补齐一种语言：复制上面 27 行 dict，键名原样保留只改值，文件名取 `sub_languages_<两字母代码>.py`，然后跑 `python build-lang-pages.py`。多个文件按文件名字母序加载并 `dict.update`，所以既能补漏也能完全替换。

### 2. 专属介绍（about）

**`content/about_l10n.py`** — 加载器：

- 中文从 `content/about_zh.py` 读
- 其他语言从 `content/about_batch_*.py` 扫，每个文件定义 `ABOUT_BATCH = {lang: {code: 介绍段, ...}}`
- 多文件按文件名字母序合并（`dict.update`），所以既能增量补齐（只写缺失的币种）也能整体替换

`build-lang-pages.py` 在生成币种页时按「`en` 根目录用英文 → 其它语言先查 `ABOUT_L10N[lang][code]` → 都没有再回退到 `CONTENT_UI["curAbout"]` 模板」的顺序取介绍段。

**`content/about_batch_<name>.py`** — 每批语言一个 drop-in 文件：

```python
ABOUT_BATCH = {
 "de": {
  "USD": "Der US-Dollar wird von der US-Notenbank ausgegeben und ist die wichtigste Reservewährung der Welt.",
  "EUR": "…",
  …  # 38 条全部键都要有（USD/EUR/GBP/JPY/TRY/CNY/CHF/INR/KRW/AUD/CAD/MXN/BRL/ZAR/RUB/SAR/AED/SEK/NOK/NZD/SGD/HKD/THB/IDR/MYR/PHP/VND/LAK/PKR/BDT/NGN/EGP/UAH/PLN/CZK/DKK/ILS/QAR）
 },
 "<lang2>": {…},
}
```

每段 ≤ 150 字符，1-2 句，包含发行机构/当局 + 1 个显著事实（储备货币、挂钩、侨汇、大宗商品等）。文件命名以 `about_batch_` 开头即可被识别（示例：`about_batch_4.py`、`about_batch_hi_bn.py`、`about_batch_ar_fa.py`）。

### 3. 关键约束 & 常见坑

- **键集合**：`UNIT_L10N` 的 27 个规范键就是引擎消费的全部，不要新增/删除键，也不要拼错（特别是 `groszy` 不是 `gros`、`kopiyok` 不是 `kop`）。漏一个键就回退英文。
- **币种集合**：38 个键固定。`about` 文件想要严格自检，可 `set(d.keys()) == set(ABOUT_ZH.keys())` 验证。
- **EUR 专属**：欧元的「分」在多数语言和美元相同，但 `es / fr / it / pt / el / nl / ja` 等会区分，用 vocab 里的 `eur` 键覆盖 `cents` 键；引擎会自动回退。
- **停用注记**：只对 JPY / KRW / LAK 触发，需要在 `sub_languages_*.py` 的 `RARENOTES[lang]` 写一句话（如 ja「現在は使われていない」）。没写就不附加注记，和原英文保持一致。
- **两级结构**：CNY 与 VND 会被引擎自动拼成「10 X = 100 Y」格式，词表里 `jiao/fen` 和 `hao/xu` 这 4 个键必须填。
- **多文件合并不会冲突**：两个 `about_batch_*.py` 都定义同一语言时，后加载的文件会覆盖前者的对应键（`dict.update`），所以"填缺失"和"全文覆盖"是同一种操作。

### 4. 当前覆盖快照

| 维度 | 已覆盖 | 未覆盖（回退英文 / 模板） |
|---|---|---|
| 辅币单位 | **29 语言 × 38 币种全覆盖**（每语言一个 sub_languages_<lang>.py） | 无 |
| 专属介绍 | **29 语言 × 57 币种 = 1653 条全覆盖** | 无 |
| FAQ 标题（curFaq） | **29 语言全覆盖**（TRUST_OVERRIDES["curFaq"]） | 无 |

要把任意一种拉满，向 `content/` 目录丢一个 `sub_languages_<lang>.py` 或 `about_batch_<lang>.py`，跑一次构建，结束。

---

## 四、部署（GitHub Pages）

1. 全部文件提交到 `main` 分支并 push（包括生成的 28 个语言目录、currencies/、guides/、support/）
2. 仓库 Settings → Pages：Branch 选 `main`，目录选 `/ (root)`
3. 域名：根目录已有 `CNAME` 文件（内容 `fxverter.com`）。注册域名后，在域名商处添加 4 条 A 记录：`185.199.108–111.153` 指向根域名，GitHub Pages 会自动绑定并签发 HTTPS
4. 上线后：[Google Search Console](https://search.google.com/search-console) 添加资源 `fxverter.com`，提交 `https://fxverter.com/sitemap.xml`，并对首页"请求编入索引"

**IndexNow（必应/雅虎等引擎的秒级推送）**：每次 push 部署完成后跑一次

```bash
python submit-indexnow.py            # 把 sitemap 里全部收录页推送给必应等引擎
python submit-indexnow.py --dry-run  # 只看 payload 不发送
```

所有权靠根目录的密钥文件 `ebad7e82a81a05f950421869b7058a56.txt`（内容 = 文件名，已在仓库里），部署上去即自动完成验证，必应站长平台的 IndexNow 面板无需任何配置。脚本把 sitemap 里的全部 URL 一次性 POST 给 `api.indexnow.org`（同时路由到 Bing / Yandex / Seznam / Naver，单次上限 1 万条）。返回 200/202 即成功；403/422 说明密钥文件还没部署上去。大改版后尤其要跑——它能让必应尽快用新快照替换旧数据（比如"标题重复"这类基于旧爬取的告警会随之消除）。

**统计**：Cloudflare Web Analytics 代码已内置在全部页面（token 已配置）。登录 [dash.cloudflare.com](https://dash.cloudflare.com) → Web Analytics 即可看到访问量、国家、来源。

---

## 五、PWA 说明（安装横幅 + 原生安装入口）

**安装横幅（所有页面底部）**：未安装访客每 **12 小时**自动弹一次底部安装横幅（进入页面约 4 秒后滑入）。点"暂不/Not now"关闭后 12 小时内不再弹；点"安装"时：

- **Android / 桌面 Chrome/Edge**：直接调起浏览器原生安装弹窗（`beforeinstallprompt`）
- **iOS Safari**：iOS 不支持原生安装提示，横幅改为常驻显示"点按分享按钮 → 添加到主屏幕"的操作引导
- 已安装（standalone 模式）或 `appinstalled` 事件触发后横幅永久隐藏（localStorage 记 `installed`）
- 时间戳存 localStorage 键 `fxInstLast`，改横幅文案/逻辑去 `content/ui_strings.py` 的 `inst*` 五个键（29 语言）+ `index.html` 的 `#pwa-install` 脚本，然后重跑构建

**浏览器原生入口**（仍然并存）：

- **桌面 Chrome/Edge**：地址栏右侧出现"安装"图标（⊕ 或显示器图标），点击后 Fxverter 变成独立窗口应用
- **手机**：浏览器菜单里出现"添加到主屏幕/安装应用"，安装后桌面出现 Fxverter 图标（青色渐变 💱）
- **离线能力**：装过之后断网也能打开最近访问过的页面，汇率显示最后一次缓存的数据
- 开发者工具验证：F12 → Application → Manifest 可看到应用配置；Service Workers 面板可见已注册的 `sw.js`

本地 `file://` 打开单个 HTML 时不加载 PWA（属预期行为，保持单文件可用性）；本地测横幅需 `http://localhost` 并把 localStorage 的 `fxInstLast` 清零或设为 12 小时前。

---

## 五+、支持页（赞助可乐）+ Creem 收款配置教程

支持页由 `build_support_page()`（build-lang-pages.py）生成。**所有文案、档位、认领表单标签都在 `content/trust_l10n.py` 的 `TRUST_OVERRIDES["support"]` 里（29 种语言各一份）**，不在 `content_ui.py` 里改。

### 0. 合规前提（为什么是"名单产品"而不是"捐赠"）

Creem 是 **Merchant of Record（记录商户）**：它作为转售方为每笔交易开票、代缴税费，因此**每笔收款必须对应一个交付了价值的产品，纯捐赠/打赏不符合其模式**（Lemon Squeezy、Paddle 等同类 MoR 平台同样禁止 donation）。

本站做法：把"支持"做成**数字商品，交付物 = 买家名字登上支持页的支持者名单**（可附一句话、可匿名）。文案已明确写出（"这不是捐款，而是一份数字谢礼……"），档位只是商品命名风格。支持页现已预置三档文案与"收款链接配置中"过渡提示，只等贴入链接。

### 1. Creem 创建三个产品（约 10 分钟）

1. 注册/登录 [creem.io](https://www.creem.io) Dashboard
2. 左侧 **Products → New Product**，依次创建三个**一次性（one-time）**产品：
   | 产品名（可自定） | 价格 | 说明（可自定） |
   |---|---|---|
   | A can of Coke / 一罐可乐 | **$2** | Your name on the Fxverter supporters wall |
   | A six-pack / 六罐装 | **$9** | 同上 |
   | A whole crate / 一整箱 | **$29** | 同上 |
3. 每个产品创建后进入详情页，复制 **Checkout Link**（形如 `https://www.creem.io/checkout/prod_xxxxxx`）
4. 打开 `content/trust_l10n.py`，找到 `TRUST_OVERRIDES["support"]`，把链接填进**每种语言**的 `tiers` 第三个元素：
   ```python
   "tiers": [("一罐可乐", "$2", "https://www.creem.io/checkout/prod_xxx"),
             ("六罐装",    "$9", "https://www.creem.io/checkout/prod_yyy"),
             ("一整箱",    "$29", "https://www.creem.io/checkout/prod_zzz")],
   ```
   （链接三个语言目录里是同一组，直接全部替换即可；也可以按语言用不同价位）
5. 重新构建后：档位行自动变成可点击的 Creem 结账按钮，"收款链接正在配置中"提示**自动消失**

> 只想先上线、暂时不做自动化？到这里就完成了，跳到第 6 节手动维护名单。

### 2. Creem 配置 Webhook（自动化名单的前置）

1. Dashboard → **Developers → Webhooks → Create Webhook**
2. **URL** 先填占位（下一步部署完 Worker 再回来改成真实地址）：`https://暂定.workers.dev/creem-webhook`
3. 订阅事件：勾选 **payment.succeeded**、**checkout.completed**（名称以界面实际为准，含"支付成功"语义的事件都勾上）
4. 创建后**复制 Webhook Signing Secret**（`whsec_...`），第 3 步要用
5. 记下界面标注的**签名校验方式**（header 名称/算法），部署 Worker 后按它补校验代码

### 3. 部署 Cloudflare Worker（约 15 分钟，免费额度够用）

1. 登录 [dash.cloudflare.com](https://dash.cloudflare.com) → **Workers & Pages → Create → Create Worker**，名字随意（如 `fxverter-creem`）→ Deploy
2. 点 **Edit code**，把仓库根目录 **`creem-worker.js`** 的全部内容粘贴进去 → **Deploy**
3. 绑定 KV：Worker → **Settings → Bindings → Add → KV Namespace**；先去 **Storage & Databases → KV → Create Namespace** 建一个（如 `fxverter-creem`），然后绑定，**Variable name 必须填 `KV`**
4. 加环境变量：**Settings → Variables and Secrets → Add**：
   | 变量名 | 值 | 说明 |
   |---|---|---|
   | `CREEM_WEBHOOK_SECRET` | 第 2 步复制的 `whsec_...` | webhook 签名密钥 |
   | `ALLOWED_ORIGIN` | `https://fxverter.com` | CORS 白名单（本地调试可临时加 `http://127.0.0.1:8437`）|
5. 回到 Worker 概览页记下地址（形如 `https://fxverter-creem.<你的子域>.workers.dev`）
6. **回填 Creem Webhook URL**：把第 2 步的占位改成 `https://fxverter-creem.<子域>.workers.dev/creem-webhook`，保存。Creem 后台一般有 **Send test** 按钮，点了之后去 Worker → Logs 应能看到一条请求
7. **补签名校验（上线前必做）**：`creem-worker.js` 里标了 `TODO` 的位置，按第 2 步记录的签名方式验证 `x-creem-signature`（或实际 header），验证不过返回 401。没有这一步，任何知道地址的人都能伪造"已付款"记录

### 4. 站点侧接线（1 分钟）

`build-lang-pages.py` 顶部：

```python
SUPPORTERS_API = "https://fxverter-creem.<你的子域>.workers.dev/supporters"
```

重新构建。此时支持页（29 种语言）自动出现两样东西：

- **名单墙从 API 实时渲染**：`/supporters` 返回的 JSON 会替换静态兜底名单（`content/supporters.py` 的内容仍留在 HTML 里作 SEO/无 JS 兜底）
- **"已经支持了？认领你的名单"表单**：买家填**支付邮箱 + 展示名（可匿名）**提交 → Worker 核对该邮箱 30 天内确有 Creem 支付记录 → 名字进入名单 → 刷新页面即可见。不配置 `SUPPORTERS_API` 时这两样都不会出现，页面保持纯静态

### 5. 端到端测试清单

1. Creem 后台若有 **Test Mode**，先开测试模式走一遍真实结账
2. 支付成功 → Worker **Logs** 应出现一条 `/creem-webhook` 请求（200）
3. 打开线上支持页 → 认领表单填**支付时用的邮箱** + 展示名 → 提交显示 ✓
4. 刷新页面 → 名单墙出现该名字（`/supporters` 有 5 分钟 `Cache-Control`，本地验证可加 `?t=` 参数绕过）
5. 负路径：随便填一个没付过款的邮箱 → 应提示"暂未找到匹配的支付记录"

### 6. 手动维护名单（不用 Worker 的兜底）

支持者名字维护在 `content/supporters.py`：

```python
SUPPORTERS = [
    {"name": "Ada", "tier": "Hero", "message": "Great tool!"},
    # 仅收录本人同意的名字；tier 是档位标签，message 可省略
]
```

改完重新构建即可。注意：若已配置 `SUPPORTERS_API`，运行时 API 名单会覆盖静态名单，历史名单要迁进 Worker 的 KV（把 `content/supporters.py` 里的条目手工 `PUT` 到 KV 的 `supporters` 键，格式 `[{name, message, tier, ts}]`）。

### 7. 常见问题排查

| 现象 | 原因与处理 |
|---|---|
| 付款了但 Worker Logs 没有请求 | Webhook URL 填错 / 事件没订阅 / Creem 侧未保存，回第 2 步检查 |
| Worker 收到请求但名单没更新 | 事件类型不匹配（脚本用 `succeeded|completed|paid` 正则过滤），看日志里的实际 `eventType` 调整 |
| 认领提示"暂未找到支付记录" | 认领邮箱与支付邮箱不一致；或 KV `paid:` 记录已过 30 天 |
| 浏览器控制台 CORS 报错 | Worker 的 `ALLOWED_ORIGIN` 没包含当前站点域名 |
| 名单更新了但页面没变 | `/supporters` 有 5 分钟缓存；或页面是旧缓存（大改动记得 `sw.js` 版本号 +1） |
| 想临时下线自动化 | 把 `SUPPORTERS_API` 置空重新构建，页面回到纯静态名单 |

### 8. 反馈表单（splitforms）

- 独立页 `/feedback/`（29 种语言）：表单直接铺在页面上，提交到 `https://splitforms.com/api/submit`（access_key 已内置），后台登录 splitforms.com 查看收件
- 首页/二级页工具栏的 ✎ 按钮是内嵌面板，提交地址相同
- 相关文案位置：反馈页在 `trust_l10n.py` 的 `FEEDBACK`；联系页"更快的方式"段落指向 `/feedback/`

---

## 六、发布新内容检查清单

1. 改源文件（见上表）
2. `python build-lang-pages.py`
3. 浏览器抽查：根页 + 一两个语言页 + 相关内容页
4. push 到 GitHub
5. 部署生效后 `python submit-indexnow.py`，推送新 URL 给必应等引擎
6. 大改动（新页面类型/新语言）时：把 `sw.js` 版本号 +1，确保老访客拿到新缓存
