"""КРОК 1 порівняння: запуск прототипу викладача (практичне 2) БЕЗ змін.

Навіщо: перевірити, що прототип працює, і зафіксувати його поведінку на ВЛАСНИХ даних (з PDF).
Що робить: виконує original/drones_yield_original.py «безголово» (headless = без вікна на екрані):
  замість plt.show() малюнок зберігається у файл. Сам оригінал не змінюється.
Що виводить: для кожного дрона - чи досяг цілі і скільки лишилось, мінімальну відстань між дронами,
  мінімальний просвіт до перешкод, кількість кроків очікування.
Результат: results/original_final_frame.png
Запуск: python run_original_headless.py"""
import os
import runpy
os.environ["MPLBACKEND"] = "Agg"
import numpy as np
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results", "original_final_frame.png")
os.makedirs(os.path.dirname(OUT), exist_ok=True)
plt.show = lambda *a, **k: plt.gcf().savefig(OUT, dpi=150)

ns = runpy.run_path(os.path.join(HERE, "original", "drones_yield_original.py"))
sim = ns["sim"]
H = [np.array(d.trajectory) for d in sim.drones]
n = min(len(h) for h in H)
pair = min(float(np.linalg.norm(H[i][:n] - H[j][:n], axis=1).min())
           for i in range(len(H)) for j in range(i + 1, len(H)))
clear_center = min(float(np.linalg.norm(h - op, axis=1).min() - r) for h in H for op, r in sim.obstacles)
clear_surface = min(float(np.linalg.norm(h - op, axis=1).min() - r - sim.drones[0].radius)
                    for h in H for op, r in sim.obstacles)
print("Дрон | досяг цілі | кінцева відстань до цілі | кроків руху")
for d, h in zip(sim.drones, H):
    dist = float(np.linalg.norm(d.pos - d.goal))
    print(f"  {d.id}  | {'так' if d.reached_goal else 'НІ'} | {dist:5.2f} м | {len(h) - 1}")
print(f"Мінімальна відстань між центрами дронів: {pair:.2f} м")
print(f"Мінімальний просвіт до краю перешкоди (від центру дрона): {clear_center:.2f} м; (від поверхні дрона): {clear_surface:.2f} м")
print(f"Кроків очікування (зупинок): {len(sim.waiting_events)}")
print("Кадр збережено:", OUT)
