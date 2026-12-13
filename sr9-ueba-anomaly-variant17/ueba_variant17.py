# Основа (клас UEBADetector: Isolation Forest за числовими метриками сесії + марковська матриця переходів між
# командами + комплексний бал ризику): прототип Пасічника Романа Мирославовича з навчальних матеріалів курсу ЗУНУ
# (Prakt_10_General+.pdf, див. original/ueba_original.py). Формалізація (пороги s >= 0,60 і P < 0,05) і дані
# варіанта 17 - з Prakt_10_1_Var+.pdf.
# Адаптація для варіанта 17 (зміни C1-C6): Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026.
# Самостійна робота, індивідуальне завдання 9: виявлення атипової поведінки зловмисника після проникнення.
#
# Відмінності від прототипу позначено коментарями [ВАРІАНТ], [ПРИПУЩЕННЯ] або [ЗМІНА]; див. CHANGES.md.
import numpy as np
from sklearn.ensemble import IsolationForest
import matplotlib.pyplot as plt

# ==========================================
# 0. ДАНІ ВАРІАНТА 17 (Prakt_10_1_Var+.pdf, рядок 17)   [ВАРІАНТ]
# ==========================================
X_TEST = [770000, 36, 1400]                                    # [трафік, кількість IP, тривалість, с]
SEQ_TEST = ["login", "qwinsta", "psexec", "mimikatz", "exfil"]
TABLE_SUSPICIOUS = [("psexec", "mimikatz"), ("mimikatz", "exfil")]   # аномальні переходи, вказані в таблиці
# Контрольна легітимна сесія (таблиця варіантів, рядок 4) - для перевірки відсутності хибної тривоги
X_LEGIT = [5100, 2, 27000]
SEQ_LEGIT = ["login", "git_pull", "code_editor", "build", "logout"]

# [ЗМІНА C1] параметри моделі за формалізацією варіанта (у прототипі - «зашиті» в код, частково інші)
W_VECTOR = 50.0        # вага числової аномалії
W_STEP = 25.0          # вага кожного атипового переходу
P_THRESHOLD = 0.05     # атиповий перехід: P(s_{i+1} | s_i) < 0,05 (у прототипі 0,01)
S_THRESHOLD = 0.60     # числова аномалія: s(X, n) >= 0,60, де s = -score_samples (у прототипі - predict == -1)
RISK_ALARM = 50.0      # сесія атипова, якщо Risk Score >= 50
P_UNKNOWN = 1e-4       # ймовірність переходу, якого немає в навчальній матриці (як у прототипі)
SEED = 17

# [ПРИПУЩЕННЯ] Навчальні дані. Числові метрики - той самий розподіл, що в прототипі, але з фіксованим зерном.
# Послідовності: у прототипі лише маршрут розробника, тоді будь-яка інша команда (включно з qwinsta) - атипова.
# Таблиця варіанта вважає атиповими лише psexec -> mimikatz і mimikatz -> exfil, тобто навчальний профіль містить
# адміністративні сесії з qwinsta і psexec (обидві - штатні утиліти адміністратора Windows). Тому до 80 сесій
# розробника додано 20 сесій адміністратора (частка 20 %; вплив частки - sensitivity.py).
DEV_ROUTE = ["login", "git_pull", "code_editor", "build", "logout"]
ADMIN_ROUTE = ["login", "qwinsta", "psexec", "logout"]
N_SESSIONS, ADMIN_SHARE = 100, 0.20


def make_training(seed=SEED, admin_share=ADMIN_SHARE, n=N_SESSIONS):
    rng = np.random.default_rng(seed)
    metrics = rng.normal(loc=[5000, 2, 28000], scale=[1000, 1, 3000], size=(n, 3))
    n_admin = int(round(n * admin_share))
    commands = [DEV_ROUTE for _ in range(n - n_admin)] + [ADMIN_ROUTE for _ in range(n_admin)]
    return metrics, commands


