"""
Комбинаторные системы кодирования:
- вектор в смешанной системе счисления `M`;
- перестановки `P_n` и вектор инверсий `T_n`;
- размещения `A(n, k)`;
- сочетания `C(n, k)`;
- сочетания с повторениями `C̄(n, k)` через бинарное кодирование.

Файл ориентирован на учебный пошаговый разбор.
"""

from math import factorial
from typing import List, Sequence, Tuple


# ------------------------------------------------------------
# Общие служебные функции
# ------------------------------------------------------------


def product(values: Sequence[int]) -> int:
    """Перемножает числа последовательности."""
    out = 1
    for v in values:
        out *= v
    return out


def format_tuple(values: Sequence[int]) -> str:
    """Форматирует кортеж в фигурных скобках."""
    return "{" + ", ".join(str(v) for v in values) + "}"


def validate_nonnegative(values: Sequence[int], name: str) -> None:
    """Проверяет, что все элементы неотрицательны."""
    for v in values:
        if v < 0:
            raise ValueError(f"В {name} найдено отрицательное значение: {v}.")


# ------------------------------------------------------------
# 1) Смешанная система счисления M
# ------------------------------------------------------------


def mixed_base_size(radices: Sequence[int]) -> int:
    """Размер множества M для заданных оснований."""
    if not radices:
        raise ValueError("Список оснований не должен быть пустым.")
    validate_nonnegative(radices, "radices")
    if any(r <= 0 for r in radices):
        raise ValueError("Каждое основание должно быть положительным.")
    return product(radices)


def mixed_lex_weights(radices: Sequence[int]) -> List[int]:
    """
    Веса для лексикографического порядка (слева направо):
    x[i] = произведение оснований правее i.
    """
    n = len(radices)
    w = [1] * n
    for i in range(n):
        w[i] = product(radices[i + 1 :]) if i + 1 < n else 1
    return w


def validate_mixed_vector(vector: Sequence[int], radices: Sequence[int]) -> None:
    """Проверяет корректность вектора в смешанной системе."""
    if len(vector) != len(radices):
        raise ValueError("Длина вектора и число оснований должны совпадать.")
    for i, (v, base) in enumerate(zip(vector, radices)):
        if not (0 <= v < base):
            raise ValueError(
                f"Компонента r[{i}]={v} вне диапазона [0, {base - 1}]."
            )


def rank_mixed_lex(vector: Sequence[int], radices: Sequence[int]) -> Tuple[int, List[str]]:
    """Ранг вектора в лексикографическом порядке."""
    validate_mixed_vector(vector, radices)
    weights = mixed_lex_weights(radices)
    steps: List[str] = []
    rank = 0
    for i, (v, w) in enumerate(zip(vector, weights)):
        term = v * w
        rank += term
        steps.append(f"i={i}: r[{i}]={v}, x[{i}]={w}, вклад={term}, накоплено={rank}")
    return rank, steps


def unrank_mixed_lex(rank: int, radices: Sequence[int]) -> Tuple[List[int], List[str]]:
    """Восстанавливает вектор по рангу в лексикографическом порядке."""
    size = mixed_base_size(radices)
    if not (0 <= rank < size):
        raise ValueError(f"Ранг {rank} вне диапазона [0, {size - 1}].")

    weights = mixed_lex_weights(radices)
    remainder = rank
    out: List[int] = []
    steps: List[str] = []
    for i, (base, w) in enumerate(zip(radices, weights)):
        digit = remainder // w
        remainder %= w
        if digit >= base:
            raise ValueError("Получена компонента вне основания; проверьте входные данные.")
        out.append(digit)
        steps.append(f"i={i}: digit={digit}, остаток={remainder}")
    return out, steps


def rank_mixed_colex(vector: Sequence[int], radices: Sequence[int]) -> int:
    """Ранг в колексикографическом порядке (сравнение справа налево)."""
    rev_vec = list(reversed(vector))
    rev_rad = list(reversed(radices))
    r, _ = rank_mixed_lex(rev_vec, rev_rad)
    return r


def unrank_mixed_colex(rank: int, radices: Sequence[int]) -> List[int]:
    """Обратное преобразование для колексикографического порядка."""
    rev_rad = list(reversed(radices))
    rev_vec, _ = unrank_mixed_lex(rank, rev_rad)
    return list(reversed(rev_vec))


