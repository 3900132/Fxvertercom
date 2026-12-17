---
slug: mid-market-rate
title: What Is the Mid-Market Rate?
description: The mid-market rate is the midpoint between what buyers pay and sellers accept — and the benchmark you should compare money transfers against.
---

When you send money abroad or buy foreign currency, providers quote you a rate with a markup. To know whether the offer is fair, you need one number: the **mid-market rate**.

## Definition

The mid-market rate is the midpoint between the **bid** (what buyers are currently willing to pay) and the **ask** (what sellers accept) on the global currency market. It is the fairest single snapshot of a currency's value — the same rate you see on Fxverter, Google and financial news sites.

The bid and the ask are never identical. The gap between them, the **spread**, is how the wholesale market compensates for risk and liquidity. For heavily traded pairs such as EUR/USD the spread is tiny — a fraction of a percent. For thin or restricted currencies it can be several percent, which is one reason conversions in those currencies cost more.

## Where the number comes from

There is no single official mid-market rate. It is derived from prices quoted by banks and brokers in the over-the-counter foreign-exchange market, where currencies trade continuously during the working week.

Data providers and central banks then publish **reference rates** based on those prices. The European Central Bank, for example, publishes euro reference rates once each working day around 16:00 CET. Fxverter's default feed uses those ECB rates via the Frankfurter API. Other sources — ExchangeRate-API and the Fawaz Currency API — aggregate commercial and central-bank data for currencies the ECB does not cover.

This is why the number on a converter is best understood as a daily benchmark, not a price you can necessarily trade at. It tells you what the market thinks a currency is worth; it does not guarantee that any bank will sell it to you at that exact rate.

## Why your bank's rate is worse

Banks and transfer services typically hide a margin **inside** the exchange rate — often 1–4% and sometimes much more — plus fees on top. A 3% margin on a 10,000-unit transfer silently costs 300 units, usually more than any stated "fee".

The margin is easy to miss because the quote looks like a normal exchange rate. If the mid-market rate is 1.08 and you are offered 1.05, the difference is not a rounding error: it is a charge of roughly 2.8% built into the price. On a 10,000 USD transfer that is about 280 USD, whether or not the provider advertises a fee.

## How to calculate the margin you are paying

You need two numbers: the mid-market rate and the rate you were quoted, both for the same pair and the same direction.

1. Divide the quoted rate by the mid-market rate.
2. Subtract 1.
3. Multiply by 100 to express the result as a percentage.

For example: 1.05 ÷ 1.08 = 0.972; minus 1 = −0.028; multiplied by 100 = −2.8%. You are paying about 2.8% over the benchmark.

Then add any separate fees. The honest comparison is the **total cost in the currency you receive**, not the headline rate or the fee alone.

## Typical pricing, in rough terms

Costs vary by provider, corridor and amount, but the broad pattern is consistent:

- **High-street banks:** often 2–4% all-in for international transfers, with additional fixed fees on small amounts.
- **Card networks:** a foreign-exchange markup is typically built into the card rate, plus possible ATM or issuer fees abroad.
- **Online transfer services:** frequently 0.3–1.5% over mid-market plus a small fixed fee, though pricing changes and not every corridor is cheap.
- **Cash exchange:** spreads at airports and tourist counters can be much wider than online options, sometimes 5–10% or more.

These ranges are indicative, not promises. The only reliable method is to compare the all-in cost for your exact amount and destination on the day you send.

## How to use the mid-market rate

- Compare the rate you are offered with the Fxverter rate for the same pair
- Ask the provider for the **total cost in the received currency**, including all fees and margins
- Smaller differences are normal — providers need some margin — but several percent is worth shopping around
- Check the rate on the same day you send: a quote from last week is not a fair comparison
- For large amounts, ask for a firm quote and confirm how long it is valid

## Limitations to know

Mid-market rates are reference rates, usually updated once or a few times per day, not a live trading price. The exact rate of any real transfer will differ slightly; the mid-market rate is the benchmark, not the contract.

Reference rates also lag fast-moving markets. On a volatile day, or over a weekend when the ECB does not publish, the rate on a converter may be hours old. That does not make it wrong — it makes it a benchmark with a timestamp. For a large transfer, ask your provider for the rate it will actually apply, and compare that number with the latest mid-market rate you can find.

## Sources and further reading

- European Central Bank — [euro foreign exchange reference rates](https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html)
- Bank for International Settlements — [Triennial Central Bank Survey of foreign exchange turnover](https://www.bis.org/statistics/rpfx22.htm)
- Frankfurter — [open API for ECB reference rates](https://frankfurter.dev/)
- Fxverter — [how exchange rates are set](/guides/how-exchange-rates-work/) and [hidden currency fees](/guides/hidden-currency-fees/)
