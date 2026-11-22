# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""АВТОТЕСТИ (7 штук): перевіряють прототип, умову варіанта і стійкість результату.

Запуск: python -m unittest -v   (у разі успіху внизу «OK»)
Перевіряє: прототип (лістинг 2) працює і в «Yamada»-сценарії перемагає Yamada; розбиття 24 / 6 періодів; генератор
  дає цілий неспадний ряд; MARE рахується правильно; у варіанті 17 перемагає Yamada S-Shaped за RMSE і MARE;
  оцінки a, b близькі до істинних; перемога стійка до реалізації шуму (≥ 90% із 50 зерен)."""
import os
import runpy
import unittest
import warnings
from pathlib import Path
os.environ.setdefault("MPLBACKEND", "Agg")

import numpy as np
import matplotlib.pyplot as plt

import srgm_variant17 as v

HERE = Path(__file__).parent
warnings.filterwarnings("ignore", category=RuntimeWarning)


class Variant17(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = v.run_variant(verbose=False)

    def test_prototype_runs_and_yamada_wins_its_scenario(self):
        plt.show = lambda *a, **k: None
        ns = runpy.run_path(str(HERE / "original" / "srgm_experiment_original.py"))
        plt.close("all")
        self.assertEqual(ns["res2"][3], "Yamada S-Shaped")

    def test_split_24_6(self):
        self.assertEqual(self.res["split_idx"], 24)
        self.assertEqual(list(self.res["t_test"]), list(range(25, 31)))

    def test_generator_integer_non_decreasing(self):
        y = self.res["y_data"]
        self.assertTrue(np.all(np.diff(y) >= 0) and np.allclose(y, np.round(y)) and len(y) == 30)

    def test_mare_formula(self):
        rmse, mare, _ = v.evaluate(lambda t, a: a * t, [1.0], np.array([1.0, 2.0]), np.array([2.0, 2.0]))
        self.assertAlmostEqual(mare, 25.0)            # (|2-1|/2 + |2-2|/2) / 2 * 100
        self.assertAlmostEqual(rmse, np.sqrt(0.5))

    def test_yamada_wins_rmse_and_mare(self):
        self.assertEqual(self.res["winner"], v.EXPECTED_WINNER)
        self.assertEqual(self.res["winner_mare"], v.EXPECTED_WINNER)

    def test_yamada_parameters_close_to_true(self):
        a, b = self.res["results"]["Yamada S-Shaped"]["params"]
        self.assertLess(abs(a - v.A_17) / v.A_17, 0.03)
        self.assertLess(abs(b - v.B_17) / v.B_17, 0.05)

    def test_winner_robust_to_noise_realisation(self):
        wins = sum(v.run_variant(verbose=False, seed=s)["winner"] == v.EXPECTED_WINNER for s in range(1, 51))
        self.assertGreaterEqual(wins, 45)


if __name__ == "__main__":
    unittest.main()
