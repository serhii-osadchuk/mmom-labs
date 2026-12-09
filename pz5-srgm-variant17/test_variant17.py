# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""АВТОТЕСТИ (7 штук): перевіряють прототип, дані варіанта, метрики, підбір параметрів і стійкість висновку.

Запуск: python -m unittest -v   (у разі успіху внизу «OK»)
Перевіряє: прототип (лістинг 2) працює і в «Yamada»-сценарії перемагає Yamada; ряди в коді = таблиця варіантів
  (3 ряди по 35 неспадних значень); розбиття 26 / 9 періодів; формула MARE; підбір із кількох стартів не гірший
  за одностартовий (SSE); у варіанті 17 за RMSE на всіх трьох рядах перемагає SGR-Delayed; висновок не змінюється
  для розбиттів 0,70-0,85."""
import os
import runpy
import unittest
import warnings
from pathlib import Path
os.environ.setdefault("MPLBACKEND", "Agg")

import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import minimize

import srgm_variant17 as v

HERE = Path(__file__).parent
warnings.filterwarnings("ignore", category=RuntimeWarning)
SGR = "SGR-Delayed (Тед-Сгрм)"


class Variant17(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = v.run_variant(verbose=False)

    def test_prototype_runs_and_yamada_wins_its_scenario(self):
        plt.show = lambda *a, **k: None
        ns = runpy.run_path(str(HERE / "original" / "srgm_experiment_original.py"))
        plt.close("all")
        self.assertEqual(ns["res2"][3], "Yamada S-Shaped")

    def test_series_match_table(self):
        s = v.SERIES_17
        self.assertEqual([len(s[k]) for k in ("С1", "С2", "С3")], [35, 35, 35])
        self.assertEqual((s["С1"][0], s["С1"][-1], s["С2"][13], s["С3"][-1]), (6, 78, 53, 88))
        for y in s.values():
            self.assertTrue(all(b >= a for a, b in zip(y, y[1:])))

    def test_split_26_9(self):
        r = self.res["С1"]
        self.assertEqual(r["split_idx"], 26)
        self.assertEqual(list(r["t_test"]), list(range(27, 36)))

    def test_mare_formula(self):
        rmse, mare, _ = v.evaluate(lambda t, a: a * t, [1.0], np.array([1.0, 2.0]), np.array([2.0, 2.0]))
        self.assertAlmostEqual(mare, 25.0)
        self.assertAlmostEqual(rmse, np.sqrt(0.5))

    def test_multistart_not_worse_than_single_start(self):
        t = np.arange(1, 27)
        y = np.array(v.SERIES_17["С1"][:26], dtype=float)
        _, sse_multi = v.fit_multistart(v.m_sgr_delayed, 3, t, y, r_max=10)
        single = minimize(lambda p: np.sum((y - v.m_sgr_delayed(t, *p)) ** 2), [y[-1] * 1.2, 0.1, 0.5],
                          bounds=[(1, 10000), (0.0001, 1), (0, 10)])
        self.assertLessEqual(sse_multi, single.fun + 1e-9)

    def test_sgr_wins_all_series(self):
        self.assertEqual({k: r["winner"] for k, r in self.res.items()}, {"С1": SGR, "С2": SGR, "С3": SGR})
        self.assertEqual({k: r["winner_mare"] for k, r in self.res.items()}, {"С1": SGR, "С2": SGR, "С3": SGR})

    def test_conclusion_stable_for_other_splits(self):
        for split in (0.70, 0.80, 0.85):
            res = v.run_variant(split_ratio=split, verbose=False)
            self.assertEqual({r["winner"] for r in res.values()}, {SGR}, split)


if __name__ == "__main__":
    unittest.main()
