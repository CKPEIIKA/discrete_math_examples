"""
Конвертеры графа:
- буквенные рёбра -> матрица;
- матрица -> буквенные рёбра;
- текстовый вывод матрицы смежности.
"""

from typing import Iterable, List, Sequence, Tuple


Matrix = List[List[int]]
Edge = Tuple[int, int, int]  # начало, конец, вес


def char_to_index(ch: str) -> int:
    """Преобразует букву вершины в индекс: a -> 0, b -> 1, ..."""
    return ord(ch.lower()) - ord("a")


def index_to_char(i: int) -> str:
    """Преобразует индекс вершины в букву: 0 -> a, 1 -> b, ..."""
    return chr(ord("a") + i)


def format_matrix(matrix: Matrix, labels: Sequence[str] | None = None) -> str:
    """Форматирует матрицу для печати."""
    n = len(matrix)
    if labels is None:
        labels = [index_to_char(i) for i in range(n)]
    header = "     " + " ".join(f"{labels[j]:>3}" for j in range(n))
    lines = [header]
    for i in range(n):
        lines.append(f"{labels[i]:>3} " + " ".join(f"{matrix[i][j]:>3}" for j in range(n)))
    return "\n".join(lines)


def parse_letter_edges(input_data: str, size: int, weighted: bool = False) -> List[Edge]:
    """
    Разбирает строку рёбер:
    - без весов: "ab,bc,cd,"
    - с весами: "ab12,bc4,cd-3,"
    """
    edges: List[Edge] = []
    for raw in input_data.split(","):
        token = raw.strip()
        if not token:
            continue
        if len(token) < 2:
            raise ValueError(f"Некорректный токен: {token!r}")

        u = char_to_index(token[0])
        v = char_to_index(token[1])
        if not (0 <= u < size and 0 <= v < size):
            raise ValueError(
                f"Вершина в токене {token!r} вне диапазона a..{index_to_char(size - 1)}."
            )

        if weighted:
            if len(token) < 3:
                raise ValueError(f"Ожидался вес в токене {token!r}.")
            w = int(token[2:])
        else:
            w = 1
        edges.append((u, v, w))
    return edges


def edges_to_matrix(
    edges: Iterable[Edge],
    size: int,
    directed: bool = True,
    weighted: bool = False,
) -> Matrix:
    """Строит матрицу смежности/весов из списка рёбер."""
    matrix: Matrix = [[0] * size for _ in range(size)]
    for u, v, w in edges:
        matrix[u][v] = w if weighted else 1
        if not directed:
            matrix[v][u] = w if weighted else 1
    return matrix


def matrix_to_letter_edges(
    matrix: Matrix,
    directed: bool = True,
    weighted: bool = False,
) -> str:
    """Преобразует матрицу в строку рёбер."""
    n = len(matrix)
    parts: List[str] = []
    for i in range(n):
        for j in range(n):
            if matrix[i][j] == 0:
                continue
            if not directed and j < i:
                continue
            if weighted:
                parts.append(f"{index_to_char(i)}{index_to_char(j)}{matrix[i][j]}")
            else:
                parts.append(f"{index_to_char(i)}{index_to_char(j)}")
    return ",".join(parts) + ("," if parts else "")


def matrix_to_plain_text(matrix: Matrix) -> str:
    """Возвращает простой текст матрицы (строки с пробелами)."""
    return "\n".join(" ".join(str(x) for x in row) for row in matrix)


def parse_matrix_text(matrix_text: str) -> Matrix:
    """Разбирает текст матрицы в квадратную матрицу int."""
    rows: List[List[int]] = []
    for raw in matrix_text.strip().splitlines():
        line = raw.strip()
        if not line:
            continue
        rows.append([int(x) for x in line.split()])
    if not rows:
        raise ValueError("Пустая матрица.")
    n = len(rows)
    if any(len(r) != n for r in rows):
        raise ValueError("Матрица должна быть квадратной.")
    return rows


def run_example() -> None:
    """Демонстрация конвертации в обе стороны."""
    n = 8
    input_edges = "ba,bd,cd,dc,af,ga,bc,ad,de,ac,fg,eb,bh,gh,"

    print("=== Буквенные рёбра -> матрица ===")
    edges = parse_letter_edges(input_edges, n, weighted=False)
    matrix = edges_to_matrix(edges, n, directed=True, weighted=False)
    print(format_matrix(matrix))

    print("\n=== Матрица -> буквенные рёбра ===")
    print(matrix_to_letter_edges(matrix, directed=True, weighted=False))

    print("\n=== Текстовый вывод матрицы ===")
    print(matrix_to_plain_text(matrix))


if __name__ == "__main__":
    run_example()
