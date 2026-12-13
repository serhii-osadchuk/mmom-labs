# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""КРОК 2 порівняння: в ОРИГІНАЛ підставляються ЛИШЕ дані варіанта 17 (жодних інших правок).

Навіщо: показати, що логіка прототипу для варіанта не змінюється: остаточний код дає ті самі числа.
Що робить: читає текст оригіналу, у пам'яті замінює список system_threats на дані варіанта 17 і запускає без вікна.
Результат: results/params_only.png і числа в консолі
Запуск: python run_params_only.py"""
import os
import re
import runpy
import tempfile
from pathlib import Path
os.environ["MPLBACKEND"] = "Agg"
import matplotlib.pyplot as plt

from cyber_risk_variant17 import THREATS_17

HERE = Path(__file__).parent


def params_only_source():
    src = (HERE / "original" / "cyber_risk_original.py").read_text(encoding="utf-8")
    src, n = re.subn(r"system_threats = \[.*?\n    \]", "system_threats = " + repr(THREATS_17), src, flags=re.S)
    assert n == 1
    return src.replace('filename="two_factor_risk_report.png"', f'filename="{HERE / "results" / "params_only.png"}"')


if __name__ == "__main__":
    (HERE / "results").mkdir(exist_ok=True)
    plt.show = lambda *a, **k: None
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "params_only_run.py"
        f.write_text(params_only_source(), encoding="utf-8")
        runpy.run_path(str(f), run_name="__main__")
