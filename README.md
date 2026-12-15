# Stockout Blind Spot

**A synthetic retail planning case study, not production experience.** When sales hit the inventory cap, sales are not a reliable measure of demand. The decision: switch a replenishment team’s first-pass estimator from a pooled mean to one matched by weekday, or keep the simpler method?

[Open the interactive case study](https://rydham-analytics-demos-dec16.vercel.app/stockout-blind-spot/) · [Download the Excel evidence workbook](holdout-review.xlsx)

## What the audit found

In the 126-day holdout, **771,070** rows hit their sales cap. The simulation knows what happened before the cap; over those rows **7,333,354 potential units** were missed. The weekday estimator had **4.39 units/row absolute error** compared with **4.89** for the pooled estimate, about 10% lower. This is sufficient evidence to prefer it as the first-pass estimator for this simulation. The wider interval covered **94.17%** of at-cap holdout outcomes for the weekday estimator versus **92.27%** for the mean. These figures are audit outcomes, not guarantees. Use the severity filter to see where the model should prompt review rather than an automatic order.

## Reproduce and verify

- Python 3 with NumPy: `python audit.py` regenerates `data.js` and independently checks counts, units, mean absolute error and interval invariants across the population. Seed 16126.
- Open `index.html` locally or serve with `python -m http.server 8000`. The browser loads **6,048 grouped evidence rows**, not all raw facts. Choose region, family, window, severity, estimator and interval multiplier; the trace, “What changed?” summary, evidence table and CSV respond together.
- Install Playwright and Chromium: `python -m playwright install chromium`, then run `python test_browser.py`. To select an existing browser, set `CHROMIUM_BIN` to its executable.
- Optional Excel rebuild (openpyxl): `python workbook.py`. The XLSX has native cell formulas, filtering and a summary sheet. Its structure/formulas were verified by reopening it programmatically; Excel itself was not used for validation.

## Grain and assumptions

One generated fact is one unique store × item × day: **240 stores × 160 SKUs × 168 days = 6,451,200**. Stores and SKUs have independent rates; the data adds promotion shocks, weekend peaks, trend and intermittent inventory disruption. Observed sales are the minimum of latent demand and available stock. Train only on the first 42 days, excluding days that exactly meet the cap. The 126 later days are not used for model fitting. Both estimates have a lower constraint of observed units. Day-level bands sum per-row limits and are **not** calibrated confidence intervals for total units. Caps cannot distinguish true lost sales from exact sell-through. Simulated truth is for evaluation only, and would not be available for normal operations. Neither method models substitutions, extra stock costs or live purchase decisions.

| Demonstrated skill | Working evidence |
| --- | --- |
| Retail business analysis, censoring logic | Generator, rules and independent reconciliations in [audit.py](audit.py) |
| Forecasting, frozen baselines and evaluation | Two estimators, held-out MAE and interval coverage in [audit.py](audit.py) |
| Dashboard design and responsive analytics | Live controls, trace, accessible summary and CSV in [app.js](app.js) and [index.html](index.html) |
| Excel formula review | Formula generation in [workbook.py](workbook.py), model in [holdout-review.xlsx](holdout-review.xlsx) |
| UAT and regressions | Three viewport widths, combined controls, table-to-CSV parity and reset in [test_browser.py](test_browser.py) |

**Design fingerprint:** Ice-sky paper `#e8f6fb`, lagoon ink `#185873`, coral warning `#a53c32`, lilac limits `#ded3ec`; long ruled notebook with sans and monospace annotations. A full-width line/interval trace shows recorded, modeled and latent demand at the same scale. No 3D perspective distorts the values; short fades respect reduced-motion settings.
