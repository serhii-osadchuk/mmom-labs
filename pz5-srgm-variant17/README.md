# Практичне заняття 5 (індивідуальне завдання №5), варіант 17

**Оцінювання ступеня росту надійності програмного забезпечення (моделі NHPP: Goel-Okumoto, Yamada S-Shaped, SGR-Delayed).**
Дисципліна «Математичне моделювання та обчислювальні методи», ЗУНУ.
**Автор адаптації:** Осадчук Сергій, аспірант 1 року навчання. Прототип — Пасічник Р. М. (`Prakt_8_1General+.pdf`),
дані варіанта 17 — з `Prakt_8_2_variants+.pdf`.

Варіант 17 — **«Розгін тестування нових модулів»**: генеруючий процес Yamada, a = 225, b = 0,16; T = 30 періодів;
навчальна вибірка t = 1…24, контрольна t = 25…30; очікуваний переможець — Yamada S-Shaped.

![Результат](results/variant17_final.png)

Переможець — **Yamada S-Shaped**: RMSE 1,45, MARE 0,62% на контрольних періодах (Goel-Okumoto 23,72 / 10,85%,
SGR-Delayed 5,55 / 2,52%); оцінки a = 222,9, b = 0,161. Що змінено у прототипі і чому — у [CHANGES.md](CHANGES.md).

## Як запустити

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python run_original_headless.py   # 1) обидва лістинги прототипу без змін -> results/original_final_frame.png
python run_params_only.py         # 2) лістинг 2 + лише дані варіанта -> results/params_only.png
python run_variant17.py           # 3) адаптований код -> results/variant17_final.png, metrics.json
python sensitivity.py             # стійкість переможця до шуму
python -m unittest -v             # автотести
```

## Структура

| Файл | Призначення |
|---|---|
| `original/srgm_simple_original.py` | лістинг 1 з PDF (виправлено розірвані f-рядки) |
| `original/srgm_experiment_original.py` | лістинг 2 з PDF («комплексний експеримент», без змін) |
| `srgm_variant17.py` | адаптований код: дані варіанта 17, розбиття 80/20, RMSE і MARE, зміни C1–C5 |
| `run_original_headless.py`, `run_params_only.py`, `run_variant17.py` | три запуски: оригінал, лише підстановка, остаточний |
| `sensitivity.py`, `test_variant17.py` | розгортка (зерна й рівень шуму), автотести |
| `CHANGES.md`, `results/changes.diff` | що змінено: артефакти PDF, обмеження прототипу, зміни для варіанта |

## На заліку з іншим варіантом

У `srgm_variant17.py` змінюється лише секція «0. ДАНІ ВАРІАНТА»: `SCENARIO_17`, `PROCESS_17` (`"goel"`, `"yamada"`
або `"delayed"`), `A_17`, `B_17`, `R_17` (для Delayed), `EXPECTED_WINNER`.
