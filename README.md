# Forecasting sticker sales · S5E1

[Playground Series S5E1](https://www.kaggle.com/competitions/playground-series-s5e1) · Daily demand across 90 country, store and product combinations.

Which seasonal patterns still help when the entire next three years must be forecast at once?

## Data

Of 230,130 rows from 2010–2016, 8,871 have no label. The Discount Stickers series for Holographic Goose in Canada and Kenya have no observed sales. I use country-product medians scaled by store for those gaps, with the global median as a last resort. [Coverage](coverage.csv) shows labeled rows per series. Local validation cannot measure performance on the two fully missing series.

## Backtest

I select the lowest MAPE on 2013–2015 using 2010–2012 for fitting. I then move the origin forward one year. The two windows overlap, so the second score is a sensitivity check. Both windows exclude missing labels and use only past observations to estimate levels and calendar effects.

| Method | 2013–15 MAPE | 2014–16 MAPE |
|---|---:|---:|
| Series median | 14.88% | 17.46% |
| Month and weekday | 11.20% | 14.39% |
| Pooled seasonality | 11.07% | 14.16% |
| Last year + pooled effects | **9.57%** | **13.44%** |
| Shrunk level | 10.13% | 13.67% |

The last observed year provides a better level than the long-run median here. Weekly factors are shared across stores after normalizing each series by its annual median. Day-of-week multipliers correct the remaining weekly rhythm. [Full comparison](scores.csv).

**Итог.** Медиана за последний год с поправками на неделю и день недели дала меньшую ошибку в обоих окнах. Для 2017–2019 годов получено 98 550 прогнозов. Публичная таблица лидеров не использовалась.

## Reproduce

Place train.csv, test.csv, sample_submission.csv under `data/`. From the repository root, use Python 3.12 in a fresh virtual environment.

```sh
python -m pip install -r requirements.txt
shasum -a 256 -c inputs.sha256
OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 python train.py
python -m unittest
```

The local submission.csv stays outside Git. No leaderboard submission is included.

Git author and committer dates were reconstructed retrospectively to reflect a 2025 study schedule.
