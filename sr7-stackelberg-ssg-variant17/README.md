# Самостійна робота, індивідуальне завдання 7, варіант 17

**Ігрова адаптивна модель кіберзахисту: гра безпеки Штакельберга (Strong Stackelberg Equilibrium) з бюджетом.**
Дисципліна «Математичне моделювання та обчислювальні методи», ЗУНУ.
**Автор адаптації:** Осадчук Сергій, аспірант 1 року навчання. Прототип — Пасічник Р. М. (`Prakt_9_2General+.pdf`),
постановка й дані варіанта 17 — з `Prakt_9_2_1_Var+.pdf`.

| Параметр | A1 (база даних / сервер) | A2 (АРМ / веб-вузол) |
|---|---|---|
| Збитки Захисника, якщо актив не захищено, U_D^u | −92 | −32 |
| Виграш Нападника, якщо актив не захищено, U_A^u | 72 | 26 |
| Бюджет B | 52 у.о. | |

Припущення (у таблиці варіантів їх немає, див. CHANGES.md): U_D^c = 0, U_A^c = −10, вартість повного захисту активу C = 100.

![Результат](results/variant17_final.png)

Рівновага: p* = [0,52; 0] — увесь бюджет на A1, Нападник атакує A1, V_D = −44,16 (без захисту −92). Поріг бюджету, з якого
атака переходить на дешевший A2, — B* ≈ 56,1. Що змінено у прототипі і чому — у [CHANGES.md](CHANGES.md).

## Як запустити

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python run_original_headless.py   # 1) прототип без змін -> results/original_final_frame.png
python run_params_only.py         # 2) прототип на матрицях 2 x 2 варіанта -> results/params_only.png
python run_variant17.py           # 3) гра безпеки з бюджетом -> results/variant17_final.png, metrics.json
python sensitivity.py             # вплив припущень (U_A^c, C) на рівновагу і поріг B*
python -m unittest -v             # автотести
```

## Структура

| Файл | Призначення |
|---|---|
| `original/stackelberg_original.py` | прототип з PDF (виправлено два розірвані рядки) |
| `stackelberg_variant17.py` | клас прототипу без змін + `SecurityGameSolver` (покриття, бюджет), дані й припущення варіанта |
| `run_original_headless.py`, `run_params_only.py`, `run_variant17.py` | три запуски: оригінал, лише підстановка, остаточний |
| `sensitivity.py`, `test_variant17.py` | розгортка припущень, автотести |
| `CHANGES.md`, `results/changes.diff` | що змінено: артефакти PDF, обмеження прототипу, зміни для варіанта |

## На заліку з іншим варіантом

У `stackelberg_variant17.py` змінюються `UD_U`, `UA_U`, `BUDGET` (і, за потреби, припущення `UD_C`, `UA_C`, `COST`).
