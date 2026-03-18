"""
Перестановки: алгоритм Стейнхауса–Джонсона–Троттера
(соседние транспозиции), ранжирование и циклический сдвиг.

Источник:
Johnson, S. M. (1963).
Generation of permutations by adjacent transposition.
Mathematics of Computation, 17(83), 282-285.
https://doi.org/10.1090/S0025-5718-1963-0159764-2
"""

import math
from typing import Dict, List, Optional, Tuple


LEFT = -1
RIGHT = 1


# ------------------------------------------------------------
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ------------------------------------------------------------


def validate_zero_based_permutation(values: List[int]) -> None:
    """Проверяет, что values — перестановка чисел 0..n-1."""
    n = len(values)
    if sorted(values) != list(range(n)):
        raise ValueError(
            "Ожидалась перестановка 0..n-1 без повторов. "
            f"Получено: {values}"
        )


def to_one_based(values: List[int]) -> List[int]:
    """Переход 0..n-1 -> 1..n."""
    return [x + 1 for x in values]


def to_zero_based(values: List[int]) -> List[int]:
    """Переход 1..n -> 0..n-1."""
    return [x - 1 for x in values]


def format_perm(values: List[int]) -> str:
    """Форматирует перестановку в строку."""
    return " ".join(str(x) for x in values)


# ------------------------------------------------------------
# ЯДРО АЛГОРИТМА ДЖОНСОНА–ТРОТТЕРА
# ------------------------------------------------------------


def init_directions(n: int) -> Dict[int, int]:
    """
    Начальные направления для значений 1..n.
    По классике все смотрят влево.
    """
    return {value: LEFT for value in range(1, n + 1)}


def find_largest_mobile(perm: List[int], directions: Dict[int, int]) -> Optional[int]:
    """
    Находит наибольший подвижный элемент.
    Подвижный элемент больше соседа в направлении своей стрелки.
    """
    largest_mobile: Optional[int] = None
    n = len(perm)

    for i, value in enumerate(perm):
        direction = directions[value]
        j = i + direction
        if j < 0 or j >= n:
            continue
        if value > perm[j]:
            if largest_mobile is None or value > largest_mobile:
                largest_mobile = value

    return largest_mobile


def next_permutation_jt(perm: List[int], directions: Dict[int, int]) -> bool:
    """
    Выполняет один шаг алгоритма Джонсона–Троттера.
    Возвращает False, если следующей перестановки нет.
    """
    mobile = find_largest_mobile(perm, directions)
    if mobile is None:
        return False

    pos = perm.index(mobile)
    swap_pos = pos + directions[mobile]
    perm[pos], perm[swap_pos] = perm[swap_pos], perm[pos]

    for value in perm:
        if value > mobile:
            directions[value] *= -1

    return True


# ------------------------------------------------------------
# РАНГ / РАЗРАНГ В ПОРЯДКЕ ДЖОНСОНА–ТРОТТЕРА
# ------------------------------------------------------------


def rank_permutation_jt(target_zero_based: List[int]) -> int:
    """
    Возвращает номер перестановки в порядке Johnson–Trotter (0-индексация).
    """
    validate_zero_based_permutation(target_zero_based)
    target = to_one_based(target_zero_based)
    n = len(target)

    current = list(range(1, n + 1))
    if current == target:
        return 0

    directions = init_directions(n)
    total = math.factorial(n)

    for rank in range(1, total):
        ok = next_permutation_jt(current, directions)
        if not ok:
            break
        if current == target:
            return rank

    raise ValueError("Перестановка не найдена в порядке Johnson–Trotter (неожиданная ошибка).")


def unrank_permutation_jt(n: int, rank: int) -> List[int]:
    """
    Возвращает перестановку (0..n-1) по номеру ранга в порядке Johnson–Trotter.
    """
    if n < 0:
        raise ValueError("n должно быть неотрицательным.")
    if n == 0:
        return []

    total = math.factorial(n)
    if rank < 0 or rank >= total:
        raise ValueError(f"Ранг {rank} вне диапазона [0, {total - 1}].")

    current = list(range(1, n + 1))
    directions = init_directions(n)

    for _ in range(rank):
        ok = next_permutation_jt(current, directions)
        if not ok:
            raise ValueError("Не удалось достроить перестановку по заданному рангу.")

    return to_zero_based(current)


def shift_permutation_jt(
    input_zero_based: List[int],
    shift: int,
    verbose: bool = True,
) -> Tuple[List[int], int, int]:
    """
    Циклически сдвигает перестановку на shift позиций в порядке Johnson–Trotter.

    Возвращает:
    - итоговую перестановку;
    - исходный ранг;
    - новый ранг.
    """
    validate_zero_based_permutation(input_zero_based)

    n = len(input_zero_based)
    total = math.factorial(n)
    current_rank = rank_permutation_jt(input_zero_based)
    new_rank = (current_rank + shift) % total
    result = unrank_permutation_jt(n, new_rank)

    if verbose:
        print("Порядок генерации: Джонсона–Троттера")
        print("Исходная перестановка:", format_perm(input_zero_based))
        print(f"Исходный ранг: {current_rank} из {total - 1}")
        print(f"Сдвиг: {shift}")
        print(f"Новый ранг: {new_rank}")
        print("Результат:", format_perm(result))

    return result, current_rank, new_rank


# ------------------------------------------------------------
# ДЕМОНСТРАЦИЯ
# ------------------------------------------------------------


def run_example() -> None:
    """
    Демонстрация на фиксированном учебном наборе.
    """
    vinput = [0, 1, 2, 3, 4]
    shift = -10

    result, _, _ = shift_permutation_jt(vinput, shift, verbose=True)
    print("\nКороткий вывод:")
    print(format_perm(result))


if __name__ == "__main__":
    run_example()
