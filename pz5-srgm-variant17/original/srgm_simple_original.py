# Автор прототипу: Пасічник Роман Мирославович, навчальні матеріали курсу ЗУНУ (використано в навчальних цілях).
# Прототип викладача (лістинг 1, стор. 3-4): Prakt_8_1General+.pdf, «Практичне заняття 5. Оцінювання ступеня росту
# надійності програмного забезпечення»: Goel-Okumoto проти Yamada S-Shaped на фіксованому ряді, метрики RMSE і MARE.
# Перенесено з PDF БЕЗ змін логіки. Виправлено лише артефакти копіювання (../CHANGES.md, група A): три f-рядки print,
# розірвані переносом рядка.
import numpy as np
import scipy.stats as stats
from scipy.optimize import minimize
import matplotlib.pyplot as plt

# 1. Генерація/Завантаження експериментальних даних (днях/тижнях)
t_data = np.arange(1, 31) # 30 періодів тестування
# Реальні кумулятивні дані з S-подібним ефектом
y_data = np.array([1, 3, 6, 11, 18, 27, 38, 50, 62, 75, 87, 98, 108, 117, 125,
                   132, 138, 143, 147, 150, 153, 155, 157, 158, 159, 160, 161, 161, 162, 162])

# Розбиття на Навчальну (80%) та Контрольну (20%) вибірки
split_idx = int(len(t_data) * 0.8)
t_train, y_train = t_data[:split_idx], y_data[:split_idx]
t_test, y_test = t_data[split_idx:], y_data[split_idx:]

# 2. Формули кумулятивних функцій m(t)
def m_goel(t, a, b):
    return a * (1 - np.exp(-b * t))

def m_yamada(t, a, b):
    return a * (1 - (1 + b * t) * np.exp(-b * t))

# 3. Оптимізація параметрів (LSE / MLE) на навчальній вибірці
def fit_model(model_func, t_tr, y_tr):
    def loss(params):
        a, b = params
        if a <= 0 or b <= 0: return 1e9
        preds = model_func(t_tr, a, b)
        return np.sum((y_tr - preds) ** 2)

    res = minimize(loss, x0=[200, 0.1], method='Nelder-Mead')
    return res.x

params_goel = fit_model(m_goel, t_train, y_train)
params_yamada = fit_model(m_yamada, t_train, y_train)

# 4. Обчислення метрик на тестовій вибірці
def evaluate(model_func, params, t_val, y_val):
    preds = model_func(t_val, *params)
    rmse = np.sqrt(np.mean((y_val - preds) ** 2))
    mare = np.mean(np.abs((y_val - preds) / y_val)) * 100
    return rmse, mare, preds

rmse_g, mare_g, pred_g = evaluate(m_goel, params_goel, t_test, y_test)
rmse_y, mare_y, pred_y = evaluate(m_yamada, params_yamada, t_test, y_test)

# 5. Вивід результатів порівняльного експерименту
print(f"{'Модель':<20} | {'Параметри (a, b)':<20} | {'RMSE (Тест)':<12} | {'MARE (%)':<10}")
print("-" * 70)
print(f"{'Goel-Okumoto':<20} | a={params_goel[0]:.1f}, b={params_goel[1]:.3f}   | {rmse_g:<12.2f} | {mare_g:<10.2f}%")
print(f"{'Yamada S-Shaped':<20} | a={params_yamada[0]:.1f}, b={params_yamada[1]:.3f} | {rmse_y:<12.2f} | {mare_y:<10.2f}%")

best_model = "Yamada S-Shaped" if rmse_y < rmse_g else "Goel-Okumoto"
print(f"\nВИСНОВОК: Кращою моделлю для цих даних є '{best_model}', оскільки вона має найменшу похибку RMSE на тестовій вибірці.")
