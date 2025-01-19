import unittest

import pandas as pd
import train as t


class ForecastTests(unittest.TestCase):
    def test_mape(self):
        self.assertAlmostEqual(t.mape([100, 200], [110, 160]), 15)
