# Практичне заняття 5 (індивідуальне завдання №5), варіант 17

**Оцінювання ступеня росту надійності програмного забезпечення (моделі NHPP: Goel-Okumoto, Yamada S-Shaped, SGR-Delayed).**
Дисципліна «Математичне моделювання та обчислювальні методи», ЗУНУ.
**Автор адаптації:** Осадчук Сергій, аспірант 1 року навчання. Прототип — Пасічник Р. М. (`Prakt_8_1General+.pdf`),
дані варіанта 17 — з `Prakt_8_2_variants+2.pdf`.

Варіант 17 — три ряди кумулятивної кількості відмов (N = 35): **С1** (Goel-подібний), **С2** (Yamada-подібний),
**С3** (Inflection / SGR-Delayed). Навчальна вибірка t = 1…26, контрольна t = 27…35 (розбиття прототипу 75 / 25).

![Результат](results/variant17_final.png)

На всіх трьох рядах переможець за RMSE, MARE і AIC — **SGR-Delayed** (RMSE 0,26 / 2,29 / 1,26). На С1 вона практично
збігається з Goel-Okumoto (r = 0,18, RMSE Goel 0,70). Що змінено у прототипі і чому — у [CHANGES.md](CHANGES.md).

## Як запустити

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python run_original_headless.py   # 1) обидва лістинги прототипу без змін -> results/original_final_frame.png
python run_params_only.py         # 2) лістинг 2 + лише ряди варіанта -> results/params_only.png
python run_variant17.py           # 3) адаптований код -> results/variant17_final.png, metrics.json
python sensitivity.py             # стійкість переможця до розбиття, межі r і способу підбору
python -m unittest -v             # автотести
```

## Структура

| Файл | Призначення |
|---|---|
| `original/srgm_simple_original.py` | лістинг 1 з PDF (виправлено розірвані f-рядки) |
| `original/srgm_experiment_original.py` | лістинг 2 з PDF («комплексний експеримент», без змін) |
| `srgm_variant17.py` | адаптований код: ряди варіанта 17, підбір із кількох стартів, RMSE / MARE / AIC, зміни C1–C5 |
| `run_original_headless.py`, `run_params_only.py`, `run_variant17.py` | три запуски: оригінал, лише підстановка, остаточний |
| `sensitivity.py`, `test_variant17.py` | розгортка, автотести |
| `CHANGES.md`, `results/changes.diff` | що змінено: артефакти PDF, обмеження прототипу, зміни для варіанта |

## На заліку з іншим варіантом

У `srgm_variant17.py` змінюється лише словник `SERIES_17` (три ряди варіанта з таблиці).
