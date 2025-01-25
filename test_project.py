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

    def test_split(self):
        past, future = t.split(pd.DataFrame({"year": range(2012, 2019)}), 2014)
        self.assertEqual(future.year.tolist(), [2014, 2015, 2016])
        self.assertLess(past.year.max(), future.year.min())

    def test_unknown_country(self):
        past = t.calendar(pd.DataFrame(dict(date=pd.to_datetime(["2012-01-01"]),
                                            country=["A"], store=["S"], product=["P"],
                                            num_sold=[15])))
        future = past.drop(columns="num_sold").assign(country="B")
        for name, pred in t.forecasts(past, future):
            self.assertEqual(pred[0], 15, name)

    def test_output(self):
        result = pd.read_csv("submission.csv")
        self.assertTrue(result.id.equals(t.read("test").id))
        self.assertTrue(result.num_sold.between(0, float("inf"), inclusive="neither").all())
