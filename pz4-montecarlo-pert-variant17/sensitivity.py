# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""РОЗГОРТКА ПАРАМЕТРІВ: як коефіцієнт адаптивності λ і кількість ітерацій N впливають на оцінку.

Навіщо: показати, що дає адаптивне правило (λ > 0) порівняно зі статичним PERT (λ = 0), і що N = 10 000
  достатньо для стабільних P80 / P95.
Що робить: (1) λ = 0 / 0.05 / 0.10 / 0.13 / 0.20 / 0.30 при N = 10 000; (2) N = 1 000 / 10 000 / 50 000 при λ = 0.13
  (кілька зерен генератора - розкид оцінки P95).
Результат: results/sensitivity.json
Запуск: python sensitivity.py"""
import json
from pathlib import Path

import numpy as np

from headless import install_tk_stubs

install_tk_stubs()
import cost_estimation_variant17 as v   # noqa: E402

OUT = Path(__file__).parent / "results"


def summary(lam, n, seed=42):
    np.random.seed(seed)
    t, g = v.adaptive_pert(v.STAGES_17, lam, n)
    total = t.sum(axis=0)
    return {"lambda": lam, "n": n, "seed": seed, "mean": round(float(total.mean()), 2),
            "sd": round(float(total.std(ddof=1)), 2), "p50": round(float(np.percentile(total, 50)), 2),
            "p80": round(float(np.percentile(total, 80)), 2), "p95": round(float(np.percentile(total, 95)), 2),
            "prob_td": round(float(np.mean(total <= v.T_REAL) * 100), 2),
            "gamma_last_mean": round(float(g[-1].mean()), 3)}


def main():
    OUT.mkdir(exist_ok=True)
    lam_rows = [summary(lam, v.NUM_SAMPLES) for lam in (0.0, 0.05, 0.10, 0.13, 0.20, 0.30)]
    n_rows = [summary(v.LAMBDA, n, seed) for n in (1000, 10000, 50000) for seed in (1, 2, 3)]
    res = {"t_d": v.T_REAL, "lambda_sweep": lam_rows, "n_sweep": n_rows}
    (OUT / "sensitivity.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"T_d = {v.T_REAL}")
    print("   λ  | середнє |   σ   |  P80  |  P95  | P(T≤T_d) | γ перед Е5")
    for r in lam_rows:
        print(f" {r['lambda']:4.2f} | {r['mean']:7.1f} | {r['sd']:5.2f} | {r['p80']:5.1f} | {r['p95']:5.1f} | "
              f"{r['prob_td']:7.1f}% | {r['gamma_last_mean']:.3f}")
    print("Стабільність P95 за N (λ = 0.13, зерна 1..3):")
    for n in (1000, 10000, 50000):
        p95 = [r["p95"] for r in n_rows if r["n"] == n]
        print(f"  N = {n:6d}: P95 = {p95}  (розмах {max(p95) - min(p95):.2f} дн.)")


if __name__ == "__main__":
    main()
