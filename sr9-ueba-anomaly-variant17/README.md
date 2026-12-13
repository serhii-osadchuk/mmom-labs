# Самостійна робота, індивідуальне завдання 9, варіант 17

**Кібернетична модель виявлення атипової поведінки зловмисника після проникнення (UEBA: Isolation Forest +
марковські переходи між командами).**
Дисципліна «Математичне моделювання та обчислювальні методи», ЗУНУ.
**Автор адаптації:** Осадчук Сергій, аспірант 1 року навчання. Прототип — Пасічник Р. М. (`Prakt_10_General+.pdf`),
формалізація й дані варіанта 17 — з `Prakt_10_1_Var+.pdf`.

Варіант 17: X_test = [770000; 36; 1400], Seq_test = [login, qwinsta, psexec, mimikatz, exfil].

![Результат](results/variant17_final.png)

Risk Score = 100/100: числова аномалія (s = 0,731 ≥ 0,60) + два атипові переходи psexec → mimikatz і
mimikatz → exfil (збігаються з таблицею варіанта). Контрольна легітимна сесія — 0/100. Що змінено у прототипі
і чому (включно з припущенням про склад навчального профілю) — у [CHANGES.md](CHANGES.md).

## Як запустити

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python run_original_headless.py   # 1) прототип без змін (кілька запусків: дані в ньому випадкові)
python run_params_only.py         # 2) прототип на сесії варіанта 17
python run_variant17.py           # 3) остаточний -> results/variant17_final.png, metrics.json
python sensitivity.py             # склад профілю, зерна, пороги, легітимні сесії з таблиці
python -m unittest -v             # автотести
```

## Структура

| Файл | Призначення |
|---|---|
| `original/ueba_original.py` | прототип з PDF (виправлено розірвані рядки) |
| `ueba_variant17.py` | клас прототипу з порогами формалізації варіанта, відтворювані навчальні дані, графік |
| `run_original_headless.py`, `run_params_only.py`, `run_variant17.py` | три запуски: оригінал, лише підстановка, остаточний |
| `sensitivity.py`, `test_variant17.py` | аналіз чутливості, автотести |
| `CHANGES.md`, `results/changes.diff` | що змінено: артефакти PDF, обмеження прототипу, зміни для варіанта |

## На заліку з іншим варіантом

У `ueba_variant17.py` змінюються `X_TEST`, `SEQ_TEST` (і `TABLE_SUSPICIOUS` для тесту); за потреби — склад
навчального профілю (`DEV_ROUTE`, `ADMIN_ROUTE`, `ADMIN_SHARE`).
