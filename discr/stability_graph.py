"""
Устойчивость графа (независимое множество вершин):
- все устойчивые множества;
- максимальные и наибольшие;
- число устойчивости alpha(G).

Источник:
Tarjan, R. E.; Trojanowski, A. E. (1977).
Finding a Maximum Independent Set.
SIAM Journal on Computing, 6(3), 537-546.
https://doi.org/10.1137/0206038
"""

from typing import List


Matrix = List[List[int]]


def char_to_index(ch: str) -> int:
    """Преобразует букву вершины в индекс: a -> 0, b -> 1, ..."""
    return ord(ch.lower()) - ord("a")


def index_to_char(i: int) -> str:
    """Преобразует индекс вершины в букву: 0 -> a, 1 -> b, ..."""
    return chr(ord("a") + i)


def parse_letter_edges_to_directed_matrix(input_data: str, size: int) -> Matrix:
    """Разбирает строку рёбер вида 'ab,bc,...' в ориентированную матрицу смежности."""
    matrix: Matrix = [[0] * size for _ in range(size)]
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
        matrix[u][v] = 1
    return matrix


def to_undirected_simple(matrix: Matrix) -> Matrix:
    """Переход к неориентированному простому графу."""
    n = len(matrix)
    out: Matrix = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            if matrix[i][j] != 0 or matrix[j][i] != 0:
                out[i][j] = 1
                out[j][i] = 1
    return out


def format_matrix(matrix: Matrix) -> str:
    """Форматирует матрицу для печати."""
    n = len(matrix)
    header = "     " + " ".join(f"{index_to_char(j):>3}" for j in range(n))
    lines = [header]
    for i in range(n):
        lines.append(f"{index_to_char(i):>3} " + " ".join(f"{matrix[i][j]:>3}" for j in range(n)))
    return "\n".join(lines)


def mask_to_vertices(mask: int, n: int) -> List[int]:
    """Преобразует маску в список вершин."""
    return [i for i in range(n) if (mask >> i) & 1]


def vertices_to_str(vertices: List[int]) -> str:
    """Печатает множество вершин в буквенном виде."""
    if not vertices:
        return "{}"
    return "{" + ", ".join(index_to_char(v) for v in vertices) + "}"


def is_independent(vertices: List[int], matrix: Matrix) -> bool:
    """Проверяет независимость множества вершин."""
    for i in range(len(vertices)):
        for j in range(i + 1, len(vertices)):
            if matrix[vertices[i]][vertices[j]] != 0:
                return False
    return True


def is_maximal(vertices: List[int], matrix: Matrix) -> bool:
    """Проверяет максимальность по включению."""
    n = len(matrix)
    current = set(vertices)
    for v in range(n):
        if v in current:
            continue
        if is_independent(vertices + [v], matrix):
            return False
    return True


def build_stability_constraints(matrix: Matrix) -> str:
    """
    Формирует ограничения независимости:
    для каждого ребра (u,v): (¬u ∨ ¬v).
    """
    n = len(matrix)
    clauses: List[str] = []
    for i in range(n):
        for j in range(i + 1, n):
            if matrix[i][j] != 0:
                clauses.append(f"(¬{index_to_char(i)} ∨ ¬{index_to_char(j)})")
    return " ∧ ".join(clauses) if clauses else "1"


def analyze_stability(matrix: Matrix, detailed: bool = True) -> None:
    """Выполняет полный перебор и печатает детальный разбор."""
    n = len(matrix)
    all_masks = 1 << n

    stable_sets: List[List[int]] = []
    for mask in range(all_masks):
        vertices = mask_to_vertices(mask, n)
        ok = is_independent(vertices, matrix)
        if detailed:
            print(
                f"{mask:0{n}b} -> {vertices_to_str(vertices)} : "
                + ("устойчивое" if ok else "неустойчивое")
            )
        if ok:
            stable_sets.append(vertices)

    alpha = max((len(s) for s in stable_sets), default=0)
    maximum_sets = [s for s in stable_sets if len(s) == alpha]
    maximal_sets = [s for s in stable_sets if is_maximal(s, matrix)]

    print("\nОграничения для устойчивости:")
    print(build_stability_constraints(matrix))

    print("\nИтог:")
    print(f"Всего устойчивых множеств: {len(stable_sets)} из {all_masks}")
    print(f"Число устойчивости alpha(G): {alpha}")
    print("Максимальные устойчивые множества:")
    for s in maximal_sets:
        print(f"  {vertices_to_str(s)}")
    print("Наибольшие устойчивые множества:")
    for s in maximum_sets:
        print(f"  {vertices_to_str(s)}")


def run_example() -> None:
    """Демонстрация на учебном примере задачи устойчивости."""
    n = 8
    input_edges = "ba,bd,cd,dc,af,ga,bc,ad,de,ac,fg,eb,bh,gh,"

    directed = parse_letter_edges_to_directed_matrix(input_edges, n)
    undirected = to_undirected_simple(directed)

    print("Ориентированная матрица (как в исходных данных):")
    print(format_matrix(directed))
    print("\nНеориентированная простая матрица для устойчивости:")
    print(format_matrix(undirected))
    print("\nПошаговый перебор:")
    analyze_stability(undirected, detailed=True)


if __name__ == "__main__":
    run_example()
