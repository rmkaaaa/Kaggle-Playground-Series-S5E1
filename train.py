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
