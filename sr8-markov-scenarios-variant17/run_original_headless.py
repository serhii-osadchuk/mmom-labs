# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""КРОК 1 порівняння: запуск прототипу викладача (самостійна робота 8) БЕЗ змін.

Навіщо: перевірити, що прототип працює і друкує ті самі таблиці, що в PDF.
Що робить: виконує original/markov_original.py без вікна в тимчасовій папці (прототип сам зберігає три графіки
  markov_dynamics_<сценарій>.png) і копіює їх у results/ під латинськими назвами.
Результат: results/original_<pessimistic|base|optimistic>.png, таблиці в консолі
Запуск: python run_original_headless.py"""
import os
import runpy
import shutil
import tempfile
os.environ["MPLBACKEND"] = "Agg"
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
NAMES = {"песимістичний": "pessimistic", "базовий": "base", "оптимістичний": "optimistic"}

if __name__ == "__main__":
    os.makedirs(RES, exist_ok=True)
    plt.show = lambda *a, **k: None
    cwd = os.getcwd()
    with tempfile.TemporaryDirectory() as tmp:
        os.chdir(tmp)
        try:
            runpy.run_path(os.path.join(HERE, "original", "markov_original.py"), run_name="__main__")
        finally:
            os.chdir(cwd)
        for ua, en in NAMES.items():
            shutil.copy(os.path.join(tmp, f"markov_dynamics_{ua}.png"), os.path.join(RES, f"original_{en}.png"))
    plt.close("all")
    print("Графіки збережено в", RES)
