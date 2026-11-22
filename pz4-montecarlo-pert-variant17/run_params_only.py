# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""КРОК 2 порівняння: у ОРИГІНАЛ підставляються ЛИШЕ дані варіанта 17 (жодних інших правок).

Навіщо: показати, чого не вистачає прототипу (див. CHANGES.md, група B): PERT-оцінки підставити можна,
  а коефіцієнт адаптивності λ - нікуди (адаптивного правила в коді немає); T_REAL = 140 лишається від прикладу.
Що робить: читає текст оригіналу, у пам'яті замінює словник PERT_DATA на оцінки варіанта 17 і запускає без вікна.
Результат: results/params_only.png, results/params_only.json
Запуск: python run_params_only.py"""
import json
import re
import tempfile
from pathlib import Path

from headless import run_app

HERE = Path(__file__).parent
OUT = HERE / "results" / "params_only.png"
STAGES_17 = [(9, 14, 22), (15, 23, 37), (29, 45, 78), (12, 18, 31), (6, 9, 17)]

src = (HERE / "original" / "montecarlo_original.py").read_text(encoding="utf-8")
new_src, n = re.subn(r"PERT_DATA = \{.*?\n\}", f"PERT_DATA = {{\n    \"PERT_17\": {STAGES_17}\n}}", src, flags=re.S)
assert n == 1

if __name__ == "__main__":
    OUT.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "params_only_run.py"
        f.write_text(new_src, encoding="utf-8")
        app, ns = run_app(str(f), str(OUT))
    print(f"{'Методика':10s} | {'Похибка P99':>11s} | {'2σ':>7s} | {'3σ':>7s} | P(T≤140)")
    for r in app.tree.rows:
        print(f"{r[0]:10s} | {r[1]:>11s} | {r[2]:>7s} | {r[3]:>7s} | {r[4]}")
    res = {name: {k: round(float(v), 2) for k, v in s.items()} for name, s in app.stats.items()}
    res["note"] = "λ = 0.13 підставити нікуди; T_REAL = 140 - з прикладу прототипу; COCOMO_1..3 - дані прикладу"
    (HERE / "results" / "params_only.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Кадр збережено:", OUT)
