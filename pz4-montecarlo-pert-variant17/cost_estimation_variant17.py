# Основа (клас SimplifiedApp, методи run_monte_carlo і _render, симуляція PERT): прототип Пасічника Романа
# Мирославовича з навчальних матеріалів курсу ЗУНУ (Prakt_7_1General++.pdf, див. original/montecarlo_original.py).
# Адаптація для варіанта 17 (зміни C1-C6): Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026.
# Практичне заняття 4 (ІЗ №4): оцінювання затратності ІТ-проєкту методом Монте-Карло, метод адаптивних оцінок.
#
# Усі відмінності від прототипу позначено коментарями [ВАРІАНТ] (дані варіанта) або [ЗМІНА] (правка коду)
# і розписано в CHANGES.md; повний перелік рядків: results/changes.diff.
import math
import numpy as np
import scipy.stats as stats
import tkinter as tk
from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# === 0. ДАНІ ВАРІАНТА 17 (Prakt_7_2Variants++.pdf, рядок 17: «Блокчейн/DeFi платформа») ===  [ВАРІАНТ]
VARIANT_NAME = "Блокчейн/DeFi платформа"
STAGES_17 = [(9, 14, 22),      # Е1: аналіз вимог та концептуальне проєктування
             (15, 23, 37),     # Е2: архітектурне проєктування та UI/UX
             (29, 45, 78),     # Е3: основна розробка бізнес-логіки (Core)
             (12, 18, 31),     # Е4: інтеграція, тестування та безпека
             (6, 9, 17)]       # Е5: впровадження, дослідна експлуатація та реліз
LAMBDA = 0.13                  # чутливість системи до затримок / прискорення попередніх етапів

# Параметри правила адаптації з методички (розд. «Алгоритм ітерації симуляції»)
GAMMA_0, GAMMA_MIN, GAMMA_MAX = 1.0, 0.85, 1.35


def pert_expected(stages):
    """Класичний PERT: E_i = (o + 4m + p) / 6, sigma_i = (p - o) / 6; повертає (E_total, sigma_total)."""
    e = sum((o + 4 * m + p) / 6 for o, m, p in stages)
    v = sum(((p - o) / 6) ** 2 for o, m, p in stages)
    return e, math.sqrt(v)


# Основні константи
# [ЗМІНА C2] було T_REAL = 140.0 (тривалість проєкту з прикладу). У варіанті директивний термін не задано,
# тому за нього взято класичну PERT-оцінку варіанта: T_d = сума (o + 4m + p) / 6.
T_REAL = round(pert_expected(STAGES_17)[0], 1)
NUM_SAMPLES = 10000

# [ЗМІНА C1] COCOMO-параметрів у варіанті немає (дані прототипу стосуються іншого проєкту) - порівняння COCOMO
# вимкнено; гілку коду збережено, тож для іншого варіанта сюди можна додати {"a", "b", "stages", "sigma"}.
COCOMO_DATA = {}
# [ВАРІАНТ] PERT-оцінки варіанта 17 (у прототипі - три набори PERT_1..PERT_3 з прикладу)
PERT_DATA = {
    "PERT_17": STAGES_17,
}
# [ЗМІНА C3] нова методика: адаптивна багатоетапна симуляція (зворотний зв'язок між етапами з коефіцієнтом λ)
ADAPTIVE_DATA = {
    "ADAPT_17": {"stages": STAGES_17, "lam": LAMBDA},
}


