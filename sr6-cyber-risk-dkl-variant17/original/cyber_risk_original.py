# Автор прототипу: Пасічник Роман Мирославович, навчальні матеріали курсу ЗУНУ (використано в навчальних цілях).
# Прототип викладача: Prakt_9_1General+.pdf («Практичне заняття 9_1. Кількісне оцінювання кіберзагрози»;
# самостійна робота, індивідуальне завдання 6): двофакторна модель кіберризику з дивергенцією Кульбака-Лейблера.
# Перенесено з PDF БЕЗ змін: код компілюється як є (перенесені рядки опинились усередині дужок або є коментарями);
# прибрано лише кінцеві пробіли та зайві порожні рядки.
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import entropy
import os

class TwoFactorCyberRiskEvaluator:
    """
    Модуль оцінки зведеного та часткових кіберризиків для 2-факторних загроз
    із врахуванням дивергенції Кульбака-Лейблера (D_KL).
    """
    def __init__(self, scale_factor: float = 2.0):#ввід значення коефіцієнта чутливості до аномалій
        self.scale_factor = scale_factor  # Коефіцієнт чутливості до аномалій

    def calculate_dkl_factor(self, p_observed: list, q_baseline: list) -> tuple: #обчислення значення метрики
                                                                                                                                      #Кульбака
        P = np.array(p_observed, dtype=float) #спостережені значення показників телеметрії
        Q = np.array(q_baseline, dtype=float) #нормативні значення показників телеметрії

        # Згладжування Лапласа для запобігання діленню на нуль

        eps = 1e-9
        P = np.clip(P, eps, 1.0)
        Q = np.clip(Q, eps, 1.0)
        P /= np.sum(P)
        Q /= np.sum(Q)

        # Обчислення D_KL у бітах (base=2)
        dkl_val = entropy(P, Q, base=2)
        dkl_factor = 1.0 + min(dkl_val / self.scale_factor, 1.0)
        return float(dkl_factor), float(dkl_val)

    def evaluate_and_report(self, threats_data: list, filename: str = "two_factor_risk_report.png", dpi: int =
300):
        total_system_risk = 0.0
        n_threats = len(threats_data)
        fig, axes = plt.subplots(1, n_threats, figsize=(13, 5), sharey=True)
        if n_threats == 1:
            axes = [axes]

        print("=" * 70)
        print(f"{'АНАЛІЗ ЗВЕДЕНОГО ТА ЧАСТКОВИХ КІБЕРРИЗИКІВ (D_KL МОДЕЛЬ)':^70}")
        print("=" * 70)

        categories = ['Норма 1 (Low)', 'Норма 2 (Med)', 'Аномалія (High)']

        for idx, threat in enumerate(threats_data):
           # задіювання вхідних параметрів по факторах
            name = threat['name']
            p_base = threat['p_base']
            impact = threat['impact_usd']
            cvss = threat['cvss_score']

            Q = threat['baseline_distribution']
            P = threat['observed_distribution']

            # 1. Фактор телеметричної аномалії через D_KL
            d_factor, dkl_val = self.calculate_dkl_factor(P, Q)

            # 2. Динамічна ймовірність (Фактор 1)
            p_dynamic = min(p_base * d_factor, 1.0)

            # 3. Фактор технічної вразливості (Фактор 2)
            v_factor = cvss / 10.0

            # 4. Розрахунок часткового ризику
            risk_k = p_dynamic * impact * v_factor
            total_system_risk += risk_k

            # Консольний вивід
            print(f"\n[Вектор загрози]: {name}")
            print(f"  • Апріорна ймовірність (p_base):      {p_base}")
            print(f"  • Дивергенція Кульбака (D_KL):        {dkl_val:.4f} біт")
            print(f"  • Коефіцієнт аномальності (D_factor): {d_factor:.4f}")
            print(f"  • Динамічна ймовірність (p_dynamic):  {p_dynamic:.4f}")
            print(f"  • Фактор вразливості (CVSS/10):       {v_factor:.2f}")
            print(f"  • Потенційний збиток (Impact):        {impact} USD")

            print(f"  • РОЗРАХОВАНИЙ ЧАСТКОВИЙ РИЗИК:       {risk_k:.2f} USD")

            # Побудова графіка розподілів
            ax = axes[idx]
            x = np.arange(len(categories))
            width = 0.35

            ax.bar(x - width/2, Q, width, label='Еталон Q (Норма)', color='#2b5c8f', alpha=0.85)
            ax.bar(x + width/2, P, width, label='Поточне P (Аномалія)', color='#d95f02', alpha=0.85)

            ax.set_title(f"{name}\n$D_{{KL}} = {dkl_val:.4f}$ біт", fontsize=11, fontweight='bold')
            ax.set_xlabel("Стани телеметрії", fontsize=9)
            ax.set_ylabel("Ймовірність $p(x)$", fontsize=9)
            ax.set_xticks(x)
            ax.set_xticklabels(categories, fontsize=8)
            ax.set_ylim(0, 1.0)
            ax.legend(loc='upper right', fontsize=8)
            ax.grid(axis='y', linestyle='--', alpha=0.5)

            text_str = f"p_base: {p_base}\nCVSS: {cvss}\nRisk: ${risk_k:.2f}"
            props = dict(boxstyle='round', facecolor='wheat', alpha=0.4)
            ax.text(0.03, 0.95, text_str, transform=ax.transAxes, fontsize=8,
                    verticalalignment='top', bbox=props)

        print("\n" + "-" * 70)
        print(f"СУКУПНИЙ (ЗВЕДЕНИЙ) СИСТЕМНИЙ КІБЕРРИЗИК: {total_system_risk:.2f} USD")
        print("=" * 70)

        plt.suptitle(f"Зведений аналіз кіберризиків (Сукупний ризик: ${total_system_risk:.2f})", fontsize=13,
fontweight='bold', y=1.02)
        plt.tight_layout()
        plt.savefig(filename, dpi=dpi, bbox_inches='tight')
        print(f"\n[Експорт] Графічний звіт успішно збережено у файл: {os.path.abspath(filename)}")
        plt.show()

# ==========================================
# ПРИКЛАД ВИКОРИСТАННЯ (2 вектори загроз)
# ==========================================
if __name__ == "__main__":
    system_threats = [
        {
            'name': 'Threat 1: API Gateway Intrusion',
            'p_base': 0.15,
            'impact_usd': 500.0,
            'cvss_score': 9.8,
            'baseline_distribution': [0.80, 0.15, 0.05],  # Q (норма)
            'observed_distribution': [0.70, 0.20, 0.10]   # P (аномалія)
        },
        {
            'name': 'Threat 2: Database Exfiltration',
            'p_base': 0.25,
            'impact_usd': 200.0,
            'cvss_score': 8.5,
            'baseline_distribution': [0.85, 0.12, 0.03],  # Q (норма)
            'observed_distribution': [0.80, 0.15, 0.05]   # P (аномалія)
        }

    ]

    evaluator = TwoFactorCyberRiskEvaluator(scale_factor=2.0)
    evaluator.evaluate_and_report(system_threats, filename="two_factor_risk_report.png", dpi=300)
