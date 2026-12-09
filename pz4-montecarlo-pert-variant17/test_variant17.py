# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""АВТОТЕСТИ (7 штук): перевіряють прототип, підстановку даних і правдоподібність результатів варіанта 17.

Запуск: python -m unittest -v   (у разі успіху внизу «OK»)
Перевіряє: прототип без змін відтворює таблицю з PDF; дані варіанта 17 у коді збігаються з таблицею
  Prakt_7_4Variants+.pdf; остаточний код дає ТІ САМІ числа, що й «лише підстановка» (логіку не змінено);
  середні PERT = аналітичному Σ(a + 4m + b)/6; середні COCOMO ≈ a·(ΣKLOC)^b; для всіх 6 методик є CDF і метрики;
  показники стабільні між зернами генератора (розмах P(T≤140) < 2 в.п. при N = 10 000)."""
import unittest
from pathlib import Path

import numpy as np

from headless import run_app
import run_params_only
import sensitivity

HERE = Path(__file__).parent


class Variant17(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app, cls.ns = run_app(str(HERE / "cost_estimation_variant17.py"))

    def test_prototype_reproduces_pdf_table(self):
        app, _ = run_app(str(HERE / "original" / "montecarlo_original.py"))
        rows = {r[0]: r for r in app.tree.rows}
        self.assertEqual(rows["COCOMO_1"][1:], ("+18.9%", "±20.1%", "±30.2%", "67.5%"))
        self.assertEqual(rows["PERT_3"][1:], ("-1.8%", "±11.4%", "±17.0%", "99.6%"))

    def test_variant_data_matches_table(self):
        c, p = self.ns["COCOMO_DATA"], self.ns["PERT_DATA"]
        self.assertEqual((c["COCOMO_1"]["a"], c["COCOMO_1"]["b"], c["COCOMO_1"]["sigma"]), (2.34, 1.06, 0.11))
        self.assertEqual(c["COCOMO_3"]["stages"], [5.0, 13.0, 9.0, 14.0, 6.0])
        self.assertEqual(p["PERT_2"][0], (6, 13, 20))
        self.assertEqual(p["PERT_3"][-1], (7, 14, 23))
        self.assertEqual(self.ns["T_REAL"], 140.0)

    def test_final_equals_params_only(self):
        po = run_params_only.run()
        self.assertEqual(po.tree.rows, self.app.tree.rows)

    def test_pert_mean_equals_analytic(self):
        for name, st in self.ns["PERT_DATA"].items():
            e = sum((a + 4 * m + b) / 6 for a, m, b in st)
            self.assertAlmostEqual(float(np.mean(self.app.samples[name])), e, delta=0.5, msg=name)

    def test_cocomo_mean_close_to_formula(self):
        for name, p in self.ns["COCOMO_DATA"].items():
            f = p["a"] * sum(p["stages"]) ** p["b"]
            self.assertAlmostEqual(float(np.mean(self.app.samples[name])), f, delta=0.02 * f, msg=name)

    def test_all_six_methods_present(self):
        self.assertEqual(sorted(self.app.stats), ["COCOMO_1", "COCOMO_2", "COCOMO_3", "PERT_1", "PERT_2", "PERT_3"])
        self.assertEqual(len(self.app.tree.rows), 6)

    def test_results_stable_between_seeds(self):
        App = self.ns["SimplifiedApp"]
        p = [sensitivity.run_once(App, dict(self.ns), 10000, s)["COCOMO_2"]["prob140"] for s in (1, 2, 3)]
        self.assertLess(max(p) - min(p), 2.0)


if __name__ == "__main__":
    unittest.main()
