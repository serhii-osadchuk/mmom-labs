# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""КРОК 2 порівняння: прототип викладача на даних варіанта 17 БЕЗ інших змін («лише підстановка параметрів»).

Навіщо: показати, що для цієї задачі для отримання результату варіанта достатньо замінити дані, а всі інші зміни
  (функції, перевірка, стаціонарний розподіл, зведений графік) - лише доповнення.
Що робить: у тексті оригіналу в пам'яті замінює словники P_initial і transition_matrices на дані варіанта 17 (взяті
  з markov_variant17.py) і виконує без вікна в тимчасовій папці.
Результат: таблиці в консолі; results/params_only_<сценарій>.png
Запуск: python run_params_only.py"""
import os
import re
import runpy
import shutil
import tempfile
os.environ["MPLBACKEND"] = "Agg"
import matplotlib.pyplot as plt

import markov_variant17 as v

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
NAMES = {"песимістичний": "pessimistic", "базовий": "base", "оптимістичний": "optimistic"}


def params_only_source():
    src = open(os.path.join(HERE, "original", "markov_original.py"), encoding="utf-8").read()
    p0 = "P_initial = {\n" + ",\n".join(f"    '{s}': np.array({v.P_initial[s].tolist()})" for s in v.P_initial) + "\n}\n"
    tm = "transition_matrices = {\n" + ",\n".join(
        f"    '{s}': np.array({v.transition_matrices[s].tolist()})" for s in v.transition_matrices) + "\n}\n"
    src, n1 = re.subn(r"P_initial = \{.*?\n\}\n", lambda m: p0, src, count=1, flags=re.S)
    src, n2 = re.subn(r"transition_matrices = \{.*?\n\}\n", lambda m: tm, src, count=1, flags=re.S)
    assert n1 == n2 == 1
    return src


if __name__ == "__main__":
    os.makedirs(RES, exist_ok=True)
    plt.show = lambda *a, **k: None
    cwd = os.getcwd()
    with tempfile.TemporaryDirectory() as tmp:
        f = os.path.join(tmp, "params_only_run.py")
        open(f, "w", encoding="utf-8").write(params_only_source())
        os.chdir(tmp)
        try:
            runpy.run_path(f, run_name="__main__")
        finally:
            os.chdir(cwd)
        for ua, en in NAMES.items():
            shutil.copy(os.path.join(tmp, f"markov_dynamics_{ua}.png"), os.path.join(RES, f"params_only_{en}.png"))
    plt.close("all")
    print("Графіки збережено в", RES)
