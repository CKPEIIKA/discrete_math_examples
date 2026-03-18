"""
Сочетания: сдвиг в лексикографическом и антилексикографическом порядке.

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


def choose(n: int, k: int) -> int:
    """Вычисляет биномиальный коэффициент C(n, k)."""
    if k < 0 or n < 0 or k > n:
        return 0
    k = min(k, n - k)
    value = 1
    for i in range(1, k + 1):
        value = value * (n - k + i) // i
    return value


def validate_combination(combo: List[int], n: int) -> None:
    """Проверяет корректность сочетания."""
    if n <= 0:
        raise ValueError("n должно быть положительным.")
    if len(combo) == 0:
        raise ValueError("Сочетание не должно быть пустым.")

    prev = -1
    for x in combo:
        if x < 0 or x >= n:
            raise ValueError(f"Элемент {x} вне диапазона [0, {n - 1}].")
        if x <= prev:
            raise ValueError("Элементы сочетания должны быть строго возрастающими.")
        prev = x


def format_combination(combo: List[int]) -> str:
    """Форматирует сочетание в строку."""
    return "{" + ", ".join(str(x) for x in combo) + "}"


# ------------------------------------------------------------
# РАНГ / РАЗРАНГ (ЛЕКСИКОГРАФИЧЕСКИЙ ПОРЯДОК)
# ------------------------------------------------------------


def unrank_combination_lex(rank: int, k: int, n: int) -> List[int]:
    """Возвращает сочетание с заданным рангом в лексикографическом порядке."""
    if k < 0 or n < 0 or k > n:
        raise ValueError("Должно выполняться 0 <= k <= n.")
    total = choose(n, k)
    if rank < 0 or rank >= total:
        raise ValueError(f"Ранг {rank} вне диапазона [0, {total - 1}].")

    if k == 0:
        return []
    if k == n:
        return list(range(n))

    head = choose(n - 1, k - 1)
    if rank < head:
        sub = unrank_combination_lex(rank, k - 1, n - 1)
        return [0] + [x + 1 for x in sub]

    sub = unrank_combination_lex(rank - head, k, n - 1)
    return [x + 1 for x in sub]


def rank_combination_lex(combo: List[int], n: int) -> int:
    """Возвращает лексикографический ранг сочетания (0-индексация)."""
    validate_combination(combo, n)
    k = len(combo)

    def _rank(cur: List[int], cur_k: int, cur_n: int) -> int:
        if cur_k == 0 or cur_k == cur_n:
            return 0
        if cur[0] == 0:
            return _rank([x - 1 for x in cur[1:]], cur_k - 1, cur_n - 1)
        return choose(cur_n - 1, cur_k - 1) + _rank([x - 1 for x in cur], cur_k, cur_n - 1)

    return _rank(combo, k, n)


# ------------------------------------------------------------
# СДВИГ В ЛЕКСИКОГРАФИЧЕСКОМ И АНТИЛЕКСИКОГРАФИЧЕСКОМ ПОРЯДКЕ
# ------------------------------------------------------------


def shift_combination(
    combo: List[int],
    n: int,
    place: int,
    anti: bool = False,
    reverse: bool = False,
    cyclic: bool = True,
) -> List[int]:
    """
    Сдвигает сочетание на `place` позиций.

    Параметры:
    - `anti=False`: лексикографический порядок;
    - `anti=True`: антилексикографический порядок (обратный лексикографическому);
    - `reverse=True`: меняет направление сдвига на противоположное.
    """
    validate_combination(combo, n)
    k = len(combo)
    total = choose(n, k)

    lex_rank = rank_combination_lex(combo, n)
    delta = -place if reverse else place

    if not anti:
        target_lex = lex_rank + delta
    else:
        # Ранг в антилексикографическом порядке выражается через лексикографический.
        rank_alex = total - 1 - lex_rank
        target_alex = rank_alex + delta
        if cyclic:
            target_alex %= total
        elif target_alex < 0 or target_alex >= total:
            raise ValueError(f"Сдвиг выводит индекс за диапазон: {target_alex}.")
        target_lex = total - 1 - target_alex

    if cyclic:
        target_lex %= total
    elif target_lex < 0 or target_lex >= total:
        raise ValueError(f"Сдвиг выводит индекс за диапазон: {target_lex}.")

    return unrank_combination_lex(target_lex, k, n)


def plex_combo(
    input_combo: List[int],
    n: int,
    place: int,
    anti: bool = False,
    reverse: bool = False,
) -> List[int]:
    """
    Совместимое имя с идеей `plex`: сдвиг в лексикографическом
    или антилексикографическом порядке.
    """
    return shift_combination(
        combo=input_combo,
        n=n,
        place=place,
        anti=anti,
        reverse=reverse,
        cyclic=True,
    )


# ------------------------------------------------------------
# ДЕМОНСТРАЦИЯ
# ------------------------------------------------------------


def run_example() -> None:
    """
    Демонстрация на учебном наборе данных.
    """
    input_combo = [3, 4, 5, 6]
    n = 8
    place = 13

    print("Исходное сочетание:", format_combination(input_combo))
    print(f"Параметры: n={n}, place={place}")
    print(f"Всего сочетаний: C({n}, {len(input_combo)})={choose(n, len(input_combo))}")

    out_lex = plex_combo(input_combo, n, place, anti=False, reverse=False)
    print("\nЛексикографический сдвиг (+13):", format_combination(out_lex))

    out_alex = plex_combo(input_combo, n, place, anti=True, reverse=False)
    print("Антилексикографический сдвиг (+13):", format_combination(out_alex))

    out_rev = plex_combo(input_combo, n, place, anti=False, reverse=True)
    print("Лексикографический сдвиг в обратном направлении (+13 => -13):", format_combination(out_rev))


if __name__ == "__main__":
    run_example()
