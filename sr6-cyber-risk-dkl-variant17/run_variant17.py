# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""КРОК 3 (остаточний): запуск коду варіанта 17 (cyber_risk_variant17.py).

Навіщо: отримати кінцевий результат для звіту.
Що робить: оцінює дві загрози варіанта 17 методом прототипу (D_KL -> D_factor -> p_dynamic -> ризик), будує графік
  розподілів телеметрії (як у прототипі) без вікна; додатково рахує, яку частку ризику дає телеметрична аномалія
  (ризик без неї - при D_factor = 1).
Результат: results/variant17_final.png, results/metrics.json
Запуск: python run_variant17.py"""
import json
import os
os.environ["MPLBACKEND"] = "Agg"
from pathlib import Path

import matplotlib.pyplot as plt

import cyber_risk_variant17 as v

OUT = Path(__file__).parent / "results"


def main():
    OUT.mkdir(exist_ok=True)
    plt.show = lambda *a, **k: None
    ev = v.TwoFactorCyberRiskEvaluator(scale_factor=v.SCALE_FACTOR)
    res = ev.evaluate_and_report(v.THREATS_17, filename=str(OUT / "variant17_final.png"), dpi=150)
    plt.close("all")
    for t in res["threats"]:
        t["risk_without_telemetry"] = t["p_base"] * t["impact"] * t["v_factor"]      # D_factor = 1
        t["telemetry_increase_pct"] = 100.0 * (t["risk"] / t["risk_without_telemetry"] - 1.0)
    total0 = sum(t["risk_without_telemetry"] for t in res["threats"])
    metrics = {"variant": 17, "scale_factor": v.SCALE_FACTOR, "threats_input": v.THREATS_17,
               "threats": [{k: (round(val, 4) if isinstance(val, float) else val) for k, val in t.items()}
                           for t in res["threats"]],
               "total_risk": round(res["total_risk"], 2), "total_risk_without_telemetry": round(total0, 2),
               "share": {t["name"]: round(100.0 * t["risk"] / res["total_risk"], 1) for t in res["threats"]}}
    (OUT / "metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nБез телеметричного фактора (D_factor = 1) сукупний ризик був би {total0:.2f}; "
          f"з урахуванням D_KL - {res['total_risk']:.2f}.")
    print("Кадр збережено:", OUT / "variant17_final.png")


if __name__ == "__main__":
    main()
