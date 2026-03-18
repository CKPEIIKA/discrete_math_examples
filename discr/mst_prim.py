"""
Минимальное остовное дерево: алгоритм Прима.

Источник:
Prim, R. C. (1957).
Shortest Connection Networks and Some Generalizations.
Bell System Technical Journal, 36(6), 1389-1401.
https://doi.org/10.1002/j.1538-7305.1957.tb01515.x
"""

from typing import Dict, List, Optional, Tuple


INF = 10**9
Matrix = List[List[int]]
MstEdge = Tuple[int, int, int]  # начало, конец, вес


# ------------------------------------------------------------
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ------------------------------------------------------------


def char_to_index(ch: str) -> int:
    """Преобразует букву вершины в индекс: a -> 0, b -> 1, ..."""
    return ord(ch.lower()) - ord("a")


def index_to_char(i: int) -> str:
    """Преобразует индекс вершины в букву: 0 -> a, 1 -> b, ..."""
    return chr(ord("a") + i)


def parse_weighted_edges_to_matrix(input_data: str, size: int, undirected: bool = True) -> Matrix:
    """
    Разбирает строку рёбер формата: "ab2,ac7,..." в матрицу весов.

    Если undirected=True, каждое ребро добавляется в обе стороны.
    Если между двумя вершинами указано несколько рёбер, сохраняется минимальный вес.
    """
    if size <= 0:
        raise ValueError("Размер графа size должен быть положительным.")

    matrix: Matrix = [[INF] * size for _ in range(size)]
    for i in range(size):
        matrix[i][i] = 0

    for raw in input_data.split(","):
        token = raw.strip()
        if not token:
            continue
        if len(token) < 3:
            raise ValueError(f"Некорректный токен ребра: {token!r}")

        u = char_to_index(token[0])
        v = char_to_index(token[1])
        if not (0 <= u < size and 0 <= v < size):
            raise ValueError(
                f"Ребро {token!r} содержит вершину вне диапазона a..{index_to_char(size - 1)}."
            )
        if u == v:
            raise ValueError(f"Петли не поддерживаются: {token!r}")

        try:
            w = int(token[2:])
        except ValueError as exc:
            raise ValueError(f"Некорректный вес в ребре: {token!r}") from exc

        if w < matrix[u][v]:
            matrix[u][v] = w
        if undirected and w < matrix[v][u]:
            matrix[v][u] = w

    return matrix


def format_mst_edges(edges: List[MstEdge]) -> str:
    """Форматирует список рёбер минимального остовного дерева в читаемую строку."""
    parts: List[str] = []
    for u, v, w in edges:
        parts.append(f"{index_to_char(u)}-{index_to_char(v)}({w})")
    return ", ".join(parts)


def format_candidates(min_edge: List[int], used: List[bool]) -> str:
    """Выводит текущие лучшие кандидаты для невыбранных вершин."""
    parts: List[str] = []
    for i, value in enumerate(min_edge):
        if not used[i] and value < INF:
            parts.append(f"{index_to_char(i)}={value}")
    return ", ".join(parts) if parts else "(нет доступных кандидатов)"


def canonical_tree_signature(edges: List[MstEdge]) -> Tuple[Tuple[int, int, int], ...]:
    """Каноническая подпись дерева для удаления дубликатов."""
    norm: List[Tuple[int, int, int]] = []
    for u, v, w in edges:
        a, b = (u, v) if u < v else (v, u)
        norm.append((a, b, w))
    norm.sort()
    return tuple(norm)


# ------------------------------------------------------------
# АЛГОРИТМ ПРИМА
# ------------------------------------------------------------


