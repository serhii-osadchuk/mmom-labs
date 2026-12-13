# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""КРОК 3 (остаточний): сценарний марковський прогноз для варіанта 17.

Навіщо: отримати кінцевий результат для звіту.
Що робить: для трьох сценаріїв рахує P^(t), t = 0..5, стаціонарний розподіл π, модуль другого власного числа |λ2|
  (швидкість «забування» початкового стану), відстань ||P^(5) - π||_1 і кількість кроків до ||P^(t) - π||_1 < 0,01;
  будує зведений графік трьох сценаріїв і окремі графіки у стилі прототипу.
Результат: results/variant17_dynamics.png, results/variant17_<сценарій>.png, results/metrics.json
Запуск: python run_variant17.py"""
import json
import os
os.environ["MPLBACKEND"] = "Agg"
import runpy

import numpy as np
import matplotlib.pyplot as plt

import markov_variant17 as v

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")


def main():
    os.makedirs(RES, exist_ok=True)
    plt.show = lambda *a, **k: None
    cwd = os.getcwd()
    os.chdir(RES)                       # головна програма модуля зберігає окремі графіки в поточну папку
    try:
        runpy.run_path(os.path.join(HERE, "markov_variant17.py"), run_name="__main__")
    finally:
        os.chdir(cwd)
    plt.close("all")
    v.plot_comparison(path=os.path.join(RES, "variant17_dynamics.png"))
    metrics = {"variant": 17, "P0": v.P0_VARIANT.tolist(), "n_steps": v.n_steps, "scenarios": {}}
    for s, P in v.transition_matrices.items():
        h = v.forecast(v.P0_VARIANT, P)
        pi = v.stationary(P)
        metrics["scenarios"][s] = {
            "history": np.round(h, 4).tolist(),
            "stationary": np.round(pi, 4).tolist(),
            "lambda2": round(v.second_eigenvalue(P), 4),
            "l1_to_stationary_t5": round(float(np.abs(h[-1] - pi).sum()), 4),
            "steps_to_l1_lt_0_01": v.steps_to_stationary(v.P0_VARIANT, P),
            "change_t0_t5": np.round(h[-1] - h[0], 4).tolist(),
        }
    with open(os.path.join(RES, "metrics.json"), "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2, ensure_ascii=False)
    print("\nПідсумок: |λ2|, ||P(5) - π||_1, кроків до збіжності (< 0,01)")
    for s, m in metrics["scenarios"].items():
        print(f"  {s:14s} |λ2| = {m['lambda2']:.4f}  L1 = {m['l1_to_stationary_t5']:.4f}  t* = {m['steps_to_l1_lt_0_01']}")
    print("Зведений графік:", os.path.join(RES, "variant17_dynamics.png"))


if __name__ == "__main__":
    main()
