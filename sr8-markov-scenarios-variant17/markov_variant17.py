# Основа (ітераційний прогноз P^(t) = P^(t-1)·P, консольні таблиці і графіки динаміки по станах для трьох сценаріїв):
# прототип Пасічника Романа Мирославовича з навчальних матеріалів курсу ЗУНУ (Prakt_9_3General+.pdf,
# див. original/markov_original.py). Дані варіанта - Prakt_9_3_1_Var+.pdf, варіант 17.
# Адаптація для варіанта 17 (зміни C1-C6): Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026.
# Самостійна робота, індивідуальне завдання 8: сценарний марковський прогноз розподілу ймовірностей станів.
#
# Відмінності від прототипу позначено коментарями [ВАРІАНТ] або [ЗМІНА]; див. CHANGES.md.
import os

import matplotlib.pyplot as plt
import numpy as np

# 1. Визначення станів системи та параметрів
states = ['S_1', 'S_2', 'S_3', 'S_4']
n_steps = 5

# [ВАРІАНТ] Варіант 17 задає ОДИН початковий вектор P^(0) для всіх трьох сценаріїв (у прототипі - різні)
P0_VARIANT = np.array([0.50, 0.20, 0.20, 0.10])
P_initial = {
    'Песимістичний': P0_VARIANT,
    'Базовий':       P0_VARIANT,
    'Оптимістичний': P0_VARIANT
}

# [ВАРІАНТ] Стохастичні матриці перехідних ймовірностей P варіанта 17 (сума рядків = 1.0)
transition_matrices = {
    'Песимістичний': np.array([
        [0.53, 0.27, 0.10, 0.10],
        [0.17, 0.53, 0.20, 0.10],
        [0.11, 0.29, 0.40, 0.20],
        [0.08, 0.12, 0.35, 0.45]
    ]),
    'Базовий': np.array([
        [0.69, 0.21, 0.05, 0.05],
        [0.09, 0.71, 0.10, 0.10],
        [0.05, 0.15, 0.60, 0.20],
        [0.11, 0.09, 0.20, 0.60]
    ]),
    'Оптимістичний': np.array([
        [0.81, 0.14, 0.03, 0.02],
        [0.05, 0.80, 0.10, 0.05],
        [0.02, 0.06, 0.82, 0.10],
        [0.01, 0.04, 0.10, 0.85]
    ])
}
SCENARIO_EN = {'Песимістичний': 'pessimistic', 'Базовий': 'base', 'Оптимістичний': 'optimistic'}


# [ЗМІНА C2] перевірка вхідних даних: P^(0) і рядки P - розподіли ймовірностей
def validate(P0, P):
    if np.any(P0 < 0) or not np.isclose(P0.sum(), 1.0):
        raise ValueError("P^(0) має бути розподілом ймовірностей (p_i >= 0, сума = 1)")
    if np.any(P < 0) or not np.allclose(P.sum(axis=1), 1.0):
        raise ValueError("Матриця P має бути стохастичною (p_ij >= 0, сума кожного рядка = 1)")


# [ЗМІНА C3] цикл прототипу винесено у функцію (той самий алгоритм)
def forecast(P0, P, steps=n_steps):
    validate(P0, P)
    history = [P0]
    current_P = P0
    for step in range(1, steps + 1):
        current_P = np.dot(current_P, P)
        history.append(current_P)
    return np.array(history)


# [ЗМІНА C4] стаціонарний розподіл π = π·P, Σπ = 1, і швидкість збіжності (модуль другого власного числа |λ2|)
def stationary(P):
    n = P.shape[0]
    A = np.vstack([P.T - np.eye(n), np.ones(n)])
    b = np.zeros(n + 1)
    b[-1] = 1.0
    return np.linalg.lstsq(A, b, rcond=None)[0]


def second_eigenvalue(P):
    return float(np.sort(np.abs(np.linalg.eigvals(P)))[-2])


def steps_to_stationary(P0, P, eps=0.01, max_steps=500):
    """Найменше t, з якого відстань ||P^(t) - π||_1 < eps."""
    pi = stationary(P)
    p = P0.copy()
    for t in range(max_steps + 1):
        if np.abs(p - pi).sum() < eps:
            return t
        p = p @ P
    return None


# 2. Ітераційний розрахунок динаміки розподілу станів на 5 кроків уперед
dynamics_results = {scenario: list(forecast(P0, transition_matrices[scenario]))
                    for scenario, P0 in P_initial.items()}

state_styles = [
    {'color': '#1f77b4', 'marker': 'o'},
    {'color': '#ff7f0e', 'marker': 's'},
    {'color': '#2ca02c', 'marker': '^'},
    {'color': '#d62728', 'marker': 'd'}
]


