# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""КРОК 3 (остаточний): запуск адаптованого коду srgm_variant17.py для варіанта 17.

Навіщо: отримати кінцевий результат для звіту.
Що робить: для кожного з трьох рядів варіанта (С1, С2, С3; N = 35) підбирає параметри трьох моделей на навчальній
  вибірці (t = 1..26), рахує RMSE, MARE на контрольній (t = 27..35) і AIC, визначає переможця; малює графік 1 x 3.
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
    v.plot_results(res, OUT / "variant17_final.png")
    metrics = {"variant": 17, "split_ratio": v.SPLIT_RATIO, "r_max": v.R_MAX, "series": {}}
    for key, r in res.items():
        metrics["series"][key] = {
            "type": v.SERIES_TYPE[key], "y": v.SERIES_17[key],
            "train_periods": r["split_idx"], "test_periods": len(r["t_test"]),
            "models": {n: {"params": [round(p, 4) for p in m["params"]], "rmse": round(m["rmse"], 3),
                           "mare": round(m["mare"], 3), "aic": round(m["aic"], 2),
                           "pred_test": [round(float(x), 2) for x in m["pred_test"]]}
                       for n, m in r["results"].items()},
            "winner_rmse": r["winner"], "winner_mare": r["winner_mare"], "winner_aic": r["winner_aic"]}
    (OUT / "metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Переможці за RMSE:", {k: r["winner"] for k, r in res.items()})
    print("Кадр збережено:", OUT / "variant17_final.png")


if __name__ == "__main__":
    main()
