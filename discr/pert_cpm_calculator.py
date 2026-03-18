"""
PERT/CPM-калькулятор:
- построение сети зависимостей (схема «работа-в-вершине»);
- расчёт временных параметров:
  ES (ранний старт), EF (раннее окончание),
  LS (поздний старт), LF (позднее окончание);
- критический путь;
- полный, свободный и независимый резервы времени
  (TF, FF, IF соответственно).

Источник (CPM):
Kelley, J. E. (1961).
Critical-Path Planning and Scheduling: Mathematical Basis.
Operations Research, 9(3), 296-320.
https://doi.org/10.1287/opre.9.3.296
"""

from dataclasses import dataclass
from collections import deque
from typing import Dict, List, Tuple


@dataclass(frozen=True)
class Activity:
    """Описание работы проекта."""

    name: str
    duration: int
    predecessors: Tuple[str, ...]


# ------------------------------------------------------------
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ------------------------------------------------------------


def build_successors(activities: Dict[str, Activity]) -> Dict[str, List[str]]:
    """Строит список последователей для каждой работы."""
    successors: Dict[str, List[str]] = {name: [] for name in activities}
    for name, act in activities.items():
        for pred in act.predecessors:
            if pred not in activities:
                raise ValueError(f"Работа {name} ссылается на неизвестного предшественника {pred}.")
            successors[pred].append(name)
    for name in successors:
        successors[name].sort()
    return successors


def topological_order(activities: Dict[str, Activity]) -> List[str]:
    """
    Возвращает топологический порядок работ.
    Бросает ошибку при цикле в графе зависимостей.
    """
    indegree: Dict[str, int] = {name: len(act.predecessors) for name, act in activities.items()}
    successors = build_successors(activities)

    q = deque(sorted([name for name, deg in indegree.items() if deg == 0]))
    order: List[str] = []

    while q:
        cur = q.popleft()
        order.append(cur)
        for nxt in successors[cur]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                q.append(nxt)

    if len(order) != len(activities):
        raise ValueError("В сети зависимостей обнаружен цикл; метод критического пути (CPM) неприменим.")

    return order


def format_table(rows: List[List[str]], headers: List[str]) -> str:
    """Форматирует таблицу в моноширинном виде."""
    widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(cell))

    line_header = " | ".join(headers[i].ljust(widths[i]) for i in range(len(headers)))
    sep = "-+-".join("-" * widths[i] for i in range(len(headers)))
    body = [" | ".join(row[i].ljust(widths[i]) for i in range(len(headers))) for row in rows]
    return "\n".join([line_header, sep] + body)


def to_mermaid_aon(activities: Dict[str, Activity]) -> str:
    """Формирует диаграмму в синтаксисе Mermaid для схемы «работа-в-вершине»."""
    lines: List[str] = ["flowchart LR"]
    for name, act in sorted(activities.items()):
        lines.append(f'    {name}["{name} ({act.duration})"]')
    for name, act in sorted(activities.items()):
        for pred in act.predecessors:
            lines.append(f"    {pred} --> {name}")
    return "\n".join(lines)


# ------------------------------------------------------------
# РАСЧЁТ МЕТОДОМ КРИТИЧЕСКОГО ПУТИ
# ------------------------------------------------------------


def analyze_cpm(activities: Dict[str, Activity]) -> Dict[str, Dict[str, int]]:
    """
    Выполняет расчёт методом критического пути (CPM)
    и возвращает словарь показателей по работам.
    """
    order = topological_order(activities)
    successors = build_successors(activities)

    es: Dict[str, int] = {}
    ef: Dict[str, int] = {}
    for name in order:
        preds = activities[name].predecessors
        es[name] = max([ef[p] for p in preds], default=0)
        ef[name] = es[name] + activities[name].duration

    project_duration = max(ef.values(), default=0)

    ls: Dict[str, int] = {}
    lf: Dict[str, int] = {}
    for name in reversed(order):
        succs = successors[name]
        if not succs:
            lf[name] = project_duration
        else:
            lf[name] = min(ls[s] for s in succs)
        ls[name] = lf[name] - activities[name].duration

    tf: Dict[str, int] = {name: ls[name] - es[name] for name in activities}
    ff: Dict[str, int] = {}
    inf_float: Dict[str, int] = {}

    for name, act in activities.items():
        succs = successors[name]
        preds = act.predecessors

        if succs:
            min_es_succ = min(es[s] for s in succs)
        else:
            min_es_succ = project_duration

        ff[name] = min_es_succ - ef[name]

        if preds:
            max_lf_pred = max(lf[p] for p in preds)
        else:
            max_lf_pred = 0

        inf_float[name] = max(0, min_es_succ - max_lf_pred - act.duration)

    result: Dict[str, Dict[str, int]] = {}
    for name in activities:
        result[name] = {
            "duration": activities[name].duration,
            "ES": es[name],
            "EF": ef[name],
            "LS": ls[name],
            "LF": lf[name],
            "TF": tf[name],
            "FF": ff[name],
            "IF": inf_float[name],
            "critical": 1 if tf[name] == 0 else 0,
            "project_duration": project_duration,
        }

    return result


