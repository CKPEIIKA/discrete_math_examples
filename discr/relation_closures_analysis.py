"""
Анализ бинарного отношения и его замыканий.

Алгоритмическая основа транзитивного замыкания:
Warshall, S. (1962).
A Theorem on Boolean Matrices.
Journal of the ACM, 9(1), 11-12.
https://doi.org/10.1145/321105.321107
"""

from typing import List, Tuple


Matrix = List[List[int]]


# ------------------------------------------------------------
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ------------------------------------------------------------


def char_to_index(ch: str) -> int:
    """Преобразует букву вершины в индекс: a -> 0, b -> 1, ..."""
    return ord(ch.lower()) - ord("a")


def index_to_char(i: int) -> str:
    """Преобразует индекс в букву: 0 -> a, 1 -> b, ..."""
    return chr(ord("a") + i)


def parse_relation_edges(input_data: str, size: int) -> Matrix:
    """
    Разбирает строку вида "ab,bc,ca,..." в матрицу отношения (0/1).
    """
    if size <= 0:
        raise ValueError("Размер отношения size должен быть положительным.")

    relation: Matrix = [[0] * size for _ in range(size)]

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

        relation[i][j] = 1

    return relation


def copy_matrix(matrix: Matrix) -> Matrix:
    """Создает глубокую копию матрицы."""
    return [row[:] for row in matrix]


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
# СВОЙСТВА ОТНОШЕНИЯ
# ------------------------------------------------------------


def is_reflexive(relation: Matrix) -> bool:
    """Проверяет рефлексивность: для всех i выполняется R(i, i)=1."""
    n = len(relation)
    for i in range(n):
        if relation[i][i] == 0:
            return False
    return True


def is_antireflexive(relation: Matrix) -> bool:
    """Проверяет антирефлексивность: для всех i выполняется R(i, i)=0."""
    n = len(relation)
    for i in range(n):
        if relation[i][i] == 1:
            return False
    return True


def is_symmetric(relation: Matrix) -> bool:
    """Проверяет симметричность: R(i,j)=R(j,i)."""
    n = len(relation)
    for i in range(n):
        for j in range(n):
            if relation[i][j] != relation[j][i]:
                return False
    return True


def is_asymmetric(relation: Matrix) -> bool:
    """Проверяет асимметричность: из R(i,j) следует not R(j,i), i!=j."""
    n = len(relation)
    for i in range(n):
        for j in range(n):
            if i != j and relation[i][j] == 1 and relation[j][i] == 1:
                return False
    return True


def is_functional(relation: Matrix) -> bool:
    """
    Проверяет функциональность (левототальность не требуется):
    у каждой строки не более одного значения 1.
    """
    n = len(relation)
    for i in range(n):
        count = 0
        for j in range(n):
            if relation[i][j] == 1:
                count += 1
            if count > 1:
                return False
    return True


# ------------------------------------------------------------
# ЗАМЫКАНИЯ
# ------------------------------------------------------------


def transitive_closure_warshall(relation: Matrix) -> int:
    """
    Выполняет транзитивное замыкание in-place.

    Возвращает число добавленных единиц.
    """
    n = len(relation)
    added = 0
    for k in range(n):
        for i in range(n):
            for j in range(n):
                value = 1 if (relation[i][j] == 1 or (relation[i][k] == 1 and relation[k][j] == 1)) else 0
                if relation[i][j] == 0 and value == 1:
                    added += 1
                relation[i][j] = value
    return added


def linear_close_like_original(relation: Matrix) -> int:
    """
    Логика функции `linearclose` из учебного примера.

    В этой версии матрица рассматривается как временная копия, поэтому
    наружу возвращается только число добавлений.
    """
    n = len(relation)
    work = copy_matrix(relation)
    added = 0

    for i in range(n):
        for j in range(n):
            good = True
            if work[j][i] == 0 and i != j:
                for k in range(n):
                    if work[j][k] == 1:
                        good = False
                if good:
                    work[i][j] = 1
                    added += 1

    return added


def symmetric_reflexive_closure(relation: Matrix) -> int:
    """
    Строит симметрично-рефлексивное замыкание in-place.
    Возвращает число добавленных единиц.
    """
    n = len(relation)
    added = 0

    for i in range(n):
        for j in range(n):
            if i == j and relation[i][i] == 0:
                relation[i][i] = 1
                added += 1
            if relation[i][j] == 1 and relation[j][i] == 0:
                relation[j][i] = 1
                added += 1

    return added


# ------------------------------------------------------------
# ДЕМОНСТРАЦИЯ
# ------------------------------------------------------------


def print_properties(relation: Matrix) -> None:
    """Печатает свойства отношения в кратком формате."""
    labels: List[str] = []
    if is_functional(relation):
        labels.append("f")
    if is_reflexive(relation):
        labels.append("r")
    if is_antireflexive(relation):
        labels.append("ar")
    if is_symmetric(relation):
        labels.append("s")
    if is_asymmetric(relation):
        labels.append("as")

    if labels:
        print("Свойства:", " ".join(labels))
    else:
        print("Свойства: (ни одно из проверяемых не выполняется)")


def run_example() -> None:
    """
    Демонстрация на учебном примере.
    """
    n = 8
    input_data = "bd,be,dc,ac,bc,ad,de,ca,fg,cb,hg,gh,"

    relation = parse_relation_edges(input_data, n)

    print("=== Исходная матрица отношения ===")
    print(format_matrix(relation))
    print_properties(relation)

    added_t = transitive_closure_warshall(relation)
    print(f"\nТранзитивное замыкание: добавлено {added_t} пар.")
    print("Матрица после транзитивного замыкания:")
    print(format_matrix(relation))
    print("Асимметричность после транзитивного замыкания:", "да" if is_asymmetric(relation) else "нет")

    if is_asymmetric(relation):
        added_l = linear_close_like_original(relation)
        print(f"Линейное замыкание по учебному правилу: добавлено {added_l} пар (временная копия).")

    added_sr = symmetric_reflexive_closure(relation)
    print(f"\nСимметрично-рефлексивное замыкание: добавлено {added_sr} пар.")

    added_t2 = transitive_closure_warshall(relation)
    print(f"Повторное транзитивное замыкание после sr-замыкания: добавлено {added_t2} пар.")
    print("Итоговая матрица:")
    print(format_matrix(relation))


if __name__ == "__main__":
    run_example()
