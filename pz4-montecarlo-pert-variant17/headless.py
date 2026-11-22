# Автор: Осадчук Сергій, аспірант 1 р. н., ЗУНУ (спец. G7), 2026
"""Запуск Tkinter-застосунку прототипу БЕЗ вікна (headless).

Навіщо: прототип - віконний застосунок (Tkinter, повноекранне вікно). Для звіту, тестів і запуску на машині без
  Tk (у Homebrew Python модуль _tkinter окремий: brew install python-tk@3.12) потрібен запуск без вікна.
Що робить: підміняє модулі tkinter / ttk / FigureCanvasTkAgg заглушками, створює об'єкт із полями застосунку
  (samples, stats, tree, ax1, ax2, canvas) і викликає НЕЗМІНЕНІ методи run_monte_carlo() та _render()
  класу застосунку. Таблиця з _render() збирається у список рядків, графіки зберігаються у PNG."""
import os
import sys
import types
import runpy

os.environ.setdefault("MPLBACKEND", "Agg")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def install_tk_stubs():
    """Заглушки для tkinter, щоб модуль прототипу імпортувався без графічної підсистеми."""
    tk = types.ModuleType("tkinter")
    tk.Tk = type("Tk", (), {})
    tk.TclError = Exception
    tk.END, tk.BOTH, tk.HORIZONTAL = "end", "both", "horizontal"
    ttk = types.ModuleType("tkinter.ttk")
    tk.ttk = ttk
    tkagg = types.ModuleType("matplotlib.backends.backend_tkagg")
    tkagg.FigureCanvasTkAgg = object
    sys.modules.setdefault("tkinter", tk)
    sys.modules.setdefault("tkinter.ttk", ttk)
    sys.modules["matplotlib.backends.backend_tkagg"] = tkagg


class _Tree:
    """Замінник ttk.Treeview: зберігає рядки таблиці, які вставляє _render()."""
    def __init__(self):
        self.rows = []

    def get_children(self):
        return list(range(len(self.rows)))

    def delete(self, item):
        self.rows = []

    def insert(self, parent, index, values=()):
        self.rows.append(values)


class _Canvas:
    def __init__(self, fig, path):
        self.fig, self.path = fig, path

    def draw(self):
        if self.path:
            self.fig.savefig(self.path, dpi=150, bbox_inches="tight")


def run_app(module_path, png_path=None, run_name="prototype"):
    """Виконує модуль застосунку і повертає (app, ns): app.samples, app.stats, app.tree.rows."""
    install_tk_stubs()
    ns = runpy.run_path(module_path, run_name=run_name)
    App = next(v for v in ns.values() if isinstance(v, type) and hasattr(v, "run_monte_carlo"))
    app = types.SimpleNamespace(samples={}, stats={}, tree=_Tree())
    app.fig, (app.ax1, app.ax2) = plt.subplots(2, 1, figsize=(7, 8))   # як у _init_ui (там 6 x 6)
    app.fig.tight_layout(pad=2.5)
    app.canvas = _Canvas(app.fig, png_path)
    app._render = types.MethodType(App._render, app)
    App.run_monte_carlo(app)       # метод прототипу (сам викликає _render)
    plt.close(app.fig)
    return app, ns
