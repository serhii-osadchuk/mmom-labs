# Самостійна робота, індивідуальне завдання 6, варіант 17

**Кількісне оцінювання кіберзагрози: двофакторна модель кіберризику з дивергенцією Кульбака-Лейблера (D_KL) і CVSS.**
Дисципліна «Математичне моделювання та обчислювальні методи», ЗУНУ.
**Автор адаптації:** Осадчук Сергій, аспірант 1 року навчання. Прототип — Пасічник Р. М. (`Prakt_9_1General+.pdf`),
дані варіанта 17 — з `Prakt_9_1_1_Var+.pdf`.

| Загроза | p_base | Збиток | CVSS | Еталон Q | Поточний P |
|---|---|---|---|---|---|
| T1: API Gateway | 0,230 | 1300 | 8,2 | [0,80; 0,15; 0,05] | [0,54; 0,28; 0,18] |
| T2: DB Exfiltration | 0,378 | 680 | 9,3 | [0,85; 0,12; 0,03] | [0,64; 0,23; 0,13] |

![Результат](results/variant17_final.png)

Частковий ризик T1 — 279,33, T2 — 266,40, сукупний — **545,73** (без телеметричного фактора — 484,23).
Що змінено у прототипі і чому — у [CHANGES.md](CHANGES.md).

## Як запустити

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python run_original_headless.py   # 1) прототип без змін -> results/original_final_frame.png
python run_params_only.py         # 2) прототип + лише дані варіанта -> results/params_only.png
python run_variant17.py           # 3) код варіанта -> results/variant17_final.png, metrics.json
python sensitivity.py             # чутливість до C_scale, асиметрія D_KL
python -m unittest -v             # автотести
```

## Структура

| Файл | Призначення |
|---|---|
| `original/cyber_risk_original.py` | прототип з PDF (компілюється без виправлень) |
| `cyber_risk_variant17.py` | код варіанта: дані варіанта 17, повернення результатів (зміни C1–C3) |
| `run_original_headless.py`, `run_params_only.py`, `run_variant17.py` | три запуски: оригінал, лише підстановка, остаточний |
| `sensitivity.py`, `test_variant17.py` | розгортка, автотести |
| `CHANGES.md`, `results/changes.diff` | що змінено: артефакти PDF, обмеження прототипу, зміни для варіанта |

## На заліку з іншим варіантом

У `cyber_risk_variant17.py` змінюється лише список `THREATS_17` (p_base, збиток, CVSS, розподіли Q і P для кожної загрози).
