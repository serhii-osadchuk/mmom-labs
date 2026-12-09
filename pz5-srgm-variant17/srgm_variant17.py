# Основа (моделі m_goel, m_yamada, m_sgr_delayed, функція run_experiment, три сценарії, графіки 1 x 3): прототип
# Пасічника Романа Мирославовича з навчальних матеріалів курсу ЗУНУ (Prakt_8_1General+.pdf, лістинг 2 «комплексний
# експеримент»; метрика MARE - з лістингу 1). Див. original/.
# Адаптація для варіанта 17 (зміни C1-C5): Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026.
# Практичне заняття 5 (ІЗ №5): оцінювання ступеня росту надійності програмного забезпечення (моделі NHPP).
#
# Усі відмінності від прототипу позначено коментарями [ВАРІАНТ] (дані варіанта) або [ЗМІНА] (правка коду)
# і розписано в CHANGES.md; повний перелік рядків: results/changes.diff.
import itertools
import numpy as np
from scipy.optimize import minimize
import matplotlib.pyplot as plt

# =====================================================================
# 0. ДАНІ ВАРІАНТА 17 (Prakt_8_2_variants+2.pdf, «Варіант 17»)   [ВАРІАНТ]
# Кумулятивна кількість виявлених відмов m(t), N = 35 часових точок; три ряди замість згенерованих сценаріїв
# =====================================================================
SERIES_17 = {
    "С1": [6, 11, 16, 21, 25, 29, 33, 37, 40, 43, 46, 49, 52, 54, 56, 58, 60, 62, 64, 65, 67, 68, 69, 70, 71,
           72, 73, 74, 75, 75, 76, 77, 77, 78, 78],
    "С2": [1, 2, 4, 7, 10, 14, 19, 24, 29, 34, 39, 44, 49, 53, 57, 61, 64, 67, 70, 72, 74, 76, 78, 79, 80, 81,
           82, 83, 83, 84, 84, 85, 85, 85, 85],
    "С3": [0, 1, 2, 3, 4, 6, 9, 12, 17, 22, 28, 35, 42, 49, 56, 62, 67, 71, 75, 78, 80, 82, 83, 84, 85, 86, 86,
           87, 87, 87, 87, 88, 88, 88, 88],
}
# Тип процесу кожного ряду за описом у таблиці варіантів
SERIES_TYPE = {"С1": "Goel-Okumoto (монотонне спадання інтенсивності)",
               "С2": "Yamada S-Shaped (S-подібний розгін)",
               "С3": "Inflection S-Shaped / SGR-Delayed (асиметрична S-крива із затримкою)"}
SPLIT_RATIO = 0.75       # як у прототипі (у новій таблиці варіантів розбиття не задано); див. sensitivity.py
R_MAX = 100.0            # [ЗМІНА C3] верхня межа r моделі SGR (у прототипі 10 - оптимум упирався в межу)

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


MODELS = {"Goel-Okumoto": (m_goel, 2), "Yamada S-Shaped": (m_yamada, 2), "SGR-Delayed (Тед-Сгрм)": (m_sgr_delayed, 3)}


# [ЗМІНА C3] підбір параметрів із кількох початкових наближень (у прототипі - одне: [1.2·y_last, 0.1, 0.5]);
# з одного старту оптимізатор може зупинитись у локальному мінімумі, і переможець залежить від випадку
def fit_multistart(func, n_params, t, y, r_max=R_MAX):
    a_starts = [y[-1] * k for k in (1.0, 1.2, 1.5, 2.0)]
    b_starts = [0.02, 0.05, 0.1, 0.2, 0.4]
    r_starts = [0.1, 0.5, 2.0, 10.0, 50.0] if n_params == 3 else [None]
    bounds = [(1, 10000), (0.0001, 1)] + ([(0, r_max)] if n_params == 3 else [])
    best = None
    for a0, b0, r0 in itertools.product(a_starts, b_starts, r_starts):
        x0 = [a0, b0] + ([r0] if n_params == 3 else [])
        res = minimize(lambda p: np.sum((y - func(t, *p)) ** 2), x0, bounds=bounds)
        if best is None or res.fun < best.fun:
            best = res
    return best.x, float(best.fun)


# [ЗМІНА C4] метрики точності на контрольній вибірці: RMSE (лістинг 2) і MARE (функція evaluate з лістингу 1)
def evaluate(model_func, params, t_val, y_val):
    preds = model_func(t_val, *params)
    rmse = np.sqrt(np.mean((y_val - preds) ** 2))
    mare = np.mean(np.abs((y_val - preds) / y_val)) * 100
    return rmse, mare, preds


# =====================================================================
# 2. ФУНКЦІЯ ПРОВЕДЕННЯ ЕКСПЕРИМЕНТУ ТА ОЦІНКИ НА ТЕСТОВІЙ ВИБІРЦІ
# =====================================================================

