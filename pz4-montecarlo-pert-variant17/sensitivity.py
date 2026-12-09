# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""РОЗГОРТКА: наскільки стійкі показники до кількості ітерацій N і зерна генератора.

Навіщо: показати, що N = 10 000 (як у прототипі) достатньо, і оцінити, на скільки «гуляють» P(T≤140) та похибка P99
  між незалежними запусками (в прототипі зерно фіксоване: 42).
Що робить: викликає НЕЗМІНЕНИЙ метод run_monte_carlo() коду варіанта для N = 1 000 / 10 000 / 50 000 і зерен 1..5
  (зерно підміняється на час виклику, малювання вимкнено); для кожної методики - розмах P(T≤140) і похибки P99.
Результат: results/sensitivity.json
Запуск: python sensitivity.py"""
import json
import types
from pathlib import Path

import numpy as np

from headless import run_app

HERE = Path(__file__).parent
OUT = HERE / "results"


def run_once(App, ns, n, seed):
    # runpy повертає КОПІЮ глобальних змінних модуля, тож N змінюємо там, звідки його читає сам метод
    App.run_monte_carlo.__globals__["NUM_SAMPLES"] = n
    real_seed = np.random.seed
    np.random.seed = lambda _s: real_seed(seed)        # run_monte_carlo викликає np.random.seed(42)
    try:
        app = types.SimpleNamespace(samples={}, stats={}, _render=lambda: None)
        App.run_monte_carlo(app)
    finally:
        np.random.seed = real_seed
    return app.stats


def main():
    OUT.mkdir(exist_ok=True)
    _, ns = run_app(str(HERE / "cost_estimation_variant17.py"))
    App = ns["SimplifiedApp"]
    rows = []
    for n in (1000, 10000, 50000):
        for seed in (1, 2, 3, 4, 5):
            for name, s in run_once(App, ns, n, seed).items():
                rows.append({"n": n, "seed": seed, "method": name,
                             "prob140": round(float(s["prob140"]), 2), "p99_err": round(float(s["p99_err"]), 2)})
    App.run_monte_carlo.__globals__["NUM_SAMPLES"] = 10000
    summary = []
    for n in (1000, 10000, 50000):
        for name in ("COCOMO_1", "COCOMO_2", "COCOMO_3", "PERT_1", "PERT_2", "PERT_3"):
            sel = [r for r in rows if r["n"] == n and r["method"] == name]
            p = [r["prob140"] for r in sel]
            e = [r["p99_err"] for r in sel]
            summary.append({"n": n, "method": name, "prob140_min": min(p), "prob140_max": max(p),
                            "p99_err_min": min(e), "p99_err_max": max(e)})
    (OUT / "sensitivity.json").write_text(json.dumps({"runs": rows, "summary": summary}, indent=1, ensure_ascii=False),
                                          encoding="utf-8")
    print("Розмах між 5 зернами генератора:")
    print(f"{'N':>6} | {'Методика':9s} | P(T≤140), %     | Похибка P99, %")
    for s in summary:
        print(f"{s['n']:6d} | {s['method']:9s} | {s['prob140_min']:5.1f} … {s['prob140_max']:5.1f} | "
              f"{s['p99_err_min']:+5.1f} … {s['p99_err_max']:+5.1f}")


if __name__ == "__main__":
    main()
