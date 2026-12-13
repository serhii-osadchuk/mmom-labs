# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""КРОК 1 порівняння: запуск прототипу викладача (самостійна робота 6) БЕЗ змін.

Навіщо: перевірити, що прототип працює і дає ті самі числа, що наведено в PDF («результат тестового запуску»).
Що робить: виконує original/cyber_risk_original.py як головну програму без вікна (plt.show() вимкнено); прототип сам
  зберігає графік two_factor_risk_report.png - запуск іде в папці results/, а файл перейменовується.
Що виводить: консольний звіт прототипу (D_KL, D_factor, p_dynamic, частковий і сукупний ризик).
Результат: results/original_final_frame.png
Запуск: python run_original_headless.py"""
import os
import runpy
os.environ["MPLBACKEND"] = "Agg"
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results")

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    plt.show = lambda *a, **k: None
    cwd = os.getcwd()
    os.chdir(OUT)
    try:
        runpy.run_path(os.path.join(HERE, "original", "cyber_risk_original.py"), run_name="__main__")
    finally:
        os.chdir(cwd)
    os.replace(os.path.join(OUT, "two_factor_risk_report.png"), os.path.join(OUT, "original_final_frame.png"))
    print("Кадр збережено:", os.path.join(OUT, "original_final_frame.png"))
