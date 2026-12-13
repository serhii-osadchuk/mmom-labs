# Автор прототипу: Пасічник Роман Мирославович, навчальні матеріали курсу ЗУНУ (використано в навчальних цілях).
# Прототип викладача: Prakt_9_2General+.pdf («Практичне заняття 7. Ігрова адаптивна модель кіберзахисту»; самостійна
# робота, індивідуальне завдання 7): оптимальна змішана стратегія лідера в біматричній грі Штакельберга (серія ЗЛП).
# Перенесено з PDF БЕЗ змін логіки. Виправлено лише артефакти копіювання (../CHANGES.md, група A): два рядкові
# літерали, розірвані переносом (підпис легенди в plot_leader_utilities і f-рядок print у __main__).
import numpy as np
from scipy.optimize import linprog
import matplotlib.pyplot as plt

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

    def plot_leader_utilities(self):
        """
        Будує окреме графічне вікно з розподілом виграшів лідера
        для кожної стратегії послідовника.
        """
        if not self.results_cache:
            self.solve_and_collect()

        strategies = [f"Послідовник (Дія {res['follower_strategy'] + 1})" for res in self.results_cache]
        utilities = [res['utility'] if not np.isnan(res['utility']) else 0 for res in self.results_cache]

        # Знаходимо оптимальну стратегію (глобальний максимум)
        best_idx = np.nanargmax([res['utility'] for res in self.results_cache])

        plt.figure(figsize=(9, 5))
        colors = ['#2b5c8f' if i != best_idx else '#d95f02' for i in range(len(strategies))]

        bars = plt.bar(strategies, utilities, color=colors, alpha=0.85, width=0.4)

        plt.axhline(0, color='grey', linewidth=0.8, linestyle='--')
        plt.title("Розподіл виграшів лідера для кожної стратегії послідовника", fontsize=12,
fontweight='bold', pad=12)
        plt.xlabel("Стратегії реакції послідовника", fontsize=10)
        plt.ylabel("Очікуваний виграш лідера", fontsize=10)
        plt.grid(axis='y', linestyle='--', alpha=0.5)

        # Додавання числових значень над стовпчиками
        for bar in bars:
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height + 0.05,
                     f"{height:.2f}",
                     ha='center', va='bottom', fontsize=9, fontweight='bold')

        # Легенда виділення оптимуму Штакельберга
        plt.legend(handles=[bars[best_idx]], labels=['Рівновага Штакельберга (Оптимум лідера)'], loc='upper right', fontsize=9)

        plt.tight_layout()
        plt.show()

# ==========================================
# ДЕМОНСТРАЦІЯ НАОЧНОГО ПРИКЛАДУ
# ==========================================
if __name__ == "__main__":
    # Матриці виграшів розміром 3x3 для наочності
    A = np.array([
        [4, 1, 2],
        [0, 5, 3],
        [3, 2, 6]
    ])

    B = np.array([
        [3, 1, 4],
        [2, 6, 1],
        [5, 2, 3]
    ])

    solver = StackelbergMixedVisualizerSolver(A, B)
    result = solver.solve_and_collect()

    print("=" * 65)

    print(f"{'РЕЗУЛЬТАТИ РОЗРАХУНКУ ГРИ ШТАКЕЛЬБЕРГА':^65}")
    print("=" * 65)
    print(f"Оптимальна змішана стратегія лідера (x): {result['optimal_mixed_strategy_leader']}")
    print(f"Максимальний очікуваний виграш лідера:     {result['optimal_utility_leader']}")
    print(f"Оптимальна реакція послідовника (j):       {result['follower_best_response'] + 1}")
    print("=" * 65)

    # Виклик графічного вікна
    solver.plot_leader_utilities()
