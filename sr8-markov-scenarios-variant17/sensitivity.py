# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""АНАЛІЗ ЧУТЛИВОСТІ: наскільки прогноз на 5 кроків залежить від горизонту і від початкового вектора.

Навіщо: прогноз на t = 5 - це ще не стаціонарний стан; треба показати, для яких сценаріїв 5 кроків достатньо.
Що робить: (1) відстань ||P^(t) - π||_1 для t = 0..40 за кожним сценарієм (графік, логарифмічна шкала);
  (2) «пам'ять» про початковий стан: прогноз P^(5) зі старту в кожному чистому стані S_i (P^(0) = e_i) і
  найбільша розбіжність між ними (max L1 між рядками P^5).
Результат: results/convergence.png, results/sensitivity.json
Запуск: python sensitivity.py"""
import json
import os
os.environ["MPLBACKEND"] = "Agg"

import numpy as np
import matplotlib.pyplot as plt

import markov_variant17 as v

RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
COLORS = {'Песимістичний': '#d62728', 'Базовий': '#1f77b4', 'Оптимістичний': '#2ca02c'}


def main():
    os.makedirs(RES, exist_ok=True)
    T = 40
    out = {}
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for s, P in v.transition_matrices.items():
        pi = v.stationary(P)
        h = v.forecast(v.P0_VARIANT, P, steps=T)
        dist = np.abs(h - pi).sum(axis=1)
        ax.semilogy(range(T + 1), dist, marker='o', ms=3, color=COLORS[s], label=f"{s} (|λ2| = {v.second_eigenvalue(P):.3f})")
        P5 = np.linalg.matrix_power(P, 5)
        spread = max(np.abs(P5[i] - P5[j]).sum() for i in range(4) for j in range(4))
        out[s] = {"l1_by_t": np.round(dist[:11], 4).tolist(), "steps_to_l1_lt_0_01": v.steps_to_stationary(v.P0_VARIANT, P),
                  "P5_rows_from_pure_states": np.round(P5, 4).tolist(), "max_l1_between_rows_P5": round(float(spread), 4)}
    ax.axhline(0.01, color='grey', ls='--', lw=1, label='поріг 0,01')
    ax.axvline(5, color='black', ls=':', lw=1, label='горизонт завдання t = 5')
    ax.set_xlabel('Крок t')
    ax.set_ylabel('||P(t) - π||₁ (лог. шкала)')
    ax.set_title('Збіжність до стаціонарного розподілу, варіант 17', fontweight='bold')
    ax.grid(True, which='both', ls='--', alpha=0.4)
    ax.legend(fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(RES, "convergence.png"), dpi=130)
    with open(os.path.join(RES, "sensitivity.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    for s, r in out.items():
        print(f"{s:14s} кроків до L1 < 0,01: {r['steps_to_l1_lt_0_01']:3d};  "
              f"max розбіжність P(5) за різних старту: {r['max_l1_between_rows_P5']:.4f}")


if __name__ == "__main__":
    main()
