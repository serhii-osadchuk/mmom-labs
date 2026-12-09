# Практичне заняття 4 (індивідуальне завдання №4), варіант 17

**Оцінювання затратності ІТ-проєкту методом Монте-Карло (3 моделі COCOMO і 3 набори PERT).**
Дисципліна «Математичне моделювання та обчислювальні методи», ЗУНУ.
**Автор адаптації:** Осадчук Сергій, аспірант 1 року навчання. Прототип — Пасічник Р. М. (`Prakt_7_1General++.pdf`),
дані варіанта 17 — з `Prakt_7_4Variants+.pdf`.

| Методика | Параметри варіанта 17 |
|---|---|
| COCOMO_1 | a = 2,34; b = 1,06; KLOC = [6, 12, 8, 15, 6]; σ = 11% |
| COCOMO_2 | a = 2,33; b = 1,05; KLOC = [6, 13, 8, 15, 5]; σ = 12% |
| COCOMO_3 | a = 2,45; b = 1,02; KLOC = [5, 13, 9, 14, 6]; σ = 12% |
| PERT_1 | (7, 11, 19), (21, 32, 46), (13, 20, 30), (25, 39, 55), (8, 13, 22) |
| PERT_2 | (6, 13, 20), (22, 36, 45), (13, 23, 32), (22, 40, 53), (7, 15, 25) |
| PERT_3 | (7, 15, 21), (22, 33, 47), (16, 23, 31), (23, 34, 53), (7, 14, 23) |

![Результат](results/variant17_final.png)

N = 10 000, T_real = 140. Найвища ймовірність вкластися в термін — PERT_1 (99,5%), найнижча — COCOMO_1 (53,7%, похибка P99
+26,0%). Що змінено у прототипі і чому — у [CHANGES.md](CHANGES.md).

## Як запустити

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python run_original_headless.py   # 1) оригінал прототипу без змін -> results/original_final_frame.png
python run_params_only.py         # 2) оригінал + лише дані варіанта -> results/params_only.png
python run_variant17.py           # 3) код варіанта -> results/variant17_final.png, metrics.json
python sensitivity.py             # стійкість до N і зерна генератора
python -m unittest -v             # автотести

python cost_estimation_variant17.py   # віконний застосунок (потрібен Tk; для Homebrew Python: brew install python-tk@3.12)
```

## Структура

| Файл | Призначення |
|---|---|
| `original/montecarlo_original.py` | прототип з PDF (виправлено лише артефакти копіювання) |
| `cost_estimation_variant17.py` | код варіанта: дані варіанта 17, підписи графіків (зміни C1–C2) |
| `headless.py` | запуск Tkinter-застосунку без вікна (методи прототипу не змінюються) |
| `run_original_headless.py`, `run_params_only.py`, `run_variant17.py` | три запуски: оригінал, лише підстановка, остаточний |
| `sensitivity.py`, `test_variant17.py` | розгортка, автотести |
| `CHANGES.md`, `results/changes.diff` | що змінено: артефакти PDF, обмеження прототипу, зміни для варіанта |

## На заліку з іншим варіантом

У `cost_estimation_variant17.py` змінюються лише словники `COCOMO_DATA` і `PERT_DATA` (T_REAL = 140 спільний).
