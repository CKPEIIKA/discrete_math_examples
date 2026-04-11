"""
Калькулятор задачи о назначениях венгерским методом.

Поддерживает:
- задачу минимизации затрат/времени;
- задачу максимизации предпочтений через приведение к минимизации;
- запрещённые назначения (ячейка `None`).

Источник:
Kuhn, H. W. (1955).
The Hungarian Method for the assignment problem.
Naval Research Logistics Quarterly, 2(1-2), 83-97.
https://doi.org/10.1002/nav.3800020109
"""

from dataclasses import dataclass
from typing import List, Optional, Tuple


Number = int
RawMatrix = List[List[Optional[Number]]]
CostMatrix = List[List[Number]]
BoolMatrix = List[List[bool]]


@dataclass
class AssignmentResult:
    """Результат решения задачи о назначениях."""

    assignments: List[Tuple[str, str, int]]
    total_value: int
    objective: str  # режим оптимизации: минимум или максимум


def copy_matrix(matrix: CostMatrix) -> CostMatrix:
    """Глубокая копия числовой матрицы."""
    return [row[:] for row in matrix]


def format_numeric_matrix(
    matrix: CostMatrix,
    row_labels: List[str],
    col_labels: List[str],
    allowed: Optional[BoolMatrix] = None,
) -> str:
    """Форматирует матрицу для печати."""
    if not matrix:
        return "(пустая матрица)"

    body: List[List[str]] = []
    for i in range(len(matrix)):
        row_vals: List[str] = []
        for j in range(len(matrix[0])):
            if allowed is not None and not allowed[i][j]:
                row_vals.append("-")
            else:
                row_vals.append(str(matrix[i][j]))
        body.append(row_vals)

    widths = [len(col_labels[j]) for j in range(len(col_labels))]
    for j in range(len(col_labels)):
        for i in range(len(body)):
            widths[j] = max(widths[j], len(body[i][j]))
    row_w = max(len(""), max(len(r) for r in row_labels))

    header = " " * (row_w + 1) + " ".join(col_labels[j].rjust(widths[j]) for j in range(len(col_labels)))
    lines = [header]
    for i, rlab in enumerate(row_labels):
        lines.append(rlab.rjust(row_w) + " " + " ".join(body[i][j].rjust(widths[j]) for j in range(len(col_labels))))
    return "\n".join(lines)


def ensure_balanced(
    raw: RawMatrix,
    row_labels: List[str],
    col_labels: List[str],
    objective: str,
) -> Tuple[RawMatrix, List[str], List[str], int, int]:
    """
    Балансирует задачу добавлением фиктивных строк/столбцов.

    Для режимов минимизации и максимизации в фиктивных ячейках используем 0.
    """
    rows = len(raw)
    cols = len(raw[0]) if rows else 0
    n = max(rows, cols)

    out: RawMatrix = [row[:] for row in raw]
    out_rows = row_labels[:]
    out_cols = col_labels[:]

    if rows < n:
        for i in range(n - rows):
            out.append([0] * cols)
            out_rows.append(f"DummyR{i + 1}")

    if cols < n:
        for i in range(len(out)):
            out[i].extend([0] * (n - cols))
        for j in range(n - cols):
            out_cols.append(f"DummyC{j + 1}")

    return out, out_rows, out_cols, rows, cols


