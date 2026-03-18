"""
Транзитивность бинарного отношения:
проверка, какие пары можно добавить или удалить,
сохранив транзитивность.

Алгоритмическая основа транзитивной проверки (через замыкание):
Warshall, S. (1962).
A Theorem on Boolean Matrices.
Journal of the ACM, 9(1), 11-12.
https://doi.org/10.1145/321105.321107
"""

from typing import List, Set, Tuple


Matrix = List[List[int]]
Pair = Tuple[int, int]


# ------------------------------------------------------------
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ------------------------------------------------------------


def char_to_index(ch: str) -> int:
    """Преобразует букву в индекс: a -> 0, b -> 1, ..."""
    return ord(ch.lower()) - ord("a")


def index_to_char(i: int) -> str:
    """Преобразует индекс в букву: 0 -> a, 1 -> b, ..."""
    return chr(ord("a") + i)


def parse_relation_pairs(input_data: str, size: int) -> Set[Pair]:
    """
    Разбирает строку вида "aa,ac,bd,..." в множество пар отношения.
    """
    if size <= 0:
        raise ValueError("Размер отношения должен быть положительным.")

    pairs: Set[Pair] = set()
    for raw in input_data.split(","):
        token = raw.strip()
        if not token:
            continue
        if len(token) != 2:
            raise ValueError(f"Некорректный токен отношения: {token!r}")

        i = char_to_index(token[0])
        j = char_to_index(token[1])
        if not (0 <= i < size and 0 <= j < size):
            raise ValueError(
                f"Токен {token!r} содержит вершину вне диапазона a..{index_to_char(size - 1)}."
            )
        pairs.add((i, j))

    return pairs


def pairs_to_matrix(pairs: Set[Pair], size: int) -> Matrix:
    """Строит матрицу 0/1 из множества пар отношения."""
    matrix: Matrix = [[0] * size for _ in range(size)]
    for i, j in pairs:
        matrix[i][j] = 1
    return matrix


def format_pair(pair: Pair) -> str:
    """Форматирует пару индексов в строку вида 'ab'."""
    i, j = pair
    return f"{index_to_char(i)}{index_to_char(j)}"


def format_matrix(matrix: Matrix) -> str:
    """Форматирует матрицу отношения для печати."""
    if not matrix:
        return "(пустая матрица)"

    n = len(matrix)
    header = "     " + " ".join(f"{index_to_char(i):>3}" for i in range(n))
    lines = [header]
    for i, row in enumerate(matrix):
        lines.append(f"{index_to_char(i):>3} " + " ".join(f"{value:>3}" for value in row))
    return "\n".join(lines)


# ------------------------------------------------------------
# ПРОВЕРКА ТРАНЗИТИВНОСТИ
# ------------------------------------------------------------


def is_transitive_via_closure(relation: Matrix) -> bool:
    """
    Проверяет, замкнуто ли отношение по транзитивности.

    Логика проверки:
    вычисляется транзитивное замыкание,
    и если в процессе появились новые единицы, исходное отношение
    не было транзитивно замкнутым.
    """
    n = len(relation)
    work = [row[:] for row in relation]
    closed = True

    for k in range(n):
        for i in range(n):
            for j in range(n):
                value = 1 if (work[i][j] == 1 or (work[i][k] == 1 and work[k][j] == 1)) else 0
                if work[i][j] == 0 and value == 1:
                    closed = False
                work[i][j] = value

    return closed


def find_deletable_pairs_keep_transitivity(pairs: Set[Pair], size: int) -> List[Pair]:
    """
    Находит пары, которые можно удалить, и отношение останется транзитивным.
    """
    deletable: List[Pair] = []
    for pair in sorted(pairs):
        candidate = set(pairs)
        candidate.remove(pair)
        if is_transitive_via_closure(pairs_to_matrix(candidate, size)):
            deletable.append(pair)
    return deletable


def find_addable_pairs_keep_transitivity(pairs: Set[Pair], size: int) -> List[Pair]:
    """
    Находит пары, которые можно добавить, и отношение останется транзитивным.
    """
    addable: List[Pair] = []
    for i in range(size):
        for j in range(size):
            pair = (i, j)
            if pair in pairs:
                continue
            candidate = set(pairs)
            candidate.add(pair)
            if is_transitive_via_closure(pairs_to_matrix(candidate, size)):
                addable.append(pair)
    return addable


# ------------------------------------------------------------
# ДЕМОНСТРАЦИЯ
# ------------------------------------------------------------


def run_example() -> None:
    """
    Демонстрация на учебном входе.
    """
    n = 8
    input_data = "aa,ac,ad,af,ca,cc,cd,cf,dd,df,ga,gc,gd,gf,hd,hf,hh,"

    pairs = parse_relation_pairs(input_data, n)
    matrix = pairs_to_matrix(pairs, n)

    print("=== Исходное отношение ===")
    print(f"Число пар: {len(pairs)}")
    print(format_matrix(matrix))
    print(
        "Отношение транзитивно замкнуто:"
        f" {'да' if is_transitive_via_closure(matrix) else 'нет'}"
    )

    deletable = find_deletable_pairs_keep_transitivity(pairs, n)
    addable = find_addable_pairs_keep_transitivity(pairs, n)

    print("\nМожно удалить (сохраняя транзитивность):")
    print(", ".join(format_pair(p) for p in deletable) if deletable else "(нет таких пар)")

    print("\nМожно добавить (сохраняя транзитивность):")
    print(", ".join(format_pair(p) for p in addable) if addable else "(нет таких пар)")


if __name__ == "__main__":
    run_example()
