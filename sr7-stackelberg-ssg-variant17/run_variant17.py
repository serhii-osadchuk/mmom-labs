# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""КРОК 3 (остаточний): гра безпеки Штакельберга для варіанта 17 (покриття активів, бюджет B = 52).

Навіщо: отримати кінцевий результат для звіту.
Що робить: розв'язує SSE (одна ЗЛП на кожну можливу ціль Нападника), будує графік виграшу Захисника для кожної реакції
  Нападника і залежність оптимального виграшу від бюджету; знаходить поріг бюджету, з якого Нападник переходить на
  дешевший актив A2; порівнює з розв'язком прототипу (один повний ресурс, B = C).
Результат: results/variant17_final.png, results/metrics.json
Запуск: python run_variant17.py"""
import json
import os
os.environ["MPLBACKEND"] = "Agg"
from pathlib import Path

import numpy as np

import stackelberg_variant17 as v

OUT = Path(__file__).parent / "results"


def main():
    OUT.mkdir(exist_ok=True)
    solver, res = v.solve_variant()
    budgets = np.linspace(0, 200, 401)
    values = [v.solve_variant(b)[1]['defender_utility'] for b in budgets]
    b_star = v.switch_budget()
    v.plot_results(solver, res, budgets, values, OUT / "variant17_final.png", b_star=b_star)
    A, B = v.ssg_to_bimatrix()
    proto = v.StackelbergMixedVisualizerSolver(A, B).solve_and_collect()
    one_resource = v.solve_variant(float(v.COST[0]))[1]
    metrics = {
        "variant": 17, "assets": v.ASSETS, "UD_u": v.UD_U.tolist(), "UA_u": v.UA_U.tolist(), "budget": v.BUDGET,
        "assumptions": {"UD_c": v.UD_C.tolist(), "UA_c": v.UA_C.tolist(), "cost": v.COST.tolist()},
        "result": res,
        "per_target": [{"target": r['target'], "v_d": None if np.isnan(r['v_d']) else round(r['v_d'], 4),
                        "coverage": None if r['coverage'] is None else np.round(r['coverage'], 4).tolist()}
                       for r in solver.results_cache],
        "unprotected_v_d": float(v.UD_U[0]),                       # без захисту Нападник б'є по A1
        "prototype_one_resource": proto, "ssg_with_budget_equal_cost": one_resource,
        "switch_budget": None if b_star is None else round(b_star, 3),
        "v_d_just_above_switch": None if b_star is None else round(v.solve_variant(b_star + 1e-3)[1]['defender_utility'], 3),
    }
    (OUT / "metrics.json").write_text(json.dumps(metrics, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Варіант 17 (B = {v.BUDGET:g}): p* = {res['coverage']}, атакується {v.ASSETS[res['attacked_asset']]}, "
          f"V_D = {res['defender_utility']}, V_A = {res['attacker_utility']}")
    print(f"Прототип (один повний ресурс): x = {proto['optimal_mixed_strategy_leader']}, V = {proto['optimal_utility_leader']}; "
          f"SSG при B = C: p = {one_resource['coverage']}, V_D = {one_resource['defender_utility']}")
    print(f"Поріг бюджету для переведення атаки на A2: B* = {metrics['switch_budget']} (V_D стає {metrics['v_d_just_above_switch']})")
    print("Кадр збережено:", OUT / "variant17_final.png")


if __name__ == "__main__":
    main()