def build_cost_and_allowed(raw: RawMatrix, objective: str) -> Tuple[CostMatrix, BoolMatrix, CostMatrix]:
    """
    Строит матрицу затрат для формулировки минимизации и маску допустимых ячеек.

    Возвращает:
    - transformed: матрица, с которой работает венгерский алгоритм;
    - allowed: маска допустимых назначений;
    - original_numeric: исходная числовая матрица (для итоговой суммы).
    """
    n = len(raw)
    allowed: BoolMatrix = [[raw[i][j] is not None for j in range(n)] for i in range(n)]

    # Числовая версия исходной матрицы (в запрещённых ячейках временно ставим 0).
    original_numeric: CostMatrix = [[0] * n for _ in range(n)]
    values: List[int] = []
    for i in range(n):
        for j in range(n):
            if raw[i][j] is not None:
                val = int(raw[i][j])  # Явное приведение к целому.
                original_numeric[i][j] = val
                values.append(val)

    if not values:
        raise ValueError("Нет ни одной допустимой ячейки для назначения.")

    if objective == "min":
        transformed = [[0] * n for _ in range(n)]
        for i in range(n):
            for j in range(n):
                if allowed[i][j]:
                    transformed[i][j] = original_numeric[i][j]
                else:
                    transformed[i][j] = 10**9
        return transformed, allowed, original_numeric

    if objective == "max":
        max_val = max(values)
        transformed = [[0] * n for _ in range(n)]
        for i in range(n):
            for j in range(n):
                if allowed[i][j]:
                    transformed[i][j] = max_val - original_numeric[i][j]
                else:
                    transformed[i][j] = 10**9
        return transformed, allowed, original_numeric

    raise ValueError("objective должен быть 'min' или 'max'.")


def reduce_rows(cost: CostMatrix, allowed: BoolMatrix) -> List[int]:
    """Вычитает минимум по каждой строке (только по допустимым ячейкам)."""
    n = len(cost)
    mins: List[int] = []
    for i in range(n):
        row_vals = [cost[i][j] for j in range(n) if allowed[i][j]]
        if not row_vals:
            raise ValueError(f"Строка {i} не имеет допустимых назначений.")
        m = min(row_vals)
        mins.append(m)
        for j in range(n):
            if allowed[i][j]:
                cost[i][j] -= m
    return mins


def reduce_cols(cost: CostMatrix, allowed: BoolMatrix) -> List[int]:
    """Вычитает минимум по каждому столбцу (только по допустимым ячейкам)."""
    n = len(cost)
    mins: List[int] = []
    for j in range(n):
        col_vals = [cost[i][j] for i in range(n) if allowed[i][j]]
        if not col_vals:
            raise ValueError(f"Столбец {j} не имеет допустимых назначений.")
        m = min(col_vals)
        mins.append(m)
        for i in range(n):
            if allowed[i][j]:
                cost[i][j] -= m
    return mins


def maximum_matching_on_zeros(cost: CostMatrix, allowed: BoolMatrix) -> Tuple[List[int], List[int], int]:
    """
    Максимальное паросочетание в графе нулевых ячеек.

    Возвращает:
    - row_to_col (для каждой строки назначенный столбец или -1);
    - col_to_row (для каждого столбца назначенная строка или -1);
    - размер паросочетания.
    """
    n = len(cost)
    row_to_col = [-1] * n
    col_to_row = [-1] * n

    def dfs(r: int, seen_cols: List[bool]) -> bool:
        for c in range(n):
            if not allowed[r][c]:
                continue
            if cost[r][c] != 0:
                continue
            if seen_cols[c]:
                continue
            seen_cols[c] = True
            if col_to_row[c] == -1 or dfs(col_to_row[c], seen_cols):
                col_to_row[c] = r
                row_to_col[r] = c
                return True
        return False

    match_size = 0
    for r in range(n):
        seen = [False] * n
        if dfs(r, seen):
            match_size += 1

    return row_to_col, col_to_row, match_size


def min_zero_cover_from_matching(
    cost: CostMatrix, allowed: BoolMatrix, row_to_col: List[int], col_to_row: List[int]
) -> Tuple[List[bool], List[bool], int]:
    """
    Находит минимальное покрытие нулей линиями (теорема Кёнига).

    Возвращает:
    - cover_rows: какие строки покрыты линией;
    - cover_cols: какие столбцы покрыты линией;
    - число линий.
    """
    n = len(cost)
    visited_rows = [False] * n
    visited_cols = [False] * n

    queue: List[int] = []
    for r in range(n):
        if row_to_col[r] == -1:
            visited_rows[r] = True
            queue.append(r)

    # Поиск чередующихся путей:
    # из строки идем по нулевым ребрам, не входящим в текущее паросочетание;
    # из столбца идем по ребру паросочетания обратно в строку.
    q_head = 0
    while q_head < len(queue):
        r = queue[q_head]
        q_head += 1

        for c in range(n):
            if not allowed[r][c] or cost[r][c] != 0:
                continue
            if row_to_col[r] == c:
                continue
            if not visited_cols[c]:
                visited_cols[c] = True
                rr = col_to_row[c]
                if rr != -1 and not visited_rows[rr]:
                    visited_rows[rr] = True
                    queue.append(rr)

    cover_rows = [not visited_rows[r] for r in range(n)]
    cover_cols = [visited_cols[c] for c in range(n)]
    lines = sum(1 for x in cover_rows if x) + sum(1 for x in cover_cols if x)
    return cover_rows, cover_cols, lines


