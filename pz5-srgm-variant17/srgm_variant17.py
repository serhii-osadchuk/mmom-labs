# Основа (моделі m_goel, m_yamada, m_sgr_delayed, функція run_experiment, генерація даних, графіки): прототип
# Пасічника Романа Мирославовича з навчальних матеріалів курсу ЗУНУ (Prakt_8_1General+.pdf, лістинг 2 «комплексний
# експеримент»; метрика MARE - з лістингу 1). Див. original/.
# Адаптація для варіанта 17 (зміни C1-C5): Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026.
# Практичне заняття 5 (ІЗ №5): оцінювання ступеня росту надійності програмного забезпечення (моделі NHPP).
#
# Усі відмінності від прототипу позначено коментарями [ВАРІАНТ] (дані варіанта) або [ЗМІНА] (правка коду)
# і розписано в CHANGES.md; повний перелік рядків: results/changes.diff.
import numpy as np
from scipy.optimize import minimize
import matplotlib.pyplot as plt

# =====================================================================
# 0. ДАНІ ВАРІАНТА 17 (Prakt_8_2_variants+.pdf, рядок 17)   [ВАРІАНТ]
# =====================================================================
SCENARIO_17 = "Розгін тестування нових модулів"
PROCESS_17 = "yamada"                  # генеруючий процес: Yamada Process
A_17, B_17, R_17 = 225.0, 0.16, None   # параметри генеруючого процесу (r - лише для Delayed)
EXPECTED_WINNER = "Yamada S-Shaped"    # очікувана модель-переможець за таблицею
T_PERIODS = 30                         # T = 30 періодів (тижнів) тестування
SPLIT_RATIO = 0.8                      # [ЗМІНА C2] навчальна вибірка t = 1..24, контрольна t = 25..30 (у прототипі 0.75)
NOISE_SIGMA = 1.5                      # шум генератора, як у прототипі
SEED = 42                              # зерно генератора, як у прототипі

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


MODELS = {"Goel-Okumoto": m_goel, "Yamada S-Shaped": m_yamada, "SGR-Delayed (Тед-Сгрм)": m_sgr_delayed}


# [ЗМІНА C3] метрики точності на контрольній вибірці: RMSE (лістинг 2) і MARE (функція evaluate з лістингу 1)
def evaluate(model_func, params, t_val, y_val):
    preds = model_func(t_val, *params)
    rmse = np.sqrt(np.mean((y_val - preds) ** 2))
    mare = np.mean(np.abs((y_val - preds) / y_val)) * 100
    return rmse, mare, preds


# =====================================================================
# 2. ФУНКЦІЯ ПРОВЕДЕННЯ ЕКСПЕРИМЕНТУ ТА ОЦІНКИ НА ТЕСТОВІЙ ВИБІРЦІ
# =====================================================================

def run_experiment(scenario_name, t_data, y_data, split_ratio=SPLIT_RATIO, verbose=True):
    split_idx = int(round(len(t_data) * split_ratio))   # [ЗМІНА C2] round: 30 * 0.8 = 24.000000000000004 -> 24
    t_train, y_train = t_data[:split_idx], y_data[:split_idx]
    t_test, y_test = t_data[split_idx:], y_data[split_idx:]

    # Оптимізація параметрів на навчальній вибірці (MSE Loss) - як у прототипі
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

    params = {"Goel-Okumoto": fit_goel(t_train, y_train),
              "Yamada S-Shaped": fit_yamada(t_train, y_train),
              "SGR-Delayed (Тед-Сгрм)": fit_sgr(t_train, y_train)}

    # Оцінка на контрольній (тестовій) вибірці: RMSE і MARE  [ЗМІНА C3]
    results = {}
    for name, func in MODELS.items():
        rmse, mare, preds = evaluate(func, params[name], t_test, y_test)
        results[name] = {"params": [float(x) for x in params[name]], "rmse": float(rmse), "mare": float(mare),
                         "pred_test": preds}

    winner = min(results, key=lambda k: results[k]["rmse"])
    winner_mare = min(results, key=lambda k: results[k]["mare"])

    if verbose:
        print(f"=== {scenario_name.upper()} ===")
        print(f"{'Модель':<24} | {'Параметри':<28} | {'RMSE':>7} | {'MARE, %':>7}")
        for name, r in results.items():
            p = ", ".join(f"{k}={v:.3f}" if k != "a" else f"a={v:.1f}" for k, v in zip("abr", r["params"]))
            print(f"{name:<24} | {p:<28} | {r['rmse']:7.3f} | {r['mare']:7.3f}")
        print(f"► ПЕРЕМОЖЕЦЬ за RMSE: {winner}; за MARE: {winner_mare}\n")

    return {"t_data": t_data, "y_data": y_data, "t_test": t_test, "split_idx": split_idx,
            "results": results, "winner": winner, "winner_mare": winner_mare}


