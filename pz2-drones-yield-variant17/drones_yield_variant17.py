# Основа (класи AutonomousDrone і DroneSwarmSimulation, алгоритм): прототип Пасічника Романа Мирославовича
# з навчальних матеріалів курсу ЗУНУ (Prakt_4_1General.pdf, див. original/drones_yield_original.py).
# Адаптація для варіанта 17 (зміни C1-C5): Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026.
# Практичне заняття 2 (ІЗ №2): децентралізоване керування дронами (правило правої руки, зупинки за пріоритетом).
#
# Усі відмінності від прототипу позначено коментарями [ВАРІАНТ] (дані варіанта) або [ЗМІНА] (правка коду)
# і розписано в CHANGES.md; повний перелік рядків: results/changes.diff.
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle

# === 0. ДАНІ ВАРІАНТА 17 (Prakt_4_2_var21+++.pdf, 17-й рядок таблиці) ===  [ВАРІАНТ]
FIELD = (50, 50)                                     # поле 50 x 50 м (межі осей малюнка)
STARTS = [[5, 8], [8, 45], [45, 8]]                  # S1, S2, S3
GOALS = [[45, 42], [42, 5], [8, 45]]                 # G1, G2, G3
OBSTACLES = [([22, 20], 6.0), ([27, 30], 5.0), ([14, 32], 4.5)]   # O1, O2, O3: (x, y), R
R_SAFETY = 1.1                                       # необхідний запас безпеки від краю перешкоди, м
PRIORITIES = [1, 2, 3]                               # Дрон 1 має найвищий пріоритет (як у прототипі)
COLORS = ['#2b6cb0', '#dd6b20', '#2f855a']

# === Параметри моделі (значення прототипу збережено, якщо не позначено [ЗМІНА]) ===
DT = 0.1
MAX_STEPS = 1500        # [ЗМІНА C3] було max_steps=300 (30 с); ліміт часу, виходимо раніше, коли всі прибули
# [ЗМІНА C2] параметри відштовхування від перешкод підібрано під r_safety = 1.1 (розгортка: sensitivity.py)
D_OBS = 6.0             # зона відштовхування від перешкод за ЩІЛИНОЮ, м (значення d_detect прототипу, 6.0)
K_REP_OBS = 6.0         # вага відштовхування від перешкод (у прототипі 2.5)
K_RIGHT_OBS = 6.0       # правило правої руки для ПЕРЕШКОД (у прототипі - лише між дронами, тобто 0)


class AutonomousDrone:
    def __init__(self, drone_id, start_pos, goal_pos, priority, radius=1.0,
                 max_speed=2.2, color='#1a365d'):
        self.id = drone_id
        self.pos = np.array(start_pos, dtype=float)
        self.goal = np.array(goal_pos, dtype=float)
        self.priority = priority  # 1 - найвищий пріоритет, 3 - найнижчий
        self.radius = radius
        self.max_speed = max_speed
        self.color = color
        self.trajectory = [self.pos.copy()]
        self.reached_goal = False
        self.is_waiting = False

    # [ЗМІНА C2] новий параметр d_obs (зона перешкоди за щілиною); k_rep_obs - як у прототипі
    def compute_velocity(self, drones, obstacles, k_goal=1.5, k_rep_drone=3.0,
                         k_rep_obs=K_REP_OBS, k_right=1.5, d_detect=6.0, d_yield=4.5, d_obs=D_OBS,
                         k_right_obs=K_RIGHT_OBS):

        if self.reached_goal:
            return np.array([0.0, 0.0])

        dist_to_goal = np.linalg.norm(self.goal - self.pos)
        if dist_to_goal < 0.5:
            self.reached_goal = True
            self.is_waiting = False
            return np.array([0.0, 0.0])

        # 1. ПЕРЕВІРКА ПРІОРИТЕТІВ ТА ТИМЧАСОВА ЗУПИНКА
        self.is_waiting = False
        for other in drones:
            if other.id == self.id or other.reached_goal:
                continue

            # Якщо у сусіднього дрона вищий пріоритет (менший рівень)
            if other.priority < self.priority:
                dist = np.linalg.norm(other.pos - self.pos)
                if dist < d_yield:
                    self.is_waiting = True
                    return np.array([0.0, 0.0])  # Тимчасова зупинка для пропуску

        # 2. Вектор тяги до цілі
        v_goal = (self.goal - self.pos) / (dist_to_goal + 1e-5) * self.max_speed * k_goal

        # 3. Взаємодія з іншими дронами (Відштовхування + Відхилення)
        v_rep_drones = np.array([0.0, 0.0])
        v_right_hand = np.array([0.0, 0.0])

        for other in drones:
            if other.id == self.id or other.reached_goal:
                continue
            to_other = other.pos - self.pos
            dist = np.linalg.norm(to_other)
            min_dist = self.radius + other.radius

            if dist < d_detect:
                direction = -to_other / (dist + 1e-5)
                magnitude = k_rep_drone * (1.0 / max(dist - min_dist, 0.1) - 1.0 / d_detect)
                v_rep_drones += direction * max(magnitude, 0.0)

                # Вектор відхилення за правилом правої руки
                right_vec = np.array([to_other[1], -to_other[0]]) / (dist + 1e-5)
                v_right_hand += right_vec * (k_right / max(dist - min_dist, 0.3))

        # 4. Взаємодія з 3 перешкодами
        v_rep_obs = np.array([0.0, 0.0])
        v_right_obs = np.array([0.0, 0.0])  # [ЗМІНА C2]
        for obs_pos, obs_r in obstacles:
            diff = self.pos - obs_pos
            dist = np.linalg.norm(diff)
            min_dist = self.radius + obs_r
            # [ЗМІНА C2] було: if dist < d_detect:  (відстань до ЦЕНТРУ перешкоди). Для перешкоди радіусом 6 зона
            # d_detect = 6 лежить усередині самої перешкоди, тож відштовхування не вмикалось. Тепер - за ЩІЛИНОЮ.
            gap = dist - min_dist
            if gap < d_obs:
                direction = diff / (dist + 1e-5)
                magnitude = k_rep_obs * (1.0 / max(gap, 0.1) - 1.0 / d_obs)
                v_rep_obs += direction * max(magnitude, 0.0)
                # [ЗМІНА C2] дотична складова (правило правої руки) і для перешкоди: дрон огинає її праворуч,
                # а не застрягає там, де тяга до цілі зрівноважується відштовхуванням (локальний мінімум)
                right_obs = np.array([-diff[1], diff[0]]) / (dist + 1e-5)
                v_right_obs += right_obs * (k_right_obs / max(gap, 0.3))

        # Підсумковий вектор
        v_total = v_goal + v_rep_drones + v_right_hand + v_rep_obs + v_right_obs

        # Обмеження максимуму швидкості
        speed = np.linalg.norm(v_total)
        if speed > self.max_speed:
            v_total = (v_total / speed) * self.max_speed

        return v_total

    def step(self, dt, v_total):
        if not self.reached_goal:
            self.pos += v_total * dt
            self.trajectory.append(self.pos.copy())  # запис нової побудованої точки в траєкторію