def rank_mixed(vector: Sequence[int], radices: Sequence[int], order: str) -> int:
    """
    Универсальный ранг.

    Поддерживаемые порядки перечисления:
    - `lex` — лексикографический;
    - `anti_lex` — обратный лексикографический;
    - `colex` — колексикографический;
    - `anti_colex` — обратный колексикографический.
    """
    size = mixed_base_size(radices)
    if order == "lex":
        return rank_mixed_lex(vector, radices)[0]
    if order == "anti_lex":
        return size - 1 - rank_mixed_lex(vector, radices)[0]
    if order == "colex":
        return rank_mixed_colex(vector, radices)
    if order == "anti_colex":
        return size - 1 - rank_mixed_colex(vector, radices)
    raise ValueError("Неизвестный тип порядка.")


def unrank_mixed(rank: int, radices: Sequence[int], order: str) -> List[int]:
    """Универсальное обратное преобразование."""
    size = mixed_base_size(radices)
    if order == "lex":
        return unrank_mixed_lex(rank, radices)[0]
    if order == "anti_lex":
        return unrank_mixed_lex(size - 1 - rank, radices)[0]
    if order == "colex":
        return unrank_mixed_colex(rank, radices)
    if order == "anti_colex":
        return unrank_mixed_colex(size - 1 - rank, radices)
    raise ValueError("Неизвестный тип порядка.")


def enumerate_mixed(radices: Sequence[int], order: str) -> List[List[int]]:
    """Перечисляет все векторы M в заданном порядке."""
    size = mixed_base_size(radices)
    return [unrank_mixed(i, radices, order) for i in range(size)]


# ------------------------------------------------------------
# 2) Перестановки P_n и вектор инверсий T_n
# ------------------------------------------------------------


def validate_permutation(perm: Sequence[int]) -> None:
    """Проверяет корректность перестановки 0..n-1."""
    n = len(perm)
    if sorted(perm) != list(range(n)):
        raise ValueError(f"Некорректная перестановка: {perm}.")


def permutation_to_inversion_vector(perm: Sequence[int]) -> Tuple[List[int], List[str]]:
    """
    Строит вектор инверсий T:
    t[i] = число элементов справа, меньших perm[i].
    """
    validate_permutation(perm)
    n = len(perm)
    t = [0] * n
    steps: List[str] = []
    for i in range(n):
        cnt = sum(1 for j in range(i + 1, n) if perm[j] < perm[i])
        t[i] = cnt
        steps.append(f"i={i}: p[i]={perm[i]}, меньших справа={cnt}")
    return t, steps


def inversion_vector_to_permutation(t: Sequence[int]) -> Tuple[List[int], List[str]]:
    """Восстанавливает перестановку по вектору инверсий."""
    n = len(t)
    available = list(range(n))
    out = [0] * n
    steps: List[str] = []
    for i in range(n):
        if not (0 <= t[i] < len(available)):
            raise ValueError(
                f"t[{i}]={t[i]} вне диапазона [0, {len(available) - 1}] для корректного вектора."
            )
        out[i] = available.pop(t[i])
        steps.append(f"i={i}: берем индекс {t[i]} из доступных -> {out[i]}, осталось {available}")
    return out, steps


def rank_permutation_lehmer(perm: Sequence[int]) -> Tuple[int, List[str]]:
    """Ранг перестановки по коду Лемера."""
    t, steps_t = permutation_to_inversion_vector(perm)
    n = len(perm)
    rank = 0
    steps = [f"T = {t}"] + steps_t
    for i in range(n):
        w = factorial(n - 1 - i)
        term = t[i] * w
        rank += term
        steps.append(f"i={i}: t[i]={t[i]}, вес={(n-1-i)}!={w}, вклад={term}, накоплено={rank}")
    return rank, steps


def unrank_permutation_lehmer(n: int, rank: int) -> Tuple[List[int], List[str]]:
    """Восстанавливает перестановку по рангу."""
    total = factorial(n)
    if not (0 <= rank < total):
        raise ValueError(f"Ранг {rank} вне диапазона [0, {total - 1}].")

    t = [0] * n
    rem = rank
    steps: List[str] = []
    for i in range(n):
        w = factorial(n - 1 - i)
        t[i] = rem // w
        rem %= w
        steps.append(f"i={i}: t[i]={t[i]}, остаток={rem}")

    perm, steps_p = inversion_vector_to_permutation(t)
    return perm, [f"T = {t}"] + steps + steps_p


