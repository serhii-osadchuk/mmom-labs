# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""Показники результату для практичного 2 (однакові для оригіналу, лише-підстановки і остаточного коду).

Просвіт до перешкоди - ЩІЛИНА d_k = d(центр дрона, центр перешкоди) - (R_дрона + R_перешкоди): так вона
визначена в методичці (Prakt_4_1General.pdf, пояснення до формули V_obs). Для порівняння рахується
і просвіт від центру дрона до краю перешкоди (без радіуса дрона)."""
import numpy as np


def compute_metrics(sim, r_safety=None, dt=None):
    dt = dt if dt is not None else sim.dt
    H = [np.array(d.trajectory) for d in sim.drones]
    n = min(len(h) for h in H)
    pair = min(float(np.linalg.norm(H[i][:n] - H[j][:n], axis=1).min())
               for i in range(len(H)) for j in range(i + 1, len(H)))
    gap_surface = min(float(np.linalg.norm(h - op, axis=1).min() - r - d.radius)
                      for d, h in zip(sim.drones, H) for op, r in sim.obstacles)
    gap_center = min(float(np.linalg.norm(h - op, axis=1).min() - r)
                     for h in H for op, r in sim.obstacles)
    residual = [float(np.linalg.norm(d.pos - d.goal)) for d in sim.drones]
    # reached_goal у прототипі виставляється лише в наступному виклику compute_velocity; тому дрон вважається
    # прибулим, якщо флаг уже стоїть АБО він уже в межах 0.5 м від цілі (той самий поріг, що в прототипі)
    arrived = [bool(d.reached_goal or r < 0.5) for d, r in zip(sim.drones, residual)]
    t_arrive = [round((len(h) - 1) * dt, 1) if ok else None for ok, h in zip(arrived, H)]
    path_len = [float(np.sum(np.linalg.norm(np.diff(h, axis=0), axis=1))) for h in H]
    res = {
        "reached": arrived,
        "t_arrive_s": t_arrive,
        "makespan_s": max((t for t in t_arrive if t is not None), default=None),
        "residual_m": [round(x, 2) for x in residual],
        "path_len_m": [round(x, 1) for x in path_len],
        "min_pair_m": round(pair, 3),
        "min_gap_surface_m": round(gap_surface, 3),
        "min_gap_center_m": round(gap_center, 3),
        "wait_steps": len(sim.waiting_events),
    }
    if r_safety is not None:
        res["r_safety_m"] = r_safety
        res["success"] = bool(all(res["reached"]) and gap_surface >= r_safety)
    return res
