# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""КРОК 2 порівняння: НЕЗМІННИЙ розв'язувач прототипу на даних варіанта 17.

Навіщо: прототип розв'язує біматричну гру (матриці A, B), а не гру з покриттям і бюджетом. Дані варіанта можна
  передати йому, лише якщо вважати, що Захисник має один повний ресурс (захищає один актив цілком) і бюджет не діє.
Що робить: у тексті оригіналу в пам'яті замінює матриці A, B прикладу (3 x 3) на матриці 2 x 2, побудовані з даних
  варіанта (рядки - «захистити A1 / A2», стовпці - «атакувати A1 / A2»), і запускає без вікна.
Результат: results/params_only.png і числа в консолі
Запуск: python run_params_only.py"""
import os
import re
import runpy
import tempfile
from pathlib import Path
os.environ["MPLBACKEND"] = "Agg"
import matplotlib.pyplot as plt

from stackelberg_variant17 import ssg_to_bimatrix

HERE = Path(__file__).parent
OUT = HERE / "results" / "params_only.png"


def params_only_source():
    A, B = ssg_to_bimatrix()
    src = (HERE / "original" / "stackelberg_original.py").read_text(encoding="utf-8")
    src, n1 = re.subn(r"    A = np\.array\(\[.*?\]\)\n", f"    A = np.array({A.tolist()})\n", src, count=1, flags=re.S)
    src, n2 = re.subn(r"    B = np\.array\(\[.*?\]\)\n", f"    B = np.array({B.tolist()})\n", src, count=1, flags=re.S)
    assert n1 == n2 == 1
    return src


if __name__ == "__main__":
    OUT.parent.mkdir(exist_ok=True)
    plt.show = lambda *a, **k: plt.gcf().savefig(OUT, dpi=130, bbox_inches="tight")
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "params_only_run.py"
        f.write_text(params_only_source(), encoding="utf-8")
        runpy.run_path(str(f), run_name="__main__")
    print("Кадр збережено:", OUT)