def run_experiment(scenario_name, t_data, y_data, split_ratio=SPLIT_RATIO, r_max=R_MAX, verbose=True):
    split_idx = int(len(t_data) * split_ratio)
    t_train, y_train = t_data[:split_idx], y_data[:split_idx]
    t_test, y_test = t_data[split_idx:], y_data[split_idx:]

    results = {}
    for name, (func, k) in MODELS.items():
        params, sse = fit_multistart(func, k, t_train, y_train, r_max)
        rmse, mare, preds = evaluate(func, params, t_test, y_test)
        aic = len(t_train) * np.log(sse / len(t_train)) + 2 * k   # [ЗМІНА C4] AIC на навчальній вибірці (LSE)
        results[name] = {"params": [float(x) for x in params], "rmse": float(rmse), "mare": float(mare),
                         "aic": float(aic), "pred_test": preds,
                         "at_bound": bool(k == 3 and params[2] >= r_max - 1e-6)}

    winner = min(results, key=lambda q: results[q]["rmse"])
    winner_mare = min(results, key=lambda q: results[q]["mare"])
    winner_aic = min(results, key=lambda q: results[q]["aic"])

    if verbose:
        print(f"=== {scenario_name.upper()} ===  (навчання t = 1…{split_idx}, контроль t = {split_idx + 1}…{len(t_data)})")
        print(f"{'Модель':<24} | {'Параметри':<30} | {'RMSE':>7} | {'MARE, %':>7} | {'AIC':>7}")
        for name, r in results.items():
            p = ", ".join(f"{k}={v:.1f}" if k == "a" else f"{k}={v:.3f}" for k, v in zip("abr", r["params"]))
            print(f"{name:<24} | {p:<30} | {r['rmse']:7.3f} | {r['mare']:7.3f} | {r['aic']:7.1f}")
        print(f"► ПЕРЕМОЖЕЦЬ за RMSE: {winner}; за MARE: {winner_mare}; за AIC: {winner_aic}\n")

    return {"t_data": t_data, "y_data": y_data, "t_test": t_test, "split_idx": split_idx, "results": results,
            "winner": winner, "winner_mare": winner_mare, "winner_aic": winner_aic}


# =====================================================================
# 3. ЗАПУСК ТА ВІЗУАЛІЗАЦІЯ РЕЗУЛЬТАТІВ
# =====================================================================

def run_variant(split_ratio=SPLIT_RATIO, r_max=R_MAX, verbose=True):
    """[ЗМІНА C1] три ряди варіанта 17 замість трьох згенерованих сценаріїв прототипу."""
    t_timeline = np.arange(1, len(SERIES_17["С1"]) + 1)
    return {key: run_experiment(f"{key}: {SERIES_TYPE[key]}", t_timeline, np.array(y, dtype=float),
                                split_ratio, r_max, verbose)
            for key, y in SERIES_17.items()}


def plot_results(res, path=None):
    """[ЗМІНА C5] три графіки (у прототипі 1 x 3, тут стовпчиком), криві моделей - на всьому інтервалі (пунктир - навчання,
    суцільна - прогноз на контролі), у легенді RMSE; збереження у файл."""
    colors = {"Goel-Okumoto": "b", "Yamada S-Shaped": "g", "SGR-Delayed (Тед-Сгрм)": "m"}
    # три графіки стовпчиком (у звіті на ширину сторінки 1 x 3 виходив задрібним)
    fig, axes = plt.subplots(3, 1, figsize=(10, 13))
    for ax, (key, r) in zip(axes, res.items()):
        t_full, y_full, split = r["t_data"], r["y_data"], r["split_idx"]
        tt = np.linspace(1, t_full[-1], 300)
        ax.plot(t_full[:split], y_full[:split], 'ko', ms=4, label='Навчальні дані')
        ax.plot(t_full[split:], y_full[split:], 'ro', ms=5, label='Тестові дані (Контроль)')
        for name, m in r["results"].items():
            f = MODELS[name][0]
            ax.plot(tt[tt <= split], f(tt[tt <= split], *m["params"]), colors[name] + ':', lw=1.2)
            ax.plot(tt[tt >= split], f(tt[tt >= split], *m["params"]), colors[name] + '-', lw=2,
                    label=f"{name}: RMSE {m['rmse']:.2f}")
        ax.axvline(split + 0.5, color='gray', ls=':', lw=1)
        ax.set_title(f"Варіант 17, ряд {key}\n[Переможець: {r['winner']}]", fontsize=10, fontweight='bold')
        ax.set_xlabel('Період тестування')
        ax.set_ylabel('Кумулятивні помилки')
        ax.grid(True, linestyle=':', alpha=0.6)
        ax.legend(fontsize=9, loc='lower right')
    plt.tight_layout()
    if path:
        fig.savefig(path, dpi=120, bbox_inches="tight")
        plt.close(fig)
    else:
        plt.show()


if __name__ == "__main__":
    plot_results(run_variant())
