# mmom-labs

Індивідуальні лабораторні/практичні роботи з дисципліни про моделювання автономних систем
(фільтр Калмана, керування групами дронів, мережі Петрі та ін.).

Кожна робота лежить у власній папці та **самодостатня**: має свій `README.md`,
`requirements.txt` і запускається незалежно від інших.

| Робота | Тема | Варіант |
|---|---|---|
| [pz1-astar-apf-variant17](pz1-astar-apf-variant17) | Практичне 1 (ІЗ №1): група дронів, глобальний A\* + локальні потенційні поля (APF) | 17 |
| [pz2-drones-yield-variant17](pz2-drones-yield-variant17) | Практичне 2 (ІЗ №2): децентралізоване керування дронами, правило правої руки, зупинки за пріоритетом, перешкоди | 17 |
| [pz3-pn-abm-variant17](pz3-pn-abm-variant17) | Практичне 3: мережа Петрі + агенти (PN-Supervisor / ABM-Executors) | 17 |
| [pz4-montecarlo-pert-variant17](pz4-montecarlo-pert-variant17) | Практичне 4 (ІЗ №4): оцінювання затратності ІТ-проєкту методом Монте-Карло (3 COCOMO + 3 PERT) | 17 |
| [pz5-srgm-variant17](pz5-srgm-variant17) | Практичне 5 (ІЗ №5): ріст надійності ПЗ, моделі NHPP (Goel-Okumoto, Yamada S-Shaped, SGR-Delayed), RMSE і MARE | 17 |

**Авторство.** Базові прототипи (папки `original/`) належать Пасічнику Роману Мирославовичу
і взяті з навчальних матеріалів курсу ЗУНУ. Зміни для варіанта 17 зроблено Осадчуком Сергієм;
що саме змінено відносно прототипу, описано в `CHANGES.md` та `results/changes.diff` кожної роботи.

## Як запустити будь-яку роботу

```bash
git clone https://github.com/serhii-osadchuk/mmom-labs.git
cd mmom-labs/pz1-astar-apf-variant17

python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python run_variant17.py
```

Клонування забирає лише невеликі файли коду та картинок, тож завантаження швидке.
Кожна наступна робота додається окремою папкою за тим самим шаблоном.
