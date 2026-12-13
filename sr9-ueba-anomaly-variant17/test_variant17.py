# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""АВТОТЕСТИ (7 штук): перевіряють прототип, модель і результат варіанта 17.

Запуск: python -m unittest -v   (у разі успіху внизу «OK»)
Перевіряє: прототип відтворює результат PDF; рядки матриці переходів - розподіли; атипові переходи варіанта
  збігаються з таблицею; Risk Score = min(50·1 + 25·m, 100) і L(S) = добуток P; s(X, n) = -score_samples;
  контрольна легітимна сесія - без тривоги; результат відтворюваний (фіксоване зерно); дані = таблиця."""
import contextlib
import io
import os
import runpy
import unittest
os.environ.setdefault("MPLBACKEND", "Agg")

import numpy as np

import ueba_variant17 as v

HERE = os.path.dirname(os.path.abspath(__file__))


class Variant17(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.det = v.build_detector()
        cls.res = cls.det.evaluate_behavior(v.X_TEST, v.SEQ_TEST)

    def test_prototype_reproduces_pdf(self):
        with contextlib.redirect_stdout(io.StringIO()):
            ns = runpy.run_path(os.path.join(HERE, "original", "ueba_original.py"), run_name="__main__")
        self.assertEqual((ns["res_legit"]["risk_score"], ns["res_legit"]["is_anomaly"]), (25.0, False))
        self.assertEqual((ns["res_attacker"]["risk_score"], ns["res_attacker"]["is_anomaly"]), (100.0, True))
        self.assertEqual(ns["res_attacker"]["suspicious_steps"],
                         [('login', 'whoami'), ('whoami', 'net_group'), ('net_group', 'psexec'), ('psexec', 'mimikatz')])

    def test_transition_rows_are_distributions(self):
        for row in self.det.transition_matrix.values():
            self.assertAlmostEqual(sum(row.values()), 1.0)

    def test_suspicious_match_table(self):
        self.assertEqual(self.res["suspicious_steps"], v.TABLE_SUSPICIOUS)

    def test_risk_formula_and_likelihood(self):
        m = len(self.res["suspicious_steps"])
        self.assertEqual(self.res["risk_score"], min(v.W_VECTOR * self.res["is_vector_anomaly"] + v.W_STEP * m, 100.0))
        self.assertAlmostEqual(self.res["sequence_likelihood"], float(np.prod([p for *_, p in self.res["steps"]])))
        self.assertTrue(self.res["is_anomaly"])
        self.assertAlmostEqual(self.res["s_value"], -self.det.iso_forest.score_samples([v.X_TEST])[0])
        self.assertGreaterEqual(self.res["s_value"], v.S_THRESHOLD)

    def test_control_legit_session(self):
        r = self.det.evaluate_behavior(v.X_LEGIT, v.SEQ_LEGIT)
        self.assertEqual(r["risk_score"], 0.0)
        self.assertFalse(r["is_anomaly"])

    def test_reproducible(self):
        r2 = v.build_detector().evaluate_behavior(v.X_TEST, v.SEQ_TEST)
        self.assertEqual(r2["s_value"], self.res["s_value"])

    def test_variant_data(self):
        self.assertEqual(v.X_TEST, [770000, 36, 1400])
        self.assertEqual(v.SEQ_TEST, ["login", "qwinsta", "psexec", "mimikatz", "exfil"])


if __name__ == "__main__":
    unittest.main()