def find_critical_paths(activities: Dict[str, Activity], metrics: Dict[str, Dict[str, int]]) -> List[List[str]]:
    """Находит все критические пути как цепочки работ."""
    successors = build_successors(activities)

    starts = [
        name
        for name, act in activities.items()
        if len(act.predecessors) == 0 and metrics[name]["critical"] == 1 and metrics[name]["ES"] == 0
    ]
    starts.sort()

    paths: List[List[str]] = []

    def dfs(cur: str, path: List[str]) -> None:
        next_nodes = [
            nxt
            for nxt in successors[cur]
            if metrics[nxt]["critical"] == 1 and metrics[nxt]["ES"] == metrics[cur]["EF"]
        ]
        if not next_nodes:
            paths.append(path.copy())
            return
        for nxt in sorted(next_nodes):
            path.append(nxt)
            dfs(nxt, path)
            path.pop()

    for s in starts:
        dfs(s, [s])

    return paths


# ------------------------------------------------------------
# ПРИМЕРЫ ИЗ ЗАПРОСА
# ------------------------------------------------------------


def build_example_1_network() -> Dict[str, Activity]:
    """
    Пример 1: только структура сети (длительности не заданы).
    Для визуализации ставим длительность 1 как заглушку.
    """
    return {
        "A": Activity("A", 1, ()),
        "B": Activity("B", 1, ("A",)),
        "C": Activity("C", 1, ("A",)),
        "D": Activity("D", 1, ("B",)),
        "E": Activity("E", 1, ("B", "C")),
        "F": Activity("F", 1, ("E",)),
        "G": Activity("G", 1, ("D", "F")),
        "H": Activity("H", 1, ("G",)),
    }


def build_example_2_network() -> Dict[str, Activity]:
    """Пример 2: данные с длительностями из условия."""
    return {
        "A": Activity("A", 14, ()),
        "B": Activity("B", 4, ("A",)),
        "C": Activity("C", 2, ("B",)),
        "D": Activity("D", 1, ("C",)),
        "E": Activity("E", 2, ("A",)),
        "F": Activity("F", 3, ("E",)),
        "G": Activity("G", 2, ("E",)),
        "H": Activity("H", 4, ("E",)),
        "I": Activity("I", 3, ("H", "L")),
        "J": Activity("J", 12, ("K",)),
        "K": Activity("K", 4, ("D", "F", "G")),
        "L": Activity("L", 2, ("J",)),
        "M": Activity("M", 2, ("H", "L")),
    }


def solve_example_1() -> None:
    """Печатает сетевую диаграмму для примера 1."""
    activities = build_example_1_network()
    print("=== Пример 1: сеть работ (работа-в-вершине) ===")
    print("Связи предшествования:")
    for name in sorted(activities):
        preds = ", ".join(activities[name].predecessors) if activities[name].predecessors else "-"
        print(f"  {name}: предшественники = {preds}")

    print("\nДиаграмма предшествования (в синтаксисе Mermaid):")
    print(to_mermaid_aon(activities))


def solve_example_2() -> None:
    """Решает пример 2: критический путь и запасы времени."""
    activities = build_example_2_network()
    metrics = analyze_cpm(activities)
    critical_paths = find_critical_paths(activities, metrics)
    project_duration = next(iter(metrics.values()))["project_duration"] if metrics else 0

    print("\n=== Пример 2: расчёт методом критического пути (CPM) ===")
    print("Диаграмма предшествования (схема «работа-в-вершине», синтаксис Mermaid):")
    print(to_mermaid_aon(activities))

    rows: List[List[str]] = []
    for name in sorted(activities):
        m = metrics[name]
        rows.append(
            [
                name,
                str(m["duration"]),
                str(m["ES"]),
                str(m["EF"]),
                str(m["LS"]),
                str(m["LF"]),
                str(m["TF"]),
                str(m["FF"]),
                str(m["IF"]),
                "да" if m["critical"] == 1 else "нет",
            ]
        )

    print("\nТаблица параметров:")
    print(
        format_table(
            rows,
            headers=["Работа", "Длит.", "ES", "EF", "LS", "LF", "TF", "FF", "IF", "Критич."],
        )
    )

    print(f"\nДлительность проекта: {project_duration} дней")
    if critical_paths:
        print("Критический путь(и):")
        for idx, path in enumerate(critical_paths, start=1):
            print(f"  {idx}. {' -> '.join(path)}")
    else:
        print("Критический путь не найден.")

    print("\nНерезервные (некритические) работы и их запасы:")
    for name in sorted(activities):
        m = metrics[name]
        if m["critical"] == 0:
            print(f"  {name}: полный резерв = {m['TF']}, свободный резерв = {m['FF']}")


def run_example() -> None:
    """Запускает оба примера из запроса."""
    solve_example_1()
    solve_example_2()


if __name__ == "__main__":
    run_example()