def adjust_by_smallest_uncovered(cost: CostMatrix, allowed: BoolMatrix, cover_rows: List[bool], cover_cols: List[bool]) -> int:
    """
    Корректирует таблицу:
    - вычитает k из непокрытых ячеек;
    - прибавляет k в ячейках на пересечении двух линий.
    Возвращает k.
    """
    n = len(cost)
    uncovered_vals: List[int] = []
    for i in range(n):
        if cover_rows[i]:
            continue
        for j in range(n):
            if cover_cols[j]:
                continue
            if allowed[i][j]:
                uncovered_vals.append(cost[i][j])

    if not uncovered_vals:
        raise ValueError("Нет непокрытых допустимых ячеек для корректировки.")

    k = min(uncovered_vals)
    for i in range(n):
        for j in range(n):
            if not allowed[i][j]:
                continue
            if (not cover_rows[i]) and (not cover_cols[j]):
                cost[i][j] -= k
            elif cover_rows[i] and cover_cols[j]:
                cost[i][j] += k
    return k


def solve_hungarian_detailed(
    raw: RawMatrix,
    row_labels: List[str],
    col_labels: List[str],
    objective: str,
    title: str,
) -> AssignmentResult:
    """
    Решает задачу о назначениях с подробным пошаговым выводом.
    """
    print(f"\n==================== {title} ====================")

    balanced_raw, balanced_rows, balanced_cols, orig_row_count, orig_col_count = ensure_balanced(
        raw, row_labels, col_labels, objective
    )
    n = len(balanced_raw)

    print(f"Размер исходной таблицы: {len(raw)} x {len(raw[0])}")
    if len(raw) == len(raw[0]):
        print("Задача сбалансирована.")
    else:
        print(f"Задача несбалансирована, добавлены фиктивные элементы до размера {n} x {n}.")

    transformed, allowed, original_numeric = build_cost_and_allowed(balanced_raw, objective)

    print("\nИсходная таблица:")
    print(format_numeric_matrix(original_numeric, balanced_rows, balanced_cols, allowed=allowed))

    if objective == "max":
        print("\nПреобразование задачи максимизации к минимизации (матрица альтернативных затрат):")
        print(format_numeric_matrix(transformed, balanced_rows, balanced_cols, allowed=allowed))

    work = copy_matrix(transformed)

    print("\nШаг 1: редукция по строкам.")
    row_mins = reduce_rows(work, allowed)
    print("Минимумы строк:", ", ".join(f"{balanced_rows[i]}:{row_mins[i]}" for i in range(n)))
    print(format_numeric_matrix(work, balanced_rows, balanced_cols, allowed=allowed))

    print("\nШаг 2: редукция по столбцам.")
    col_mins = reduce_cols(work, allowed)
    print("Минимумы столбцов:", ", ".join(f"{balanced_cols[j]}:{col_mins[j]}" for j in range(n)))
    print(format_numeric_matrix(work, balanced_rows, balanced_cols, allowed=allowed))

    iteration = 0
    while True:
        iteration += 1
        row_to_col, col_to_row, match_size = maximum_matching_on_zeros(work, allowed)
        cover_rows, cover_cols, lines = min_zero_cover_from_matching(work, allowed, row_to_col, col_to_row)

        print(f"\nИтерация покрытия нулей №{iteration}:")
        print(f"Размер максимального паросочетания по нулям: {match_size}")
        print(f"Минимальное число линий для покрытия всех нулей: {lines}")
        print("Покрытые строки:", ", ".join(balanced_rows[i] for i, x in enumerate(cover_rows) if x) or "-")
        print("Покрытые столбцы:", ", ".join(balanced_cols[j] for j, x in enumerate(cover_cols) if x) or "-")

        if lines == n:
            print("Число линий равно размеру матрицы: достигнута оптимальность.")
            break

        k = adjust_by_smallest_uncovered(work, allowed, cover_rows, cover_cols)
        print(f"Минимальный непокрытый элемент k = {k}")
        print("Обновлённая таблица после корректировки:")
        print(format_numeric_matrix(work, balanced_rows, balanced_cols, allowed=allowed))

    row_to_col, _, match_size = maximum_matching_on_zeros(work, allowed)
    if match_size != n:
        raise ValueError("Не удалось построить полное назначение. Вероятно, ограничения недопустимы.")

    assignments: List[Tuple[str, str, int]] = []
    total = 0
    impossible = False

    for i in range(orig_row_count):
        j = row_to_col[i]
        if j < 0 or j >= orig_col_count:
            # Назначение на фиктивный столбец для реальной строки означает дефицит реальных работ.
            impossible = True
            continue
        if not allowed[i][j]:
            impossible = True
            continue
        val = original_numeric[i][j]
        assignments.append((balanced_rows[i], balanced_cols[j], val))
        total += val

    if impossible:
        raise ValueError("Нет допустимого полного назначения без запрещённых ячеек.")

    print("\nОптимальные назначения:")
    for r, c, v in assignments:
        if objective == "min":
            print(f"  {r} -> {c}, стоимость = {v}")
        else:
            print(f"  {r} -> {c}, предпочтение = {v}")

    if objective == "min":
        print(f"Итоговая минимальная стоимость: {total}")
    else:
        print(f"Итоговый максимальный суммарный балл предпочтений: {total}")

    return AssignmentResult(assignments=assignments, total_value=total, objective=objective)


