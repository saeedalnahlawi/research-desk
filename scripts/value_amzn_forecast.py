#!/usr/bin/env python3
"""Amazon (AMZN) forward DCF — capex-normalisation case.

A mechanical DCF on Amazon's FY2025 filings produces NEGATIVE free cash flow to the firm:
capex was $131.8bn against $65.8bn of depreciation, so cash generation net of investment
is -$2.9bn. Perpetuating a negative number through a terminal value is meaningless, so this
model forecasts the capex path explicitly: what happens if investment intensity falls back to
a maintenance-like level by 2030 while margins hold.

Every base-year input is read from the local EDGAR database (data/research.db), not typed in.

  python3 scripts/value_amzn_forecast.py --wacc 0.1151 --g 0.03

Outputs: a per-year forecast table and a sensitivity grid on WACC x terminal growth.
"""
from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parent.parent / "data" / "research.db"


def series(con: sqlite3.Connection, concept: str) -> dict[int, float]:
    rows = con.execute(
        "SELECT end, value FROM annual WHERE ticker = 'AMZN' AND concept = ? ORDER BY end", (concept,))
    return {int(r[0][:4]): float(r[1]) / 1e6 for r in rows if r[1] is not None}


def case(con: sqlite3.Connection, wacc: float, g: float, margin_end: float,
         capex_end: float, verbose: bool = False) -> dict:
    rev = series(con, "RevenueFromContractWithCustomerExcludingAssessedTax")
    ebit = series(con, "OperatingIncomeLoss")
    da = series(con, "DepreciationDepletionAndAmortization")
    capex = series(con, "PaymentsToAcquireProductiveAssets")
    tax = series(con, "IncomeTaxExpenseBenefit")
    pbt = series(con, "IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest")
    cash = series(con, "CashAndCashEquivalentsAtCarryingValue")
    debt = series(con, "LongTermDebt")

    base = max(rev)
    r0, e0 = rev[base], ebit[base]
    # Pre-tax income is tagged inconsistently; fall back to net income + tax expense.
    if base in pbt:
        t = tax[base] / pbt[base]
    else:
        ni = series(con, "NetIncomeLoss")
        t = tax[base] / (ni[base] + tax[base])
    # Ten explicit years, not five. Amazon still grows ~12%; a five-year window hands the
    # terminal value a business that has already faded, and the answer swings by more than
    # 2x. Growth fades 12% -> 5%, margin and capex intensity walk to their end-state.
    growth = [0.12, 0.12, 0.11, 0.11, 0.10, 0.09, 0.08, 0.07, 0.06, 0.05]
    margin0 = e0 / r0
    margins = [margin0 + (margin_end - margin0) * (i + 1) / len(growth) for i in range(len(growth))]
    capex_start = capex[base] / r0
    capex_path = [capex_start + (capex_end - capex_start) * (i + 1) / len(growth)
                  for i in range(len(growth))]
    da_int = da[base] / r0

    rows, pv = [], 0.0
    r = r0
    for i, g_rev in enumerate(growth):
        prev_r = r
        r = r * (1 + g_rev)
        ebit_i = r * margins[i]
        nopat = ebit_i * (1 - t)
        da_i = r * da_int
        capex_i = r * capex_path[i]
        dnwc = 0.003 * (r - prev_r)
        fcff = nopat + da_i - capex_i - dnwc
        disc = fcff / ((1 + wacc) ** (i + 1))
        pv += disc
        rows.append((base + 1 + i, r, ebit_i, margins[i], capex_i, fcff, disc))

    fcff_next = rows[-1][5] * (1 + g)
    tv = fcff_next / (wacc - g)
    pv_tv = tv / ((1 + wacc) ** len(growth))
    # Share count comes from the dei cover page, which the facts table does not store;
    # reuse the same reader the general DCF uses so the two scripts cannot disagree.
    from value_dcf import shares_outstanding  # noqa: PLC0415  (same directory, imported lazily)
    shares_m = shares_outstanding("AMZN")
    ev = pv + pv_tv
    equity = ev - debt[base] + cash[base]

    if verbose:
        print(f"=== AMZN forward DCF · base FY{base} (USD m) ===")
        print(f"  revenue {r0:,.0f} | EBIT {e0:,.0f} ({margin0:.1%}) | D&A {da[base]:,.0f} "
              f"| capex {capex[base]:,.0f} ({capex[base]/r0:.1%}) | tax {t:.1%}")
        print(f"  debt {debt[base]:,.0f} | cash {cash[base]:,.0f} | shares {shares_m:,.1f}m")
        print("\n  year    revenue     EBIT   margin     capex      FCFF        PV")
        for y, rr, ee, mm, cc, ff, dd in rows:
            print(f"  {y}  {rr:9,.0f} {ee:8,.0f}  {mm:6.1%} {cc:9,.0f} {ff:9,.0f} {dd:9,.0f}")
        print(f"\n  PV of FCFF {pv:,.0f} | PV of TV {pv_tv:,.0f} ({pv_tv/ev:.0%} of EV)")
        print(f"  EV {ev:,.0f} - debt {debt[base]:,.0f} + cash {cash[base]:,.0f} = equity {equity:,.0f}")
        print(f"  value per share ${equity/shares_m:,.2f}")

    return {"ev": ev, "equity": equity, "shares": shares_m, "per_share": equity / shares_m,
            "pv_fcff": pv, "pv_tv": pv_tv, "fcff_2030": rows[-1][5]}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--wacc", type=float, default=0.1151)
    ap.add_argument("--g", type=float, default=0.03)
    ap.add_argument("--price", type=float, default=262.48)
    a = ap.parse_args()
    con = sqlite3.connect(DB)

    base = case(con, a.wacc, a.g, margin_end=0.12, capex_end=0.11, verbose=True)
    print(f"  market price ${a.price:,.2f} -> {base['per_share']/a.price-1:+.0%} vs model\n")

    print("=== scenarios (value per share) ===")
    for name, me, ce in [("base: margin 12.0%, capex 11%", 0.12, 0.11),
                         ("bull: margin 14.0%, capex 9%", 0.14, 0.09),
                         ("bear: margin 11.2%, capex 14%", 0.112, 0.14)]:
        r = case(con, a.wacc, a.g, margin_end=me, capex_end=ce)
        print(f"  {name:34s} ${r['per_share']:7.2f}")

    print("\n=== sensitivity: value per share (WACC x terminal g) ===")
    print("  WACC    " + "".join(f"g{g:.0%}      " for g in (0.02, 0.03, 0.04)))
    for w in (a.wacc - 0.02, a.wacc - 0.01, a.wacc, a.wacc + 0.01, a.wacc + 0.02):
        line = f"  {w:6.2%}  "
        for g in (0.02, 0.03, 0.04):
            line += f"${case(con, w, g, 0.12, 0.11)['per_share']:8.2f} "
        print(line)
    con.close()


if __name__ == "__main__":
    main()
