# Автор прототипу: Пасічник Роман Мирославович, навчальні матеріали курсу ЗУНУ (використано в навчальних цілях).
# Прототип викладача: Prakt_4_1General.pdf (на Moodle - Практичне заняття 2 «Взаємний рух мобільних пристроїв»;
# децентралізоване керування 3 дронами з відхиленням за правилом правої руки та часовими зупинками за пріоритетом).
# Перенесено з PDF БЕЗ змін логіки. Виправлено лише артефакти копіювання (див. ../CHANGES.md, група A):
# відступ рядка `for d, v in zip(...)`, розірваний переносом f-рядок із підписом траєкторії і коментар `# Фініш`.
# Прибрано також кінцеві пробіли в рядках.
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle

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

    def compute_velocity(self, drones, obstacles, k_goal=1.5, k_rep_drone=3.0,
k_rep_obs=2.5, k_right=1.5, d_detect=6.0, d_yield=4.5):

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
        for obs_pos, obs_r in obstacles:
            diff = self.pos - obs_pos
            dist = np.linalg.norm(diff)
            min_dist = self.radius + obs_r

            if dist < d_detect:
                direction = diff / (dist + 1e-5)
                magnitude = k_rep_obs * (1.0 / max(dist - min_dist, 0.1) - 1.0 / d_detect)
                v_rep_obs += direction * max(magnitude, 0.0)

        # Підсумковий вектор
        v_total = v_goal + v_rep_drones + v_right_hand + v_rep_obs

        # Обмеження максимуму швидкості
        speed = np.linalg.norm(v_total)
        if speed > self.max_speed:
            v_total = (v_total / speed) * self.max_speed

        return v_total

    def step(self, dt, v_total):
        if not self.reached_goal:
            self.pos += v_total * dt
            self.trajectory.append(self.pos.copy())# запис нової побудованої точки
               # в траєкторію


class DroneSwarmSimulation:
#формування класу - контейнера для імітування рою дронів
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

    def run(self, max_steps=300):
        for step_idx in range(max_steps):
            velocities = [d.compute_velocity(self.drones, self.obstacles) for d in
self.drones]

            for d, v in zip(self.drones, velocities):
                if d.is_waiting:
                    self.waiting_events.append((d.id, d.pos.copy()))
                d.step(self.dt, v)

    def visualize(self):  # візуалізація зображень:
        fig, ax = plt.subplots(figsize=(8, 8), dpi=300)
        ax.set_facecolor("#f9fafb")

        # 3 перешкоди
        for i, (obs_pos, obs_r) in enumerate(self.obstacles):
            label = "Перешкода" if i == 0 else ""
            ax.add_patch(Circle(obs_pos, obs_r, color='#e53e3e', alpha=0.65,
ec='#9b2c2c', lw=1.5, label=label, zorder=3))

        # траєкторії дронів
        for d in self.drones:
            traj = np.array(d.trajectory)
            ax.plot(traj[:, 0], traj[:, 1], color=d.color, lw=2.5, label=f"Дрон {d.id} (Пріоритет {d.priority})", zorder=4)
            ax.plot(d.trajectory[0][0], d.trajectory[0][1], 'o', color=d.color, ms=8,
zorder=5) # Старт
            ax.plot(d.goal[0], d.goal[1], 'X', color=d.color, ms=8, mew=2, zorder=5) # Фініш

        # Позначення точок тимчасових зупинок
        first_wait = True
        for d_id, pos in self.waiting_events[::4]:
            label = "Тимчасова зупинка" if first_wait else ""
            ax.plot(pos[0], pos[1], 's', color='#d69e2e', ms=6, label=label, zorder=6)
            first_wait = False

        ax.set_xlim(-18, 18)
        ax.set_ylim(-18, 18)
        ax.set_aspect('equal')
        ax.set_title("Планування руху 3 дронів із зупинками та 3 перешкодами",
fontsize=11, fontweight='bold', pad=12)
        ax.set_xlabel("X (м)")
        ax.set_ylabel("Y (м)")
        ax.grid(True, linestyle="--", alpha=0.5)
        ax.legend(loc="upper right", fontsize=8)
        plt.tight_layout()
        plt.show()             # відображення всього візуалізованого


# Ініціалізація та запуск
# - формування об’єкту sim для запуску імітації
# на основі класу-контейнера DroneSwarmSimulation

sim = DroneSwarmSimulation(dt=0.1)


# 1. Монтування 3 перешкод у центрі
sim.add_obstacle([2.0, 2.0], 1.2)   # Перешкода 1
sim.add_obstacle([-2.5, 1.5], 1.3)  # Перешкода 2
sim.add_obstacle([0.5, -2.5], 1.2)  # Перешкода 3

# 2. Монтування 3 дронів у конфігурації зустрічного руху (радіус 15 м)
r_circle = 15.0
angles = [0, 2 * np.pi / 3, 4 * np.pi / 3]
colors = ['#2b6cb0', '#dd6b20', '#2f855a']
priorities = [1, 2, 3] # Дрон 1 має найвищий пріоритет

for i in range(3):
    start = [r_circle * np.cos(angles[i]), r_circle * np.sin(angles[i])]
    goal = [-r_circle * np.cos(angles[i]), -r_circle * np.sin(angles[i])]
    sim.add_drone(i + 1, start, goal, priority=priorities[i], color=colors[i])

# 3. Виконання моделювання та вивід результатів
sim.run(max_steps=300)   # запуск виконання
sim.visualize()    # візуалізація результатів
