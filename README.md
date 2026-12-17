# 💱 Fxverter

> **[🌐 fxverter.com](https://fxverter.com)** · No API key · No sign-up · 141 currencies · 29 languages | [🇨🇳 中文说明](#-中文版)

A free, multilingual online currency converter. Conversion calculations run in your browser, while your browser makes network requests to third-party rate providers, Cloudflare Web Analytics and Google Fonts. No account or API key is required — open the website and convert, or install it as an app (PWA). See the [Privacy Policy](https://fxverter.com/privacy/) for details.

---

## ✨ Features

- 💱 **141 currencies** from every corner of the world
- 🌍 **29 languages** with automatic browser-language detection, full RTL support for Arabic and Persian
- 🔄 **3 switchable data sources**:
  - [Frankfurter](https://frankfurter.dev) — ECB reference rates, most stable, ~30 major currencies
  - [ExchangeRate-API](https://www.exchangerate-api.com) — 160+ currencies, free tier
  - [Fawaz Currency API](https://github.com/fawazahmed0/exchange-api) — 170+ currencies, CDN-hosted, zero CORS
- ⚡ **Smart caching** — rates are fetched once per session per base currency; missing pairs fall back to another source automatically
- 📲 **Installable app (PWA)** with a guided install banner — offered once every 12 hours until installed or dismissed (with native install prompt on Android/desktop and "Add to Home Screen" guidance on iOS); works offline after install with the last known rates
- 📊 **Per-currency pages** (e.g. [USD](https://fxverter.com/currencies/usd/)) with 30/90-day trend charts, quick facts, a calculator and — across all 56 indexed currencies — a written deep-dive profile (history, drivers, practice, FAQ) in all 29 languages; non-English BGN pages remain available but temporarily noindex during the 2026 Bulgaria euro-changeover review
- 🔀 **Currency-pair pages** (e.g. [USD to EUR](https://fxverter.com/currencies/usd-to-eur/)) — interactive converter, a dated reference-rate snapshot with common-amount tables in both directions, and pair-specific FAQs in 29 languages. Rates are indicative; provider availability and update schedules vary.
- 📚 **Plain-language exchange-rate guides** (e.g. [how exchange rates work](https://fxverter.com/guides/))
- 🌓 Light / dark / auto **theme**, 3-level **font-size control** (A / A+ / A++) for accessibility
- 🔖 Saved currency pairs, share button, in-page feedback form
- ♥ **"Buy us a Coke" support tiers** (Creem checkout) and a supporters wall on the [support page](https://fxverter.com/support/) — payments can update the wall automatically via the Cloudflare Worker in [`creem-worker.js`](creem-worker.js); plus a contact address (hello@fxverter.com)
- 🔒 **Privacy-aware** — conversion calculations run locally in your browser. Your browser still makes requests to third-party rate providers, Cloudflare Web Analytics and Google Fonts. See the [Privacy Policy](https://fxverter.com/privacy/).

## 🚀 How to use

1. **Online:** visit **[fxverter.com](https://fxverter.com)** — the root page auto-redirects to your language
2. **Install as an app:** open the site in Chrome/Edge/Safari and accept the install banner (or use the browser's "Install app" / "Add to Home Screen") — it then works like a native app, even offline
3. **Self-host:** the site is 100% static HTML — clone the repo and serve it from any static host (GitHub Pages, Cloudflare Pages, …)

## 🛠️ Development

Source files generate the whole site (currently about 5,162 static pages). After editing a source file, build in an isolated copy first; verify the generated sitemap and index directives, then sync only the affected HTML and `sitemap.xml`:

```bash
python build-lang-pages.py
```

| Source file | What it controls |
|---|---|
| `index.html` | Main template: UI, styles, converter logic, head meta. All 29 language pages are generated from it |
| `page_content.py` | About/FAQ translations (28 languages) |
| `content/ui_strings.py` | UI strings — buttons, banners, install prompt (29 languages) |
| `content/content_ui.py` | Secondary-page chrome: currency pages, guides, support page |
| `content/currencies.py` | Currency profiles: flag, country, symbol, minor unit, about text |
| `content/currency_names.py` | Generated CLDR currency/region names for the 28 non-English languages (static localization) |
| `content/currency_sources.py` | Primary-source links for currency pages: central banks, ECB reference rates, BIS survey |
| `guides/*.md` | Exchange-rate guide articles (canonical English source) |
| `content/site_config.py` | Indexation policy: which languages/currencies are search-indexed; everything else is noindexed |
| `content/trust_l10n.py` | About / Privacy / Terms / Contact / Feedback pages + support-page copy (29 languages: 7 in the main file + 22 drop-in `trust_l10n_<lang>.py` extensions) |
| `content/currency_articles.py` + `content/currency_articles_b2_en.py` | Long-form currency articles (English, 56 currencies) |
| `content/currency_articles_l10n.py` + `content/*_b1a_<lang>.py` / `*_b1b_<lang>.py` / `*_b2_<lang>.py` | Currency-article translations (all 29 languages, auto-discovered drop-in files per language) |
| `content/pair_pages.py` + `content/pair_pages_l10n_<lang>.py` | Currency-pair pages ("USD to EUR"): pair list, per-language copy and UI strings (29 languages) |
| `content/guide_articles_*.py` | Guide-article translations (drop-in per language, 29 languages) |
| `creem-worker.js` | Optional Cloudflare Worker: Creem webhook → automatic supporters wall (see DEVELOPMENT.md) |

See `DEVELOPMENT.md` for the full workflow (build, deploy to GitHub Pages with the `fxverter.com` CNAME, PWA notes, checklist).

## 🌐 Language versions

Each language has its own directory (`/tr/`, `/zh/`, `/ja/`, …, 29 in total) with localized static HTML. All 29 language homes are in the search-index policy and interlinked via `rel="alternate" hreflang`. Currency pages are indexed only when both a localized currency profile and a complete article exist; non-English BGN pages remain available but are temporarily `noindex` while the 2026 Bulgaria euro-changeover wording is maintained. Pair pages and guides also pass page-specific completeness checks. The `bn/fa/lo/th/tl` trust-page translations remain available but their About / Privacy / Terms / Contact pages are `noindex`, excluded from the sitemap and excluded from trust-page hreflang until legal/privacy review is complete. Pages without complete editorial content remain available to visitors but are noindexed and omitted from the sitemap.

**EN** English · **TR** Türkçe · **DE** Deutsch · **FR** Français · **ES** Español · **PT** Português · **RU** Русский · **ZH** 中文 · **JA** 日本語 · **KO** 한국어 · **AR** العربية · **HI** हिन्दी · **ID** Bahasa Indonesia · **MS** Bahasa Melayu · **TL** Filipino · **IT** Italiano · **NL** Nederlands · **PL** Polski · **UK** Українська · **SV** Svenska · **TH** ไทย · **LO** ພາສາລາວ · **VI** Tiếng Việt · **EL** Ελληνικά · **BN** বাংলা · **FA** فارسی · **CS** Čeština · **RO** Română · **DA** Dansk

## ⚠️ Disclaimer

All exchange rates are **indicative only** and sourced from free, open APIs. Do not use for financial transactions, bank transfers, or official accounting. Always verify rates with your bank or financial institution.

---

## 🇨🇳 中文版

免费、多语言的在线货币换算器。换算在浏览器中完成，但浏览器会向第三方汇率服务商、Cloudflare Web Analytics 和 Google Fonts 发起网络请求。无需账号或 API 密钥。打开网站即可换算，也可安装为应用（PWA）。详见[隐私政策](https://fxverter.com/zh/privacy/)。

### ✨ 功能

- 💱 **141 种货币**，覆盖全球
- 🌍 **29 种界面语言**，自动检测浏览器语言；阿拉伯语和波斯语完整支持从右到左（RTL）
- 🔄 **3 个可切换的数据源**：
  - [Frankfurter](https://frankfurter.dev) — 欧洲央行参考汇率，最稳定，约 30 种主要货币
  - [ExchangeRate-API](https://www.exchangerate-api.com) — 160+ 种货币，免费额度
  - [Fawaz Currency API](https://github.com/fawazahmed0/exchange-api) — 170+ 种货币，CDN 分发，零 CORS 限制
- ⚡ **智能缓存** — 每个会话每种基准货币只请求一次；某数据源缺少的货币对会自动切换到其他源获取
- 📲 **可安装应用（PWA）** — 带引导式安装横幅，未安装时每 12 小时提醒一次（可关闭）；Android/桌面调起浏览器原生安装弹窗，iOS 显示"添加到主屏幕"引导；安装后离线可用，显示最后一次缓存的汇率
- 📊 **币种详情页**（如 [人民币 CNY](https://fxverter.com/zh/currencies/cny/)）：30/90 天趋势图、币种资料、汇率计算器——56 个收录币种均有 29 种语言的深度长文；非英语 BGN 页仍可访问，但在 2026 年保加利亚欧元过渡复核期间暂不索引
- 🔀 **货币对页**（如 [美元兑欧元](https://fxverter.com/zh/currencies/usd-to-eur/)）：交互式换算器、附日期的参考汇率快照与双向常用金额表、货币对 FAQ——29 种语言
- 📚 **汇率科普指南**（如[汇率是怎么定出来的](https://fxverter.com/zh/guides/)）
- 🌓 浅色/深色/跟随系统**主题**，三档**字号调节**（A / A+ / A++）
- 🔖 收藏常用货币对、分享按钮、页面内反馈表单
- ♥ **"请我们喝杯可乐"赞助档位**（Creem 结账）与支持者名单，见[支持页](https://fxverter.com/zh/support/)——通过仓库里的 [`creem-worker.js`](creem-worker.js)（Cloudflare Worker）可实现付款后名单自动更新；联系邮箱 hello@fxverter.com
- 🔒 **隐私说明** — 换算在本地浏览器中完成，但浏览器会向第三方汇率服务商、Cloudflare Web Analytics 和 Google Fonts 发起网络请求。详见[隐私政策](https://fxverter.com/zh/privacy/)

### 🚀 如何使用

1. **在线：** 访问 **[fxverter.com](https://fxverter.com)** — 首页会按浏览器语言自动跳转
2. **安装为应用：** 在 Chrome/Edge/Safari 中打开网站，接受安装横幅（或用浏览器的"安装应用 / 添加到主屏幕"）——之后像原生应用一样使用，离线也能打开
3. **自托管：** 本站是 100% 静态 HTML — 克隆仓库后可部署到任意静态托管（GitHub Pages、Cloudflare Pages 等）

### 🛠️ 开发说明

源文件生成整站（当前构建约 5162 个静态页面）；改完源文件后应先在隔离副本运行一次构建，确认 sitemap、robots、canonical 和 hreflang 后，再同步受影响的 HTML 和 sitemap：

```bash
python build-lang-pages.py
```

| 源文件 | 管什么 |
|---|---|
| `index.html` | 主模板：界面、样式、换算逻辑、head 元信息。29 个语言页都由它生成 |
| `page_content.py` | About/FAQ 正文翻译（28 种语言） |
| `content/ui_strings.py` | UI 文案——按钮、横幅、安装提示（29 种语言） |
| `content/content_ui.py` | 二级页面框架：币种页、指南页、支持页 |
| `content/currencies.py` | 币种档案：国旗、国家、符号、辅币单位、介绍 |
| `content/currency_names.py` | 构建时生成的 CLDR 币种/地区名（28 个非英语语言静态本地化） |
| `content/currency_sources.py` | 币种页的一手来源：各国央行、欧洲央行参考汇率、BIS 调查 |
| `guides/*.md` | 汇率指南文章（英文权威源） |
| `content/site_config.py` | 收录策略：哪些语言/币种进搜索引擎，其余 noindex |
| `content/trust_l10n.py` | 关于/隐私/条款/联系/反馈页 + 支持页文案（本体 7 种语言 + 22 个 drop-in 扩展） |
| `content/currency_articles.py` + `content/currency_articles_b2_en.py` | 币种深度文章（英文，56 个币种） |
| `content/currency_articles_l10n.py` + `content/*_b1a_<lang>.py` / `*_b1b_<lang>.py` / `*_b2_<lang>.py` | 币种文章翻译（全部 29 种语言，文件名自动发现） |
| `content/pair_pages.py` + `content/pair_pages_l10n_<lang>.py` | 货币对页（"USD 兑 EUR"）：配对清单、各语言文案与 UI 字符串 |
| `content/guide_articles_*.py` | 指南文章翻译（每语言一个 drop-in 文件） |
| `creem-worker.js` | 可选的 Cloudflare Worker：Creem 回调 → 自动支持者名单（见 DEVELOPMENT.md） |

完整流程（构建、GitHub Pages 部署绑定 fxverter.com、PWA 说明、检查清单）见 `DEVELOPMENT.md`。

### ⚠️ 免责声明

所有汇率均为**仅供参考**的参考汇率，来自免费公开 API。请勿用于金融交易、银行汇款或正式记账——进行任何交易前请与银行或金融机构核实。

### 📄 许可证

MIT — 可自由使用、修改和分发。

---

## 🇹🇷 Türkçe

Tarayıcıda tamamen çalışan, ücretsiz ve çok dilli bir döviz çevirici. Sunucu yok, hesap gerekmez, takip yok — siteyi açın ve çevirin, ya da uygulama (PWA) olarak kurun.

**Öne çıkanlar:** 141 para birimi · 29 dil (otomatik algılama) · 3 veri kaynağı: [Frankfurter](https://frankfurter.dev) (ECB, ~30 ana para birimi), [ExchangeRate-API](https://www.exchangerate-api.com) (160+), [Fawaz Currency API](https://github.com/fawazahmed0/exchange-api) (170+) · akıllı önbellekleme, eksik parlar otomatik yedek kaynağa düşer · 12 saatlik döngüyle kurulum bildirimi gösteren, kurulumdan sonra çevrimdışı çalışan **PWA** · para başına trend grafiği ve hesap makinesi olan 141 ayrı sayfa · açıklayıcı döviz kuru rehberleri · açık/koyu/otomatik tema · 3 kademeli yazı boyutu (A / A+ / A++) · kayıtlı çiftler, paylaşım, geri bildirim formu · [destek sayfası](https://fxverter.com/tr/support/) ve hello@fxverter.com iletişim adresi · çerez yok, hesap yok, takip yok.

**Kullanım:** [fxverter.com](https://fxverter.com) adresini ziyaret edin; tarayıcı Chrome/Edge/Safari ise "Yükle / Ana ekrana ekle" ile uygulamayı kurun (kurulumdan sonra çevrimdışı çalışır). Site 100% statiktir — repoyu klonlayıp herhangi bir statik barındırıcıda çalıştırabilirsiniz.

**Geliştirme:** Kaynak dosyaları düzenledikten sonra tüm siteyi (5,100+ sayfa) yeniden üretmek için bir kez çalıştırın: `python build-lang-pages.py`. Ayrıntılar için `DEVELOPMENT.md`.

**Yasal uyarı:** Tüm kurlar yalnızca **gösterge niteliğindedir** ve ücretsiz, açık API'lerden alınır. Finansal işlemler, banka transferleri veya resmi muhasebe için kullanmayın; bankanızla doğrulayın.

---

## 🇩🇪 Deutsch

Ein kostenloser, mehrsprachiger Währungsrechner. Die Umrechnungen laufen im Browser; dabei stellt der Browser Netzwerkverbindungen zu Drittanbietern für Wechselkurse, Cloudflare Web Analytics und Google Fonts her. Kein Konto und kein API-Schlüssel erforderlich. Website öffnen und umrechnen oder als App (PWA) installieren. Einzelheiten stehen in der [Datenschutzerklärung](https://fxverter.com/de/privacy/).

**Highlights:** 141 Währungen · 29 Sprachen (automatische Erkennung) · 3 Datenquellen: [Frankfurter](https://frankfurter.dev) (EZB, ~30 Hauptwährungen), [ExchangeRate-API](https://www.exchangerate-api.com) (160+), [Fawaz Currency API](https://github.com/fawazahmed0/exchange-api) (170+) · intelligentes Caching, fehlende Paare weichen automatisch auf eine andere Quelle aus · **PWA** mit Installationsbanner im 12-Stunden-Rhythmus, nach der Installation offline nutzbar · 141 einzelne Währungsseiten mit Trendchart und Rechner · verständliche Wechselkurs-Ratgeber · Hell-/Dunkel-/Auto-Design · 3 Schriftgrößen (A / A+ / A++) · gespeicherte Paare, Teilen, Feedback-Formular · [Support-Seite](https://fxverter.com/de/support/) und Kontakt hello@fxverter.com · Umrechnungen laufen lokal im Browser; Netzwerkverbindungen bestehen zu Drittanbietern für Wechselkurse, Cloudflare Web Analytics und Google Fonts. Details in der [Datenschutzerklärung](https://fxverter.com/de/privacy/).

**Nutzung:** [fxverter.com](https://fxverter.com) besuchen; in Chrome/Edge/Safari über „Installieren / Zum Startbildschirm hinzufügen" als App installieren (danach offline nutzbar). Die Seite ist 100 % statisch — Repository klonen und auf jedem statischen Hoster betreiben.

**Entwicklung:** Nach dem Bearbeiten der Quelldateien einmal `python build-lang-pages.py` ausführen, um die gesamte Website (5,100+ Seiten) neu zu erzeugen. Details in `DEVELOPMENT.md`.

**Haftungsausschluss:** Alle Kurse sind **nur Richtwerte** aus freien, offenen APIs. Nicht für Finanztransaktionen, Banküberweisungen oder offizielle Buchhaltung verwenden — mit deiner Bank abstimmen.

---

## 🇫🇷 Français

Un convertisseur de devises gratuit et multilingue qui fonctionne entièrement dans votre navigateur. Pas de serveur, pas de compte, pas de suivi — ouvrez le site et convertissez, ou installez-le comme application (PWA).

**Points forts :** 141 devises · 29 langues (détection automatique) · 3 sources de données : [Frankfurter](https://frankfurter.dev) (BCE, ~30 devises principales), [ExchangeRate-API](https://www.exchangerate-api.com) (160+), [Fawaz Currency API](https://github.com/fawazahmed0/exchange-api) (170+) · cache intelligent, les paires manquantes basculent automatiquement vers une autre source · **PWA** avec bannière d'installation au rythme de 12 heures, utilisable hors ligne après installation · 141 pages de devises avec graphique de tendance et calculatrice · guides clairs sur les taux de change · thème clair/sombre/auto · 3 tailles de police (A / A+ / A++) · paires enregistrées, partage, formulaire de retour · [page de soutien](https://fxverter.com/fr/support/) et contact hello@fxverter.com · pas de cookies, pas de comptes, pas de suivi.

**Utilisation :** visitez [fxverter.com](https://fxverter.com) ; dans Chrome/Edge/Safari, installez l'application via « Installer / Ajouter à l'écran d'accueil » (fonctionne ensuite hors ligne). Le site est 100 % statique — clonez le dépôt et hébergez-le où vous voulez.

**Développement :** après avoir modifié les fichiers sources, exécutez une fois `python build-lang-pages.py` pour régénérer tout le site (5,100+ pages). Détails dans `DEVELOPMENT.md`.

**Avertissement :** tous les taux sont **indicatifs** et proviennent d'API publiques gratuites. À ne pas utiliser pour des transactions financières, virements bancaires ou comptabilité officielle — vérifiez avec votre banque.

---

## 🇪🇸 Español

Un conversor de divisas gratuito y multilingüe que funciona completamente en tu navegador. Sin servidor, sin cuenta, sin rastreo — abre la web y convierte, o instálalo como app (PWA).

**Lo destacado:** 141 divisas · 29 idiomas (detección automática) · 3 fuentes de datos: [Frankfurter](https://frankfurter.dev) (BCE, ~30 divisas principales), [ExchangeRate-API](https://www.exchangerate-api.com) (160+), [Fawaz Currency API](https://github.com/fawazahmed0/exchange-api) (170+) · caché inteligente, los pares que faltan pasan automáticamente a otra fuente · **PWA** con banner de instalación cada 12 horas, funciona sin conexión tras instalarla · 141 páginas por divisa con gráfico de tendencia y calculadora · guías claras sobre tipos de cambio · tema claro/oscuro/auto · 3 tamaños de fuente (A / A+ / A++) · pares guardados, botón de compartir, formulario de feedback · [página de apoyo](https://fxverter.com/es/support/) y contacto hello@fxverter.com · sin cookies, sin cuentas, sin rastreo.

**Uso:** visita [fxverter.com](https://fxverter.com); en Chrome/Edge/Safari instala la app con «Instalar / Añadir a pantalla de inicio» (después funciona sin conexión). El sitio es 100 % estático — clona el repositorio y hazlo funcionar en cualquier alojamiento estático.

**Desarrollo:** tras editar los archivos fuente, ejecuta una vez `python build-lang-pages.py` para regenerar todo el sitio (5,100+ páginas). Detalles en `DEVELOPMENT.md`.

**Aviso legal:** todos los tipos de cambio son **solo orientativos** y provienen de APIs públicas gratuitas. No los uses para transacciones financieras, transferencias bancarias ni contabilidad oficial — verifica con tu banco.

---

## 🇯🇵 日本語

ブラウザだけで動作する、無料の多言語通貨コンバーター。サーバー不要・アカウント不要・追跡なし——サイトを開いて換算するか、アプリ（PWA）としてインストールできます。

**主な機能：** 141 通貨 · 29 言語（自動検出）· 3 つのデータソース：[Frankfurter](https://frankfurter.dev)（ECB、約 30 の主要通貨）、[ExchangeRate-API](https://www.exchangerate-api.com)（160+）、[Fawaz Currency API](https://github.com/fawazahmed0/exchange-api)（170+）·スマートキャッシュ、欠けたペアは自動で別ソースに切替 · **PWA** は 12 時間ごとのインストール案内バナー付き、インストール後はオフラインで動作 · 通貨ごとの 141 ページ（トレンドチャート・計算機付き）·わかりやすい為替ガイド · ライト/ダーク/自動テーマ · 3 段階の文字サイズ（A / A+ / A++）· 通貨ペアの保存、共有、フィードバックフォーム · [サポートページ](https://fxverter.com/ja/support/)と連絡先 hello@fxverter.com · クッキーなし・アカウントなし・追跡なし。

**使い方：** [fxverter.com](https://fxverter.com) にアクセス。Chrome/Edge/Safari なら「インストール / ホーム画面に追加」でアプリとして導入できます（導入後はオフラインで動作）。サイトは 100% 静的 — リポジトリをクローンして任意の静的ホスティングで運用できます。

**開発：** ソースファイルを編集したら `python build-lang-pages.py` を一度実行してサイト全体（5,100+ ページ）を再生成。詳細は `DEVELOPMENT.md`。

**免責事項：** 表示されるレートは**参考値**であり、無料の公開 API からのものです。金融取引・銀行送金・正式な会計には使用しないでください。取引の前に銀行で確認してください。

---

## 🇧🇷 Português

Um conversor de moedas gratuito e multilíngue. As conversões são feitas no navegador, que também faz solicitações de rede a provedores de taxas de terceiros, ao Cloudflare Web Analytics e ao Google Fonts. Não é necessário criar conta nem usar chave de API. Abra o site e converta, ou instale como aplicativo (PWA). Consulte a [Política de Privacidade](https://fxverter.com/pt/privacy/).

**Destaques:** 141 moedas · 29 idiomas (detecção automática) · 3 fontes de dados: [Frankfurter](https://frankfurter.dev) (BCE, ~30 moedas principais), [ExchangeRate-API](https://www.exchangerate-api.com) (160+), [Fawaz Currency API](https://github.com/fawazahmed0/exchange-api) (170+) · cache inteligente, pares ausentes caem automaticamente para outra fonte · **PWA** com banner de instalação a cada 12 horas, funciona offline após instalar · 141 páginas por moeda com gráfico de tendência e calculadora · guias claros sobre câmbio · tema claro/escuro/automático · 3 tamanhos de fonte (A / A+ / A++) · pares salvos, compartilhar, formulário de feedback · [página de apoio](https://fxverter.com/pt/support/) e contato hello@fxverter.com · conversões no navegador; solicitações de rede a provedores de taxas de terceiros, Cloudflare Web Analytics e Google Fonts. Consulte a [Política de Privacidade](https://fxverter.com/pt/privacy/).

**Como usar:** visite [fxverter.com](https://fxverter.com); no Chrome/Edge/Safari, instale o app via «Instalar / Adicionar à Tela de Início» (depois funciona offline). O site é 100% estático — clone o repositório e hospede onde quiser.

**Desenvolvimento:** depois de editar os arquivos-fonte, execute uma vez `python build-lang-pages.py` para regenerar todo o site (5,100+ páginas). Detalhes em `DEVELOPMENT.md`.

**Aviso legal:** todas as taxas são **apenas indicativas**, de APIs públicas gratuitas. Não use para transações financeiras, transferências bancárias ou contabilidade oficial — confirme com seu banco.

---

## 📄 License

MIT — free to use, modify, and distribute.

## 🙏 Credits

- [Frankfurter API](https://frankfurter.dev) — ECB reference rates
- [ExchangeRate-API](https://www.exchangerate-api.com)
- [Fawaz Currency API](https://github.com/fawazahmed0/exchange-api) by @fawazahmed0
- Built with ❤️ — [source code on GitHub](https://github.com/SeyyidKadir/fx-currency-converter)
