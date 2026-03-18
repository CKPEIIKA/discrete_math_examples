"""
Сочетания: ранжирование и разранжирование в лексикографическом порядке.

Алгоритмическая основа:
Buckles, B. P.; Lybanon, M. (1977).
Algorithm 515: Generation of a Vector from the Lexicographical Index.
ACM Transactions on Mathematical Software, 3(2), 180-182.
Сводная страница CALGO: https://calgo.acm.org/
"""

from typing import List


# ------------------------------------------------------------
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ------------------------------------------------------------


def factorial(n: int) -> int:
    """Вычисляет факториал n! (для учебных целей)."""
    if n < 0:
        raise ValueError("Факториал определен только для n >= 0.")
    if n == 0:
        return 1
    return n * factorial(n - 1)


def choose(n: int, k: int) -> int:
    """
    Вычисляет биномиальный коэффициент C(n, k).
    Формула устойчива для целых значений и не использует вещественные числа.
    """
    if k < 0 or n < 0 or k > n:
        return 0
    k = min(k, n - k)
    value = 1
    for i in range(1, k + 1):
        value = value * (n - k + i) // i
    return value


def validate_combination(combo: List[int], n: int) -> None:
    """
    Проверяет корректность сочетания.

    Требования:
    - элементы в диапазоне [0, n-1];
    - строго возрастающий порядок;
    - без повторов.
    """
    if n <= 0:
        raise ValueError("Размер множества n должен быть положительным.")
    if not combo:
        raise ValueError("Сочетание не должно быть пустым в этой демонстрации.")

    prev = -1
    for x in combo:
        if x < 0 or x >= n:
            raise ValueError(f"Элемент {x} вне диапазона [0, {n - 1}].")
        if x <= prev:
            raise ValueError("Элементы сочетания должны идти строго по возрастанию.")
        prev = x


def format_combination(combo: List[int]) -> str:
    """Возвращает красивую строку вида {1, 3, 5}."""
    return "{" + ", ".join(str(x) for x in combo) + "}"


# ------------------------------------------------------------
# АЛГОРИТМЫ РАНЖИРОВАНИЯ / РАЗРАНЖИРОВАНИЯ
# ------------------------------------------------------------


def unrank_combination(rank: int, k: int, n: int) -> List[int]:
    """
    Возвращает сочетание с заданным рангом
    (0-индексация) размера k из n элементов.
    Порядок: лексикографический.
    """
    if k < 0 or n < 0 or k > n:
        raise ValueError("Должно выполняться 0 <= k <= n.")

    total = choose(n, k)
    if rank < 0 or rank >= total:
        raise ValueError(
            f"Ранг {rank} вне диапазона [0, {total - 1}] для C({n}, {k})={total}."
        )

    if k == 0:
        return []
    if k == n:
        return list(range(n))

    head_block_size = choose(n - 1, k - 1)
    if rank < head_block_size:
        sub = unrank_combination(rank, k - 1, n - 1)
        return [0] + [x + 1 for x in sub]

    sub = unrank_combination(rank - head_block_size, k, n - 1)
    return [x + 1 for x in sub]


def rank_combination(combo: List[int], n: int) -> int:
    """
    Возвращает лексикографический индекс сочетания (0-индексация).
    """
    validate_combination(combo, n)
    k = len(combo)

    def _rank_recursive(cur_combo: List[int], cur_k: int, cur_n: int) -> int:
        if cur_k == 0 or cur_k == cur_n:
            return 0
        if cur_combo[0] == 0:
            sub = [x - 1 for x in cur_combo[1:]]
            return _rank_recursive(sub, cur_k - 1, cur_n - 1)
        sub = [x - 1 for x in cur_combo]
        return choose(cur_n - 1, cur_k - 1) + _rank_recursive(sub, cur_k, cur_n - 1)

    return _rank_recursive(combo, k, n)


def shift_combination(
    combo: List[int],
    n: int,
    place: int,
    reverse: bool = False,
    cyclic: bool = False,
) -> List[int]:
    """
    Сдвигает сочетание на place позиций в лексикографическом порядке.

    Параметры:
    - reverse=True: сдвиг в обратном направлении (параметр place берется со знаком минус);
    - cyclic=True: циклический переход по модулю C(n, k).
    """
    validate_combination(combo, n)
    k = len(combo)
    total = choose(n, k)

    delta = -place if reverse else place
    current_rank = rank_combination(combo, n)
    next_rank = current_rank + delta

    if cyclic:
        next_rank %= total
    elif next_rank < 0 or next_rank >= total:
        raise ValueError(
            f"Сдвиг выводит индекс за диапазон: {next_rank}. "
            f"Допустимо [0, {total - 1}] для C({n}, {k})={total}."
        )

    return unrank_combination(next_rank, k, n)


# ------------------------------------------------------------
# ДЕМОНСТРАЦИЯ
# ------------------------------------------------------------


def run_example() -> None:
    """
    Демонстрирует поведение на учебном примере.
    """
    combo = [3, 4, 5, 6]
    n = 8
    place = 13
    reverse = False

    print("=== Демонстрация ранжирования сочетаний ===")
    print(f"Исходное сочетание: {format_combination(combo)}")
    print(f"Параметры: n={n}, k={len(combo)}, place={place}, обратное_направление={reverse}")
    print(f"Число всех сочетаний C(n, k) = C({n}, {len(combo)}) = {choose(n, len(combo))}")

    current_rank = rank_combination(combo, n)
    print(f"Лексикографический индекс исходного сочетания: {current_rank}")

    print("\nРежим 1: строгий сдвиг (без выхода за границы).")
    try:
        shifted = shift_combination(combo, n, place, reverse=reverse, cyclic=False)
        shifted_rank = rank_combination(shifted, n)
        print(f"Сочетание после сдвига на {place}: {format_combination(shifted)}")
        print(f"Новый индекс: {shifted_rank}")
    except ValueError as exc:
        print(f"Невозможно выполнить строгий сдвиг: {exc}")

    print("\nРежим 2: циклический сдвиг (по модулю C(n, k)).")
    shifted_cyclic = shift_combination(combo, n, place, reverse=reverse, cyclic=True)
    shifted_cyclic_rank = rank_combination(shifted_cyclic, n)
    print(f"Сочетание после циклического сдвига на {place}: {format_combination(shifted_cyclic)}")
    print(f"Новый индекс: {shifted_cyclic_rank}")
    print("Проверка через обратное преобразование:")
    print(
        f"unrank_combination({shifted_cyclic_rank}, {len(combo)}, {n}) = "
        f"{format_combination(unrank_combination(shifted_cyclic_rank, len(combo), n))}"
    )


if __name__ == "__main__":
    run_example()