def run_examples() -> None:
    """Запускает примеры из задания пользователя."""
    # ------------------------------------------------------------------
    # Пример 1 (минимизация): программисты и программы
    # ------------------------------------------------------------------
    matrix1: RawMatrix = [
        [6, 3, 5],
        [5, 9, 2],
        [5, 7, 8],
    ]
    rows1 = ["Prog1", "Prog2", "Prog3"]
    cols1 = ["A", "B", "C"]

    solve_hungarian_detailed(
        raw=matrix1,
        row_labels=rows1,
        col_labels=cols1,
        objective="min",
        title="Пример 1: минимизация (время программирования)",
    )

    # ------------------------------------------------------------------
    # Пример 2 (максимизация): пилоты и рейсы с запретами
    # ------------------------------------------------------------------
    matrix2: RawMatrix = [
        [8, 2, None, 5, 4],
        [10, 9, 2, 8, 4],
        [5, 4, 9, 6, None],
        [3, 6, 2, 8, 7],
        [5, 6, 10, 4, 3],
    ]
    rows2 = ["A", "B", "C", "D", "E"]
    cols2 = ["I", "II", "III", "IV", "V"]

    solve_hungarian_detailed(
        raw=matrix2,
        row_labels=rows2,
        col_labels=cols2,
        objective="max",
        title="Пример 2: максимизация (предпочтения пилотов)",
    )

    # ------------------------------------------------------------------
    # Пример 3 (минимизация): контрольный пример из условия
    # ------------------------------------------------------------------
    matrix3: RawMatrix = [
        [10, 5, 13, 15, 16],
        [3, 9, 18, 13, 6],
        [10, 7, 2, 2, 2],
        [7, 11, 9, 7, 12],
        [7, 9, 10, 4, 12],
    ]
    rows3 = ["A", "B", "C", "D", "E"]
    cols3 = ["I", "II", "III", "IV", "V"]

    solve_hungarian_detailed(
        raw=matrix3,
        row_labels=rows3,
        col_labels=cols3,
        objective="min",
        title="Пример 3: минимизация (контрольная таблица из задания)",
    )


if __name__ == "__main__":
    run_examples()
