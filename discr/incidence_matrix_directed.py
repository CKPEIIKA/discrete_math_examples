"""
Матрица инцидентности ориентированного графа.

Источник:
Kirchhoff, G. (перевод, 1958).
On the Solution of the Equations Obtained from the Investigation
of the Linear Distribution of Galvanic Currents.
IRE Transactions on Circuit Theory, 5(1), 4-7.
https://doi.org/10.1109/TCT.1958.1086426
"""

from typing import List, Tuple


Matrix = List[List[int]]
ParsedEdge = Tuple[int, int, int]  # начало, конец, номер ребра (с 1)


# ------------------------------------------------------------
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ------------------------------------------------------------


def char_to_index(ch: str) -> int:
    """Преобразует букву вершины в индекс: a -> 0, b -> 1, ..."""
    return ord(ch.lower()) - ord("a")


def index_to_char(i: int) -> str:
    """Преобразует индекс вершины в букву: 0 -> a, 1 -> b, ..."""
    return chr(ord("a") + i)


def parse_indexed_edges(input_data: str) -> List[ParsedEdge]:
    """
    Разбирает строку вида:
    "hl1,bi2,ac3,..."

    Формат токена:
    - первый символ: вершина-источник;
    - второй символ: вершина-назначение;
    - остальные символы: номер ребра (с 1).
    """
    edges: List[ParsedEdge] = []

    for raw in input_data.split(","):
        token = raw.strip()
        if not token:
            continue
        if len(token) < 3:
            raise ValueError(f"Некорректный токен ребра: {token!r}")

        u = char_to_index(token[0])
        v = char_to_index(token[1])
        try:
            edge_id = int(token[2:])
        except ValueError as exc:
            raise ValueError(f"Некорректный номер ребра в токене: {token!r}") from exc

        if edge_id <= 0:
            raise ValueError(f"Номер ребра должен быть >= 1, получено: {token!r}")

        edges.append((u, v, edge_id))

    return edges


def format_matrix(matrix: Matrix, rows_as_letters: bool = True) -> str:
    """Форматирует матрицу для удобного вывода."""
    if not matrix:
        return "(пустая матрица)"

    row_count = len(matrix)
    col_count = len(matrix[0])

    header = "     " + " ".join(f"e{j + 1:>2}" for j in range(col_count))
    lines = [header]

    for i, row in enumerate(matrix):
        if rows_as_letters:
            row_name = index_to_char(i)
        else:
            row_name = str(i)
        lines.append(f"{row_name:>3} " + " ".join(f"{value:>3}" for value in row))

    return "\n".join(lines)


# ------------------------------------------------------------
# ПОСТРОЕНИЕ МАТРИЦЫ ИНЦИДЕНТНОСТИ
# ------------------------------------------------------------


def build_incidence_matrix(
    vertex_count: int,
    input_data: str,
    edge_count: int | None = None,
    verbose: bool = True,
) -> Matrix:
    """
    Строит матрицу инцидентности ориентированного графа.

    Соглашение по знакам:
    - -1 в строке вершины-источника ребра,
    - +1 в строке вершины-назначения ребра.

    edge_count:
    - если не указан, берется как максимальный номер ребра из входа;
    - если указан, проверяется, что все номера ребер входят в [1, edge_count].
    """
    if vertex_count <= 0:
        raise ValueError("Число вершин должно быть положительным.")

    edges = parse_indexed_edges(input_data)
    if not edges:
        raise ValueError("Вход не содержит рёбер.")

    max_edge_id = max(edge_id for _, _, edge_id in edges)
    m = max_edge_id if edge_count is None else edge_count
    if m <= 0:
        raise ValueError("Число рёбер должно быть положительным.")

    matrix: Matrix = [[0] * m for _ in range(vertex_count)]

    if verbose:
        print(f"Вершин: {vertex_count}, столбцов (рёбер): {m}")
        print("Разбор входных рёбер:")

    for u, v, edge_id in edges:
        if not (0 <= u < vertex_count and 0 <= v < vertex_count):
            raise ValueError(
                f"Ребро {index_to_char(u)}{index_to_char(v)}{edge_id} использует "
                f"вершину вне диапазона a..{index_to_char(vertex_count - 1)}."
            )
        if edge_id > m:
            raise ValueError(
                f"Номер ребра {edge_id} превышает число столбцов {m}. "
                "Увеличьте edge_count или исправьте вход."
            )

        col = edge_id - 1
        matrix[u][col] = -1
        matrix[v][col] = 1

        if verbose:
            print(
                f"  e{edge_id}: {index_to_char(u)} -> {index_to_char(v)} | "
                f"{index_to_char(u)}=-1, {index_to_char(v)}=+1"
            )

    return matrix


# ------------------------------------------------------------
# ДЕМОНСТРАЦИЯ
# ------------------------------------------------------------


def run_example() -> None:
    """
    Демонстрация на учебном примере.
    """
    n = 12
    input_data = "hl1,bi2,ac3,di4,ef5,lf6,fb7,if8,be9,jh10,kg11,ck12,"

    matrix = build_incidence_matrix(
        vertex_count=n,
        input_data=input_data,
        edge_count=n,
        verbose=True,
    )

    print("\nМатрица инцидентности:")
    print(format_matrix(matrix, rows_as_letters=True))


if __name__ == "__main__":
    run_example()