# [ЗМІНА C5] зведений графік для звіту: три сценарії поруч, пунктир - стаціонарний розподіл
def plot_comparison(results=dynamics_results, path=None):
    steps_range = np.arange(n_steps + 1)
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.6), sharey=True)
    for ax, (scenario, history) in zip(axes, results.items()):
        pi = stationary(transition_matrices[scenario])
        ax.set_facecolor('#f8f9fa')
        ax.grid(True, linestyle='--', alpha=0.6, zorder=0)
        for i, state_name in enumerate(states):
            ax.plot(steps_range, [p[i] for p in history], label=f'Стан {state_name}', color=state_styles[i]['color'],
                    marker=state_styles[i]['marker'], linewidth=2, markersize=6, zorder=3)
            ax.axhline(pi[i], color=state_styles[i]['color'], linestyle=':', linewidth=1.2, alpha=0.8)
        ax.set_title(f'Сценарій "{scenario}"', fontsize=12)
        ax.set_xticks(steps_range, [f"t={t}" for t in steps_range])
        ax.set_xlabel('Часові кроки (t)')
        ax.set_ylim(0, 0.6)
    axes[0].set_ylabel('Ймовірність перебування ($p_i$)')
    axes[-1].legend(loc='center left', bbox_to_anchor=(1, 0.5), fontsize=10)
    fig.suptitle('Варіант 17: динаміка ймовірностей станів, P(0) = [0.50, 0.20, 0.20, 0.10] '
                 '(пунктир - стаціонарний розподіл)', fontsize=12, fontweight='bold')
    plt.tight_layout()
    if path:
        fig.savefig(path, dpi=130, bbox_inches='tight')
        plt.close(fig)
    return fig


if __name__ == "__main__":
    # 3. Вивід результатів моделювання на консоль для кожного сценарію (як у прототипі)
    print("=" * 80)
    print(f"{'МАРКІВСЬКИЙ ПРОГНОЗ РОЗПОДІЛУ ЙМОВІРНОСТЕЙ СТАНІВ ЗА СЦЕНАРІЯМИ':^80}")
    print("=" * 80)
    for scenario, history in dynamics_results.items():
        print(f"\n[Сценарій: {scenario}]")
        header = f"{'Крок (t)':<10} | " + " | ".join([f"{s:>8}" for s in states])
        print(header)
        print("-" * 55)
        for t, p_vec in enumerate(history):
            vals_str = " | ".join([f"{val:8.4f}" for val in p_vec])
            print(f"t = {t:<7} | {vals_str}")
        pi = stationary(transition_matrices[scenario])
        print(f"{'π (стац.)':<10} | " + " | ".join([f"{val:8.4f}" for val in pi]))
    print("=" * 80)

    # 4. Візуалізація: окремий графік для кожного сценарію (як у прототипі)
    steps_range = np.arange(n_steps + 1)
    for scenario, history in dynamics_results.items():
        plt.figure(figsize=(9, 5), dpi=150)
        ax = plt.gca()
        ax.set_facecolor('#f8f9fa')
        plt.grid(True, linestyle='--', alpha=0.6, zorder=0)
        for i, state_name in enumerate(states):
            state_values = [step_probs[i] for step_probs in history]
            plt.plot(steps_range, state_values, label=f'Стан {state_name}', color=state_styles[i]['color'],
                     marker=state_styles[i]['marker'], linewidth=2, markersize=7, zorder=3)
        plt.title(f'Динаміка ймовірностей станів: Сценарій "{scenario}" (варіант 17)', fontsize=13, pad=12)
        plt.xlabel('Часові кроки (t)', fontsize=11, labelpad=8)
        plt.ylabel('Ймовірність перебування ($p_i$)', fontsize=11, labelpad=8)
        plt.xticks(steps_range, [f"t={t}" for t in steps_range], fontsize=10)
        plt.yticks(np.arange(0.0, 1.1, 0.2), fontsize=10)
        plt.ylim(-0.05, 1.05)
        plt.legend(loc='center left', bbox_to_anchor=(1, 0.5), fontsize=10, framealpha=0.9)
        plt.tight_layout()
        # [ЗМІНА C6] латинська назва файлу замість кириличної
        filename = f"variant17_{SCENARIO_EN[scenario]}.png"
        plt.savefig(filename, dpi=150)
        print(f"[ЗБЕРЕЖЕНО] Графік для сценарію '{scenario}' записано у файл '{os.path.abspath(filename)}'")
    plot_comparison()
    plt.show()
