# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""КРОК 3 (остаточний): виявлення атипової поведінки для сесії варіанта 17.

Навіщо: отримати кінцевий результат для звіту.
Що робить: навчає детектор (фіксоване зерно, профіль розробників + адміністраторів), оцінює контрольну легітимну
  сесію і сесію варіанта 17, будує графік і зберігає метрики; порівнює з незмінним прототипом.
Результат: results/variant17_final.png, results/metrics.json
Запуск: python run_variant17.py"""
import contextlib
import io
import json
import os
os.environ["MPLBACKEND"] = "Agg"

import numpy as np

import ueba_variant17 as v
import run_params_only

RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")


def main():
    os.makedirs(RES, exist_ok=True)
    det = v.build_detector(verbose=True)
    res = det.evaluate_behavior(v.X_TEST, v.SEQ_TEST)
    legit = det.evaluate_behavior(v.X_LEGIT, v.SEQ_LEGIT)
    v.plot_results(det, res, legit, os.path.join(RES, "variant17_final.png"))
    with contextlib.redirect_stdout(io.StringIO()):
        proto = run_params_only.run()["res_attacker"]
    metrics = {
        "variant": 17, "X_test": v.X_TEST, "Seq_test": v.SEQ_TEST, "table_suspicious": v.TABLE_SUSPICIOUS,
        "params": {"W_vector": v.W_VECTOR, "W_step": v.W_STEP, "P_threshold": v.P_THRESHOLD,
                   "s_threshold": v.S_THRESHOLD, "alarm": v.RISK_ALARM, "seed": v.SEED, "admin_share": v.ADMIN_SHARE},
        "transition_matrix": det.transition_matrix,
        "train_s": {"min": round(float(det.train_scores.min()), 4), "max": round(float(det.train_scores.max()), 4),
                    "share_ge_threshold": round(float(np.mean(det.train_scores >= v.S_THRESHOLD)), 3)},
        "variant17": {"risk_score": res["risk_score"], "risk_uncapped": res["risk_uncapped"], "is_anomaly": res["is_anomaly"],
                      "s_value": round(float(res["s_value"]), 4), "score_samples": round(float(res["vector_score"]), 4),
                      "predict_anomaly": res["predict_anomaly"], "sequence_likelihood": res["sequence_likelihood"],
                      "steps": [[a, b, p] for a, b, p in res["steps"]], "suspicious": res["suspicious_steps"]},
        "control_legit": {"risk_score": legit["risk_score"], "is_anomaly": legit["is_anomaly"],
                          "s_value": round(float(legit["s_value"]), 4), "suspicious": legit["suspicious_steps"]},
        "prototype_params_only": {"risk_score": proto["risk_score"], "is_anomaly": bool(proto["is_anomaly"]),
                                  "suspicious": proto["suspicious_steps"]},
    }
    with open(os.path.join(RES, "metrics.json"), "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2, ensure_ascii=False, default=float)
    print(f"Контроль (легітимна): ризик {legit['risk_score']}/100, s = {legit['s_value']:.3f}, переходи {legit['suspicious_steps']}")
    print(f"Варіант 17: ризик {res['risk_score']}/100 (без обмеження {res['risk_uncapped']}), аномалія {res['is_anomaly']}, "
          f"s = {res['s_value']:.3f}, L(S) = {res['sequence_likelihood']:.1e}")
    print(f"  атипові переходи: {res['suspicious_steps']} (таблиця: {v.TABLE_SUSPICIOUS})")
    print(f"Прототип без змін: ризик {proto['risk_score']}/100, атипові переходи: {proto['suspicious_steps']}")
    print("Графік:", os.path.join(RES, "variant17_final.png"))


if __name__ == "__main__":
    main()
