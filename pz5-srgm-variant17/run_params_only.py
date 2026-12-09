# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""КРОК 2 порівняння: у ОРИГІНАЛ (лістинг 2) підставляються ЛИШЕ дані варіанта 17 (жодних інших правок).

Навіщо: показати, як працює прототип на рядах варіанта без змін у підборі параметрів: одне початкове наближення,
  межа r ≤ 10, лише RMSE (див. CHANGES.md, група B).
Що робить: читає текст оригіналу, у пам'яті замінює три згенеровані сценарії (y_scen1..3, t = 1..30) на ряди С1, С2, С3
  варіанта 17 (t = 1..35) і запускає без вікна. Файл original/ не змінюється.
Результат: results/params_only.png, results/params_only.json
Запуск: python run_params_only.py"""
import json
import os
import re
import runpy
import tempfile
import warnings
from pathlib import Path
os.environ["MPLBACKEND"] = "Agg"
import matplotlib.pyplot as plt

from srgm_variant17 import SERIES_17

HERE = Path(__file__).parent
OUT = HERE / "results" / "params_only.png"


def params_only_source():
    src = (HERE / "original" / "srgm_experiment_original.py").read_text(encoding="utf-8")
    a = src.index("np.random.seed(42)")
    b = src.index("# =", src.index("y_scen3 = np.maximum.accumulate"))
    data = ("np.random.seed(42)\nt_timeline = np.arange(1, 36)\n"
            + "".join(f"y_scen{i} = np.array({SERIES_17[k]}, dtype=float)\n" for i, k in ((1, "С1"), (2, "С2"), (3, "С3")))
            + "\n\n")
    return src[:a] + data + src[b:]


if __name__ == "__main__":
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    OUT.parent.mkdir(exist_ok=True)
    plt.show = lambda *a, **k: plt.gcf().savefig(OUT, dpi=110)
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "params_only_run.py"
        f.write_text(params_only_source(), encoding="utf-8")
        ns = runpy.run_path(str(f))
    np = ns["np"]
    res = {}
    for key, name in (("С1", "res1"), ("С2", "res2"), ("С3", "res3")):
        t_full, y_full, t_test, winner, preds = ns[name]
        y_test = y_full[len(t_full) - len(t_test):]
        res[key] = {"train_periods": len(t_full) - len(t_test), "test_periods": len(t_test), "winner": winner,
                    "rmse": {n: round(float(np.sqrt(np.mean((y_test - p) ** 2))), 3)
                             for n, p in zip(("Goel-Okumoto", "Yamada S-Shaped", "SGR-Delayed (Тед-Сгрм)"), preds)}}
    (HERE / "results" / "params_only.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Кадр збережено:", OUT)
