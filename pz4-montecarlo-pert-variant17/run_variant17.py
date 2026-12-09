# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""КРОК 3 (остаточний): запуск адаптованого коду cost_estimation_variant17.py для варіанта 17.

Навіщо: отримати кінцевий результат для звіту.
Що робить: виконує застосунок без вікна (headless.py): методи run_monte_carlo() і _render() прототипу з даними
  варіанта 17 (3 COCOMO + 3 PERT, N = 10 000, T_real = 140). Додатково рахує описові показники кожної методики
  (середнє, σ, P50 / P80 / P95 / P99) і аналітичну PERT-оцінку - для пояснення результату у звіті.
Результат: results/variant17_final.png, results/metrics.json
Запуск: python run_variant17.py"""
import json
import math
from pathlib import Path

import numpy as np

from headless import run_app

HERE = Path(__file__).parent
OUT = HERE / "results"


def pert_analytic(stages):
    """Класичний PERT: E = Σ(a + 4m + b)/6, σ = sqrt(Σ((b - a)/6)²)."""
    e = sum((a + 4 * m + b) / 6 for a, m, b in stages)
    return e, math.sqrt(sum(((b - a) / 6) ** 2 for a, m, b in stages))


def main():
    OUT.mkdir(exist_ok=True)
    app, ns = run_app(str(HERE / "cost_estimation_variant17.py"), str(OUT / "variant17_final.png"))
    T = ns["T_REAL"]
    desc = {}
    for name, d in app.samples.items():
        desc[name] = {"mean": float(np.mean(d)), "sd": float(np.std(d, ddof=1)),
                      **{f"p{q}": float(np.percentile(d, q)) for q in (50, 80, 95, 99)}}
    analytic = {}
    for name, p in ns["COCOMO_DATA"].items():
        analytic[name] = {"effort_at_mean_kloc": p["a"] * sum(p["stages"]) ** p["b"], "kloc": sum(p["stages"])}
    for name, st in ns["PERT_DATA"].items():
        e, s = pert_analytic(st)
        analytic[name] = {"e_total": e, "sigma_total": s}
    best = max(app.stats, key=lambda k: app.stats[k]["prob140"])
    metrics = {
        "variant": 17, "t_real": T, "num_samples": ns["NUM_SAMPLES"],
        "cocomo": ns["COCOMO_DATA"], "pert": {k: [list(x) for x in v] for k, v in ns["PERT_DATA"].items()},
        "methods": {n: {**{k: round(float(v), 3) for k, v in app.stats[n].items()},
                        **{k: round(v, 3) for k, v in desc[n].items()}} for n in app.stats},
        "analytic": {n: {k: round(v, 3) for k, v in a.items()} for n, a in analytic.items()},
        "best_prob140": best,
    }
    (OUT / "metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"Варіант 17, T_real = {T}, N = {ns['NUM_SAMPLES']}")
    print(f"{'Методика':9s} | Середнє |    σ   |  P99  | Похибка P99 |     2σ |     3σ | P(T≤140)")
    for r in app.tree.rows:
        d = desc[r[0]]
        print(f"{r[0]:9s} | {d['mean']:7.1f} | {d['sd']:6.2f} | {d['p99']:5.1f} | {r[1]:>11s} | {r[2]:>6s} | {r[3]:>6s} | {r[4]}")
    for n, a in analytic.items():
        print(f"  аналітика {n}: " + ", ".join(f"{k} = {v:.2f}" for k, v in a.items()))
    print("Найбільша P(T≤140):", best)
    print("Кадр збережено:", OUT / "variant17_final.png")


if __name__ == "__main__":
    main()
