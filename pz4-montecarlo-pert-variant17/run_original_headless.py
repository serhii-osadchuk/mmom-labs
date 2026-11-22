# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""КРОК 1 порівняння: запуск прототипу викладача (практичне 4) БЕЗ змін.

Навіщо: перевірити, що прототип працює і відтворює таблицю та графіки з PDF.
Що робить: виконує original/montecarlo_original.py без вікна (див. headless.py): методи run_monte_carlo() і
  _render() прототипу не змінюються, лише вікно Tkinter замінено заглушками.
Що виводить: таблицю прототипу (похибка P99, 2σ, 3σ, P(T≤140)) для COCOMO_1..3 і PERT_1..3.
Результат: results/original_final_frame.png
Запуск: python run_original_headless.py"""
from pathlib import Path

from headless import run_app

HERE = Path(__file__).parent
OUT = HERE / "results" / "original_final_frame.png"

if __name__ == "__main__":
    OUT.parent.mkdir(exist_ok=True)
    app, _ = run_app(str(HERE / "original" / "montecarlo_original.py"), str(OUT))
    print(f"{'Методика':10s} | {'Похибка P99':>11s} | {'2σ':>7s} | {'3σ':>7s} | P(T≤140)")
    for r in app.tree.rows:
        print(f"{r[0]:10s} | {r[1]:>11s} | {r[2]:>7s} | {r[3]:>7s} | {r[4]}")
    print("Кадр збережено:", OUT)