def prim_mst(matrix: Matrix, start: int, verbose: bool = True) -> Tuple[List[MstEdge], int]:
    """
    Строит минимальное остовное дерево алгоритмом Прима.

    Возвращает:
    - список рёбер минимального остовного дерева;
    - суммарный вес минимального остовного дерева.
    """
    n = len(matrix)
    if n == 0:
        raise ValueError("Граф пуст.")
    if any(len(row) != n for row in matrix):
        raise ValueError("Матрица графа должна быть квадратной.")
    if not (0 <= start < n):
        raise ValueError("Стартовая вершина вне диапазона.")

    used = [False] * n
    min_edge = [INF] * n
    parent = [-1] * n
    min_edge[start] = 0

    mst_edges: List[MstEdge] = []
    total_weight = 0

    if verbose:
        print(f"Старт алгоритма Прима из вершины {index_to_char(start)}.")

    for step in range(n):
        v = -1
        for u in range(n):
            if not used[u] and (v == -1 or min_edge[u] < min_edge[v]):
                v = u

        if v == -1 or min_edge[v] >= INF:
            raise ValueError("Граф несвязный: невозможно построить остов для всех вершин.")

        used[v] = True

        if parent[v] != -1:
            w = matrix[v][parent[v]]
            mst_edges.append((parent[v], v, w))
            total_weight += w

        if verbose:
            chosen_parent = "-" if parent[v] == -1 else index_to_char(parent[v])
            print(
                f"Шаг {step + 1}: выбрана вершина {index_to_char(v)} "
                f"(входящее ребро от {chosen_parent}, ключ={min_edge[v]})."
            )

        for to in range(n):
            weight = matrix[v][to]
            if not used[to] and weight < min_edge[to]:
                min_edge[to] = weight
                parent[to] = v

        if verbose:
            print("  Лучшие веса для невзятых вершин:", format_candidates(min_edge, used))

    if verbose:
        print("Рёбра минимального остовного дерева:", format_mst_edges(mst_edges))
        print(f"Суммарный вес минимального остовного дерева: {total_weight}")

    return mst_edges, total_weight


def run_prim_from_all_starts(
    matrix: Matrix,
    verbose_first: bool = True,
    print_each: bool = True,
) -> Dict[int, Tuple[List[MstEdge], int]]:
    """
    Запускает Прима из каждой вершины и возвращает результаты.
    Первый запуск можно сделать подробным, остальные краткими.
    """
    n = len(matrix)
    results: Dict[int, Tuple[List[MstEdge], int]] = {}

    for start in range(n):
        verbose = verbose_first if start == 0 else False
        edges, weight = prim_mst(matrix, start, verbose=verbose)
        results[start] = (edges, weight)
        if print_each:
            print(
                f"start={index_to_char(start)} | weight={weight} | "
                f"edges: {format_mst_edges(edges)}"
            )

    return results


# ------------------------------------------------------------
# ДЕМОНСТРАЦИЯ
# ------------------------------------------------------------


def run_example() -> None:
    """
    Демонстрация на учебном графе.
    """
    n = 8
    input_data = "ga1,bd2,ba2,dc1,af2,ha1,bc2,ad3,de4,ac3,fg2,cb4,bh2,"

    print("Примечание: для минимального остовного дерева используется неориентированная интерпретация рёбер.")
    matrix = parse_weighted_edges_to_matrix(input_data, n, undirected=True)

    print("\nПодробный запуск из вершины a:")
    all_results = run_prim_from_all_starts(matrix, verbose_first=True, print_each=True)

    print("\nУникальные найденные варианты минимального остовного дерева (при разных стартах):")
    seen: Dict[Tuple[Tuple[int, int, int], ...], Tuple[int, List[MstEdge], int]] = {}
    for start, (edges, weight) in all_results.items():
        signature = canonical_tree_signature(edges)
        if signature not in seen:
            seen[signature] = (start, edges, weight)

    for idx, (_, (start, edges, weight)) in enumerate(seen.items(), start=1):
        print(
            f"{idx}. получено при старте {index_to_char(start)} | "
            f"weight={weight} | {format_mst_edges(edges)}"
        )


if __name__ == "__main__":
    run_example()
