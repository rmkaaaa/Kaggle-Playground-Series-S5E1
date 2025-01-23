import unittest

import pandas as pd
import train as t


class ForecastTests(unittest.TestCase):
    def test_mape(self):
        self.assertAlmostEqual(t.mape([100, 200], [110, 160]), 15)

    def test_missing(self):
        self.assertEqual(len(t.observed(pd.DataFrame({"num_sold": [1, None]}))), 1)

    def test_zero(self):
        with self.assertRaises(ValueError):
            t.observed(pd.DataFrame({"num_sold": [0]}))

    def test_leap_day(self):
        df = t.calendar(pd.DataFrame({"date": pd.to_datetime(["2016-02-29"])}))
        self.assertEqual((df.weekday[0], df.month[0]), (0, 2))