# ------------------------------------------------------------
# 3) Размещения A(n, k)
# ------------------------------------------------------------


def validate_arrangement(arr: Sequence[int], n: int) -> None:
    """Проверяет корректность размещения длины k из 0..n-1."""
    if any(not (0 <= x < n) for x in arr):
        raise ValueError("Элемент размещения вне диапазона 0..n-1.")
    if len(set(arr)) != len(arr):
        raise ValueError("В размещении не должно быть повторов.")


def arrangements_count(n: int, k: int) -> int:
    """Число размещений A(n, k)."""
    if not (0 <= k <= n):
        raise ValueError("Требуется 0 <= k <= n.")
    return factorial(n) // factorial(n - k)


def arrangement_to_digits(arr: Sequence[int], n: int) -> Tuple[List[int], List[str]]:
    """
    Кодирует размещение в позиционные цифры:
    d[i] = индекс arr[i] в текущем списке доступных значений.
    """
    validate_arrangement(arr, n)
    available = list(range(n))
    digits: List[int] = []
    steps: List[str] = []
    for i, value in enumerate(arr):
        idx = available.index(value)
        digits.append(idx)
        steps.append(f"i={i}: значение={value}, индекс среди доступных={idx}, доступные={available}")
        available.pop(idx)
    return digits, steps


def arrangement_rank(arr: Sequence[int], n: int) -> Tuple[int, List[str]]:
    """Ранг размещения в лексикографическом порядке."""
    k = len(arr)
    digits, steps_d = arrangement_to_digits(arr, n)
    rank = 0
    steps = [f"d = {digits}"] + steps_d
    for i in range(k):
        w = arrangements_count(n - i - 1, k - i - 1)
        term = digits[i] * w
        rank += term
        steps.append(f"i={i}: d[i]={digits[i]}, вес=A({n-i-1},{k-i-1})={w}, вклад={term}, накоплено={rank}")
    return rank, steps


def arrangement_unrank(n: int, k: int, rank: int) -> Tuple[List[int], List[str]]:
    """Восстанавливает размещение по рангу."""
    total = arrangements_count(n, k)
    if not (0 <= rank < total):
        raise ValueError(f"Ранг {rank} вне диапазона [0, {total - 1}].")

    available = list(range(n))
    arr: List[int] = []
    rem = rank
    steps: List[str] = []
    for i in range(k):
        w = arrangements_count(n - i - 1, k - i - 1)
        idx = rem // w
        rem %= w
        if idx >= len(available):
            raise ValueError("Некорректный индекс при восстановлении размещения.")
        value = available.pop(idx)
        arr.append(value)
        steps.append(
            f"i={i}: вес={w}, индекс={idx}, выбран={value}, остаток={rem}, доступные={available}"
        )
    return arr, steps


# ------------------------------------------------------------
# 4) Сочетания C(n, k)
# ------------------------------------------------------------


def choose(n: int, k: int) -> int:
    """Биномиальный коэффициент C(n, k)."""
    if k < 0 or n < 0 or k > n:
        return 0
    k = min(k, n - k)
    value = 1
    for i in range(1, k + 1):
        value = value * (n - k + i) // i
    return value


def validate_combination(combo: Sequence[int], n: int) -> None:
    """Проверяет корректность сочетания без повторений."""
    prev = -1
    for x in combo:
        if not (0 <= x < n):
            raise ValueError(f"Элемент {x} вне диапазона [0, {n - 1}].")
        if x <= prev:
            raise ValueError("Сочетание должно быть строго возрастающим.")
        prev = x


def combination_rank(combo: Sequence[int], n: int) -> Tuple[int, List[str]]:
    """Ранг сочетания в лексикографическом порядке."""
    validate_combination(combo, n)
    k = len(combo)
    steps: List[str] = []

    def rec(cur: List[int], cur_k: int, cur_n: int, depth: int = 0) -> int:
        indent = "  " * depth
        if cur_k == 0 or cur_k == cur_n:
            steps.append(f"{indent}База: k={cur_k}, n={cur_n}, вклад=0")
            return 0
        if cur[0] == 0:
            steps.append(f"{indent}Первый элемент 0: переходим к подзадаче (k-1, n-1)")
            return rec([x - 1 for x in cur[1:]], cur_k - 1, cur_n - 1, depth + 1)
        head = choose(cur_n - 1, cur_k - 1)
        steps.append(
            f"{indent}Первый элемент >0: добавляем C({cur_n-1},{cur_k-1})={head} и сдвигаем все -1"
        )
        return head + rec([x - 1 for x in cur], cur_k, cur_n - 1, depth + 1)

    rank = rec(list(combo), k, n)
    return rank, steps