def adaptive_pert(stages, lam, n, actuals=(), gamma0=GAMMA_0, g_min=GAMMA_MIN, g_max=GAMMA_MAX):
    """[ЗМІНА C3] Алгоритм методички: для кожного етапу k межі Beta-PERT множаться на γ_k,
    t_k ~ Beta-PERT(o·γ, m·γ, p·γ); відхилення e_k = (t_k - m̃_k) / (p̃_k - õ_k);
    γ_{k+1} = max(γ_min, min(γ_max, γ_k + λ·e_k)). Повертає (тривалості етапів [K x n], γ перед етапами [K x n]).
    actuals - фактичні тривалості вже завершених етапів (адаптивний перерахунок прогнозу після кожного етапу)."""
    gamma = np.full(n, float(gamma0))
    t_all, g_all = [], []
    for k, (o, m, p) in enumerate(stages):
        oo, mm, pp = o * gamma, m * gamma, p * gamma
        if k < len(actuals):                       # етап уже завершено: беремо факт
            t = np.full(n, float(actuals[k]))
        else:                                      # етап попереду: Beta-PERT з адаптованими межами
            alpha = 1 + 4 * (m - o) / (p - o)      # (форма не залежить від масштабу γ)
            beta_p = 1 + 4 * (p - m) / (p - o)
            t = oo + stats.beta.rvs(alpha, beta_p, size=n) * (pp - oo)
        g_all.append(gamma.copy())
        e = (t - mm) / (pp - oo)
        gamma = np.clip(gamma + lam * e, g_min, g_max)
        t_all.append(t)
    return np.array(t_all), np.array(g_all)


class SimplifiedApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"Варіант 17 ({VARIANT_NAME}): Монте-Карло, N={NUM_SAMPLES}")

        # Усунення невизначеності geometry: автоматичне розгортання вікна
        try:
            self.state('zoomed')  # Для Windows
        except tk.TclError:
            self.attributes('-fullscreen', True)  # Адаптивний фоллбек

        self.minsize(900, 600)
        self.samples = {}
        self.stats = {}

        self._init_ui()
        self.run_monte_carlo()

    def _init_ui(self):
        # Головний панований контейнер
        paned = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Ліва секція: Графіки Matplotlib
        chart_frame = ttk.Frame(paned)
        paned.add(chart_frame, weight=3)

        self.fig, (self.ax1, self.ax2) = plt.subplots(2, 1, figsize=(6, 6))
        self.fig.tight_layout(pad=2.5)

        self.canvas = FigureCanvasTkAgg(self.fig, master=chart_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        # Права секція: Проста таблиця результатів
        table_frame = ttk.Frame(paned)
        paned.add(table_frame, weight=2)
        # [ЗМІНА C4] додано стовпці середнього, P80 і P95; «prob140» -> P(T ≤ T_d)
        cols = ("method", "mean", "p80", "p95", "p99_err", "sig2", "sig3", "prob140")
        self.tree = ttk.Treeview(table_frame, columns=cols, show="headings")

        self.tree.heading("method", text="Методика")
        self.tree.heading("mean", text="Середнє")
        self.tree.heading("p80", text="P80")
        self.tree.heading("p95", text="P95")
        self.tree.heading("p99_err", text="Похибка P99")
        self.tree.heading("sig2", text="2σ (95.4%)")
        self.tree.heading("sig3", text="3σ (99.7%)")
        self.tree.heading("prob140", text=f"P(T≤{T_REAL:g})")
        for c in cols:
            self.tree.column(c, anchor="center", stretch=True, width=90)

        self.tree.pack(fill=tk.BOTH, expand=True)

    def run_monte_carlo(self):
        np.random.seed(42)
        # 1. COCOMO Симуляція (для варіанта 17 даних немає - див. C1)
        for name, p in COCOMO_DATA.items():
            kloc_sum = sum(p["stages"])
            kloc_sim = np.random.normal(kloc_sum, kloc_sum * p["sigma"], NUM_SAMPLES)
            effort_sim = p["a"] * (np.maximum(kloc_sim, 0.1) ** p["b"])
            self.samples[name] = effort_sim

        # 2. PERT Симуляція (статична: етапи незалежні - як у прототипі)
        for name, stages in PERT_DATA.items():
            totals = np.zeros(NUM_SAMPLES)
            for a, m, b in stages:
                alpha = 1 + 4 * (m - a) / (b - a)
                beta_p = 1 + 4 * (b - m) / (b - a)
                totals += a + stats.beta.rvs(alpha, beta_p, size=NUM_SAMPLES) * (b - a)
            self.samples[name] = totals

        # [ЗМІНА C3] 2a. Адаптивна PERT-симуляція (Feedback Loop між етапами, коефіцієнт λ)
        self.adaptive = {}
        for name, cfg in ADAPTIVE_DATA.items():
            t_stages, g_stages = adaptive_pert(cfg["stages"], cfg["lam"], NUM_SAMPLES)
            self.samples[name] = t_stages.sum(axis=0)
            self.adaptive[name] = {"t_stages": t_stages, "gamma": g_stages}

        # 3. Обчислення метрик
        for name, data in self.samples.items():
            sd = np.std(data, ddof=1)
            p99 = np.percentile(data, 99)

            self.stats[name] = {
                "mean": float(np.mean(data)),                          # [ЗМІНА C4]
                "p50": float(np.percentile(data, 50)),
                "p80": float(np.percentile(data, 80)),
                "p95": float(np.percentile(data, 95)),
                "p99_err": ((p99 - T_REAL) / T_REAL) * 100.0,
                "sig2": (2.0 * sd / T_REAL) * 100.0,
                "sig3": (3.0 * sd / T_REAL) * 100.0,
                "prob140": (np.sum(data <= T_REAL) / NUM_SAMPLES) * 100.0
            }

        self._render()

    def _render(self):
        # Оновлення таблиці
        for item in self.tree.get_children():
            self.tree.delete(item)

        for name, s in self.stats.items():
            self.tree.insert("", tk.END, values=(
                name,
                f"{s['mean']:.1f}",
                f"{s['p80']:.1f}",
                f"{s['p95']:.1f}",
                f"{s['p99_err']:+.1f}%",
                f"±{s['sig2']:.1f}%",
                f"±{s['sig3']:.1f}%",
                f"{s['prob140']:.1f}%"
            ))

        # Оновлення графіків
        self.ax1.clear()
        self.ax2.clear()
        # CDF Криві
        for name, data in self.samples.items():
            self.ax1.plot(np.sort(data), np.linspace(0, 1, NUM_SAMPLES), label=name)

        self.ax1.axvline(T_REAL, color="red", linestyle="--", label=f"T_d={T_REAL}")
        self.ax1.set_title(f"Кумулятивні криві (CDF), варіант 17: {VARIANT_NAME}")
        self.ax1.set_xlabel("Тривалість проєкту, дні")       # [ЗМІНА C4] підписи осей
        self.ax1.set_ylabel("P(T ≤ t)")
        self.ax1.grid(True, alpha=0.3)
        self.ax1.legend(fontsize=8)

        # Графік відхилень 2σ та 3σ
        names = list(self.stats.keys())
        sig2 = [self.stats[n]["sig2"] for n in names]
        sig3 = [self.stats[n]["sig3"] for n in names]

        x = np.arange(len(names))
        self.ax2.bar(x - 0.15, sig2, width=0.3, label="2σ (%)", color="#17becf")
        self.ax2.bar(x + 0.15, sig3, width=0.3, label="3σ (%)", color="#bcbd22")
        self.ax2.set_xticks(x)
        self.ax2.set_xticklabels(names, fontsize=8)
        self.ax2.set_title("Відхилення за правилами 2σ та 3σ (% від T_d)")
        self.ax2.grid(True, alpha=0.3)
        self.ax2.legend(fontsize=8)

        self.fig.tight_layout(pad=2.0)   # [ЗМІНА C4] перерахунок розміщення ПІСЛЯ побудови (підписи не накладаються)
        self.canvas.draw()


def stage_gate_forecast(actuals, stages=STAGES_17, lam=LAMBDA, n=NUM_SAMPLES, seed=42):
    """[ЗМІНА C5] Адаптивний перерахунок прогнозу після завершення етапів: перші len(actuals) етапів - факт,
    решта моделюється з γ, скоригованим за фактичними відхиленнями. Повертає статистику загальної тривалості."""
    np.random.seed(seed)
    t, g = adaptive_pert(stages, lam, n, actuals=actuals)
    total = t.sum(axis=0)
    return {"done_stages": len(actuals), "actual_so_far": float(sum(actuals)),
            "gamma_next": float(np.mean(g[len(actuals)])) if len(actuals) < len(stages) else None,
            "mean": float(total.mean()), "p50": float(np.percentile(total, 50)),
            "p80": float(np.percentile(total, 80)), "p95": float(np.percentile(total, 95)),
            "prob_td": float(np.mean(total <= T_REAL) * 100.0)}


if __name__ == "__main__":
    app = SimplifiedApp()
    app.mainloop()
