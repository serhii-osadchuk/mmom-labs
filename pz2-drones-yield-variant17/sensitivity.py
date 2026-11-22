# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""РОЗГОРТКА ПАРАМЕТРІВ: обґрунтування вибору значень (у CHANGES.md посилання на цей файл).

Навіщо: показати, що параметри відштовхування від перешкод обрано не навмання і що правило правої руки для
  перешкод (зміна C2) потрібне.
Що робить: серію запусків із різними значеннями:
  (1) сітка d_obs x k_rep_obs x k_right_obs (зона, вага відштовхування, правило правої руки для перешкод);
  (2) крок за часом dt = 0.05 / 0.1 / 0.2 для обраного набору (стійкість результату).
Результат: results/sensitivity.json (для кожного запуску: усі прибули, час, відстані, success).
Також корисно на заліку з іншим варіантом: швидко побачити, чи виконується r_safety при нових даних.
Запуск: python sensitivity.py"""
import itertools
import json
import os
os.environ.setdefault("MPLBACKEND", "Agg")
from pathlib import Path

import drones_yield_variant17 as v
from metrics import compute_metrics

OUT = Path(__file__).parent / "results"


def row(dt=v.DT, **params):
    sim = v.build_simulation(dt=dt)
    sim.run(max_steps=int(150 / dt), **params)
    m = compute_metrics(sim, v.R_SAFETY, dt=dt)
    return {"all_reached": all(m["reached"]), "makespan_s": m["makespan_s"], "min_pair_m": m["min_pair_m"],
            "min_gap_surface_m": m["min_gap_surface_m"], "success": m["success"]}


def main():
    OUT.mkdir(exist_ok=True)
    grid = []
    for d_obs, k_rep, k_right in itertools.product((3.0, 4.0, 6.0, 8.0), (2.5, 5.0, 6.0, 8.0), (0.0, 1.5, 3.0, 6.0)):
        r = row(d_obs=d_obs, k_rep_obs=k_rep, k_right_obs=k_right)
        grid.append({"d_obs": d_obs, "k_rep_obs": k_rep, "k_right_obs": k_right, **r})
    chosen = {"d_obs": v.D_OBS, "k_rep_obs": v.K_REP_OBS, "k_right_obs": v.K_RIGHT_OBS}
    dts = [{"dt": dt, **chosen, **row(dt=dt, **chosen)} for dt in (0.05, 0.1, 0.2)]
    res = {"r_safety_m": v.R_SAFETY, "grid": grid, "dt_check": dts}
    (OUT / "sensitivity.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")

    ok = [g for g in grid if g["success"]]
    no_right = [g for g in grid if g["k_right_obs"] == 0.0]
    print(f"Усього запусків: {len(grid)}; успішних (усі прибули, щілина >= {v.R_SAFETY} м): {len(ok)}")
    print(f"Без правої руки для перешкод (k_right_obs = 0): успішних {sum(g['success'] for g in no_right)} з {len(no_right)}, "
          f"усі прибули в {sum(g['all_reached'] for g in no_right)}")
    print(f"Обраний набір {chosen}: ", [(d['dt'], d['makespan_s'], d['min_gap_surface_m'], d['success']) for d in dts])


if __name__ == "__main__":
    main()
