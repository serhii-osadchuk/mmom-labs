# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""КРОК 2 порівняння: у ОРИГІНАЛ підставляються ЛИШЕ дані варіанта 17 (жодних інших правок).

Навіщо: показати, що для нової умови (Prakt_7_4Variants+.pdf) прототип придатний без змін логіки: досить замінити
  словники COCOMO_DATA і PERT_DATA. Остаточний код відрізняється від цього кроку лише підписами графіків.
Що робить: читає текст оригіналу, у пам'яті замінює COCOMO_DATA і PERT_DATA на дані варіанта 17, запускає без вікна.
Результат: results/params_only.png, results/params_only.json
Запуск: python run_params_only.py"""
import json
import re
import tempfile
from pathlib import Path

from headless import run_app

HERE = Path(__file__).parent
OUT = HERE / "results" / "params_only.png"

COCOMO_17 = '''COCOMO_DATA = {
    "COCOMO_1": {"a": 2.34, "b": 1.06, "stages": [6.0, 12.0, 8.0, 15.0, 6.0], "sigma": 0.11},
    "COCOMO_2": {"a": 2.33, "b": 1.05, "stages": [6.0, 13.0, 8.0, 15.0, 5.0], "sigma": 0.12},
    "COCOMO_3": {"a": 2.45, "b": 1.02, "stages": [5.0, 13.0, 9.0, 14.0, 6.0], "sigma": 0.12}
}'''
PERT_17 = '''PERT_DATA = {
    "PERT_1": [(7, 11, 19), (21, 32, 46), (13, 20, 30), (25, 39, 55), (8, 13, 22)],
    "PERT_2": [(6, 13, 20), (22, 36, 45), (13, 23, 32), (22, 40, 53), (7, 15, 25)],
    "PERT_3": [(7, 15, 21), (22, 33, 47), (16, 23, 31), (23, 34, 53), (7, 14, 23)]
}'''


def params_only_source():
    src = (HERE / "original" / "montecarlo_original.py").read_text(encoding="utf-8")
    src, n1 = re.subn(r"COCOMO_DATA = \{.*?\n\}", COCOMO_17, src, flags=re.S)
    src, n2 = re.subn(r"PERT_DATA = \{.*?\n\}", PERT_17, src, flags=re.S)
    assert n1 == n2 == 1
    return src


def run(png=None):
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "params_only_run.py"
        f.write_text(params_only_source(), encoding="utf-8")
        app, _ = run_app(str(f), png)
    return app


if __name__ == "__main__":
    OUT.parent.mkdir(exist_ok=True)
    app = run(str(OUT))
    print(f"{'Методика':10s} | {'Похибка P99':>11s} | {'2σ':>7s} | {'3σ':>7s} | P(T≤140)")
    for r in app.tree.rows:
        print(f"{r[0]:10s} | {r[1]:>11s} | {r[2]:>7s} | {r[3]:>7s} | {r[4]}")
    res = {name: {k: round(float(v), 3) for k, v in s.items()} for name, s in app.stats.items()}
    (HERE / "results" / "params_only.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Кадр збережено:", OUT)
