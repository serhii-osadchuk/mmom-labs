# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""КРОК 1 порівняння: запуск обох лістингів прототипу (практичне 5) БЕЗ змін.

Навіщо: перевірити, що прототип працює, і зафіксувати його результати.
Що робить: виконує original/srgm_simple_original.py (лістинг 1) і original/srgm_experiment_original.py (лістинг 2)
  без вікна (headless): замість plt.show() малюнок зберігається у файл. Самі файли не змінюються.
Що виводить: таблицю лістингу 1 (RMSE, MARE) і RMSE трьох моделей у трьох сценаріях лістингу 2 з переможцями.
Результат: results/original_final_frame.png (графіки лістингу 2)
Запуск: python run_original_headless.py"""
import os
import runpy
os.environ["MPLBACKEND"] = "Agg"
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results", "original_final_frame.png")

if __name__ == "__main__":
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    print("===== Лістинг 1 =====")
    runpy.run_path(os.path.join(HERE, "original", "srgm_simple_original.py"))
    print("\n===== Лістинг 2 =====")
    plt.show = lambda *a, **k: plt.gcf().savefig(OUT, dpi=110)
    runpy.run_path(os.path.join(HERE, "original", "srgm_experiment_original.py"))
    print("Кадр збережено:", OUT)
