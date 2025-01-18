from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path("data")
SERIES = ["country", "store", "product"]


def read(split):
    df = pd.read_csv(DATA / f"{split}.csv", parse_dates=["date"])
    if not df.id.is_unique or df.duplicated(["date", *SERIES]).any():
        raise ValueError("Duplicate observations")
    return df


def calendar(df):
    date = df.date.dt
    return df.assign(year=date.year, month=date.month, weekday=date.weekday,
                     week=(date.dayofyear - 1) // 7)


def observed(df):
    clean = df.dropna(subset=["num_sold"])
    if clean.empty or clean.num_sold.min() <= 0:
        raise ValueError("Expected positive observed demand")
    return clean


def split(df, start):
    past = df[df.year < start]
    future = df[df.year.between(start, start + 2)]
    if past.empty or future.empty:
        raise ValueError("Empty time window")
    return past, future


def mape(actual, predicted):
    return np.mean(np.abs(predicted / np.asarray(actual) - 1)) * 100


def lookup(history, future, keys, field="num_sold"):
    medians = history.groupby(keys)[field].median()
    return future[keys].join(medians, on=keys)[field]


def fallback(history, future):
    keys = ["country", "product"]
    midpoint = lookup(history, future, keys)
    relative = history.num_sold / lookup(history, history, keys)
    multiplier = lookup(history.assign(ratio=relative), future, ["store"], "ratio")
    return (midpoint * multiplier).fillna(history.num_sold.median())


def forecasts(history, future):
    base = lookup(history, future, SERIES).fillna(fallback(history, future))
    yield "global", np.full(len(future), history.num_sold.median())
    yield "series", base
    monthly = lookup(history, future, SERIES + ["month"])
    yield "month", monthly.fillna(base)
    full = lookup(history, future, SERIES + ["month", "weekday"])
    yield "weekday", full.fillna(monthly).fillna(base)
    annual = SERIES + ["year"]
    scale = lookup(history, history, annual)
    ratios = history.assign(relative=history.num_sold / scale)
    keys = ["country", "product", "week"]
    season = lookup(ratios, future, keys, "relative").fillna(1)
    past_season = lookup(ratios, history, keys, "relative")
    daily = ratios.assign(residual=ratios.relative / past_season)
    effect = lookup(daily, future, ["weekday"], "residual").fillna(1)
    yield "pooled", base * season * effect
    last = history[history.year == history.year.max()]
    recent = lookup(last, future, SERIES).fillna(base)
    yield "recent", recent * season * effect
    yield "shrink", (recent + base) / 2 * season * effect


def evaluate(history, future):
    truth = future.num_sold
    features = future.drop(columns="num_sold")
    return {name: mape(truth, pred) for name, pred in forecasts(history, features)}


def backtest(train):
    scores = {}
    for start in (2013, 2014):
        scores[start] = evaluate(*split(train, start))
    return pd.DataFrame(scores)


def submit(test, predicted):
    sample = pd.read_csv(DATA / "sample_submission.csv")
    if not np.array_equal(sample.id, test.id):
        raise ValueError("Test IDs out of order")
    if not np.isfinite(predicted).all() or np.min(predicted) <= 0:
        raise ValueError("Nonpositive or missing forecast")
    sample["num_sold"] = np.asarray(predicted)
    sample.to_csv("submission.csv", index=False)


def main():
    train, test = calendar(read("train")), calendar(read("test"))
    if train.date.max() >= test.date.min():
        raise ValueError("Overlapping dates")
    clean = observed(train)
    scores = backtest(clean)
    best = scores[2013].idxmin()
    print(best, scores)
    scores.to_csv("scores.csv", float_format="%.6f")
    train.groupby(SERIES).num_sold.count().to_csv("coverage.csv")
    submit(test, dict(forecasts(clean, test))[best])


if __name__ == "__main__":
    main()
