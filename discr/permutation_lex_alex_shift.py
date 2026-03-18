"""
Сдвиг перестановки в лексикографическом и антилексикографическом порядке.

Алгоритмическая основа:
ранжирование и разранжирование перестановок
(код Лемера, факториальная система счисления).

Источник:
D. H. Lehmer (1960). Teaching combinatorial tricks to a computer.
Proceedings of Symposia in Applied Mathematics, 10, 179-193.
Также см. D. E. Knuth, The Art of Computer Programming, Vol. 4A.
"""

import math
from typing import List


# ------------------------------------------------------------
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ------------------------------------------------------------


def validate_permutation(values: List[int]) -> None:
    """
    Проверяет, что values — корректная перестановка из 0..n-1.
    """
    n = len(values)
    if sorted(values) != list(range(n)):
        raise ValueError(
            "Ожидалась перестановка чисел 0..n-1 без повторов. "
            f"Получено: {values}"
        )


def format_permutation(values: List[int]) -> str:
    """Форматирует перестановку в строку."""
    return " ".join(str(x) for x in values)


# ------------------------------------------------------------
# РАНЖИРОВАНИЕ / РАЗРАНЖИРОВАНИЕ
# ------------------------------------------------------------


def rank_permutation_lex(values: List[int]) -> int:
    """
    Лексикографический ранг перестановки (0-индексация).
    """
    n = len(values)
    if n == 0:
        return 0

    available = sorted(values)
    rank = 0

    for i, x in enumerate(values):
        index_in_available = available.index(x)
        rank += index_in_available * math.factorial(n - 1 - i)
        available.pop(index_in_available)

    return rank


def unrank_permutation_lex(rank: int, alphabet: List[int]) -> List[int]:
    """
    Восстанавливает перестановку по лексикографическому рангу (0-индексация).
    alphabet задаёт множество элементов, которые переставляются.
    """
    n = len(alphabet)
    if n == 0:
        return []

    total = math.factorial(n)
    if rank < 0 or rank >= total:
        raise ValueError(f"Ранг {rank} вне диапазона [0, {total - 1}].")

    available = sorted(alphabet)
    out: List[int] = []

    remainder = rank
    for i in range(n):
        block = math.factorial(n - 1 - i)
        idx, remainder = divmod(remainder, block)
        out.append(available.pop(idx))

    return out


# ------------------------------------------------------------
# СДВИГ ПЕРЕСТАНОВКИ
# ------------------------------------------------------------


def shift_permutation_lex_alex(
    input_perm_zero_based: List[int],
    place: int,
    anti: bool,
    reverse: bool,
    verbose: bool = True,
) -> List[int]:
    """
    Поведение функции `plex`:
    - `anti=True`: режим антилексикографического представления;
    - `reverse=True`: инвертирует направление сдвига.

    Возвращает перестановку в нулевой нумерации.
    """
    validate_permutation(input_perm_zero_based)

    input_one_based = [x + 1 for x in input_perm_zero_based]
    work = input_one_based[:]
    effective_place = place

    if anti:
        work.reverse()
        effective_place = -effective_place
    if reverse:
        effective_place = -effective_place

    total = math.factorial(len(work))
    current_rank = rank_permutation_lex(work)
    target_rank = (current_rank + effective_place) % total
    shifted = unrank_permutation_lex(target_rank, sorted(work))

    # Возврат к исходному формату.
    if anti:
        shifted = list(reversed(shifted))

    output_zero_based = [x - 1 for x in shifted]

    if verbose:
        mode_parts: List[str] = []
        mode_parts.append("антилексикографический" if anti else "лексикографический")
        if reverse:
            mode_parts.append("с реверсом направления")

        print("Режим:", ", ".join(mode_parts))
        print("Исходная перестановка:", format_permutation(input_perm_zero_based))
        print("Смещение:", place)
        print("Эффективное смещение:", effective_place)
        print("Всего перестановок:", total)
        print("Текущий ранг:", current_rank)
        print("Новый ранг:", target_rank)
        print("Результат:", format_permutation(output_zero_based))

    return output_zero_based


def plex(input_perm_zero_based: List[int], what: int, anti: bool, reverse: bool) -> List[int]:
    """
    Совместимое имя с исходной формулировкой.
    """
    return shift_permutation_lex_alex(
        input_perm_zero_based=input_perm_zero_based,
        place=what,
        anti=anti,
        reverse=reverse,
        verbose=True,
    )


# ------------------------------------------------------------
# ДЕМОНСТРАЦИЯ
# ------------------------------------------------------------


def run_example() -> None:
    """
    Демонстрация на учебных данных.
    """
    input_perm = [6, 4, 7, 0, 5, 2, 1, 3]
    place = 47
    anti = True
    reverse = True

    result = plex(input_perm, place, anti, reverse)
    print("\nКороткий итоговый вывод:")
    prefix = "обратное направление, " if reverse else ""
    prefix += "антилексикографический порядок: " if anti else "лексикографический порядок: "
    print(prefix + format_permutation(result))


if __name__ == "__main__":
    run_example()
