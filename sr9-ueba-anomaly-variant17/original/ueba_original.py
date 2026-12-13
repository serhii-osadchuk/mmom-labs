# Автор прототипу: Пасічник Роман Мирославович, навчальні матеріали курсу ЗУНУ (використано в навчальних цілях).
# Прототип викладача: Prakt_10_General+.pdf («Практичне заняття 10. Кібернетична модель виявлення атипової поведінки
# зловмисника після проникнення в обчислювальну систему»; самостійна робота, індивідуальне завдання 9): UEBA-детектор
# (Isolation Forest за числовими метриками сесії + марковські переходи між командами).
# Перенесено з PDF БЕЗ змін логіки. Виправлено лише артефакти копіювання (../CHANGES.md, група A): два коментарі і
# f-рядок print, розірвані переносом, та перенесений аргумент size=(100, 3).
import numpy as np
from sklearn.ensemble import IsolationForest

class UEBADetector:
    def __init__(self, contamination=0.05):
        # Алгоритм Isolation Forest для багатовимірних векторів ознак
        self.iso_forest = IsolationForest(contamination=contamination, random_state=42)
        # Матриця марковських переходів між командами (простий приклад)

        self.transition_matrix = {}
        self.is_trained = False

    def train_baseline(self, feature_vectors, command_sequences):
        """
        Навчання профілю на легітимній поведінці
        feature_vectors: np.array [N, D] - числові метрики (обсяг даних, к-сть з'єднань, час)
        command_sequences: list of lists - послідовності системних команд
        """
        # 1. Навчання Isolation Forest
        self.iso_forest.fit(feature_vectors)

        # 2. Побудова Марковської матриці переходів для команд
        transitions = {}
        for seq in command_sequences:
            for i in range(len(seq) - 1):
                cmd_curr, cmd_next = seq[i], seq[i+1]
                if cmd_curr not in transitions:
                    transitions[cmd_curr] = {}
                transitions[cmd_curr][cmd_next] = transitions[cmd_curr].get(cmd_next, 0) + 1

        # Нормалізація ймовірностей
        for cmd_curr, next_dict in transitions.items():
            total = sum(next_dict.values())
            self.transition_matrix[cmd_curr] = {k: v / total for k, v in next_dict.items()}

        self.is_trained = True
        print("Базовий профіль легітимної поведінки успішно сформовано.")

    def evaluate_behavior(self, current_vector, command_sequence):
        """
        Оцінка поточного сеансу користувача на атиповість
        """
        if not self.is_trained:
            raise ValueError("Модель не навчена!")

        # 1. Оцінка векторних метрик (Isolation Forest)
        vector_anomaly_score = self.iso_forest.score_samples([current_vector])[0]  # Негативні значення = аномалія
        is_vector_anomaly = self.iso_forest.predict([current_vector])[0] == -1

        # 2. Оцінка атиповості послідовності дій (Марковські переходи)
        sequence_prob = 1.0
        anomalous_transitions = []

        for i in range(len(command_sequence) - 1):
            c_curr, c_next = command_sequence[i], command_sequence[i+1]
            prob = self.transition_matrix.get(c_curr, {}).get(c_next, 1e-4) # 1e-4 для невідомих переходів
            sequence_prob *= prob
            if prob < 0.01:
                anomalous_transitions.append((c_curr, c_next))

        # 3. Комплексна оцінка ризику

        risk_score = 0.0
        if is_vector_anomaly:
            risk_score += 50.0
        if len(anomalous_transitions) > 0:
            risk_score += len(anomalous_transitions) * 25.0

        return {
            "risk_score": min(risk_score, 100.0),
            "is_anomaly": risk_score >= 50.0,
            "vector_score": vector_anomaly_score,
            "suspicious_steps": anomalous_transitions
        }

# --- ПРИКЛАД ЕКСПЕРИМЕНТУ ---
if __name__ == "__main__":
    # Симуляція нормальної поведінки (100 сесій)
    # Метрики: [обсяг_Б, ксть_IP, тривалість_сек]
    normal_metrics = np.random.normal(loc=[5000, 2, 28000], scale=[1000, 1, 3000], size=(100, 3))
    normal_commands = [
        ["login", "git_pull", "code_editor", "build", "logout"]
        for _ in range(100)
    ]

    detector = UEBADetector()
    detector.train_baseline(normal_metrics, normal_commands)

    # Тест 1: Легітимна сесія
    test_legit_vector = [5200, 2, 27500]
    test_legit_cmds = ["login", "git_pull", "code_editor", "logout"]
    res_legit = detector.evaluate_behavior(test_legit_vector, test_legit_cmds)

    print("\n[Тест 1 - Легітимний користувач]")
    print(f"Рівень ризику: {res_legit['risk_score']}/100 | Аномалія: {res_legit['is_anomaly']}")

    # Тест 2: Поведінка зловмисника після проникнення (Lateral Movement / Data Exfiltration)
    # Збіг: великий вихідний трафік, багато нових IP, нетипові команди
    test_attacker_vector = [850000, 45, 1200]  # Масоване сканування та витік даних
    test_attacker_cmds = ["login", "whoami", "net_group", "psexec", "mimikatz"]
    res_attacker = detector.evaluate_behavior(test_attacker_vector, test_attacker_cmds)

    print("\n[Тест 2 - Зловмисник після проникнення]")
    print(f"Рівень ризику: {res_attacker['risk_score']}/100 | Аномалія: {res_attacker['is_anomaly']}")
    print(f"Підозрілі переходи дій: {res_attacker['suspicious_steps']}")
