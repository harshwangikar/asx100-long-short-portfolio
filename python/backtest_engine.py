"""
ASX 100 long-short backtest engine (130/30).

Rebuilds the stock selection workbook's calculation logic in Python so that
weighting schemes and signal-weight ratios can be tested without the macro.
Checked against the workbook's stored equal-weight results before use.

The input data (signal scores, monthly stock returns, index returns and index
weights) came from the UTS subject workbook and is not included in this repo.

Inputs expected by Engine:
    signals        long table with columns Date, ID and one column per signal
                   (for example 'ROA', 'P Accel', 'CF/P'), already standardised
    stock_returns  DataFrame of monthly log returns, index = Date, columns = stock ID
    index_returns  Series of monthly ASX 100 log returns, index = Date
    index_weights  Series of ASX 100 index weights, index = stock ID
"""

import numpy as np
import pandas as pd


class Engine:
    def __init__(self, signals, stock_returns, index_returns, index_weights,
                 start="2018-08-31", end="2026-08-31", hold_months=3):
        self.R = stock_returns
        self.IDX = index_returns
        self.Wm = index_weights
        self.end = pd.Timestamp(end)
        self.hold = hold_months
        sig_cols = [c for c in signals.columns if c not in ("Date", "ID")]
        self.Sg = {s: signals.pivot(index="Date", columns="ID", values=s).fillna(0.0)
                   for s in sig_cols}
        dates = sorted(signals["Date"].unique())
        # quarterly rebalance dates from the start of the backtest
        self.reb_dates = [d for d in dates if d >= pd.Timestamp(start)][::hold_months]

    # ---- selection -------------------------------------------------------
    def combined(self, signal_weights, date):
        """Composite score: weighted sum of the standardised signals."""
        return sum(self.Sg[s].loc[date] * w for s, w in signal_weights.items())

    @staticmethod
    def pick(score, n):
        """Top n stocks to buy and bottom n stocks to short."""
        s = score.sort_values(ascending=False, kind="mergesort")
        return s.iloc[:n], s.iloc[::-1].iloc[:n]

    def weights(self, selected, how):
        """EW = 1/N, IW = index weight rescaled, SW = composite score rescaled."""
        n = len(selected)
        if how == "EW":
            return pd.Series(1.0 / n, index=selected.index)
        if how == "IW":
            w = self.Wm.reindex(selected.index)
            return w / w.sum()
        if how == "SW":
            # shorts carry negative scores, so dividing by their sum keeps weights positive
            return selected / selected.sum()
        raise ValueError(how)

    # ---- backtest --------------------------------------------------------
    def backtest(self, signal_weights, how="EW", n=6):
        rows, holdings = [], []
        for d in self.reb_dates:
            top, bot = self.pick(self.combined(signal_weights, d), n)
            wl, ws = self.weights(top, how), self.weights(bot, how)
            holdings.append((d, wl, ws))
            future = [m for m in self.R.index if m > d][: self.hold]
            for m in future:
                if m > self.end:
                    continue
                rows.append((m, d,
                             (self.R.loc[m, wl.index] * wl).sum(),
                             (self.R.loc[m, ws.index] * ws).sum(),
                             self.IDX.loc[m]))
        out = pd.DataFrame(rows, columns=["month", "rebalance", "long", "short", "index"])
        return out, holdings

    # ---- statistics ------------------------------------------------------
    @staticmethod
    def stats(out, lev=1.3, rf=0.029, recent_years=3):
        """Annualised return, risk, drawdown, alpha and beta for a 130/30 book."""
        short = lev - 1
        port = lev * out["long"] - short * out["short"]
        bench = out["index"]

        growth = np.exp(port.cumsum()).values
        peak = np.maximum.accumulate(np.concatenate([[1.0], growth]))[1:]
        drawdown = growth / peak - 1

        def alpha_beta(p, b):
            beta = np.cov(p, b, ddof=0)[0, 1] / np.var(b)
            alpha = p.mean() - beta * b.mean()
            return 12 * alpha, beta

        def longest_negative_run(path):
            run = best = 0
            for i in range(1, len(path)):
                run = run + 1 if path[i] < path[i - 1] else 0
                best = max(best, run)
            return best

        def summary(p, b, dd, path):
            alpha, beta = alpha_beta((p - rf / 12).values, (b - rf / 12).values)
            avg, sd = 12 * p.mean(), np.sqrt(12) * p.std(ddof=0)
            return {
                "avg_return": avg,
                "std_dev": sd,
                "return_per_risk": avg / sd,
                "max_drawdown": dd.min(),
                "longest_negative_run": longest_negative_run(path),
                "share_negative_months": (p < 0).mean(),
                "alpha": alpha,
                "beta": beta,
            }

        path = np.concatenate([[1.0], growth])
        k = recent_years * 12
        full = summary(port, bench, drawdown, path)
        recent = summary(port.iloc[-k:], bench.iloc[-k:], drawdown[-k:], path[-(k + 1):])
        return full, recent

    @staticmethod
    def effective_holdings(holdings):
        """Average 1 / sum(w^2) on each side, a check on concentration."""
        longs = [1 / (wl ** 2).sum() for _, wl, _ in holdings]
        shorts = [1 / (ws ** 2).sum() for _, _, ws in holdings]
        return float(np.mean(longs)), float(np.mean(shorts))


if __name__ == "__main__":
    # Example grid: three weighting schemes x six signal-weight ratios = 18 runs
    ratios = {"1/1/1": (1, 1, 1), "2/1/1": (2, 1, 1), "1/2/1": (1, 2, 1),
              "1/1/2": (1, 1, 2), "3/2/1": (3, 2, 1), "1/2/3": (1, 2, 3)}
    print("Load the subject data into Engine(...) and loop over:")
    for name, (roa, accel, cfp) in ratios.items():
        for how in ("EW", "IW", "SW"):
            print(f"  {how}  ROA/P Accel/CF/P = {name}")