class UEBADetector:
    def __init__(self, contamination=0.05, p_threshold=P_THRESHOLD, s_threshold=S_THRESHOLD):
        # Алгоритм Isolation Forest для багатовимірних векторів ознак
        self.iso_forest = IsolationForest(contamination=contamination, random_state=42)
        # Матриця марковських переходів між командами (простий приклад)
        self.transition_matrix = {}
        self.is_trained = False
        self.p_threshold, self.s_threshold = p_threshold, s_threshold
        self.train_scores = None

    def train_baseline(self, feature_vectors, command_sequences, verbose=True):
        """
        Навчання профілю на легітимній поведінці
        feature_vectors: np.array [N, D] - числові метрики (обсяг даних, к-сть з'єднань, час)
        command_sequences: list of lists - послідовності системних команд
        """
        # 1. Навчання Isolation Forest
        self.iso_forest.fit(feature_vectors)
        self.train_scores = -self.iso_forest.score_samples(feature_vectors)   # [ЗМІНА C4] s(X, n) навчальних сесій

        # 2. Побудова Марковської матриці переходів для команд
        transitions = {}
        for seq in command_sequences:
            for i in range(len(seq) - 1):
                cmd_curr, cmd_next = seq[i], seq[i+1]
                if cmd_curr not in transitions:
                    transitions[cmd_curr] = {}
                transitions[cmd_curr][cmd_next] = transitions[cmd_curr].get(cmd_next, 0) + 1

        # Нормалізація ймовірностей
        self.transition_matrix = {}
        for cmd_curr, next_dict in transitions.items():
            total = sum(next_dict.values())
            self.transition_matrix[cmd_curr] = {k: v / total for k, v in next_dict.items()}

        self.is_trained = True
        if verbose:
            print("Базовий профіль легітимної поведінки успішно сформовано.")

    def evaluate_behavior(self, current_vector, command_sequence):
        """
        Оцінка поточного сеансу користувача на атиповість
        """
        if not self.is_trained:
            raise ValueError("Модель не навчена!")

        # 1. Оцінка векторних метрик (Isolation Forest)
        vector_anomaly_score = self.iso_forest.score_samples([current_vector])[0]  # Негативні значення = аномалія
        s_value = -vector_anomaly_score                                            # [ЗМІНА C2] s(X, n) з методички
        is_vector_anomaly = s_value >= self.s_threshold                            # [ЗМІНА C2] критерій варіанта
        predict_anomaly = self.iso_forest.predict([current_vector])[0] == -1       # критерій прототипу (для порівняння)

        # 2. Оцінка атиповості послідовності дій (Марковські переходи)
        sequence_prob = 1.0
        anomalous_transitions = []
        steps = []                                                                 # [ЗМІНА C4] усі переходи з P

        for i in range(len(command_sequence) - 1):
            c_curr, c_next = command_sequence[i], command_sequence[i+1]
            prob = self.transition_matrix.get(c_curr, {}).get(c_next, P_UNKNOWN)  # 1e-4 для невідомих переходів
            sequence_prob *= prob
            steps.append((c_curr, c_next, prob))
            if prob < self.p_threshold:                                            # [ЗМІНА C2] 0,05 замість 0,01
                anomalous_transitions.append((c_curr, c_next))

        # 3. Комплексна оцінка ризику
        risk_score = 0.0
        if is_vector_anomaly:
            risk_score += W_VECTOR
        if len(anomalous_transitions) > 0:
            risk_score += len(anomalous_transitions) * W_STEP

        return {
            "risk_score": min(risk_score, 100.0),
            "risk_uncapped": risk_score,                                           # [ЗМІНА C4]
            "is_anomaly": risk_score >= RISK_ALARM,
            "vector_score": vector_anomaly_score,
            "s_value": s_value, "is_vector_anomaly": bool(is_vector_anomaly),      # [ЗМІНА C4]
            "predict_anomaly": bool(predict_anomaly),
            "sequence_likelihood": sequence_prob,                                  # [ЗМІНА C4] L(S) у прототипі не повертався
            "steps": steps,
            "suspicious_steps": anomalous_transitions
        }


