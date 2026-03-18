"""
Алгоритм максимального потока: Эдмондса-Карпа
(метод Форда-Фалкерсона с поиском пути в ширину).

Ссылка на статью:
Edmonds, J.; Karp, R. M. (1972).
"Theoretical Improvements in Algorithmic Efficiency for Network Flow Problems"
https://doi.org/10.1145/321694.321699
"""

from collections import deque
from typing import List, Optional, Tuple


INF = 10**9


# ------------------------------------------------------------
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ------------------------------------------------------------


def index_to_letter(index: int) -> str:
    """Преобразует индекс вершины в букву: 0 -> A, 1 -> B, ..."""
    return chr(ord("A") + index)


def char_to_index(ch: str) -> int:
    """Преобразует букву вершины в индекс: a -> 0, b -> 1, ..."""
    return ord(ch.lower()) - ord("a")


def parse_edges_to_capacity(
    input_data: str, size: int
) -> List[List[int]]:
    """
    Преобразует строку вида 'ab12,ac6,...' в матрицу пропускных способностей.

    Формат ребра:
    - первые два символа: вершины (откуда, куда);
    - оставшаяся часть: пропускная способность (целое число).
    """
    capacity = [[0] * size for _ in range(size)]

    for raw in input_data.split(","):
        token = raw.strip()
        if not token:
            continue
        if len(token) < 3:
            raise ValueError(f"Некорректная запись ребра: {token!r}")

        u = char_to_index(token[0])
        v = char_to_index(token[1])
        w = int(token[2:])
        capacity[u][v] = w

    return capacity


def format_matrix(matrix: List[List[int]]) -> str:
    """Возвращает аккуратное строковое представление квадратной матрицы."""
    n = len(matrix)
    header = "     " + " ".join(f"{index_to_letter(i):>4}" for i in range(n))
    rows = [header]
    for i, row in enumerate(matrix):
        line = f"{index_to_letter(i):>3} " + " ".join(f"{value:>4}" for value in row)
        rows.append(line)
    return "\n".join(rows)


# ------------------------------------------------------------
# АЛГОРИТМ ЭДМОНДСА-КАРПА
# ------------------------------------------------------------


def build_residual_network(
    capacity: List[List[int]], flow: List[List[int]]
) -> List[List[int]]:
    """Строит остаточную сеть: capacity[u][v] - flow[u][v]."""
    n = len(capacity)
    residual = [[0] * n for _ in range(n)]
    for u in range(n):
        for v in range(n):
            residual[u][v] = capacity[u][v] - flow[u][v]
    return residual


def bfs_find_augmenting_path(
    residual: List[List[int]],
    source: int,  # индекс вершины-источника
    sink: int,  # индекс вершины-стока
) -> Optional[List[int]]:
    """
    Ищет кратчайший по числу ребер увеличивающий путь в остаточной сети.
    Возвращает массив предков либо None, если путь не найден.
    """
    n = len(residual)
    предок = [-1] * n
    предок[source] = source

    q: deque[int] = deque([source])
    while q:
        u = q.popleft()
        for v in range(n):
            if предок[v] == -1 and residual[u][v] > 0:
                предок[v] = u
                if v == sink:
                    return предок
                q.append(v)

    return None


def restore_path(предок: List[int], source: int, sink: int) -> List[int]:
    """Восстанавливает путь источник -> сток по массиву предков."""
    path: List[int] = []
    cur = sink
    while cur != source:
        path.append(cur)
        cur = предок[cur]
    path.append(source)
    path.reverse()
    return path


def edmonds_karp_verbose(
    capacity: List[List[int]],
    source: int,
    sink: int,
) -> Tuple[int, List[List[int]], List[List[int]]]:
    """
    Запускает алгоритм Эдмондса-Карпа с подробным русским логом.

    Возвращает:
    - значение максимального потока;
    - итоговую матрицу потока;
    - итоговую матрицу остаточной сети.
    """
    n = len(capacity)
    flow = [[0] * n for _ in range(n)]
    iteration = 0

    print("=== Исходная матрица пропускных способностей ===")
    print(format_matrix(capacity))

    while True:
        iteration += 1
        residual = build_residual_network(capacity, flow)
        предок = bfs_find_augmenting_path(residual, source, sink)

        print(f"\n=== Итерация {iteration} ===")
        if предок is None:
            print("Увеличивающий путь не найден. Алгоритм завершен.")
            break

        path = restore_path(предок, source, sink)
        path_edges = list(zip(path[:-1], path[1:]))
        узкое_место = min(residual[u][v] for u, v in path_edges) if path_edges else INF

        path_str = " -> ".join(index_to_letter(v) for v in path)
        print(f"Найден путь: {path_str}")
        print(
            "Минимальная остаточная пропускная способность на пути: "
            f"{узкое_место}"
        )
        print("Обновление потока по ребрам пути:")

        for u, v in path_edges:
            старое_прямое_значение = flow[u][v]
            старое_обратное_значение = flow[v][u]

            flow[u][v] += узкое_место
            flow[v][u] -= узкое_место

            print(
                f"  {index_to_letter(u)} -> {index_to_letter(v)}: "
                f"поток {старое_прямое_значение} -> {flow[u][v]}, "
                f"обратное {index_to_letter(v)} -> {index_to_letter(u)}: "
                f"{старое_обратное_значение} -> {flow[v][u]}"
            )

        текущий_поток = sum(
            flow[source][v] for v in range(n) if capacity[source][v] > 0
        )
        print(f"Текущее значение потока из источника: {текущий_поток}")

    residual = build_residual_network(capacity, flow)
    max_flow = sum(flow[source][v] for v in range(n) if capacity[source][v] > 0)

    print("\n=== Финальный результат ===")
    print(f"Максимальный поток: {max_flow}")
    print("\nМатрица итогового потока:")
    print(format_matrix(flow))
    print("\nМатрица остаточной сети:")
    print(format_matrix(residual))

    return max_flow, flow, residual


def run_example() -> None:
    """
    Демонстрация на исходном примере.
    Источник: A (0), сток: G (6), всего 7 вершин.
    """
    n = 7
    source = 0
    sink = n - 1
    input_data = "ab12,ac6,bc6,bd6,bf4,cf8,de5,eg11,fe6,fg7,"

    capacity = parse_edges_to_capacity(input_data, n)
    edmonds_karp_verbose(capacity, source, sink)


if __name__ == "__main__":
    run_example()
