# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""РОЗГОРТКА: наскільки стійкий вибір моделі-переможця.

Навіщо: дані генеруються з випадковим шумом, тож один запуск може бути «вдалим». Перевіряємо, як часто
  перемагає Yamada S-Shaped при різних реалізаціях шуму і різному рівні шуму, та наскільки точно оцінюються a і b.
Що робить: (1) 200 зерен генератора при σ = 1.5; (2) σ = 0.5 / 1.5 / 3 / 5 / 8 по 100 зерен; для кожного - частка
  перемог кожної моделі за RMSE, середня оцінка a, b моделі Yamada.
Результат: results/sensitivity.json
Запуск: python sensitivity.py"""
import json
import warnings
from collections import Counter
from pathlib import Path

import numpy as np

import srgm_variant17 as v

OUT = Path(__file__).parent / "results"


def batch(sigma, seeds):
    wins, wins_mare, a_est, b_est, rmse_y = Counter(), Counter(), [], [], []
    for s in seeds:
        r = v.run_variant(verbose=False, sigma=sigma, seed=s)
        wins[r["winner"]] += 1
        wins_mare[r["winner_mare"]] += 1
        a, b = r["results"]["Yamada S-Shaped"]["params"]
        a_est.append(a), b_est.append(b), rmse_y.append(r["results"]["Yamada S-Shaped"]["rmse"])
    n = len(seeds)
    return {"sigma": sigma, "runs": n,
            "win_share_rmse": {k: round(100 * c / n, 1) for k, c in wins.items()},
            "win_share_mare": {k: round(100 * c / n, 1) for k, c in wins_mare.items()},
            "yamada_a_mean": round(float(np.mean(a_est)), 2), "yamada_a_sd": round(float(np.std(a_est)), 2),
            "yamada_b_mean": round(float(np.mean(b_est)), 4), "yamada_b_sd": round(float(np.std(b_est)), 4),
            "yamada_rmse_mean": round(float(np.mean(rmse_y)), 3)}


def main():
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    OUT.mkdir(exist_ok=True)
    seeds_main = batch(v.NOISE_SIGMA, range(1, 201))
    noise = [batch(s, range(1, 101)) for s in (0.5, 1.5, 3.0, 5.0, 8.0)]
    res = {"true": {"a": v.A_17, "b": v.B_17}, "seeds_sigma_1_5": seeds_main, "noise_sweep": noise}
    (OUT / "sensitivity.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"200 зерен, σ = {v.NOISE_SIGMA}: частка перемог за RMSE {seeds_main['win_share_rmse']}")
    print(f"  оцінка Yamada: a = {seeds_main['yamada_a_mean']} ± {seeds_main['yamada_a_sd']} (істинне {v.A_17:g}), "
          f"b = {seeds_main['yamada_b_mean']} ± {seeds_main['yamada_b_sd']} (істинне {v.B_17:g})")
    print("Рівень шуму (100 зерен на рівень):")
    for r in noise:
        print(f"  σ = {r['sigma']:3.1f}: перемоги за RMSE {r['win_share_rmse']}; RMSE Yamada {r['yamada_rmse_mean']}")


if __name__ == "__main__":
    main()
