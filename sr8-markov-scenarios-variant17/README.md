# Самостійна робота, індивідуальне завдання 8, варіант 17

**Сценарний марковський прогноз розподілу ймовірностей станів системи (S₁…S₄) на 5 кроків.**
Дисципліна «Математичне моделювання та обчислювальні методи», ЗУНУ.
**Автор адаптації:** Осадчук Сергій, аспірант 1 року навчання. Прототип — Пасічник Р. М. (`Prakt_9_3General+.pdf`),
дані варіанта 17 — з `Prakt_9_3_1_Var+.pdf`.

Варіант 17: P^(0) = [0,50; 0,20; 0,20; 0,10] для всіх сценаріїв; три матриці переходів 4 × 4 (песимістичний,
базовий, оптимістичний) — у [`markov_variant17.py`](markov_variant17.py) і [CHANGES.md](CHANGES.md).

![Результат](results/variant17_dynamics.png)

За 5 кроків ймовірність стану S₁ спадає з 0,50 до 0,22–0,24. Песимістичний сценарій на t = 5 уже практично
стаціонарний (|λ₂| = 0,46), оптимістичний — ще далекий від рівноваги (|λ₂| = 0,84, потрібно ≈ 27 кроків).

## Як запустити

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python run_original_headless.py   # 1) прототип без змін -> results/original_*.png
python run_params_only.py         # 2) прототип з даними варіанта -> results/params_only_*.png
python run_variant17.py           # 3) остаточний: таблиці, π, |λ2| -> results/variant17_*.png, metrics.json
python sensitivity.py             # збіжність до стаціонарного розподілу -> results/convergence.png
python -m unittest -v             # автотести
```

## Структура

| Файл | Призначення |
|---|---|
| `original/markov_original.py` | прототип з PDF (без змін) |
| `markov_variant17.py` | дані варіанта, той самий алгоритм + перевірка вхідних даних, стаціонарний розподіл, зведений графік |
| `run_original_headless.py`, `run_params_only.py`, `run_variant17.py` | три запуски: оригінал, лише підстановка, остаточний |
| `sensitivity.py`, `test_variant17.py` | збіжність і залежність від початкового вектора, автотести |
| `CHANGES.md`, `results/changes.diff` | що змінено: особливості PDF, обмеження прототипу, зміни для варіанта |

## На заліку з іншим варіантом

У `markov_variant17.py` змінюються `P0_VARIANT` (або словник `P_initial`) і `transition_matrices`.
