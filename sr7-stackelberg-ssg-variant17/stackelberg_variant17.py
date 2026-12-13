# Основа (клас StackelbergMixedVisualizerSolver і метод «одна ЗЛП на кожну найкращу відповідь послідовника» з
# оптимістичним розв'язанням нічиїх): прототип Пасічника Романа Мирославовича з навчальних матеріалів курсу ЗУНУ
# (Prakt_9_2General+.pdf, див. original/stackelberg_original.py). Постановка задачі варіанта (гра безпеки Штакельберга з
# покриттям активів і бюджетом) - з Prakt_9_2_1_Var+.pdf.
# Адаптація для варіанта 17 (зміни C1-C5): Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026.
# Самостійна робота, індивідуальне завдання 7: ігрова адаптивна модель кіберзахисту (Strong Stackelberg Equilibrium).
#
# Відмінності від прототипу позначено коментарями [ВАРІАНТ], [ПРИПУЩЕННЯ] або [ЗМІНА]; див. CHANGES.md.
import numpy as np
from scipy.optimize import linprog
import matplotlib.pyplot as plt

# ==========================================
# 0. ДАНІ ВАРІАНТА 17 (Prakt_9_2_1_Var+.pdf, рядок 17)   [ВАРІАНТ]
# ==========================================
ASSETS = ["A1: База даних / Сервер", "A2: АРМ / Веб-вузол"]
UD_U = np.array([-92.0, -32.0])   # U_D^u(A_j): збитки Захисника, якщо атакований актив НЕ захищено
UA_U = np.array([72.0, 26.0])     # U_A^u(A_j): виграш Нападника, якщо атакований актив НЕ захищено
BUDGET = 52.0                     # B, у.о.

# [ПРИПУЩЕННЯ] Параметри, яких немає в таблиці варіантів (обґрунтування - CHANGES.md, розгортка - sensitivity.py):
UD_C = np.array([0.0, 0.0])       # U_D^c: виграш Захисника при відбитій атаці («зазвичай 0» - методичка, розд. 3.1)
UA_C = np.array([-10.0, -10.0])   # U_A^c: «негативний штраф» Нападника за невдалу спробу (методичка, розд. 3.1)
COST = np.array([100.0, 100.0])   # C_j: вартість повного захисту активу (p_j = 1), у.о.


# === 1. ПРОТОТИП: біматрична гра Штакельберга (логіку не змінено) ===
class StackelbergMixedVisualizerSolver:
    """
    Модуль для обчислення оптимальної змішаної стратегії лідера
    в іграх Штакельберга з візуалізацією виграшів лідера для кожної стратегії послідовника.
    """
    def __init__(self, A: np.ndarray, B: np.ndarray):
        self.A = np.array(A, dtype=float) # Матриця виграшів лідера
        self.B = np.array(B, dtype=float) # Матриця виграшів послідовника
        self.m, self.n = self.A.shape
        self.results_cache = []

    def solve_and_collect(self):
        self.results_cache = []
        best_utility = -np.inf
        best_strategy = None
        best_follower_resp = None

        # Перебираємо кожну можливу найкращу відповідь послідовника (стовпець j)
        for j in range(self.n):
            c = -self.A[:, j]

            # Умова нормування: sum(x_i) = 1
            A_eq = np.ones((1, self.m))
            b_eq = np.array([1.0])

            # Межі ймовірностей: 0 <= x_i <= 1
            bounds = [(0, 1) for _ in range(self.m)]

            # Обмеження найкращої відповіді послідовника: B[:, j] >= B[:, k]
            A_ub = []
            b_ub = []
            for k in range(self.n):
                if k != j:
                    ineq = self.B[:, k] - self.B[:, j]
                    A_ub.append(ineq)
                    b_ub.append(0.0)

            if A_ub:
                A_ub = np.array(A_ub)
                b_ub = np.array(b_ub)
            else:
                A_ub = None
                b_ub = None

            res = linprog(c, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=bounds,
                          method='highs')

            if res.success:
                leader_utility = -res.fun
                self.results_cache.append({
                    'follower_strategy': j,
                    'utility': leader_utility,
                    'strategy': res.x
                })
                if leader_utility > best_utility:
                    best_utility = leader_utility
                    best_strategy = res.x
                    best_follower_resp = j
            else:
                self.results_cache.append({
                    'follower_strategy': j,
                    'utility': np.nan,
                    'strategy': None
                })

        return {
            'optimal_utility_leader': round(best_utility, 4),
            'optimal_mixed_strategy_leader': np.round(best_strategy, 4).tolist(),
            'follower_best_response': int(best_follower_resp)
        }


