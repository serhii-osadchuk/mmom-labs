# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""КРОК 2 порівняння: у ОРИГІНАЛ підставляються ЛИШЕ дані варіанта 17 (жодних інших правок).

Навіщо: показати, що простої підстановки даних недостатньо (див. CHANGES.md, група B).
Що робить: читає текст оригіналу, у пам'яті замінює старти, цілі, перешкоди (і межі осей малюнка, щоб
  поле 50 x 50 було видно) на дані варіанта 17 і запускає. Файл original/ не змінюється; запуск «безголовий».
Що виводить: показники (досяг цілі, відстані, просвіт до перешкод) і перевірку вимоги r_safety.
Результат: results/params_only.png
Запуск: python run_params_only.py"""
import json
import os
import runpy
import tempfile
from pathlib import Path
os.environ["MPLBACKEND"] = "Agg"
import matplotlib.pyplot as plt

from metrics import compute_metrics

HERE = Path(__file__).parent
OUT = HERE / "results" / "params_only.png"

# Дані варіанта 17 (Prakt_4_2_var21+++.pdf, 17-й рядок таблиці)
STARTS = [[5, 8], [8, 45], [45, 8]]
GOALS = [[45, 42], [42, 5], [8, 45]]
OBSTACLES = [([22, 20], 6), ([27, 30], 5), ([14, 32], 4.5)]
R_SAFETY = 1.1

src = (HERE / "original" / "drones_yield_original.py").read_text(encoding="utf-8")


def sub(text, old, new):
    assert old in text, old
    return text.replace(old, new)


src = sub(src, "sim.add_obstacle([2.0, 2.0], 1.2)   # Перешкода 1\n"
               "sim.add_obstacle([-2.5, 1.5], 1.3)  # Перешкода 2\n"
               "sim.add_obstacle([0.5, -2.5], 1.2)  # Перешкода 3\n",
          "".join(f"sim.add_obstacle({list(p)}, {r})\n" for p, r in OBSTACLES))
src = sub(src, "for i in range(3):\n"
               "    start = [r_circle * np.cos(angles[i]), r_circle * np.sin(angles[i])]\n"
               "    goal = [-r_circle * np.cos(angles[i]), -r_circle * np.sin(angles[i])]\n",
          f"STARTS, GOALS = {STARTS}, {GOALS}\n"
          "for i in range(3):\n"
          "    start, goal = STARTS[i], GOALS[i]\n")
src = sub(src, "ax.set_xlim(-18, 18)", "ax.set_xlim(0, 50)")
src = sub(src, "ax.set_ylim(-18, 18)", "ax.set_ylim(0, 50)")

OUT.parent.mkdir(exist_ok=True)
plt.show = lambda *a, **k: plt.gcf().savefig(OUT, dpi=150)
with tempfile.TemporaryDirectory() as tmp:
    f = Path(tmp) / "params_only_run.py"
    f.write_text(src, encoding="utf-8")
    ns = runpy.run_path(str(f))
sim = ns["sim"]
m = compute_metrics(sim, R_SAFETY)
(HERE / "results" / "params_only.json").write_text(json.dumps(m, indent=2, ensure_ascii=False), encoding="utf-8")
print("Дрон | досяг цілі | залишок до цілі, м")
for d, ok, r in zip(sim.drones, m["reached"], m["residual_m"]):
    print(f"  {d.id}  | {'так' if ok else 'НІ'} | {r}")
print(f"Мін. відстань між дронами: {m['min_pair_m']} м")
print(f"Мін. щілина до перешкоди (від поверхні дрона): {m['min_gap_surface_m']} м (вимога r_safety = {R_SAFETY} м)")
print(f"Вимога виконана: {m['success']}")
print("Кадр збережено:", OUT)
