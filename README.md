# Forecasting sticker sales · S5E1

[Playground Series S5E1](https://www.kaggle.com/competitions/playground-series-s5e1) · Daily demand across 90 country, store and product combinations.

Which seasonal patterns still help when the entire next three years must be forecast at once?

## Data

Of 230,130 rows from 2010–2016, 8,871 have no label. The Discount Stickers series for Holographic Goose in Canada and Kenya have no observed sales. I use country-product medians scaled by store for those gaps, with the global median as a last resort. [Coverage](coverage.csv) shows labeled rows per series. Local validation cannot measure performance on the two fully missing series.

Git author and committer dates were reconstructed retrospectively to reflect a 2025 study schedule.