# =====================================================================
# 3. ГЕНЕРАЦІЯ ЕКСПЕРИМЕНТАЛЬНИХ ДАНИХ ВАРІАНТА 17
# =====================================================================

def generate_data(process=PROCESS_17, a=A_17, b=B_17, r=R_17, sigma=NOISE_SIGMA, seed=SEED, T=T_PERIODS):
    """[ЗМІНА C1] генератор прототипу (m(t) + нормальний шум, округлення, кумулятивний максимум),
    винесений у функцію з параметрами варіанта (у прототипі - три фіксовані сценарії на рівні модуля)."""
    np.random.seed(seed)
    t = np.arange(1, T + 1)
    base = {"goel": lambda: m_goel(t, a, b), "yamada": lambda: m_yamada(t, a, b),
            "delayed": lambda: m_sgr_delayed(t, a, b, r)}[process]()
    y = base + np.random.normal(0, sigma, len(t))
    y = np.maximum.accumulate(np.round(y))
    return t, y


# =====================================================================
# 4. ВІЗУАЛІЗАЦІЯ РЕЗУЛЬТАТІВ
# =====================================================================

def plot_result(res, title, path=None):
    """[ЗМІНА C4] один сценарій (варіант 17): ліворуч - дані й криві моделей на всьому інтервалі (пунктир - навчання,
    суцільна - прогноз на контролі), праворуч - контрольні періоди крупно з RMSE / MARE у легенді."""
    t_full, y_full, split = res["t_data"], res["y_data"], res["split_idx"]
    tt = np.linspace(1, t_full[-1], 300)
    colors = {"Goel-Okumoto": "b", "Yamada S-Shaped": "g", "SGR-Delayed (Тед-Сгрм)": "m"}
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(13, 5), gridspec_kw={"width_ratios": [3, 2]})
    ax.plot(t_full[:split], y_full[:split], 'ko', ms=4, label='Навчальні дані (t = 1…%d)' % split)
    for a_ in (ax, ax2):
        a_.plot(t_full[split:], y_full[split:], 'ro', ms=6, label='Контрольні дані (t = %d…%d)' % (split + 1, t_full[-1]))
    for name, r in res["results"].items():
        f = MODELS[name]
        ax.plot(tt[tt <= split], f(tt[tt <= split], *r["params"]), colors[name] + '--', lw=1.2)
        ax.plot(tt[tt >= split], f(tt[tt >= split], *r["params"]), colors[name] + '-', lw=2, label=name)
        ax2.plot(res["t_test"], r["pred_test"], colors[name] + '-', marker='.', lw=2,
                 label=f"{name}: RMSE {r['rmse']:.2f}, MARE {r['mare']:.2f}%")
    ax.axvline(split + 0.5, color='gray', ls=':', lw=1)
    ax2.set_xlim(split + 0.5, t_full[-1] + 0.5)
    ax.set_title(f"{title}\n[Переможець: {res['winner']}]", fontsize=10, fontweight='bold')
    ax2.set_title("Контрольні періоди (прогноз моделей)", fontsize=10, fontweight='bold')
    for a_ in (ax, ax2):
        a_.set_xlabel('Період тестування')
        a_.set_ylabel('Кумулятивні помилки')
        a_.grid(True, linestyle=':', alpha=0.6)
    ax.legend(fontsize=8, loc='lower right')
    ax2.legend(fontsize=7, loc='upper left')
    plt.tight_layout()
    if path:
        fig.savefig(path, dpi=130, bbox_inches="tight")
        plt.close(fig)
    else:
        plt.show()


def run_variant(verbose=True, **gen):
    """[ЗМІНА C5] сценарій варіанта 17 замість трьох демонстраційних сценаріїв прототипу."""
    t, y = generate_data(**gen)
    return run_experiment(f"Варіант 17: {SCENARIO_17}", t, y, verbose=verbose)


if __name__ == "__main__":
    res = run_variant()
    plot_result(res, f"Варіант 17: {SCENARIO_17} (Yamada, a = {A_17:g}, b = {B_17:g})")
