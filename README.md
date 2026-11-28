# ASX 100 Long-Short Equity Portfolio

A team project (3 people) from the University of Technology Sydney, 2026. We designed and backtested a quantitative 130/30 long-short portfolio of ASX 100 stocks for a client advisory brief.

**Tools:** Excel (VBA-driven stock selection model), Python (pandas)

## My role: weighting and portfolio construction

I was responsible for how the portfolio is weighted and for building the final recommended portfolio.

- **Rebuilt the model in Python.** The workbook's stock selection ran through a macro, so I rebuilt its calculation logic in Python and checked it against the workbook's stored outputs to machine precision before using it for new scenarios.
- **Tested 18 set-ups.** Three weighting schemes (equal, index and score weights) combined with six signal-weight ratios (1/1/1, 2/1/1, 1/2/1, 1/1/2, 3/2/1 and 1/2/3).
- **Chose the weighting on risk, not just return.** Return per unit of risk was almost identical across the three schemes (0.81, 0.81 and 0.82), so we compared concentration instead. Index weighting left an effective 2.8 long stocks with 54% of the long book in one name. Equal weighting kept six effective names per side and was the most transparent.
- **Found two errors** in the original dashboard: a short-weight lookup pointing to the wrong column and a drawdown cell referencing the wrong range.
- Built the recommended holdings table and the cumulative return and drawdown charts, and wrote the weighting section and executive summary of the report.

## Recommended portfolio

- 130% long and 30% short, rebalanced quarterly
- Six longs and six shorts at equal weights (21.7% of capital per long, 5.0% per short)
- Stocks ranked on a composite of return on assets (quality), price acceleration (momentum, double weighted) and cash flow to price (value)

## Weighting comparison (130/30, six stocks per side, signals 1/2/1)

| Scheme | Return per unit of risk | Max drawdown | Beta | Effective long holdings | Largest long weight |
| --- | --- | --- | --- | --- | --- |
| Equal (EW), recommended | 0.81 | -38.1% | 1.30 | 6.0 | 16.7% |
| Index (IW) | 0.81 | -25.5% | 0.94 | 2.8 | 54.2% |
| Score (SW) | 0.82 | -39.2% | 1.34 | 5.8 | 22.0% |

Index weighting had the smallest drawdown, but most of the long book sat in one or two stocks. Score weighting edged ahead on return per unit of risk by a margin too small to matter. Equal weighting gave the same risk-adjusted return with full diversification and is the easiest for a client to follow.

## Backtest, August 2018 to August 2026

| Measure | Portfolio | ASX 100 |
| --- | --- | --- |
| Annual return | 25.3% | 7.7% |
| Return per unit of risk | 0.81 | 0.40 |
| Volatility | 31.3% | |
| Alpha | 16.1% p.a. | |
| Maximum drawdown | -38.1% | |

These are in-sample results. The signal weights were tuned on the same period, and borrowing fees, margin costs and short-squeeze risk are not included, so live results would likely be lower.

## Files

- `python/backtest_engine.py` is the Python rebuild of the workbook logic: composite scoring, stock selection, the three weighting schemes, the quarterly backtest and the performance statistics (return, risk, drawdown, alpha, beta and effective holdings).

The stock selection workbook and data were supplied by UTS for the subject, so they are not published here. I am happy to walk through the model and the Python validation in an interview.

## Author

Harsh Wangikar · [LinkedIn](https://linkedin.com/in/harshwangikar) · [Portfolio](https://harshwangikar.github.io)
