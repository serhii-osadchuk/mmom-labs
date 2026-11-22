# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""КРОК 2 порівняння: у ОРИГІНАЛ (лістинг 2) підставляються ЛИШЕ дані варіанта 17 (жодних інших правок).

Навіщо: показати, чого бракує прототипу для умови варіанта (див. CHANGES.md, група B): розбиття 75/25 замість 80/20,
  немає метрики MARE, поруч лишаються два чужі сценарії.
Що робить: читає текст оригіналу, у пам'яті замінює параметри генератора Yamada-сценарію (a=220, b=0.18) на дані
  варіанта 17 (a=225, b=0.16) і запускає без вікна. Файл original/ не змінюється.
Результат: results/params_only.png
Запуск: python run_params_only.py"""
import os
import runpy
import tempfile
from pathlib import Path
os.environ["MPLBACKEND"] = "Agg"
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
OUT = HERE / "results" / "params_only.png"

src = (HERE / "original" / "srgm_experiment_original.py").read_text(encoding="utf-8")
old = "m_yamada(t_timeline, a=220, b=0.18)"
assert old in src
src = src.replace(old, "m_yamada(t_timeline, a=225, b=0.16)")

if __name__ == "__main__":
    OUT.parent.mkdir(exist_ok=True)
    plt.show = lambda *a, **k: plt.gcf().savefig(OUT, dpi=110)
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "params_only_run.py"
        f.write_text(src, encoding="utf-8")
        ns = runpy.run_path(str(f))
    t_full, y_full, t_test, winner, preds = ns["res2"]
    y_test = y_full[len(t_full) - len(t_test):]
    rmse = {n: float(ns["np"].sqrt(ns["np"].mean((y_test - p) ** 2)))
            for n, p in zip(("Goel-Okumoto", "Yamada S-Shaped", "SGR-Delayed (Тед-Сгрм)"), preds)}
    import json
    (HERE / "results" / "params_only.json").write_text(json.dumps(
        {"train_periods": len(t_full) - len(t_test), "test_periods": len(t_test), "rmse": rmse, "winner": winner,
         "note": "розбиття 75/25 замість 80/20; MARE не обчислюється; поруч сценарії 1 і 3 прототипу"},
        indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Сценарій 2 з даними варіанта 17: навчальна вибірка t = 1…{len(t_full) - len(t_test)}, "
          f"контрольна {len(t_test)} періодів (умова варіанта: 1…24 і 25…30); MARE не обчислюється.")
    print("Кадр збережено:", OUT)
