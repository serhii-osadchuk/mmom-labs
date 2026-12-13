# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""КРОК 1 порівняння: запуск прототипу викладача (самостійна робота 7) БЕЗ змін.

Навіщо: перевірити, що прототип працює і дає результат, наведений у PDF (x = [0, 1, 0], виграш 5,0, реакція 2).
Що робить: виконує original/stackelberg_original.py як головну програму без вікна (plt.show() зберігає графік у файл).
Результат: results/original_final_frame.png
Запуск: python run_original_headless.py"""
import os
import runpy
os.environ["MPLBACKEND"] = "Agg"
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results", "original_final_frame.png")

if __name__ == "__main__":
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    plt.show = lambda *a, **k: plt.gcf().savefig(OUT, dpi=130, bbox_inches="tight")
    runpy.run_path(os.path.join(HERE, "original", "stackelberg_original.py"), run_name="__main__")
    print("Кадр збережено:", OUT)
