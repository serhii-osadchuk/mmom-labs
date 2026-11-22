# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""КРОК 3 (остаточний): запуск адаптованого коду drones_yield_variant17.py для варіанта 17.

Навіщо: отримати кінцевий результат для звіту.
Що робить: run_simulation() з drones_yield_variant17.py, потім малює траєкторії (суцільна лінія - реальний
  шлях, кружок - старт, X - ціль, червоний круг - перешкода, пунктирне коло - межа r_safety, жовті квадрати -
  тимчасові зупинки). Без вікна: малюнок зберігається у файл.
Результат: results/variant17_final.png і results/metrics.json (час прибуття, відстані, щілина до перешкод).
Запуск: python run_variant17.py"""
import json
import os
os.environ.setdefault("MPLBACKEND", "Agg")
from pathlib import Path

import drones_yield_variant17 as v
from metrics import compute_metrics

OUT = Path(__file__).parent / "results"


def main():
    OUT.mkdir(exist_ok=True)
    sim = v.run_simulation()
    m = compute_metrics(sim, v.R_SAFETY)
    m.update({"variant": 17, "params": {"d_obs": v.D_OBS, "k_rep_obs": v.K_REP_OBS, "k_right_obs": v.K_RIGHT_OBS,
                                       "dt": v.DT, "max_steps": v.MAX_STEPS}})
    sim.visualize(path=OUT / "variant17_final.png")
    (OUT / "metrics.json").write_text(json.dumps(m, indent=2, ensure_ascii=False), encoding="utf-8")
    print("Дрон | прибув | час, с | залишок, м | довжина шляху, м")
    for d, ok, t, r, L in zip(sim.drones, m["reached"], m["t_arrive_s"], m["residual_m"], m["path_len_m"]):
        print(f"  {d.id}  | {'так' if ok else 'НІ'} | {t} | {r} | {L}")
    print(f"Загальний час: {m['makespan_s']} с")
    print(f"Мін. відстань між дронами: {m['min_pair_m']} м")
    print(f"Мін. щілина до перешкоди (від поверхні дрона): {m['min_gap_surface_m']} м (вимога r_safety = {v.R_SAFETY} м); "
          f"від центру дрона: {m['min_gap_center_m']} м")
    print(f"Кроків очікування (зупинок за пріоритетом): {m['wait_steps']}")
    print(f"Успіх (усі прибули, щілина >= r_safety): {m['success']}")
    print("Кадр збережено:", OUT / "variant17_final.png")


if __name__ == "__main__":
    main()
