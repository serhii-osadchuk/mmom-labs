# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""АВТОТЕСТИ (7 штук): перевіряють прототип, підстановку даних і правильність розрахунку варіанта 17.

Запуск: python -m unittest -v   (у разі успіху внизу «OK»)
Перевіряє: прототип дає числа з PDF (75,27 / 42,82 / 118,09); дані в коді = таблиця варіантів; D_KL збігається з
  ручним розрахунком за формулою Σ P·log2(P/Q); ризик = p_dynamic · I · CVSS/10; сукупний ризик = сума часткових;
  D_factor обмежений [1; 2]; остаточний код і «лише підстановка» дають однаковий результат."""
import io
import os
import re
import runpy
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
os.environ.setdefault("MPLBACKEND", "Agg")

import numpy as np
import matplotlib.pyplot as plt

import cyber_risk_variant17 as v
import run_params_only

HERE = Path(__file__).parent
plt.show = lambda *a, **k: None


def run_quiet(path):
    buf = io.StringIO()
    cwd = os.getcwd()
    with tempfile.TemporaryDirectory() as tmp, redirect_stdout(buf):
        os.chdir(tmp)
        try:
            runpy.run_path(str(path), run_name="__main__")
        finally:
            os.chdir(cwd)
    plt.close("all")
    return buf.getvalue()


class Variant17(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            cls.res = v.TwoFactorCyberRiskEvaluator(v.SCALE_FACTOR).evaluate_and_report(
                v.THREATS_17, filename=os.path.join(tmp, "x.png"), dpi=50)
        plt.close("all")

    def test_prototype_reproduces_pdf(self):
        out = run_quiet(HERE / "original" / "cyber_risk_original.py")
        self.assertIn("75.27 USD", out)
        self.assertIn("42.82 USD", out)
        self.assertIn("118.09 USD", out)

    def test_variant_data_matches_table(self):
        t1, t2 = v.THREATS_17
        self.assertEqual((t1["p_base"], t1["impact_usd"], t1["cvss_score"]), (0.230, 1300.0, 8.2))
        self.assertEqual((t2["p_base"], t2["impact_usd"], t2["cvss_score"]), (0.378, 680.0, 9.3))
        self.assertEqual(t1["observed_distribution"], [0.54, 0.28, 0.18])
        self.assertEqual(t2["observed_distribution"], [0.64, 0.23, 0.13])

    def test_dkl_manual(self):
        for t, r in zip(v.THREATS_17, self.res["threats"]):
            P, Q = np.array(t["observed_distribution"]), np.array(t["baseline_distribution"])
            self.assertAlmostEqual(r["dkl_bits"], float(np.sum(P * np.log2(P / Q))), places=6)

    def test_risk_formula(self):
        for t, r in zip(v.THREATS_17, self.res["threats"]):
            p_dyn = min(t["p_base"] * (1 + min(r["dkl_bits"] / v.SCALE_FACTOR, 1.0)), 1.0)
            self.assertAlmostEqual(r["risk"], p_dyn * t["impact_usd"] * t["cvss_score"] / 10, places=6)

    def test_total_is_sum(self):
        self.assertAlmostEqual(self.res["total_risk"], sum(r["risk"] for r in self.res["threats"]), places=9)
        self.assertAlmostEqual(self.res["total_risk"], 545.73, places=2)

    def test_d_factor_bounded(self):
        ev = v.TwoFactorCyberRiskEvaluator(scale_factor=0.01)
        f, _ = ev.calculate_dkl_factor([0.1, 0.1, 0.8], [0.8, 0.15, 0.05])
        self.assertEqual(f, 2.0)
        f1, _ = ev.calculate_dkl_factor([0.8, 0.15, 0.05], [0.8, 0.15, 0.05])
        self.assertAlmostEqual(f1, 1.0)

    def test_final_equals_params_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "po.py"
            f.write_text(run_params_only.params_only_source().replace(str(HERE / "results" / "params_only.png"),
                                                                       str(Path(tmp) / "po.png")), encoding="utf-8")
            out = run_quiet(f)
        total = float(re.search(r"СИСТЕМНИЙ КІБЕРРИЗИК:\s+([\d.]+)", out).group(1))
        self.assertAlmostEqual(total, round(self.res["total_risk"], 2), places=2)


if __name__ == "__main__":
    unittest.main()