# [ЗМІНА C1] перехід від параметрів варіанта до біматричної гри прототипу: чиста стратегія Захисника i - «повністю
# захистити актив i» (один повний ресурс, бюджет не враховується), чиста стратегія Нападника j - «атакувати актив j».
def ssg_to_bimatrix(ud_c=UD_C, ud_u=UD_U, ua_c=UA_C, ua_u=UA_U):
    m = len(ud_u)
    A = np.array([[ud_c[j] if i == j else ud_u[j] for j in range(m)] for i in range(m)])
    B = np.array([[ua_c[j] if i == j else ua_u[j] for j in range(m)] for i in range(m)])
    return A, B


# === 2. [ЗМІНА C2] Гра безпеки Штакельберга з покриттям і бюджетом (постановка варіанта) ===
class SecurityGameSolver:
    """Strong Stackelberg Equilibrium гри «Захисник - Нападник» на m активах.

    Змінні Захисника - ймовірності (частки ресурсу) захисту p_j ∈ [0, 1] при обмеженні Σ C_j·p_j ≤ B.
    V_D(p_j) = p_j·U_D^c + (1 - p_j)·U_D^u,  V_A(p_j) = p_j·U_A^c + (1 - p_j)·U_A^u.
    Як у прототипі: для кожної можливої цілі Нападника t розв'язується окрема ЗЛП «максимізувати V_D(p_t) за умови,
    що t - найкраща відповідь Нападника (V_A(p_t) >= V_A(p_k))»; серед допустимих береться найкраща для Захисника
    (оптимістичне розв'язання нічиїх, Strong SSE)."""

    def __init__(self, ud_c, ud_u, ua_c, ua_u, cost, budget):
        self.ud_c, self.ud_u = np.asarray(ud_c, float), np.asarray(ud_u, float)
        self.ua_c, self.ua_u = np.asarray(ua_c, float), np.asarray(ua_u, float)
        self.cost, self.budget = np.asarray(cost, float), float(budget)
        self.m = len(self.ud_u)
        self.results_cache = []

    def v_d(self, p):
        return p * self.ud_c + (1 - p) * self.ud_u

    def v_a(self, p):
        return p * self.ua_c + (1 - p) * self.ua_u

    def solve_and_collect(self):
        self.results_cache = []
        best = None
        d_gain = self.ud_c - self.ud_u          # приріст V_D від повного захисту активу
        a_gain = self.ua_c - self.ua_u          # (від'ємна) зміна V_A від повного захисту активу
        for t in range(self.m):
            c = np.zeros(self.m)
            c[t] = -d_gain[t]                   # max V_D(p_t) <=> min -d_gain_t · p_t
            A_ub, b_ub = [], []
            for k in range(self.m):             # t - найкраща відповідь: V_A(p_k) <= V_A(p_t)
                if k != t:
                    row = np.zeros(self.m)
                    row[k], row[t] = a_gain[k], -a_gain[t]
                    A_ub.append(row)
                    b_ub.append(self.ua_u[t] - self.ua_u[k])
            A_ub.append(self.cost.copy())       # бюджет: Σ C_j p_j <= B
            b_ub.append(self.budget)
            res = linprog(c, A_ub=np.array(A_ub), b_ub=np.array(b_ub), bounds=[(0, 1)] * self.m, method='highs')
            if res.success:
                p = res.x
                rec = {'target': t, 'coverage': p, 'v_d': float(self.v_d(p)[t]), 'v_a': float(self.v_a(p)[t]),
                       'spent': float(self.cost @ p)}
                if best is None or rec['v_d'] > best['v_d'] + 1e-9:
                    best = rec
            else:
                rec = {'target': t, 'coverage': None, 'v_d': np.nan, 'v_a': np.nan, 'spent': np.nan}
            self.results_cache.append(rec)
        return {'coverage': np.round(best['coverage'], 4).tolist(), 'attacked_asset': int(best['target']),
                'defender_utility': round(best['v_d'], 4), 'attacker_utility': round(best['v_a'], 4),
                'budget_spent': round(best['spent'], 4)}