class DroneSwarmSimulation:
    # формування класу - контейнера для імітування рою дронів
    def __init__(self, dt=0.1):
        self.dt = dt
        self.drones = []
        self.obstacles = []
        self.waiting_events = []

    def add_obstacle(self, pos, radius):
        self.obstacles.append((np.array(pos, dtype=float), radius))

    def add_drone(self, drone_id, start_pos, goal_pos, priority, color):
        self.drones.append(AutonomousDrone(drone_id, start_pos, goal_pos, priority,
                                           color=color))

    def run(self, max_steps=MAX_STEPS, **params):
        for step_idx in range(max_steps):
            velocities = [d.compute_velocity(self.drones, self.obstacles, **params) for d in
                          self.drones]

            for d, v in zip(self.drones, velocities):
                if d.is_waiting:
                    self.waiting_events.append((d.id, d.pos.copy()))
                d.step(self.dt, v)
            # [ЗМІНА C3] зупинка, коли всі дрони прибули (у прототипі цикл завжди повний)
            if all(d.reached_goal or np.linalg.norm(d.goal - d.pos) < 0.5 for d in self.drones):
                break

    def visualize(self, path=None, title=None):  # візуалізація зображень:
        fig, ax = plt.subplots(figsize=(8, 8), dpi=300)
        ax.set_facecolor("#f9fafb")

        # 3 перешкоди
        for i, (obs_pos, obs_r) in enumerate(self.obstacles):
            label = "Перешкода" if i == 0 else ""
            ax.add_patch(Circle(obs_pos, obs_r, color='#e53e3e', alpha=0.65,
                                ec='#9b2c2c', lw=1.5, label=label, zorder=3))
            # [ЗМІНА C4] коло вимоги r_safety навколо кожної перешкоди (для візуальної перевірки)
            ax.add_patch(Circle(obs_pos, obs_r + R_SAFETY + self.drones[0].radius, fill=False, ls=':',
                                ec='#9b2c2c', lw=1.0, zorder=3))

        # траєкторії дронів
        for d in self.drones:
            traj = np.array(d.trajectory)
            ax.plot(traj[:, 0], traj[:, 1], color=d.color, lw=2.5,
                    label=f"Дрон {d.id} (Пріоритет {d.priority})", zorder=4)
            ax.plot(d.trajectory[0][0], d.trajectory[0][1], 'o', color=d.color, ms=8,
                    zorder=5)  # Старт
            ax.plot(d.goal[0], d.goal[1], 'X', color=d.color, ms=8, mew=2, zorder=5)  # Фініш

        # Позначення точок тимчасових зупинок
        first_wait = True
        for d_id, pos in self.waiting_events[::4]:
            label = "Тимчасова зупинка" if first_wait else ""
            ax.plot(pos[0], pos[1], 's', color='#d69e2e', ms=6, label=label, zorder=6)
            first_wait = False

        ax.set_xlim(0, FIELD[0])  # [ВАРІАНТ] було -18..18
        ax.set_ylim(0, FIELD[1])
        ax.set_aspect('equal')
        ax.set_title(title or "Планування руху 3 дронів із зупинками та 3 перешкодами (варіант 17)",
                     fontsize=11, fontweight='bold', pad=12)
        ax.set_xlabel("X (м)")
        ax.set_ylabel("Y (м)")
        ax.grid(True, linestyle="--", alpha=0.5)
        ax.legend(loc="upper right", fontsize=8)
        plt.tight_layout()
        if path:                  # [ЗМІНА C4] збереження у файл замість блокуючого plt.show()
            fig.savefig(path, dpi=150)
            plt.close(fig)
        else:
            plt.show()


def build_simulation(starts=STARTS, goals=GOALS, obstacles=OBSTACLES, priorities=PRIORITIES,
                     colors=COLORS, dt=DT):
    """[ЗМІНА C5] ініціалізація сценарію винесена з рівня модуля у функцію (для тестів і розгортки параметрів)."""
    sim = DroneSwarmSimulation(dt=dt)
    for pos, r in obstacles:
        sim.add_obstacle(pos, r)
    for i in range(len(starts)):
        sim.add_drone(i + 1, starts[i], goals[i], priority=priorities[i], color=colors[i])
    return sim


def run_simulation(max_steps=MAX_STEPS, **params):
    sim = build_simulation()
    sim.run(max_steps=max_steps, **params)
    return sim
