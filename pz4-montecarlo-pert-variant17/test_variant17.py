# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""АВТОТЕСТИ (7 штук): перевіряють прототип, коректність симуляції та адаптивного правила.

Запуск: python -m unittest -v   (у разі успіху внизу «OK»)
Перевіряє: прототип без змін відтворює таблицю з PDF; середнє статичної симуляції = аналітичному PERT;
  адаптивна симуляція з λ = 0 збігається зі статичною (правило - узагальнення, а не інша модель); γ у межах
  [0.85; 1.35]; λ > 0 збільшує розкид; перерахунок прогнозу реагує на затримку / випередження."""
import unittest
from pathlib import Path

import numpy as np

from headless import install_tk_stubs, run_app

install_tk_stubs()
import cost_estimation_variant17 as v   # noqa: E402

HERE = Path(__file__).parent


class Variant17(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app, _ = run_app(str(HERE / "cost_estimation_variant17.py"))

    def test_prototype_reproduces_pdf_table(self):
        app, _ = run_app(str(HERE / "original" / "montecarlo_original.py"))
        rows = {r[0]: r for r in app.tree.rows}
        self.assertEqual(rows["COCOMO_1"][1:], ("+18.9%", "±20.1%", "±30.2%", "67.5%"))
        self.assertEqual(rows["PERT_3"][1:], ("-1.8%", "±11.4%", "±17.0%", "99.6%"))

    def test_static_mean_equals_analytic_pert(self):
        e_tot, _ = v.pert_expected(v.STAGES_17)
        self.assertAlmostEqual(self.app.stats["PERT_17"]["mean"], e_tot, delta=0.5)

    def test_adaptive_with_zero_lambda_equals_static(self):
        np.random.seed(7)
        t0, _ = v.adaptive_pert(v.STAGES_17, 0.0, 5000)
        np.random.seed(7)
        total = np.zeros(5000)
        for a, m, b in v.STAGES_17:   # статична симуляція, як у прототипі
            total += a + v.stats.beta.rvs(1 + 4 * (m - a) / (b - a), 1 + 4 * (b - m) / (b - a), size=5000) * (b - a)
        self.assertTrue(np.allclose(t0.sum(axis=0), total))

    def test_gamma_within_bounds(self):
        g = self.app.adaptive["ADAPT_17"]["gamma"]
        self.assertTrue((g >= v.GAMMA_MIN - 1e-12).all() and (g <= v.GAMMA_MAX + 1e-12).all())

    def test_adaptation_widens_spread(self):
        sd = {k: np.std(d, ddof=1) for k, d in self.app.samples.items()}
        self.assertGreater(sd["ADAPT_17"], sd["PERT_17"])

    def test_stage_gate_reacts_to_delay(self):
        base = v.stage_gate_forecast([])["p80"]
        late = v.stage_gate_forecast([18, 27])["p80"]
        self.assertGreater(late, base)

    def test_stage_gate_reacts_to_acceleration(self):
        base = v.stage_gate_forecast([])["prob_td"]
        early = v.stage_gate_forecast([12, 20])["prob_td"]
        self.assertGreater(early, base)


if __name__ == "__main__":
    unittest.main()
