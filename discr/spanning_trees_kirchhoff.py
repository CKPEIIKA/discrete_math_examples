"""
Подсчёт числа остовных деревьев в неориентированном графе:
теорема Кирхгофа (теорема о матрице-дереве).

Источник:
Kirchhoff, G. (перевод, 1958).
On the Solution of the Equations Obtained from the Investigation
of the Linear Distribution of Galvanic Currents.
IRE Transactions on Circuit Theory, 5(1), 4-7.
https://doi.org/10.1109/TCT.1958.1086426
"""

from typing import List


Matrix = List[List[int]]


# ------------------------------------------------------------
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ------------------------------------------------------------


def char_to_index(ch: str) -> int:
    """Преобразует букву вершины в индекс: a -> 0, b -> 1, ..."""
    return ord(ch.lower()) - ord("a")


def index_to_char(i: int) -> str:
    """Преобразует индекс вершины в букву: 0 -> a, 1 -> b, ..."""
    return chr(ord("a") + i)


def format_matrix(matrix: Matrix) -> str:
    """Форматирует матрицу в читаемый вид."""
    if not matrix:
        return "(пустая матрица)"

    n = len(matrix)
    header = "     " + " ".join(f"{index_to_char(i):>4}" for i in range(n))
    lines = [header]
    for i, row in enumerate(matrix):
        lines.append(f"{index_to_char(i):>3} " + " ".join(f"{value:>4}" for value in row))
    return "\n".join(lines)


def parse_undirected_graph_to_adjacency(input_data: str, size: int) -> Matrix:
    """
    Разбирает строку рёбер вида "ac,ad,bc,..."
    и строит симметричную матрицу смежности (0/1).
    """
    if size <= 0:
        raise ValueError("Размер графа size должен быть положительным.")

    adjacency: Matrix = [[0] * size for _ in range(size)]

    for raw in input_data.split(","):
        token = raw.strip()
        if not token:
            continue
        if len(token) != 2:
            raise ValueError(f"Ожидался токен длины 2, получено: {token!r}")

        u = char_to_index(token[0])
        v = char_to_index(token[1])
        if not (0 <= u < size and 0 <= v < size):
            raise ValueError(
                f"Ребро {token!r} использует вершину вне диапазона a..{index_to_char(size - 1)}."
            )
        if u == v:
            raise ValueError(f"Петля {token!r} не поддерживается в этой реализации.")

        adjacency[u][v] = 1
        adjacency[v][u] = 1

    return adjacency


def vertex_degree(row: List[int]) -> int:
    """Возвращает степень вершины по строке матрицы смежности."""
    return sum(1 for value in row if value == 1)


# ------------------------------------------------------------
# АЛГОРИТМ КИРХГОФА (ТЕОРЕМА О МАТРИЦЕ-ДЕРЕВЕ)
# ------------------------------------------------------------


def build_laplacian(adjacency: Matrix) -> Matrix:
    """
    Строит матрицу Лапласа:
    - на диагонали: степени вершин;
    - вне диагонали: -1, если есть ребро, иначе 0.
    """
    n = len(adjacency)
    laplacian: Matrix = [[0] * n for _ in range(n)]

    for i in range(n):
        deg = vertex_degree(adjacency[i])
        for j in range(n):
            if i == j:
                laplacian[i][j] = deg
            elif adjacency[i][j] == 1:
                laplacian[i][j] = -1
            else:
                laplacian[i][j] = 0

    return laplacian


def build_cofactor(matrix: Matrix, row_to_remove: int = 0, col_to_remove: int = 0) -> Matrix:
    """Удаляет одну строку и один столбец (алгебраическое дополнение)."""
    if not matrix:
        return []
    n = len(matrix)
    if not (0 <= row_to_remove < n and 0 <= col_to_remove < n):
        raise ValueError("Индекс удаляемой строки/столбца вне диапазона.")

    reduced: Matrix = []
    for i in range(n):
        if i == row_to_remove:
            continue
        row: List[int] = []
        for j in range(n):
            if j == col_to_remove:
                continue
            row.append(matrix[i][j])
        reduced.append(row)
    return reduced


def determinant_bareiss(matrix: Matrix) -> int:
    """
    Вычисляет определитель целочисленной матрицы методом Барейса.
    Метод сохраняет точность на целых числах и лучше подходит,
    чем рекурсивное разложение по минорам.
    """
    n = len(matrix)
    if n == 0:
        return 1
    if any(len(row) != n for row in matrix):
        raise ValueError("Матрица должна быть квадратной.")
    if n == 1:
        return matrix[0][0]

    a = [row[:] for row in matrix]
    sign = 1
    pivot_prev = 1

    for k in range(n - 1):
        pivot = a[k][k]
        if pivot == 0:
            swap_row = -1
            for r in range(k + 1, n):
                if a[r][k] != 0:
                    swap_row = r
                    break
            if swap_row == -1:
                return 0
            a[k], a[swap_row] = a[swap_row], a[k]
            sign *= -1
            pivot = a[k][k]

        for i in range(k + 1, n):
            for j in range(k + 1, n):
                a[i][j] = (a[i][j] * pivot - a[i][k] * a[k][j]) // pivot_prev
        pivot_prev = pivot

    return sign * a[n - 1][n - 1]


def count_spanning_trees_kirchhoff(adjacency: Matrix, verbose: bool = True) -> int:
    """
    Возвращает число остовных деревьев графа по теореме Кирхгофа.
    """
    n = len(adjacency)
    if n == 0:
        return 0
    if any(len(row) != n for row in adjacency):
        raise ValueError("Матрица смежности должна быть квадратной.")

    if verbose:
        print("=== Матрица смежности ===")
        print(format_matrix(adjacency))

    laplacian = build_laplacian(adjacency)
    if verbose:
        print("\n=== Матрица Лапласа (Кирхгофа) ===")
        print(format_matrix(laplacian))

    cofactor = build_cofactor(laplacian, row_to_remove=0, col_to_remove=0)
    if verbose:
        print("\n=== Алгебраическое дополнение (удалены 0-я строка и 0-й столбец) ===")
        print(format_matrix(cofactor))

    det_value = determinant_bareiss(cofactor)
    if verbose:
        print(f"\nОпределитель дополнения: {det_value}")
        print(f"Число остовных деревьев: {det_value}")

    return det_value


# ------------------------------------------------------------
# ДЕМОНСТРАЦИЯ
# ------------------------------------------------------------


def run_example() -> None:
    """
    Демонстрация на учебном примере.
    """
    n = 4
    input_data = "ac,ad,bc,bd,cd,"

    adjacency = parse_undirected_graph_to_adjacency(input_data, n)
    count_spanning_trees_kirchhoff(adjacency, verbose=True)


if __name__ == "__main__":
    run_example()
