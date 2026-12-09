# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""РОЗГОРТКА: чи залежить вибір моделі від розбиття вибірки, межі r і способу підбору параметрів.

Навіщо: у новій таблиці варіантів розбиття не задано (у прототипі 0,75, у попередній редакції умови - 0,8), а підбір
  параметрів у прототипі - з одного старту і з межею r ≤ 10. Перевіряємо, чи стійкий висновок.
Що робить: (1) розбиття 0,70 / 0,75 / 0,80 / 0,85 при межі r = 10, 100, 1000 (підбір із кількох стартів);
  (2) той самий набір розбиттів із підбором як у прототипі (один старт, r ≤ 10).
Результат: results/sensitivity.json
Запуск: python sensitivity.py"""
import json
import warnings
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

import srgm_variant17 as v

OUT = Path(__file__).parent / "results"
SPLITS = (0.70, 0.75, 0.80, 0.85)


def prototype_fit_winners(split):
    """Підбір точно як у лістингу 2: старт [1.2·y_last, 0.1(, 0.5)], межі a ≤ 10000, b ≤ 1, r ≤ 10; критерій RMSE."""
    out = {}
    t = np.arange(1, 36)
    for key, y in v.SERIES_17.items():
        y = np.array(y, dtype=float)
        n = int(len(t) * split)
        rmse = {}
        for name, (f, k) in v.MODELS.items():
            x0 = [y[n - 1] * 1.2, 0.1] + ([0.5] if k == 3 else [])
            bnds = [(1, 10000), (0.0001, 1)] + ([(0, 10)] if k == 3 else [])
            p = minimize(lambda q: np.sum((y[:n] - f(t[:n], *q)) ** 2), x0, bounds=bnds).x
            rmse[name] = round(float(np.sqrt(np.mean((y[n:] - f(t[n:], *p)) ** 2))), 3)
        out[key] = {"winner": min(rmse, key=rmse.get), "rmse": rmse}
    return out


def main():
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    OUT.mkdir(exist_ok=True)
    multistart = []
    for r_max in (10.0, 100.0, 1000.0):
        for split in SPLITS:
            res = v.run_variant(split_ratio=split, r_max=r_max, verbose=False)
            multistart.append({"r_max": r_max, "split": split,
                               "winners": {k: r["winner"] for k, r in res.items()},
                               "rmse": {k: {n: round(m["rmse"], 3) for n, m in r["results"].items()} for k, r in res.items()}})
    proto = [{"split": s, **{"series": prototype_fit_winners(s)}} for s in SPLITS]
    (OUT / "sensitivity.json").write_text(json.dumps({"multistart": multistart, "prototype_fit": proto}, indent=1,
                                                     ensure_ascii=False), encoding="utf-8")
    short = {"Goel-Okumoto": "Goel", "Yamada S-Shaped": "Yamada", "SGR-Delayed (Тед-Сгрм)": "SGR"}
    print("Підбір із кількох стартів - переможець за RMSE (С1 / С2 / С3):")
    for row in multistart:
        w = row["winners"]
        print(f"  r ≤ {row['r_max']:6.0f}, розбиття {row['split']:.2f}: " + " / ".join(short[w[k]] for k in ("С1", "С2", "С3")))
    print("Підбір як у прототипі (один старт, r ≤ 10):")
    for row in proto:
        s = row["series"]
        print(f"  розбиття {row['split']:.2f}: " + " / ".join(f"{short[s[k]['winner']]} (RMSE SGR {s[k]['rmse']['SGR-Delayed (Тед-Сгрм)']})"
                                                         for k in ("С1", "С2", "С3")))


if __name__ == "__main__":
    main()
