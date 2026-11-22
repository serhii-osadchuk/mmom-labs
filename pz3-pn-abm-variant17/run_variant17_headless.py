"""КРОК 3 (остаточний): запуск адаптованого коду pn_abm_variant17.py для варіанта 17.

Навіщо: отримати кінцевий результат для звіту.
Що робить: run_production_simulation() без вікна (headless): замість показу малюнка зберігає кадри
  стану системи в різні моменти часу.
Що виводить: журнал переходів мережі Петрі та перевірки властивостей (безпека, завершеність).
Результат: results/snapshot_t*.png
Запуск: python run_variant17_headless.py"""
import os
os.environ["MPLBACKEND"] = "Agg"
import matplotlib.pyplot as plt
import pn_abm_variant17 as v

here = os.path.dirname(os.path.abspath(__file__))
v.SNAPSHOT_PREFIX = os.path.join(here, "results", "snapshot")
plt.show = lambda *a, **k: None
sup, amrs = v.run_production_simulation()

print(f"{'t, с':>6s}  {'перехід':20s}  маркування M")
for t, tid, m in sup.log:
    print(f"{t:6.1f}  {tid:20s}  {m.tolist()}")
ok_cz, max_in_cz, done = v.check_invariants(sup)
print("\nІнваріант 'місць у CZ = K' виконується завжди:", ok_cz)
print("Максимум роботів у CZ одночасно:", max_in_cz, "(K =", v.CZ_CAPACITY, ")")
print("Усі верстати обробили по одній деталі:", done)
print("Час очікування дозволу, с:", {f"AMR{a.id}": round(a.wait_time, 1) for a in amrs})
print("Кінцеві стани:", {f"AMR{a.id}": a.state for a in amrs})

# Показники для звіту -> results/metrics.json
import json
finish = {tid: round(t, 1) for t, tid, _ in sup.log if tid.startswith("t_finish")}
metrics = {
    "variant": 17,
    "params": {"n_amr": v.N_AMR, "n_machines": v.N_MACHINES, "cz_capacity": v.CZ_CAPACITY, "v_max": v.V_MAX,
               "cz_entry_x": v.CZ_ENTRY_X, "cz_exit_x": v.CZ_EXIT_X, "t_proc": v.T_PROC},
    "transitions": [{"t_s": round(t, 1), "transition": tid} for t, tid, _ in sup.log],
    "invariant_cz_ok": bool(ok_cz), "max_in_cz": int(max_in_cz), "all_machines_done": bool(done),
    "wait_time_s": {f"AMR{a.id}": round(a.wait_time, 1) for a in amrs},
    "final_states": {f"AMR{a.id}": a.state for a in amrs},
    "finish_times_s": finish, "makespan_s": max(finish.values()),
}
with open(os.path.join(here, "results", "metrics.json"), "w", encoding="utf-8") as f:
    json.dump(metrics, f, indent=2, ensure_ascii=False)
