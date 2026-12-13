# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""АВТОТЕСТИ (7 штук): перевіряють прототип, коректність гри безпеки і рівновагу варіанта 17.

Запуск: python -m unittest -v   (у разі успіху внизу «OK»)
Перевіряє: прототип дає результат із PDF; при одному повному ресурсі (B = C) гра безпеки збігається з розв'язком
  прототипу; бюджет не перевищено; атакований актив - справді найкраща відповідь Нападника; рівновага оптимальна
  (не гірша за перебір покриттів на сітці); дані = таблиця; поріг B* = 100·46/82 (аналітично)."""
import io
import os
import runpy
import unittest
from contextlib import redirect_stdout
from pathlib import Path
os.environ.setdefault("MPLBACKEND", "Agg")

import numpy as np
import matplotlib.pyplot as plt

import stackelberg_variant17 as v

HERE = Path(__file__).parent


class Variant17(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.solver, cls.res = v.solve_variant()

    def test_prototype_reproduces_pdf(self):
        plt.show = lambda *a, **k: None
        with redirect_stdout(io.StringIO()):
            ns = runpy.run_path(str(HERE / "original" / "stackelberg_original.py"), run_name="__main__")
        plt.close("all")
        self.assertEqual(ns["result"]["optimal_mixed_strategy_leader"], [0.0, 1.0, 0.0])
        self.assertEqual(ns["result"]["optimal_utility_leader"], 5.0)
        self.assertEqual(ns["result"]["follower_best_response"], 1)

    def test_one_resource_equals_prototype(self):
        A, B = v.ssg_to_bimatrix()
        proto = v.StackelbergMixedVisualizerSolver(A, B).solve_and_collect()
        ssg = v.solve_variant(float(v.COST[0]))[1]
        self.assertTrue(np.allclose(proto["optimal_mixed_strategy_leader"], ssg["coverage"], atol=1e-3))
        self.assertAlmostEqual(proto["optimal_utility_leader"], ssg["defender_utility"], places=3)

    def test_budget_respected(self):
        self.assertLessEqual(float(v.COST @ np.array(self.res["coverage"])), v.BUDGET + 1e-6)

    def test_attacker_best_response(self):
        va = self.solver.v_a(np.array(self.res["coverage"]))
        self.assertAlmostEqual(va[self.res["attacked_asset"]], va.max(), places=6)

    def test_equilibrium_optimal_on_grid(self):
        best = -np.inf
        for p1 in np.linspace(0, 1, 401):
            for p2 in np.linspace(0, 1, 401):
                p = np.array([p1, p2])
                if v.COST @ p > v.BUDGET + 1e-9:
                    continue
                va, vd = self.solver.v_a(p), self.solver.v_d(p)
                br = np.flatnonzero(va >= va.max() - 1e-9)          # оптимістичне розв'язання нічиїх
                best = max(best, vd[br].max())
        self.assertGreaterEqual(self.res["defender_utility"] + 1e-6, best)

    def test_variant_data(self):
        self.assertEqual(v.UD_U.tolist(), [-92.0, -32.0])
        self.assertEqual(v.UA_U.tolist(), [72.0, 26.0])
        self.assertEqual(v.BUDGET, 52.0)

    def test_switch_threshold_analytic(self):
        # атака на A2 можлива, коли 72 - 82·p1 <= 26 при p2 = 0, тобто p1 >= 46/82; при C = 100 - B* = 100·46/82
        b_star = 100 * 46 / 82
        self.assertEqual(v.solve_variant(b_star - 0.01)[1]["attacked_asset"], 0)
        self.assertEqual(v.solve_variant(b_star + 0.01)[1]["attacked_asset"], 1)


if __name__ == "__main__":
    unittest.main()
