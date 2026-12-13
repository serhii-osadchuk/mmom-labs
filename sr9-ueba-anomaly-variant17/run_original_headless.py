# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""КРОК 1 порівняння: запуск прототипу викладача (самостійна робота 9) БЕЗ змін.

Навіщо: перевірити, що прототип працює і дає результат, наведений у PDF (тест 1: ризик 25, не аномалія; тест 2:
  ризик 100, аномалія, 4 підозрілі переходи).
Що робить: виконує original/ueba_original.py як головну програму N разів (за замовчуванням 20). Прототип генерує
  навчальні метрики через np.random.normal БЕЗ фіксованого зерна, тому результат числової частини може змінюватися
  від запуску до запуску - скрипт показує, чи стабільні підсумки.
Результат: підсумки в консолі (графіків прототип не будує)
Запуск: python run_original_headless.py [N]"""
import contextlib
import io
import os
import runpy
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = os.path.join(HERE, "original", "ueba_original.py")

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    ns = runpy.run_path(ORIG, run_name="__main__")          # перший запуск - з повним виводом прототипу
    outcomes = Counter()
    for _ in range(n - 1):
        with contextlib.redirect_stdout(io.StringIO()):
            ns = runpy.run_path(ORIG, run_name="__main__")
        outcomes[(ns["res_legit"]["risk_score"], ns["res_legit"]["is_anomaly"],
                  ns["res_attacker"]["risk_score"], ns["res_attacker"]["is_anomaly"])] += 1
    print(f"\nЩе {n - 1} запусків (ризик тест 1, аномалія 1, ризик тест 2, аномалія 2): {dict(outcomes)}")
