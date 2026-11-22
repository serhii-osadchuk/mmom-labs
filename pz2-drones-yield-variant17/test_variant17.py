# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""АВТОТЕСТИ (7 штук): перевіряють, що остаточний результат правильний, а правки справді потрібні.

Запуск: python -m unittest -v   (у разі успіху внизу «OK»)
Перевіряє: усі дрони прибули; щілина до перешкод >= r_safety; прапорець успіху; траєкторії в межах поля;
  зупинка за пріоритетом із прототипу збереглась; а також, що БЕЗ правок (правило правої руки для перешкод
  вимкнено, вага відштовхування з прототипу) вимога порушується."""
import os
os.environ.setdefault("MPLBACKEND", "Agg")
import unittest

import numpy as np

import drones_yield_variant17 as v
from metrics import compute_metrics


class Variant17(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sim = v.run_simulation()
        cls.m = compute_metrics(cls.sim, v.R_SAFETY)

    def test_all_arrived(self):
        self.assertTrue(all(self.m["reached"]), self.m["residual_m"])
        self.assertTrue(all(r < 0.5 for r in self.m["residual_m"]), self.m["residual_m"])

    def test_gap_to_obstacles_at_least_r_safety(self):
        self.assertGreaterEqual(self.m["min_gap_surface_m"], v.R_SAFETY)

    def test_success_flag(self):
        self.assertTrue(self.m["success"])

    def test_trajectories_inside_field(self):
        for d in self.sim.drones:
            t = np.array(d.trajectory)
            self.assertTrue((t >= 0).all() and (t[:, 0] <= v.FIELD[0]).all() and (t[:, 1] <= v.FIELD[1]).all(), d.id)

    def test_yield_rule_from_prototype_still_works(self):
        # два дрони поруч: нижчий пріоритет має зупинитись (V = 0), вищий - рухатись
        sim = v.DroneSwarmSimulation(dt=0.1)
        sim.add_drone(1, [10, 10], [40, 10], priority=1, color="b")
        sim.add_drone(2, [12, 10], [40, 20], priority=2, color="r")
        vel = [d.compute_velocity(sim.drones, sim.obstacles) for d in sim.drones]
        self.assertTrue(sim.drones[1].is_waiting)
        self.assertTrue(np.allclose(vel[1], 0))
        self.assertFalse(sim.drones[0].is_waiting)
        self.assertGreater(np.linalg.norm(vel[0]), 0)

    def test_without_right_hand_for_obstacles_requirement_fails(self):
        sim = v.run_simulation(k_right_obs=0.0)
        m = compute_metrics(sim, v.R_SAFETY)
        self.assertFalse(m["success"], m)

    def test_with_prototype_obstacle_weight_requirement_fails(self):
        sim = v.run_simulation(k_rep_obs=2.5)
        m = compute_metrics(sim, v.R_SAFETY)
        self.assertFalse(m["success"], m)


if __name__ == "__main__":
    unittest.main()
