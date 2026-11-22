# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""КРОК 3 (остаточний): запуск адаптованого коду srgm_variant17.py для варіанта 17.

Навіщо: отримати кінцевий результат для звіту.
Що робить: генерує ряд кумулятивних дефектів варіанта 17 (процес Yamada, a = 225, b = 0.16, T = 30), підбирає
  параметри трьох моделей на t = 1..24, рахує RMSE і MARE на t = 25..30, визначає переможця; малює графік без вікна.
Результат: results/variant17_final.png, results/metrics.json
Запуск: python run_variant17.py"""
import json
import os
import warnings
os.environ.setdefault("MPLBACKEND", "Agg")
from pathlib import Path

import srgm_variant17 as v

OUT = Path(__file__).parent / "results"


def main():
    warnings.filterwarnings("ignore", category=RuntimeWarning)   # переповнення exp на межах пошуку оптимізатора
    OUT.mkdir(exist_ok=True)
    res = v.run_variant()
    v.plot_result(res, f"Варіант 17: {v.SCENARIO_17} (процес Yamada, a = {v.A_17:g}, b = {v.B_17:g})",
                  OUT / "variant17_final.png")
    metrics = {
        "variant": 17, "scenario": v.SCENARIO_17, "process": v.PROCESS_17, "a": v.A_17, "b": v.B_17,
        "expected_winner": v.EXPECTED_WINNER, "noise_sigma": v.NOISE_SIGMA, "seed": v.SEED,
        "train_periods": res["split_idx"], "test_periods": len(res["t_test"]),
        "y_data": [int(x) for x in res["y_data"]],
        "models": {n: {"params": [round(p, 4) for p in r["params"]], "rmse": round(r["rmse"], 3),
                       "mare": round(r["mare"], 3), "pred_test": [round(float(x), 2) for x in r["pred_test"]]}
                   for n, r in res["results"].items()},
        "winner_rmse": res["winner"], "winner_mare": res["winner_mare"],
        "matches_expected": res["winner"] == v.EXPECTED_WINNER,
    }
    (OUT / "metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Ряд y(t):", metrics["y_data"])
    print(f"Збігається з очікуваним переможцем ({v.EXPECTED_WINNER}): {metrics['matches_expected']}")
    print("Кадр збережено:", OUT / "variant17_final.png")


if __name__ == "__main__":
    main()
