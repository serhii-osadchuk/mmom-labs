# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""КРОК 2 порівняння: прототип викладача на тестовій сесії варіанта 17 БЕЗ інших змін («лише підстановка»).

Навіщо: показати, що дає незмінний прототип (його навчальний профіль - лише сесії розробника, поріг переходу 0,01,
  критерій predict()) на даних варіанта, і чим це відрізняється від таблиці варіанта.
Що робить: у тексті оригіналу в пам'яті замінює тестовий вектор і послідовність «зловмисника» на X_test і Seq_test
  варіанта 17 і виконує як головну програму.
Результат: підсумки в консолі
Запуск: python run_params_only.py"""
import os
import re
import runpy
import tempfile

import ueba_variant17 as v

HERE = os.path.dirname(os.path.abspath(__file__))


def params_only_source():
    src = open(os.path.join(HERE, "original", "ueba_original.py"), encoding="utf-8").read()
    src, n1 = re.subn(r"test_attacker_vector = \[.*?\]", lambda m: f"test_attacker_vector = {v.X_TEST}", src, count=1)
    src, n2 = re.subn(r"test_attacker_cmds = \[.*?\]", lambda m: f"test_attacker_cmds = {v.SEQ_TEST}", src, count=1)
    assert n1 == n2 == 1
    return src


def run():
    with tempfile.TemporaryDirectory() as tmp:
        f = os.path.join(tmp, "params_only_run.py")
        with open(f, "w", encoding="utf-8") as fh:
            fh.write(params_only_source())
        return runpy.run_path(f, run_name="__main__")


if __name__ == "__main__":
    ns = run()
    print(f"\nДля порівняння: таблиця варіанта вказує атиповими лише {v.TABLE_SUSPICIOUS}")
