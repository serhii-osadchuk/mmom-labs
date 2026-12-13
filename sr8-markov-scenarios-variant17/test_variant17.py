# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""АВТОТЕСТИ (7 штук): перевіряють прототип, дані й розрахунок варіанта 17.

Запуск: python -m unittest -v   (у разі успіху внизу «OK»)
Перевіряє: прототип відтворює таблицю PDF; дані = таблиця варіанта і стохастичні; варіант дає те саме, що прототип
  з підставленими даними; P^(t) = P^(0)·P^t; суми розподілів = 1; π стаціонарний; перевірка відхиляє некоректні дані."""
import contextlib
import io
import os
import runpy
import tempfile
import unittest
os.environ.setdefault("MPLBACKEND", "Agg")

import numpy as np
import matplotlib.pyplot as plt

import markov_variant17 as v
from run_params_only import params_only_source

HERE = os.path.dirname(os.path.abspath(__file__))


def run_source_in_tmp(path):
    plt.show = lambda *a, **k: None
    cwd = os.getcwd()
    with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
        os.chdir(tmp)
        try:
            ns = runpy.run_path(path, run_name="__main__")
        finally:
            os.chdir(cwd)
    plt.close("all")
    return ns


class Variant17(unittest.TestCase):
    def test_prototype_reproduces_pdf(self):
        ns = run_source_in_tmp(os.path.join(HERE, "original", "markov_original.py"))
        base = np.round(ns["dynamics_results"]["Базовий"][5], 4)
        self.assertTrue(np.allclose(base, [0.2344, 0.3412, 0.2127, 0.2117]))
        opt = np.round(ns["dynamics_results"]["Оптимістичний"][5], 4)
        self.assertTrue(np.allclose(opt, [0.1445, 0.2965, 0.3263, 0.2328]))

    def test_variant_data(self):
        self.assertEqual(v.P0_VARIANT.tolist(), [0.50, 0.20, 0.20, 0.10])
        self.assertEqual(v.transition_matrices['Песимістичний'][3].tolist(), [0.08, 0.12, 0.35, 0.45])
        self.assertEqual(v.transition_matrices['Базовий'][3].tolist(), [0.11, 0.09, 0.20, 0.60])
        self.assertEqual(v.transition_matrices['Оптимістичний'][0].tolist(), [0.81, 0.14, 0.03, 0.02])
        for P in v.transition_matrices.values():
            self.assertTrue(np.allclose(P.sum(axis=1), 1.0))

    def test_equals_params_only_prototype(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = os.path.join(tmp, "po.py")
            open(f, "w", encoding="utf-8").write(params_only_source())
            ns = run_source_in_tmp(f)
        for s in v.transition_matrices:
            self.assertTrue(np.allclose(np.array(ns["dynamics_results"][s]), np.array(v.dynamics_results[s])))

    def test_matrix_power(self):
        for P in v.transition_matrices.values():
            h = v.forecast(v.P0_VARIANT, P)
            self.assertTrue(np.allclose(h[5], v.P0_VARIANT @ np.linalg.matrix_power(P, 5)))

    def test_distributions_sum_to_one(self):
        for hist in v.dynamics_results.values():
            self.assertTrue(np.allclose(np.sum(hist, axis=1), 1.0))

    def test_stationary(self):
        for P in v.transition_matrices.values():
            pi = v.stationary(P)
            self.assertTrue(np.allclose(pi @ P, pi))
            self.assertAlmostEqual(pi.sum(), 1.0)
            self.assertTrue(np.allclose(v.forecast(v.P0_VARIANT, P, steps=200)[-1], pi, atol=1e-8))

    def test_validation_rejects_bad_input(self):
        P = v.transition_matrices['Базовий'].copy()
        P[0, 0] += 0.1
        with self.assertRaises(ValueError):
            v.forecast(v.P0_VARIANT, P)
        with self.assertRaises(ValueError):
            v.forecast(np.array([0.5, 0.5, 0.5, -0.5]), v.transition_matrices['Базовий'])


if __name__ == "__main__":
    unittest.main()
