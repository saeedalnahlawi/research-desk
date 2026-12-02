# Amazon (AMZN, NASDAQ) — the capex inversion

_Working note. 2 December 2026. All company figures from SEC EDGAR XBRL (FY2025 10-K); price from Nasdaq (1 Dec 2026)._

## What the filings say

| Input | FY2025 | Source |
|---|---|---|
| Revenue | $716,924m | `RevenueFromContractWithCustomerExcludingAssessedTax` |
| Operating income | $79,975m (11.2%) | `OperatingIncomeLoss` |
| Depreciation & amortisation | $65,756m (9.2%) | `DepreciationDepletionAndAmortization` |
| Capex | $131,819m (18.4%) | `PaymentsToAcquireProductiveAssets` |
| Operating cash flow | $139,514m | `NetCashProvidedByUsedInOperatingActivities` |
| Net income | $77,670m | `NetIncomeLoss` |
| Total debt | $68,836m | `LongTermDebt` |
| Cash | $86,810m | `CashAndCashEquivalentsAtCarryingValue` |
| Shares | 10,813.1m | dei cover page |
| Effective tax | 19.7% | tax ÷ (net income + tax) |

Market cap $2,838bn, enterprise value $2,820bn at $262.48.

## The inversion

Capex intensity, by year: **9.2% (2023) → 13.0% (2024) → 18.4% (2025)**.

Free cash flow to the firm = NOPAT $63,180m + D&A $65,756m − capex $131,819m = **−$2,883m**.

It is negative. A standard DCF fed this number produces a negative terminal value and a
value per share of about minus $3 — not because Amazon is worthless, but because a
perpetuity of cash consumption has no meaning. The general DCF script (`value_dcf.py`) does
exactly that, and its output should be ignored; it is kept as a demonstration of the failure.

Reported free cash flow (operating cash flow less capex) is $7,695m, a **0.3% yield on
enterprise value**.

## Forecasting the capex path

`scripts/value_amzn_forecast.py` — ten explicit years, revenue growth fading 12% → 5%, EBIT
margin walking 11.2% → 12.0%, capex intensity walking 18.4% → 11.0% of revenue, tax 19.7%,
WACC 11.51% (risk-free 5.12%, ERP 4.5%, beta 1.466 from a five-year regression on SPY, R² 0.49),
terminal growth 3%.

- PV of forecast FCFF: $271bn
- PV of terminal value: $542bn (67% of EV)
- EV $813bn → equity $830bn → **$76.80 per share** against a market price of $262.48

Scenarios: bear $41.26 (margin 11.2%, capex still 14%), base $76.80, bull $111.99 (margin 14%,
capex 9%). Sensitivity at WACC 9.51%: $97–$124.

**Do not read $76.80 as a target price.** The model is systematically conservative for this
company: it prices a blended 12% margin while AWS — the profit engine — is not separated out;
it assumes capex never earns above its cost of capital; and it ignores buybacks. Its value is
that it makes the assumption visible.

## The number the price actually needs

Required steady-state FCFF = EV × (WACC − terminal growth). Then, holding the base model's
2035 revenue of $1,709bn, the EBIT margin needed to deliver it:

| Cost of capital | FCFF required | Multiple of today's EBIT | EBIT margin needed on 2035 revenue |
|---|---|---|---|
| 8.0% | $141bn | 1.8x | **10.3%** |
| 9.5% | $182bn | 2.3x | **13.3%** |
| 11.5% | $240bn | 3.0x | **17.5%** |

At an 8% cost of capital, today's price is justified by **continuing exactly as now** — a 10.3%
margin is what Amazon already earns. At 11.5%, the price needs margins to rise two-thirds.

That single line of the table is the whole investment case: not growth, not capex — the
discount rate. A defensive view of the risk gets you $262; a demanding one gets you $77.

## Where this could be wrong

1. **AWS is not modelled separately.** Roughly a third of revenue carries far higher margins;
   a segment DCF would value the retail business as a capex machine and AWS on its own
   economics. Blending them into 11–12% is the single biggest simplification here.
2. **Capex is treated as pure cost.** If the 2025–26 buildout (data centres, custom silicon)
   earns a return above the cost of capital, some of that $132bn is investment, not expense —
   and the FCFF measure double-counts the pain.
3. **Buybacks and share count** are held flat at 10.8bn.
4. **Beta 1.466** comes from five years of daily returns; a longer window or a peer-based beta
   would move WACC by a point or more, which — as the table shows — moves value by 30%+.

## A bug this caught

The first run reported **capex of zero** and an FCFF of $139bn, valuing Amazon at $207 a share.
Amazon stopped tagging `PaymentsToAcquirePropertyPlantAndEquipment` after 2016 and reports
`PaymentsToAcquireProductiveAssets` instead, so the script picked a stale series. The same
pattern as the Coca-Cola debt tag: a fallback that returns whichever series exists rather than
the one that covers the base year. Cross-checking capex against revenue (18.4%) is what caught it.

## Reproduce

```bash
python3 scripts/fetch_sec.py --tickers AMZN
python3 scripts/load_sqlite.py
python3 scripts/fetch_prices.py --tickers AMZN SPY --years 5
python3 scripts/estimate_beta.py --stock data/prices/AMZN.csv --index data/prices/SPY.csv
python3 scripts/value_amzn_forecast.py
```
