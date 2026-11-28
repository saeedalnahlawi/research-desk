# Coca-Cola (KO, NYSE) — what does $97.53 imply?

_Working note. 27 November 2026. All figures from SEC EDGAR XBRL company facts (FY2025 10-K), price from Nasdaq._

## The arithmetic, from the filings

| Input | Value | Source |
|---|---|---|
| Revenue FY2025 | $47,941m | XBRL `Revenues` |
| Operating income FY2025 | $13,762m (28.7% margin) | `OperatingIncomeLoss` |
| D&A | $1,050m | `DepreciationDepletionAndAmortization` |
| Capex | $2,112m (4.4% of revenue) | `PaymentsToAcquirePropertyPlantAndEquipment` |
| Total debt | $42,119m | `LongTermDebtAndCapitalLeaseObligations` |
| Cash | $10,270m | `CashAndCashEquivalentsAtCarryingValue` |
| Shares | 4,301.9m | `dei:EntityCommonStockSharesOutstanding` |
| Price (27 Nov 2026) | $97.53 | Nasdaq quote API |
| Market cap | $419.6bn | price × shares |
| Enterprise value | $451.4bn | mcap + debt − cash |
| FCFF FY2025 (derived) | ≈$10.5bn | NOPAT + D&A − capex |

EV / FCFF = **43x** for a business compounding revenue at 3.7% over three years.

## The forward model

Five-year forecast at 3.5% revenue growth, EBIT margin held at 28.7%, capex at 4.4% of revenue,
tax 17.9%, WACC 7.41% (risk-free 5.12%, ERP 4.5%, beta 0.60, cost of debt 4% pre-tax), terminal
growth 2.5%.

- PV of forecast FCFF: $45.2bn
- PV of terminal value: $172.7bn (**79% of EV**)
- Equity value: $186.0bn → **$43.25/share**

## The number that matters

Run it backwards: at $97.53, the market is pricing **5.27% perpetual growth**, against 3.7% of
realised revenue growth and a nominal-GDP anchor of roughly 4%. To justify today's price the
margin has to keep expanding for a decade, not just hold.

Sensitivity (fair value per share, WACC × terminal growth):

| WACC | g 1.5% | g 2.5% | g 3.5% |
|---|---|---|---|
| 5.41% | 58.55 | 78.14 | **118.29** |
| 6.41% | 45.05 | 56.23 | 75.10 |
| 7.41% | 36.13 | 43.25 | 54.01 |
| 8.41% | 29.79 | 34.66 | 41.52 |
| 9.41% | 25.05 | 28.56 | 33.26 |

Only the most generous corner of the grid (a 5.4% WACC) gets near the market price. That is the
honest way to say it: the valuation is not "KO is worth $43", it is "at any defensible discount
rate, the price needs growth the filings do not show".

## Where this could be wrong

1. **Equity income from bottlers is outside EBIT.** KO consolidates less than it controls; equity-method
   income from stakes in bottlers and Monster flows into net income but not into operating income, so
   FCFF understates economic earnings by roughly $1.5–2.5bn a year depending on the year. That is
   worth maybe 10–15% of value, not 50%.
2. **Buybacks.** 4,302m shares is the current count; KO retires ~1% a year, so per-share value grows
   faster than enterprise value. A per-share DCF already captures this only through the share count —
   this model holds it flat, which is conservative.
3. **Beta.** The regression in this pipeline returns 0.23 (R² 0.06) on five years of daily returns,
   which is not a number worth using for a consumer staple; 0.60 is the assumption used here and it
   is stated, not hidden. At the regression beta the valuation would be far higher, which is exactly
   why the sensitivity grid is the output rather than one number.
4. **Terminal margin.** Holding 28.7% forever is generous to the bear case and harsh to the bull case
   at the same time — a business with pricing power can defend it.

## A bug this caught

The DCF initially reported Coca-Cola with **zero debt**. KO stopped tagging `LongTermDebt` after
FY2023 and reports `LongTermDebtAndCapitalLeaseObligations` instead; the script picked whichever
concept returned a non-empty series, which was the stale one, and silently valued the equity
without subtracting $42bn of debt. The fix selects the concept that actually covers the base year.
Cross-checking against the balance sheet is what found it — not the model.

## Reproduce

```bash
python3 scripts/fetch_prices.py --tickers KO SPY --years 5
python3 scripts/fetch_sec.py --tickers KO
python3 scripts/load_sqlite.py
python3 scripts/value_dcf.py --ticker KO --beta 0.60
```