def combination_unrank(rank: int, k: int, n: int) -> Tuple[List[int], List[str]]:
    """Восстанавливает сочетание по рангу."""
    total = choose(n, k)
    if not (0 <= rank < total):
        raise ValueError(f"Ранг {rank} вне диапазона [0, {total - 1}].")
    steps: List[str] = []

    def rec(r: int, ck: int, cn: int, depth: int = 0) -> List[int]:
        indent = "  " * depth
        if ck == 0:
            steps.append(f"{indent}База: k=0 -> пустое сочетание")
            return []
        if ck == cn:
            steps.append(f"{indent}База: k=n -> {list(range(cn))}")
            return list(range(cn))
        head = choose(cn - 1, ck - 1)
        if r < head:
            steps.append(f"{indent}r={r} < {head}: выбираем 0 и идем в (r, k-1, n-1)")
            sub = rec(r, ck - 1, cn - 1, depth + 1)
            return [0] + [x + 1 for x in sub]
        steps.append(
            f"{indent}r={r} >= {head}: пропускаем блок, идем в (r-{head}, k, n-1) и +1 к элементам"
        )
        sub = rec(r - head, ck, cn - 1, depth + 1)
        return [x + 1 for x in sub]

    combo = rec(rank, k, n)
    return combo, steps


# ------------------------------------------------------------
# 5) Сочетания с повторениями C̄(n, k)
# ------------------------------------------------------------


def validate_multicombination(multicomb: Sequence[int], n: int) -> None:
    """Проверяет сочетание с повторениями (неубывающая последовательность)."""
    prev = -1
    for x in multicomb:
        if not (0 <= x < n):
            raise ValueError(f"Элемент {x} вне диапазона [0, {n - 1}].")
        if x < prev:
            raise ValueError("Для сочетания с повторениями требуется неубывающий порядок.")
        prev = x


def multicomb_count(n: int, k: int) -> int:
    """Число сочетаний с повторениями: C(n+k-1, k)."""
    return choose(n + k - 1, k)


def multicomb_to_binary(multicomb: Sequence[int], n: int) -> Tuple[List[int], List[int]]:
    """
    Кодирует сочетание с повторениями в бинарный вектор длины n+k-1:
    позиции единиц: b_i = multicomb_i + i.
    """
    validate_multicombination(multicomb, n)
    k = len(multicomb)
    total_len = n + k - 1
    ones_pos = [multicomb[i] + i for i in range(k)]
    bits = [0] * total_len
    for p in ones_pos:
        bits[p] = 1
    return ones_pos, bits


def binary_to_multicomb(ones_pos: Sequence[int]) -> List[int]:
    """Обратное преобразование: b_i -> c_i = b_i - i."""
    return [ones_pos[i] - i for i in range(len(ones_pos))]


def multicomb_rank(multicomb: Sequence[int], n: int) -> Tuple[int, List[str]]:
    """Ранг сочетания с повторениями через отображение в обычное сочетание."""
    ones_pos, bits = multicomb_to_binary(multicomb, n)
    total_len = len(bits)
    rank, steps = combination_rank(ones_pos, total_len)
    out_steps = [
        f"ones_pos = {ones_pos}",
        f"binary = {bits}",
        f"Переход к C({total_len},{len(ones_pos)}) и вычисление ранга:",
    ] + steps
    return rank, out_steps


def multicomb_unrank(rank: int, n: int, k: int) -> Tuple[List[int], List[str]]:
    """Обратное преобразование ранга в сочетание с повторениями."""
    total_len = n + k - 1
    ones_pos, steps = combination_unrank(rank, k, total_len)
    multicomb = binary_to_multicomb(ones_pos)
    bits = [0] * total_len
    for p in ones_pos:
        bits[p] = 1
    out_steps = steps + [
        f"ones_pos = {ones_pos}",
        f"binary = {bits}",
        f"multicomb = {multicomb}",
    ]
    return multicomb, out_steps


