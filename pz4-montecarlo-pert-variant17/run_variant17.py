# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""КРОК 3 (остаточний): запуск адаптованого коду cost_estimation_variant17.py для варіанта 17.

Навіщо: отримати кінцевий результат для звіту.
Що робить: виконує застосунок без вікна (headless.py): статична PERT-симуляція і адаптивна (λ = 0.13);
  будує CDF і діаграму 2σ/3σ (як у прототипі), профіль коефіцієнта γ та сценарії перерахунку прогнозу
  після завершення етапів (stage-gate).
Результат: results/variant17_final.png, results/metrics.json
Запуск: python run_variant17.py"""
import json
from pathlib import Path

import numpy as np

from headless import run_app

HERE = Path(__file__).parent
OUT = HERE / "results"

# Сценарії фактичного виконання для адаптивного перерахунку (тривалості завершених етапів, дні)
SCENARIOS = {
    "затримка": [[], [18], [18, 27], [18, 27, 50]],      # кожен етап довший за m
    "випередження": [[], [12], [12, 20], [12, 20, 40]],  # кожен етап коротший за m
}


def main():
    OUT.mkdir(exist_ok=True)
    app, ns = run_app(str(HERE / "cost_estimation_variant17.py"), str(OUT / "variant17_final.png"))
    e_tot, s_tot = ns["pert_expected"](ns["STAGES_17"])
    ad = app.adaptive["ADAPT_17"]
    metrics = {
        "variant": 17, "name": ns["VARIANT_NAME"], "stages": ns["STAGES_17"], "lambda": ns["LAMBDA"],
        "t_d": ns["T_REAL"], "num_samples": ns["NUM_SAMPLES"],
        "pert_analytic": {"e_total": round(e_tot, 2), "sigma_total": round(s_tot, 2),
                          "e_stages": [round((o + 4 * m + p) / 6, 2) for o, m, p in ns["STAGES_17"]]},
        "methods": {name: {k: round(float(v), 2) for k, v in s.items()} for name, s in app.stats.items()},
        "sd": {name: round(float(np.std(d, ddof=1)), 2) for name, d in app.samples.items()},
        "adaptive_profile": {"gamma_mean": [round(float(x), 3) for x in ad["gamma"].mean(axis=1)],
                             "stage_mean": [round(float(x), 2) for x in ad["t_stages"].mean(axis=1)]},
        "stage_gate": {name: [{k: (round(v, 3) if isinstance(v, float) else v)
                               for k, v in ns["stage_gate_forecast"](acts).items()} | {"actuals": acts}
                              for acts in seq] for name, seq in SCENARIOS.items()},
    }
    (OUT / "metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"Варіант 17: {ns['VARIANT_NAME']}, λ = {ns['LAMBDA']}")
    print(f"Класичний PERT: E_total = {e_tot:.1f} дн., σ = {s_tot:.2f} дн.  ->  T_d = {ns['T_REAL']}")
    print(f"{'Методика':9s} | Середнє |   P80 |   P95 | Похибка P99 |     2σ |     3σ | P(T≤T_d)")
    for r in app.tree.rows:
        print(f"{r[0]:9s} | {r[1]:>7s} | {r[2]:>5s} | {r[3]:>5s} | {r[4]:>11s} | {r[5]:>6s} | {r[6]:>6s} | {r[7]}")
    print("γ перед етапами Е1..Е5 (середнє):", metrics["adaptive_profile"]["gamma_mean"])
    for name, rows in metrics["stage_gate"].items():
        print(f"Сценарій «{name}»:")
        for r in rows:
            print(f"  факт {r['actuals']!s:14s} -> P50 {r['p50']:.1f}, P80 {r['p80']:.1f}, P95 {r['p95']:.1f}, "
                  f"P(T≤T_d) {r['prob_td']:.1f}%")
    print("Кадр збережено:", OUT / "variant17_final.png")


if __name__ == "__main__":
    main()
