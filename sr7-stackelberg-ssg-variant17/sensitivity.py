# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""РОЗГОРТКА ПРИПУЩЕНЬ: як параметри, яких немає в таблиці варіантів, впливають на рівновагу.

Навіщо: таблиця варіантів задає лише U_D^u, U_A^u і бюджет B; виграші при захищеному активі (U_D^c, U_A^c) і вартості
  захисту C_j прийнято за припущенням (U_D^c = 0, U_A^c = -10, C = 100). Перевіряємо, які висновки від них залежать.
Що робить: U_A^c = 0 / -10 / -30 і вартості C = (80, 80), (100, 100), (120, 120), (92, 32) («пропорційно цінності
  активу»): для кожної комбінації - покриття p*, атакований актив, V_D і поріг бюджету B*, з якого атака переходить на A2.
Результат: results/sensitivity.json
Запуск: python sensitivity.py"""
import json
from pathlib import Path

import numpy as np

import stackelberg_variant17 as v

OUT = Path(__file__).parent / "results"


def main():
    OUT.mkdir(exist_ok=True)
    rows = []
    for ua in (0.0, -10.0, -30.0):
        for cost in ((80.0, 80.0), (100.0, 100.0), (120.0, 120.0), (92.0, 32.0)):
            r = v.solve_variant(ua_c=np.array([ua, ua]), cost=np.array(cost))[1]
            rows.append({"UA_c": ua, "cost": list(cost), **r,
                         "switch_budget": (lambda x: None if x is None else round(x, 2))(v.switch_budget(np.array([ua, ua]), np.array(cost)))})
    (OUT / "sensitivity.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    print(" U_A^c | C1, C2     | p*               | атака | V_D     | поріг B*")
    for r in rows:
        print(f" {r['UA_c']:5.0f} | {r['cost'][0]:4.0f}, {r['cost'][1]:4.0f} | {str(r['coverage']):16s} | "
              f"A{r['attacked_asset'] + 1}    | {r['defender_utility']:7.2f} | {r['switch_budget']}")


if __name__ == "__main__":
    main()