# ------------------------------------------------------------
# Демонстрация
# ------------------------------------------------------------


def run_mixed_demo() -> None:
    """Демонстрация M с четырьмя порядками."""
    print("=== M: смешанная система счисления ===")
    radices = [3, 2]
    size = mixed_base_size(radices)
    weights = mixed_lex_weights(radices)
    print(f"m = {radices}, |M| = {size}, x_M = {weights}")

    order_labels = [
        ("lex", "лексикографический"),
        ("anti_lex", "обратный лексикографический"),
        ("colex", "колексикографический"),
        ("anti_colex", "обратный колексикографический"),
    ]
    for order_code, order_name in order_labels:
        seq = enumerate_mixed(radices, order_code)
        print(f"{order_name} ({order_code}): " + ", ".join(format_tuple(v) for v in seq))

    sample = [2, 1]
    rank, steps = rank_mixed_lex(sample, radices)
    print(f"\nРанг в лексикографическом порядке для r={sample}: N={rank}")
    for s in steps:
        print("  " + s)
    back, steps_back = unrank_mixed_lex(rank, radices)
    print(f"Обратное восстановление: {back}")
    for s in steps_back:
        print("  " + s)


def run_permutation_demo() -> None:
    """Демонстрация P_n и T_n."""
    print("\n=== P_n (перестановки) и T_n (векторы инверсий) ===")
    p = [4, 1, 0, 5, 3, 2]
    t, steps_t = permutation_to_inversion_vector(p)
    print(f"p = {p}")
    print(f"T(p) = {t}")
    for s in steps_t:
        print("  " + s)

    p_back, steps_back = inversion_vector_to_permutation(t)
    print(f"Восстановление p из T: {p_back}")
    for s in steps_back:
        print("  " + s)

    rank, steps_rank = rank_permutation_lehmer(p)
    print(f"Ранг перестановки: {rank}")
    for s in steps_rank:
        print("  " + s)

    p2, steps_unrank = unrank_permutation_lehmer(len(p), rank)
    print(f"Обратное восстановление по рангу: {p2}")
    for s in steps_unrank:
        print("  " + s)


def run_arrangement_demo() -> None:
    """Демонстрация размещений A(n, k)."""
    print("\n=== A(n, k): размещения ===")
    n, k = 7, 5
    a = [3, 1, 2, 0, 5]
    r, steps = arrangement_rank(a, n)
    print(f"a = {a}, n={n}, k={k}, A(n,k)={arrangements_count(n,k)}")
    print(f"Ранг = {r}")
    for s in steps:
        print("  " + s)

    a_back, steps_back = arrangement_unrank(n, k, r)
    print(f"Обратное восстановление: {a_back}")
    for s in steps_back:
        print("  " + s)


def run_combination_demo() -> None:
    """Демонстрация C(n, k)."""
    print("\n=== C(n, k): сочетания ===")
    n, k = 8, 4
    c = [1, 4, 5, 7]
    rank, steps = combination_rank(c, n)
    print(f"c = {c}, C({n},{k}) = {choose(n,k)}, ранг = {rank}")
    for s in steps:
        print("  " + s)
    c_back, steps_back = combination_unrank(rank, k, n)
    print(f"Обратное восстановление: {c_back}")
    for s in steps_back:
        print("  " + s)


def run_multicomb_demo() -> None:
    """Демонстрация C̄(n, k)."""
    print("\n=== C̄(n, k): сочетания с повторениями ===")
    n, k = 5, 4
    cbar = [0, 1, 1, 3]
    rank, steps = multicomb_rank(cbar, n)
    print(f"c̄ = {cbar}, C̄({n},{k}) = {multicomb_count(n,k)}, ранг = {rank}")
    for s in steps:
        print("  " + s)
    cbar_back, steps_back = multicomb_unrank(rank, n, k)
    print(f"Обратное восстановление: {cbar_back}")
    for s in steps_back:
        print("  " + s)


def run_example() -> None:
    """Общий запуск демонстраций."""
    run_mixed_demo()
    run_permutation_demo()
    run_arrangement_demo()
    run_combination_demo()
    run_multicomb_demo()


if __name__ == "__main__":
    run_example()
