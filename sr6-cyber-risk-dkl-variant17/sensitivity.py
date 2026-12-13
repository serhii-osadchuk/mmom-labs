# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""РОЗГОРТКА: як коефіцієнт чутливості C_scale впливає на ризик, і що дає асиметрія D_KL.

Навіщо: C_scale (у прототипі 2,0) визначає, наскільки сильно телеметрична аномалія підсилює апріорну ймовірність:
  D_factor = 1 + min(D_KL / C_scale, 1), тобто ризик зростає не більше ніж удвічі. Перевіряємо діапазон впливу.
Що робить: (1) C_scale = 0,1 / 0,25 / 0,5 / 1 / 2 / 4 / 8 - D_factor і ризики; (2) D_KL(P||Q) проти D_KL(Q||P).
Результат: results/sensitivity.json
Запуск: python sensitivity.py"""
import json
from pathlib import Path

import numpy as np
from scipy.stats import entropy

import cyber_risk_variant17 as v

OUT = Path(__file__).parent / "results"


def risks(scale):
    ev = v.TwoFactorCyberRiskEvaluator(scale_factor=scale)
    rows = []
    for t in v.THREATS_17:
        d_factor, dkl = ev.calculate_dkl_factor(t["observed_distribution"], t["baseline_distribution"])
        p_dyn = min(t["p_base"] * d_factor, 1.0)
        rows.append({"name": t["name"], "dkl_bits": dkl, "d_factor": d_factor,
                     "risk": p_dyn * t["impact_usd"] * t["cvss_score"] / 10.0})
    return rows


def main():
    OUT.mkdir(exist_ok=True)
    sweep = []
    for c in (0.1, 0.25, 0.5, 1.0, 2.0, 4.0, 8.0):
        r = risks(c)
        sweep.append({"scale_factor": c, "d_factor": [round(x["d_factor"], 4) for x in r],
                      "risk": [round(x["risk"], 2) for x in r], "total": round(sum(x["risk"] for x in r), 2)})
    asym = []
    for t in v.THREATS_17:
        P, Q = np.array(t["observed_distribution"]), np.array(t["baseline_distribution"])
        asym.append({"name": t["name"], "dkl_P_Q": round(float(entropy(P, Q, base=2)), 4),
                     "dkl_Q_P": round(float(entropy(Q, P, base=2)), 4)})
    (OUT / "sensitivity.json").write_text(json.dumps({"scale_sweep": sweep, "asymmetry": asym}, indent=1,
                                                     ensure_ascii=False), encoding="utf-8")
    print(" C_scale | D_factor T1 / T2   | ризик T1 / T2      | сукупний")
    for s in sweep:
        print(f"  {s['scale_factor']:5.2f}  | {s['d_factor'][0]:.4f} / {s['d_factor'][1]:.4f} | "
              f"{s['risk'][0]:7.2f} / {s['risk'][1]:7.2f} | {s['total']:7.2f}")
    for a in asym:
        print(f"{a['name']}: D_KL(P||Q) = {a['dkl_P_Q']} біт, D_KL(Q||P) = {a['dkl_Q_P']} біт")


if __name__ == "__main__":
    main()
