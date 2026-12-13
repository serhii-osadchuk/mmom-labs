# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""АНАЛІЗ ЧУТЛИВОСТІ: від чого залежить висновок детектора для сесії варіанта 17.

Навіщо: частину налаштувань (склад навчального профілю, зерно генератора, пороги) задано припущеннями або
  відрізняється між прототипом і методичкою - перевіряємо, чи змінюють вони висновок.
Що робить: (1) частка адміністративних сесій у профілі 0 / 2 / 5 / 10 / 20 / 50 %: які переходи атипові, ризик;
  (2) 100 зерен генератора: s(X, n) тестової і контрольної сесій, частота числової аномалії, частка навчальних
  сесій з s >= 0,60; (3) поріг переходу 0,01 (прототип) і 0,05 (варіант); (4) легітимні сесії з таблиці
  варіантів (рядки 4, 8, 12, 16, 20) - чи немає хибних тривог.
Результат: results/sensitivity.json, консоль
Запуск: python sensitivity.py"""
import json
import os

import numpy as np

import ueba_variant17 as v

RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
LEGIT_ROWS = {4: ([5100, 2, 27000], ["login", "git_pull", "code_editor", "build", "logout"]),
              8: ([4900, 3, 28500], ["login", "git_pull", "build", "test", "logout"]),
              12: ([5300, 2, 26000], ["login", "code_editor", "git_push", "logout"]),
              16: ([5000, 1, 29000], ["login", "git_pull", "code_editor", "logout"]),
              20: ([5200, 2, 27500], ["login", "code_editor", "build", "test", "logout"])}


def main():
    os.makedirs(RES, exist_ok=True)
    out = {"admin_share": [], "seeds": {}, "p_threshold": [], "legit_rows": []}
    print("(1) Частка адміністративних сесій у навчальному профілі")
    for share in (0.0, 0.02, 0.05, 0.10, 0.20, 0.50):
        r = v.build_detector(admin_share=share).evaluate_behavior(v.X_TEST, v.SEQ_TEST)
        out["admin_share"].append({"share": share, "risk": r["risk_score"], "risk_uncapped": r["risk_uncapped"],
                                   "suspicious": r["suspicious_steps"]})
        print(f"  {share:4.0%}: ризик {r['risk_score']:5.1f} (без обмеження {r['risk_uncapped']:5.1f}), атипові: {r['suspicious_steps']}")

    s_test, s_legit, fp_train = [], [], []
    for seed in range(100):
        d = v.build_detector(seed=seed)
        s_test.append(d.evaluate_behavior(v.X_TEST, v.SEQ_TEST)["s_value"])
        s_legit.append(d.evaluate_behavior(v.X_LEGIT, v.SEQ_LEGIT)["s_value"])
        fp_train.append(float(np.mean(d.train_scores >= v.S_THRESHOLD)))
    s_test, s_legit = np.array(s_test), np.array(s_legit)
    out["seeds"] = {"s_test_min": round(float(s_test.min()), 4), "s_test_max": round(float(s_test.max()), 4),
                    "test_vector_anomaly_rate": float(np.mean(s_test >= v.S_THRESHOLD)),
                    "s_legit_max": round(float(s_legit.max()), 4),
                    "legit_vector_anomaly_rate": float(np.mean(s_legit >= v.S_THRESHOLD)),
                    "train_share_s_ge_0_6_mean": round(float(np.mean(fp_train)), 4)}
    print("(2) 100 зерен генератора:", out["seeds"])

    print("(3) Поріг атипового переходу")
    for thr in (0.01, 0.05, 0.25):
        d = v.UEBADetector(p_threshold=thr)
        m, c = v.make_training()
        d.train_baseline(m, c, verbose=False)
        r = d.evaluate_behavior(v.X_TEST, v.SEQ_TEST)
        out["p_threshold"].append({"threshold": thr, "suspicious": r["suspicious_steps"], "risk": r["risk_score"]})
        print(f"  P < {thr}: атипові {r['suspicious_steps']}, ризик {r['risk_score']}")

    print("(4) Легітимні сесії з таблиці варіантів (детектор варіанта 17)")
    det = v.build_detector()
    for row, (x, seq) in LEGIT_ROWS.items():
        r = det.evaluate_behavior(x, seq)
        out["legit_rows"].append({"row": row, "risk": r["risk_score"], "is_anomaly": r["is_anomaly"],
                                  "s_value": round(float(r["s_value"]), 4), "suspicious": r["suspicious_steps"]})
        print(f"  рядок {row:2d}: ризик {r['risk_score']:5.1f}, аномалія {r['is_anomaly']}, s = {r['s_value']:.3f}, "
              f"атипові {r['suspicious_steps']}")
    with open(os.path.join(RES, "sensitivity.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