def build_detector(seed=SEED, admin_share=ADMIN_SHARE, verbose=False):
    """[ЗМІНА C3] навчений детектор варіанта (відтворюваний: фіксоване зерно)."""
    metrics, commands = make_training(seed, admin_share)
    det = UEBADetector()
    det.train_baseline(metrics, commands, verbose=verbose)
    return det


# [ЗМІНА C5] візуалізація: s(X, n) навчальних і тестових сесій + ймовірності переходів тестової послідовності
def plot_results(det, res, res_legit, path=None):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5), gridspec_kw={'width_ratios': [1, 1.25]})
    ax1.hist(det.train_scores, bins=15, color='#2b5c8f', alpha=0.75, label='навчальні сесії (норма)')
    ax1.axvline(S_THRESHOLD, color='black', ls='--', lw=1.5, label=f'поріг s = {S_THRESHOLD:.2f}')
    ax1.axvline(res_legit['s_value'], color='green', lw=2.5, label=f"контрольна легітимна: s = {res_legit['s_value']:.3f}")
    ax1.axvline(res['s_value'], color='#d62728', lw=2.5, label=f"варіант 17: s = {res['s_value']:.3f}")
    ax1.set_xlabel('Оцінка аномальності Isolation Forest s(X, n)')
    ax1.set_ylabel('Кількість сесій')
    ax1.set_title('Числові метрики сесії', fontweight='bold')
    ax1.legend(fontsize=8.5, loc='upper center')
    ax1.grid(ls='--', alpha=0.4)
    labels = [f"{a}\n→ {b}" for a, b, _ in res['steps']]
    probs = [p for _, _, p in res['steps']]
    colors = ['#d62728' if p < P_THRESHOLD else '#2ca02c' for p in probs]
    bars = ax2.bar(labels, probs, color=colors, alpha=0.85)
    ax2.set_yscale('log')
    ax2.set_ylim(5e-5, 3)
    ax2.axhline(P_THRESHOLD, color='black', ls='--', lw=1.5, label=f'поріг P = {P_THRESHOLD}')
    for bar, p in zip(bars, probs):
        txt = 'немає в\nпрофілі' if p == P_UNKNOWN else f'{p:.2f}'
        ax2.text(bar.get_x() + bar.get_width() / 2, p * 1.3, txt, ha='center', va='bottom', fontsize=9, fontweight='bold')
    ax2.set_ylabel(r'$P(s_{i+1} \mid s_i)$, лог. шкала')
    ax2.set_title('Переходи тестової послідовності (червоні - атипові)', fontweight='bold')
    ax2.legend(fontsize=9, loc='upper right')
    ax2.grid(axis='y', ls='--', alpha=0.4)
    fig.suptitle(f"Варіант 17: Risk Score = {res['risk_score']:.0f}/100 "
                 f"({W_VECTOR:.0f} за метрики + {len(res['suspicious_steps'])} × {W_STEP:.0f} за переходи), "
                 f"сесія {'АТИПОВА' if res['is_anomaly'] else 'типова'}", fontsize=12, fontweight='bold')
    plt.tight_layout()
    if path:
        fig.savefig(path, dpi=130, bbox_inches='tight')
        plt.close(fig)
    else:
        plt.show()


if __name__ == "__main__":
    detector = build_detector(verbose=True)
    res_legit = detector.evaluate_behavior(X_LEGIT, SEQ_LEGIT)
    print("\n[Контроль - легітимна сесія (рядок 4 таблиці)]")
    print(f"Рівень ризику: {res_legit['risk_score']}/100 | Аномалія: {res_legit['is_anomaly']} | s = {res_legit['s_value']:.3f}")
    res = detector.evaluate_behavior(X_TEST, SEQ_TEST)
    print("\n[Варіант 17 - сесія після проникнення]")
    print(f"Рівень ризику: {res['risk_score']}/100 | Аномалія: {res['is_anomaly']} | s = {res['s_value']:.3f}")
    print(f"Підозрілі переходи дій: {res['suspicious_steps']}")
    plot_results(detector, res, res_legit)