# === 3. [ЗМІНА C3] Візуалізація: виграш Захисника для кожної реакції Нападника (як у прототипі) + залежність від B ===
def plot_results(solver, result, budgets, values, path=None, b_star=None):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))
    labels = [f"Атака на {ASSETS[r['target']].split(':')[0]}" for r in solver.results_cache]
    vals = [r['v_d'] if not np.isnan(r['v_d']) else 0 for r in solver.results_cache]
    colors = ['#d95f02' if r['target'] == result['attacked_asset'] else '#2b5c8f' for r in solver.results_cache]
    bars = ax1.bar(labels, vals, color=colors, alpha=0.85, width=0.45)
    for r, bar in zip(solver.results_cache, bars):
        txt = "недосяжно\n(бюджету замало)" if np.isnan(r['v_d']) else f"{r['v_d']:.2f}"
        ax1.text(bar.get_x() + bar.get_width() / 2, min(bar.get_height(), 0) - 3, txt, ha='center', va='top',
                 fontsize=9, fontweight='bold')
    ax1.axhline(0, color='grey', lw=0.8, ls='--')
    ax1.set_ylim(min(UD_U) * 1.15, 10)
    ax1.set_title("Виграш Захисника для кожної реакції Нападника\n(помаранчевий - рівновага Штакельберга)",
                  fontsize=11, fontweight='bold')
    ax1.set_ylabel("V_D, у.о.")
    ax1.grid(axis='y', ls='--', alpha=0.5)
    ax2.plot(budgets, values, color='#2b5c8f', lw=2)
    ax2.axvline(BUDGET, color='#d95f02', ls='--', lw=1.5, label=f"B варіанта = {BUDGET:g}")
    ax2.plot([BUDGET], [result['defender_utility']], 'o', color='#d95f02', ms=8)
    if b_star is not None:  # поріг, з якого Нападник переходить на дешевший актив A2
        ax2.axvline(b_star, color='green', ls=':', lw=1.5, label=f"B* = {b_star:.1f}: атака переходить на A2")
    ax2.set_title("Оптимальний виграш Захисника залежно від бюджету", fontsize=11, fontweight='bold')
    ax2.set_xlabel("Бюджет B, у.о.")
    ax2.set_ylabel("V_D у рівновазі, у.о.")
    ax2.grid(ls='--', alpha=0.5)
    ax2.legend(fontsize=9, loc='lower right')
    fig.suptitle(f"Варіант 17: p* = {result['coverage']}, атакується {ASSETS[result['attacked_asset']]}",
                 fontsize=12, fontweight='bold')
    plt.tight_layout()
    if path:
        fig.savefig(path, dpi=130, bbox_inches='tight')
        plt.close(fig)
    else:
        plt.show()


def switch_budget(ua_c=UA_C, cost=COST, step=0.5, tol=1e-4):
    """Найменший бюджет, з якого в рівновазі атакується A2 (скан із кроком step, далі бісекція).
    Повертає 0, якщо A2 атакується вже без захисту, і None, якщо такого бюджету немає."""
    budgets = np.arange(0.0, float(np.sum(cost)) + step, step)
    hits = [b for b in budgets if solve_variant(b, ua_c=ua_c, cost=cost)[1]['attacked_asset'] == 1]
    if not hits:
        return None
    hi = hits[0]
    lo = max(hi - step, 0.0)
    if lo == hi:
        return 0.0
    while hi - lo > tol:
        mid = (lo + hi) / 2
        if solve_variant(mid, ua_c=ua_c, cost=cost)[1]['attacked_asset'] == 1:
            hi = mid
        else:
            lo = mid
    return hi


def solve_variant(budget=BUDGET, ud_c=UD_C, ua_c=UA_C, cost=COST):
    """[ЗМІНА C4] розв'язок варіанта однією функцією (для тестів, розгортки і звіту)."""
    solver = SecurityGameSolver(ud_c, UD_U, ua_c, UA_U, cost, budget)
    return solver, solver.solve_and_collect()


if __name__ == "__main__":
    solver, result = solve_variant()
    print("Оптимальне покриття p*:", result['coverage'], "| атакується:", ASSETS[result['attacked_asset']])
    print("V_D =", result['defender_utility'], "| V_A =", result['attacker_utility'], "| витрачено:", result['budget_spent'])
    budgets = np.linspace(0, 200, 401)
    plot_results(solver, result, budgets, [solve_variant(b)[1]['defender_utility'] for b in budgets])
