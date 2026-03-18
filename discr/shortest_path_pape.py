"""
Кратчайшие пути из одной вершины:
алгоритм Папе (метод двусторонней очереди, корректировка меток).

Источник:
Pape, U. (1974).
Implementation and Efficiency of Moore-Algorithms for the Shortest Route Problem.
Mathematical Programming, 7(1), 212-222.
https://doi.org/10.1007/BF01585517
"""

from collections import deque
from typing import Deque, List, Tuple


INF = 10**9
Edge = Tuple[int, int]  # вершина-назначение, вес
Graph = List[List[Edge]]


# ------------------------------------------------------------
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ------------------------------------------------------------


def index_to_char(x: int) -> str:
    """Преобразует индекс вершины в букву: 0 -> a, 1 -> b, ..."""
    return chr(ord("a") + x)


def char_to_index(ch: str) -> int:
    """Преобразует букву вершины в индекс: a -> 0, b -> 1, ..."""
    return ord(ch.lower()) - ord("a")


def parse_graph_from_string(input_data: str, size: int) -> Graph:
    """
    Разбирает строку рёбер формата: "ac1,ad7,gh-5,...".

    Правило токена:
    - 1-й символ: вершина-источник;
    - 2-й символ: вершина-назначение;
    - оставшаяся часть: целочисленный вес (может быть отрицательным).
    """
    if size <= 0:
        raise ValueError("Размер графа size должен быть положительным.")

    graph: Graph = [[] for _ in range(size)]
    for raw in input_data.split(","):
        token = raw.strip()
        if not token:
            continue
        if len(token) < 3:
            raise ValueError(f"Некорректный токен ребра: {token!r}")

        src = char_to_index(token[0])
        dst = char_to_index(token[1])
        weight_str = token[2:]

        if not (0 <= src < size and 0 <= dst < size):
            raise ValueError(
                f"В токене {token!r} указана вершина вне диапазона a..{index_to_char(size - 1)}."
            )

        try:
            weight = int(weight_str)
        except ValueError as exc:
            raise ValueError(f"Вес ребра должен быть целым числом, получено: {token!r}") from exc

        graph[src].append((dst, weight))

    return graph


def format_graph(graph: Graph) -> str:
    """Формирует текстовый вид списка смежности."""
    lines: List[str] = []
    for i, edges in enumerate(graph):
        row = ",".join(f"{index_to_char(to)}({w})" for to, w in edges)
        lines.append(f"{index_to_char(i)} -> {row}")
    return "\n".join(lines)


def format_state_sets(state: List[int], dist: List[int], queue_data: Deque[int]) -> str:
    """
    Печатает текущее состояние множеств M2/M1/M0 и очереди.

    Обозначения состояния вершины:
    - 0: M2 (вершина еще не была в очереди),
    - 1: M1 (вершина находится в очереди),
    - 2: M0 (вершина уже извлекалась из очереди).
    """
    m2 = [index_to_char(i) for i, st in enumerate(state) if st == 0]
    m1 = [index_to_char(i) for i, st in enumerate(state) if st == 1]
    m0 = [index_to_char(i) for i, st in enumerate(state) if st == 2]

    dist_repr = []
    for i, value in enumerate(dist):
        if value >= INF:
            dist_repr.append(f"{index_to_char(i)}=INF")
        else:
            dist_repr.append(f"{index_to_char(i)}={value}")

    q_repr = [index_to_char(v) for v in queue_data]

    return (
        f"M2: {','.join(m2)} | "
        f"M1: {','.join(m1)} | "
        f"M0: {','.join(m0)} | "
        f"Q: {','.join(q_repr)} | "
        f"d: {', '.join(dist_repr)}"
    )


def format_parents(parent: List[int]) -> str:
    """Формирует вывод массива предков в формате a<-b."""
    pairs: List[str] = []
    for vertex, par in enumerate(parent):
        if par == -1:
            pairs.append(f"{index_to_char(vertex)}<-None")
        else:
            pairs.append(f"{index_to_char(vertex)}<-{index_to_char(par)}")
    return ", ".join(pairs)


# ------------------------------------------------------------
# АЛГОРИТМ ПАПЕ
# ------------------------------------------------------------


def pape_shortest_paths(
    graph: Graph,
    source: int,
    verbose: bool = True,
) -> Tuple[List[int], List[int]]:
    """
    Находит кратчайшие пути от вершины-источника алгоритмом Папе.

    Ограничение:
    - алгоритм корректен при отсутствии достижимых отрицательных циклов.
    """
    n = len(graph)
    if n == 0:
        raise ValueError("Граф пуст.")
    if source < 0 or source >= n:
        raise ValueError("Индекс вершины-источника вне диапазона.")

    dist = [INF] * n
    parent = [-1] * n
    state = [0] * n
    relax_count = [0] * n

    q: Deque[int] = deque()
    dist[source] = 0
    q.append(source)
    state[source] = 1

    if verbose:
        print("Старт алгоритма Папе.")
        print(f"Источник: {index_to_char(source)}")
        print(format_state_sets(state, dist, q))

    iteration = 0
    while q:
        iteration += 1
        v = q.popleft()
        state[v] = 2

        if verbose:
            print(f"\nИтерация {iteration}: извлечена вершина {index_to_char(v)} из начала очереди.")
            print("Состояние до релаксаций:")
            print(format_state_sets(state, dist, q))

        for to, weight in graph[v]:
            new_dist = dist[v] + weight
            if dist[v] < INF and dist[to] > new_dist:
                old_dist = dist[to]
                dist[to] = new_dist
                parent[to] = v

                if state[to] == 0:
                    q.append(to)
                    action = "push_back (вершина из M2)"
                elif state[to] == 2:
                    q.appendleft(to)
                    action = "push_front (вершина из M0)"
                else:
                    action = "без перемещения (уже в M1)"

                state[to] = 1
                relax_count[to] += 1

                if relax_count[to] > n:
                    raise ValueError(
                        "Обнаружены признаки достижимого отрицательного цикла: "
                        f"вершина {index_to_char(to)} улучшалась слишком много раз."
                    )

                if verbose:
                    print(
                        f"  Релаксация {index_to_char(v)} -> {index_to_char(to)} (вес {weight}): "
                        f"{'INF' if old_dist >= INF else old_dist} -> {dist[to]}, {action}"
                    )

        if verbose:
            print("Состояние после релаксаций:")
            print(format_state_sets(state, dist, q))

    if verbose:
        print("\nАлгоритм завершен.")
        print("Итоговые расстояния:")
        print(", ".join(f"{index_to_char(i)}={('INF' if d >= INF else d)}" for i, d in enumerate(dist)))
        print("Итоговые предки:")
        print(format_parents(parent))

    return dist, parent


# ------------------------------------------------------------
# ДЕМОНСТРАЦИЯ
# ------------------------------------------------------------


def run_example() -> None:
    """
    Демонстрация на учебном наборе рёбер.
    В исходной строке исправлен токен "bd1".
    """
    n = 8
    source = 0
    input_data = "ac1,ad7,ae6,af2,bc16,bd1,bh2,cb1,dc4,de2,fg5,gh-5,ga2,hd-1,"

    graph = parse_graph_from_string(input_data, n)
    print("Список смежности графа:")
    print(format_graph(graph))

    dist, parent = pape_shortest_paths(graph, source, verbose=True)

    print("\nКраткая сводка:")
    print("Расстояния:", ", ".join(f"{index_to_char(i)}={('INF' if d >= INF else d)}" for i, d in enumerate(dist)))
    print("Предки:", format_parents(parent))


if __name__ == "__main__":
    run_example()
