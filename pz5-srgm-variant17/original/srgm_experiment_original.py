# Автор прототипу: Пасічник Роман Мирославович, навчальні матеріали курсу ЗУНУ (використано в навчальних цілях).
# Прототип викладача (лістинг 2, стор. 5-8, «Python-код комплексного експерименту»): Prakt_8_1General+.pdf.
# Три моделі NHPP (Goel-Okumoto, Yamada S-Shaped, SGR-Delayed / «Тед-Сгрм»), генерація даних трьох сценаріїв,
# підбір параметрів (LSE) на навчальній вибірці, RMSE на контрольній. Перенесено з PDF БЕЗ змін: код компілюється
# як є (перенесені рядки опинились усередині дужок); прибрано лише кінцеві пробіли та зайві порожні рядки.
import numpy as np
from scipy.optimize import minimize
import matplotlib.pyplot as plt

# =====================================================================
# 1. МАТЕМАТИЧНЕ ОПИСАННЯ МОДЕЛЕЙ-КАНДИДАТІВ
# =====================================================================

def m_goel(t, a, b):
    """Goel-Okumoto Model"""

    return a * (1 - np.exp(-b * t))

def m_yamada(t, a, b):
    """Yamada S-Shaped Model"""
    return a * (1 - (1 + b * t) * np.exp(-b * t))

def m_sgr_delayed(t, a, b, r):
    """Delayed / Inflection S-Shaped Model (Тед-Сгрм)"""
    return a * (1 - np.exp(-b * t)) / (1 + r * np.exp(-b * t))

# =====================================================================
# 2. ФУНКЦІЯ ПРОВЕДЕННЯ ЕКСПЕРИМЕНТУ ТА ОЦІНКИ НА ТЕСТОВІЙ ВИБІРЦІ
# =====================================================================

def run_experiment(scenario_name, t_data, y_data, split_ratio=0.75):
    split_idx = int(len(t_data) * split_ratio)
    t_train, y_train = t_data[:split_idx], y_data[:split_idx]
    t_test, y_test = t_data[split_idx:], y_data[split_idx:]

    # Оптимізація параметрів на навчальній вибірці (MSE Loss)
    def fit_goel(t, y):
        res = minimize(lambda p: np.sum((y - m_goel(t, p[0], p[1]))**2), [y[-1]*1.2, 0.1], bounds=[(1,
10000), (0.0001, 1)])
        return res.x

    def fit_yamada(t, y):
        res = minimize(lambda p: np.sum((y - m_yamada(t, p[0], p[1]))**2), [y[-1]*1.2, 0.1],
bounds=[(1, 10000), (0.0001, 1)])
        return res.x

    def fit_sgr(t, y):
        res = minimize(lambda p: np.sum((y - m_sgr_delayed(t, p[0], p[1], p[2]))**2), [y[-1]*1.2, 0.1,
0.5], bounds=[(1, 10000), (0.0001, 1), (0, 10)])
        return res.x

    p_goel = fit_goel(t_train, y_train)
    p_yamada = fit_yamada(t_train, y_train)
    p_sgr = fit_sgr(t_train, y_train)

    # Оцінка на контрольній (тестовій) вибірці
    pred_goel = m_goel(t_test, *p_goel)
    pred_yamada = m_yamada(t_test, *p_yamada)
    pred_sgr = m_sgr_delayed(t_test, *p_sgr)

    rmse_goel = np.sqrt(np.mean((y_test - pred_goel)**2))
    rmse_yamada = np.sqrt(np.mean((y_test - pred_yamada)**2))
    rmse_sgr = np.sqrt(np.mean((y_test - pred_sgr)**2))

    results = {
        "Goel-Okumoto": rmse_goel,
        "Yamada S-Shaped": rmse_yamada,
        "SGR-Delayed (Тед-Сгрм)": rmse_sgr
    }

    winner = min(results, key=results.get)

    print(f"=== {scenario_name.upper()} ===")
    print(f"RMSE Goel-Okumoto:      {rmse_goel:.3f}")
    print(f"RMSE Yamada S-Shaped:    {rmse_yamada:.3f}")
    print(f"RMSE SGR-Delayed:        {rmse_sgr:.3f}")
    print(f"► ПЕРЕМОЖЕЦЬ: {winner}\n")

    return t_data, y_data, t_test, winner, (pred_goel, pred_yamada, pred_sgr)

# =====================================================================
# 3. ГЕНЕРАЦІЯ ЕКСПЕРИМЕНТАЛЬНИХ ДАНИХ ДЛЯ 3 СЦЕНАРІЇВ
# =====================================================================

np.random.seed(42)
t_timeline = np.arange(1, 31)

# Сценарій 1: Генерація під Goel-Okumoto (монотонне спадання швидкості)
y_scen1 = m_goel(t_timeline, a=200, b=0.12) + np.random.normal(0, 1.5, len(t_timeline))
y_scen1 = np.maximum.accumulate(np.round(y_scen1))

# Сценарій 2: Генерація під Yamada (S-подібний розгін середньої тривалості)
y_scen2 = m_yamada(t_timeline, a=220, b=0.18) + np.random.normal(0, 1.5, len(t_timeline))
y_scen2 = np.maximum.accumulate(np.round(y_scen2))

# Сценарій 3: Генерація під SGR-Delayed (асиметрична S-крива з затримкою)
y_scen3 = m_sgr_delayed(t_timeline, a=250, b=0.22, r=2.5) + np.random.normal(0, 1.5,
len(t_timeline))
y_scen3 = np.maximum.accumulate(np.round(y_scen3))

# =====================================================================
# 4. ЗАПУСК ТА ВІЗУАЛІЗАЦІЯ РЕЗУЛЬТАТІВ
# =====================================================================

res1 = run_experiment("Сценарій 1 (Максимальний старт з t=0)", t_timeline, y_scen1)
res2 = run_experiment("Сценарій 2 (Помірний розгін команд)", t_timeline, y_scen2)
res3 = run_experiment("Сценарій 3 (Залежні дефекти та важкий хвіст)", t_timeline, y_scen3)

# Побудова графіків
fig, axes = plt.subplots(1, 3, figsize=(18, 5))

scenarios = [
    ("Сценарій 1: Перемога Goel-Okumoto", res1, axes[0]),
    ("Сценарій 2: Перемога Yamada", res2, axes[1]),
    ("Сценарій 3: Перемога Тед-Сгрм", res3, axes[2])
]

for title, res, ax in scenarios:
    t_full, y_full, t_test, winner, preds = res
    split_idx = len(t_full) - len(t_test)

    ax.plot(t_full[:split_idx], y_full[:split_idx], 'ko', label='Навчальні дані')
    ax.plot(t_full[split_idx:], y_full[split_idx:], 'ro', label='Тестові дані (Контроль)')

    ax.plot(t_test, preds[0], 'b--', label='Goel-Okumoto')
    ax.plot(t_test, preds[1], 'g--', label='Yamada S-Shaped')
    ax.plot(t_test, preds[2], 'm-', label='SGR-Delayed (Тед-Сгрм)')

    ax.set_title(f"{title}\n[Переможець: {winner}]", fontsize=10, fontweight='bold')
    ax.set_xlabel('Період тестування')
    ax.set_ylabel('Кумулятивні помилки')
    ax.grid(True, linestyle=':', alpha=0.6)
    ax.legend(fontsize=8)

plt.tight_layout()
plt.show()
