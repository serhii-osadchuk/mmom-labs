# Автор прототипу: Пасічник Роман Мирославович, навчальні матеріали курсу ЗУНУ (використано в навчальних цілях).
# Прототип викладача: Prakt_9_3General+.pdf («Практичне заняття 8. Марковський процес прийняття рішень (MDP) та роль
# коефіцієнта дисконтування»; самостійна робота, індивідуальне завдання 8): сценарний марковський прогноз розподілу
# ймовірностей станів на 5 кроків. Перенесено з PDF БЕЗ змін логіки (у PDF лістинг наведено двічі - взято перший
# примірник, другий ідентичний; див. ../CHANGES.md, група A).
import matplotlib.pyplot as plt
import numpy as np

# 1. Визначення станів системи та параметрів
states = ['S_1', 'S_2', 'S_3', 'S_4']
n_steps = 5

# Початкові вектори розподілу ймовірностей станів P^(0) для 3 сценаріїв (сума = 1.0)
P_initial = {
    'Песимістичний': np.array([0.40, 0.30, 0.20, 0.10]),
    'Базовий':       np.array([0.35, 0.35, 0.20, 0.10]),
    'Оптимістичний': np.array([0.20, 0.30, 0.30, 0.20])
}

# Стохастичні матриці перехідних ймовірностей P (сума рядків = 1.0)
transition_matrices = {

    'Песимістичний': np.array([
        [0.50, 0.30, 0.10, 0.10],
        [0.20, 0.50, 0.20, 0.10],
        [0.10, 0.30, 0.40, 0.20],
        [0.05, 0.15, 0.30, 0.50]
    ]),
    'Базовий': np.array([
        [0.70, 0.20, 0.05, 0.05],
        [0.10, 0.70, 0.10, 0.10],
        [0.05, 0.15, 0.60, 0.20],
        [0.10, 0.10, 0.20, 0.60]
    ]),
    'Оптимістичний': np.array([
        [0.80, 0.15, 0.03, 0.02],
        [0.05, 0.80, 0.10, 0.05],
        [0.02, 0.08, 0.80, 0.10],
        [0.01, 0.04, 0.15, 0.80]
    ])
}

# 2. Ітераційний розрахунок динаміки розподілу станів на 5 кроків уперед
dynamics_results = {}
for scenario, P0 in P_initial.items():
    P = transition_matrices[scenario]
    history = [P0]
    current_P = P0
    for step in range(1, n_steps + 1):
        current_P = np.dot(current_P, P)
        history.append(current_P)
    dynamics_results[scenario] = history

# 3. Вивід результатів моделювання на консоль для кожного сценарію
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

print("=" * 80)
print("\n[INFO] Генерація окремих графіків динаміки для кожного сценарію...")

# 4. Візуалізація: побудова окремого графіку для кожного сценарію
steps_range = np.arange(n_steps + 1)
state_styles = [
    {'color': '#1f77b4', 'marker': 'o'},
    {'color': '#ff7f0e', 'marker': 's'},
    {'color': '#2ca02c', 'marker': '^'},
    {'color': '#d62728', 'marker': 'd'}
]

for scenario, history in dynamics_results.items():
    plt.figure(figsize=(9, 5), dpi=150)
    ax = plt.gca()
    ax.set_facecolor('#f8f9fa')
    plt.grid(True, linestyle='--', alpha=0.6, zorder=0)

    for i, state_name in enumerate(states):
        state_values = [step_probs[i] for step_probs in history]
        plt.plot(steps_range, state_values,
                 label=f'Стан {state_name}',
                 color=state_styles[i]['color'],
                 marker=state_styles[i]['marker'],
                 linewidth=2,
                 markersize=7,
                 zorder=3)

    plt.title(f'Динаміка ймовірностей станів: Сценарій "{scenario}"', fontsize=13, pad=12)
    plt.xlabel('Часові кроки (t)', fontsize=11, labelpad=8)
    plt.ylabel('Ймовірність перебування ($p_i$)', fontsize=11, labelpad=8)

    plt.xticks(steps_range, [f"t={t}" for t in steps_range], fontsize=10)
    plt.yticks(np.arange(0.0, 1.1, 0.2), fontsize=10)
    plt.ylim(-0.05, 1.05)

    plt.legend(loc='center left', bbox_to_anchor=(1, 0.5), fontsize=10, framealpha=0.9)
    plt.tight_layout()

    # Збереження кожного графіку у файл
    filename = f"markov_dynamics_{scenario.lower()}.png"
    plt.savefig(filename, dpi=300)
    print(f"[ЗБЕРЕЖЕНО] Графік для сценарію '{scenario}' записано у файл '{filename}'")

plt.show()
