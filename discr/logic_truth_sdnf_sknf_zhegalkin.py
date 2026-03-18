"""
Анализ булевого выражения:
- таблица истинности с промежуточными столбцами;
- СДНФ;
- СКНФ;
- МДНФ (минимизация в классе ДНФ);
- полином Жегалкина (алгебраическая нормальная форма, ANF — Algebraic Normal Form).

Источники:
1) Shannon, C. E. (1938).
   A Symbolic Analysis of Relay and Switching Circuits.
   https://doi.org/10.1109/T-AIEE.1938.5057767
2) Quine, W. V. (1952).
   The Problem of Simplifying Truth Functions.
3) McCluskey, E. J. (1956).
   Minimization of Boolean Functions.
4) Жегалкин И. И. (1927). О технике вычислений в символической логике.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations
from typing import Dict, FrozenSet, List, Optional, Sequence, Set, Tuple
import sys


# ------------------------------------------------------------
# Узлы синтаксического дерева
# ------------------------------------------------------------


@dataclass(frozen=True)
class Var:
    name: str


@dataclass(frozen=True)
class Const:
    value: int  # 0 или 1


@dataclass(frozen=True)
class Unary:
    op: str
    expr: "Node"


@dataclass(frozen=True)
class Binary:
    op: str
    left: "Node"
    right: "Node"


Node = Var | Const | Unary | Binary


@dataclass(frozen=True)
class Implicant:
    """Импликанта для минимизации ДНФ."""

    bits: str
    covers: FrozenSet[int]


# ------------------------------------------------------------
# Лексер
# ------------------------------------------------------------


def tokenize(expression: str) -> Tuple[List[Tuple[str, str]], List[str]]:
    """
    Токенизирует выражение.

    Поддерживаемые операторы:
    - NOT: !, ~, ¬, not
    - AND: &, *, ∧, and
    - XOR: ^, ⊕, xor
    - OR:  |, +, ∨, or
    - IMP: ->, =>, ⊃, →, imp
    - EQV: <->, ≡, ↔, equ, eqv
    - Скобки: (, )
    """
    s = expression
    i = 0
    tokens: List[Tuple[str, str]] = []
    var_order: List[str] = []
    seen_vars: set[str] = set()

    def add_var(name: str) -> None:
        if name not in seen_vars:
            seen_vars.add(name)
            var_order.append(name)

    while i < len(s):
        ch = s[i]
        if ch.isspace():
            i += 1
            continue

        if s.startswith("<->", i):
            tokens.append(("EQV", "<->"))
            i += 3
            continue
        if s.startswith("->", i):
            tokens.append(("IMP", "->"))
            i += 2
            continue
        if s.startswith("=>", i):
            tokens.append(("IMP", "=>"))
            i += 2
            continue

        if ch == "(":
            tokens.append(("LP", ch))
            i += 1
            continue
        if ch == ")":
            tokens.append(("RP", ch))
            i += 1
            continue
        if ch in ("!", "~", "¬"):
            tokens.append(("NOT", ch))
            i += 1
            continue
        if ch in ("&", "*", "∧"):
            tokens.append(("AND", ch))
            i += 1
            continue
        if ch in ("^", "⊕"):
            tokens.append(("XOR", ch))
            i += 1
            continue
        if ch in ("|", "+", "∨"):
            tokens.append(("OR", ch))
            i += 1
            continue
        if ch in ("⊃", "→"):
            tokens.append(("IMP", ch))
            i += 1
            continue
        if ch in ("≡", "↔"):
            tokens.append(("EQV", ch))
            i += 1
            continue

        if ch.isalpha() or ch == "_":
            j = i + 1
            while j < len(s) and (s[j].isalnum() or s[j] == "_"):
                j += 1
            word = s[i:j]
            lw = word.lower()
            if lw == "not":
                tokens.append(("NOT", word))
            elif lw == "and":
                tokens.append(("AND", word))
            elif lw == "xor":
                tokens.append(("XOR", word))
            elif lw == "or":
                tokens.append(("OR", word))
            elif lw in ("imp", "impl", "implies"):
                tokens.append(("IMP", word))
            elif lw in ("equ", "eqv", "equiv"):
                tokens.append(("EQV", word))
            elif lw == "true":
                tokens.append(("CONST", "1"))
            elif lw == "false":
                tokens.append(("CONST", "0"))
            else:
                tokens.append(("VAR", word))
                add_var(word)
            i = j
            continue

        if ch in ("0", "1"):
            tokens.append(("CONST", ch))
            i += 1
            continue

        raise ValueError(f"Неизвестный символ в выражении: {ch!r} (позиция {i}).")

    return tokens, var_order


# ------------------------------------------------------------
# Парсер (рекурсивный спуск)
# ------------------------------------------------------------


class Parser:
    def __init__(self, tokens: Sequence[Tuple[str, str]]) -> None:
        self.tokens = list(tokens)
        self.pos = 0

    def peek(self) -> Optional[Tuple[str, str]]:
        if self.pos >= len(self.tokens):
            return None
        return self.tokens[self.pos]

    def consume(self, expected: Optional[str] = None) -> Tuple[str, str]:
        tok = self.peek()
        if tok is None:
            raise ValueError("Неожиданный конец выражения.")
        if expected is not None and tok[0] != expected:
            raise ValueError(f"Ожидался токен {expected}, получен {tok[0]} ({tok[1]}).")
        self.pos += 1
        return tok

    def parse(self) -> Node:
        node = self.parse_equiv()
        if self.peek() is not None:
            tok = self.peek()
            raise ValueError(f"Лишний токен в конце: {tok}.")
        return node

    def parse_equiv(self) -> Node:
        node = self.parse_implies()
        while self.peek() is not None and self.peek()[0] == "EQV":
            self.consume("EQV")
            rhs = self.parse_implies()
            node = Binary("eqv", node, rhs)
        return node

    def parse_implies(self) -> Node:
        node = self.parse_or()
        if self.peek() is not None and self.peek()[0] == "IMP":
            self.consume("IMP")
            rhs = self.parse_implies()  # правоассоциативность
            node = Binary("imp", node, rhs)
        return node

    def parse_or(self) -> Node:
        node = self.parse_xor()
        while self.peek() is not None and self.peek()[0] == "OR":
            self.consume("OR")
            rhs = self.parse_xor()
            node = Binary("or", node, rhs)
        return node

    def parse_xor(self) -> Node:
        node = self.parse_and()
        while self.peek() is not None and self.peek()[0] == "XOR":
            self.consume("XOR")
            rhs = self.parse_and()
            node = Binary("xor", node, rhs)
        return node

    def parse_and(self) -> Node:
        node = self.parse_unary()
        while self.peek() is not None and self.peek()[0] == "AND":
            self.consume("AND")
            rhs = self.parse_unary()
            node = Binary("and", node, rhs)
        return node

    def parse_unary(self) -> Node:
        if self.peek() is not None and self.peek()[0] == "NOT":
            self.consume("NOT")
            return Unary("not", self.parse_unary())
        return self.parse_primary()

    def parse_primary(self) -> Node:
        tok = self.peek()
        if tok is None:
            raise ValueError("Ожидался операнд, но выражение закончилось.")
        ttype, tval = tok
        if ttype == "LP":
            self.consume("LP")
            node = self.parse_equiv()
            self.consume("RP")
            return node
        if ttype == "VAR":
            self.consume("VAR")
            return Var(tval)
        if ttype == "CONST":
            self.consume("CONST")
            return Const(1 if tval == "1" else 0)
        raise ValueError(f"Ожидался операнд, получено: {tok}.")


def parse_expression(expression: str) -> Tuple[Node, List[str]]:
    """Разбирает строку выражения в AST и возвращает также порядок переменных."""
    tokens, var_order = tokenize(expression)
    parser = Parser(tokens)
    root = parser.parse()
    return root, var_order


# ------------------------------------------------------------
# Работа с деревом: печать, вычисление, подвыражения
# ------------------------------------------------------------


def node_to_str(node: Node) -> str:
    """Каноническая строка узла."""
    if isinstance(node, Var):
        return node.name
    if isinstance(node, Const):
        return str(node.value)
    if isinstance(node, Unary):
        inner = node_to_str(node.expr)
        if isinstance(node.expr, (Binary, Unary)):
            return f"¬({inner})"
        return f"¬{inner}"
    if isinstance(node, Binary):
        left = node_to_str(node.left)
        right = node_to_str(node.right)
        op_map = {"and": "∧", "or": "∨", "xor": "⊕", "imp": "→", "eqv": "↔"}
        return f"({left} {op_map[node.op]} {right})"
    raise TypeError("Неизвестный тип узла.")


def eval_node(node: Node, env: Dict[str, int], cache: Dict[str, int]) -> int:
    """Вычисляет узел AST в точке env, используя кеш по строке узла."""
    key = node_to_str(node)
    if key in cache:
        return cache[key]

    if isinstance(node, Var):
        value = env[node.name]
    elif isinstance(node, Const):
        value = node.value
    elif isinstance(node, Unary):
        v = eval_node(node.expr, env, cache)
        value = 1 - v
    elif isinstance(node, Binary):
        a = eval_node(node.left, env, cache)
        b = eval_node(node.right, env, cache)
        if node.op == "and":
            value = a & b
        elif node.op == "or":
            value = a | b
        elif node.op == "xor":
            value = a ^ b
        elif node.op == "imp":
            value = int((1 - a) | b)
        elif node.op == "eqv":
            value = int(a == b)
        else:
            raise ValueError(f"Неизвестная операция: {node.op}")
    else:
        raise TypeError("Неизвестный тип узла.")

    cache[key] = value
    return value


def collect_intermediate_nodes(root: Node) -> List[Node]:
    """
    Собирает промежуточные узлы (unary/binary) в постфиксном порядке.
    """
    out: List[Node] = []
    seen: set[str] = set()

    def dfs(node: Node) -> None:
        if isinstance(node, Unary):
            dfs(node.expr)
            key = node_to_str(node)
            if key not in seen:
                seen.add(key)
                out.append(node)
            return
        if isinstance(node, Binary):
            dfs(node.left)
            dfs(node.right)
            key = node_to_str(node)
            if key not in seen:
                seen.add(key)
                out.append(node)
            return
        # Переменные и константы не добавляем как промежуточные столбцы.

    dfs(root)
    return out


# ------------------------------------------------------------
# Таблица истинности + СДНФ/СКНФ
# ------------------------------------------------------------


def build_truth_rows(root: Node, variables: List[str]) -> Tuple[List[Dict[str, int]], List[str]]:
    """Строит строки таблицы истинности с промежуточными столбцами."""
    intermediates = collect_intermediate_nodes(root)
    inter_labels = [node_to_str(n) for n in intermediates]

    rows: List[Dict[str, int]] = []
    n = len(variables)
    total = 1 << n

    for idx in range(total):
        env: Dict[str, int] = {}
        # Первая переменная меняется медленнее (как в классической таблице).
        for i, var in enumerate(variables):
            bit = (idx >> (n - 1 - i)) & 1
            env[var] = bit

        cache: Dict[str, int] = {}
        row: Dict[str, int] = {}
        for var in variables:
            row[var] = env[var]
        for node in intermediates:
            row[node_to_str(node)] = eval_node(node, env, cache)
        row["f"] = eval_node(root, env, cache)
        rows.append(row)

    return rows, inter_labels


def format_table(headers: List[str], rows: List[List[str]]) -> str:
    """Форматирует произвольную таблицу."""
    widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(cell))
    line_h = " | ".join(headers[i].ljust(widths[i]) for i in range(len(headers)))
    sep = "-+-".join("-" * widths[i] for i in range(len(headers)))
    body = [" | ".join(row[i].ljust(widths[i]) for i in range(len(headers))) for row in rows]
    return "\n".join([line_h, sep] + body)


def build_sdnf(rows: List[Dict[str, int]], variables: List[str]) -> str:
    """Строит СДНФ из таблицы истинности."""
    terms: List[str] = []
    for row in rows:
        if row["f"] == 1:
            lits = [var if row[var] == 1 else f"¬{var}" for var in variables]
            terms.append("(" + " ∧ ".join(lits) + ")")
    return " ∨ ".join(terms) if terms else "0"


def build_sknf(rows: List[Dict[str, int]], variables: List[str]) -> str:
    """Строит СКНФ из таблицы истинности."""
    clauses: List[str] = []
    for row in rows:
        if row["f"] == 0:
            lits = [var if row[var] == 0 else f"¬{var}" for var in variables]
            clauses.append("(" + " ∨ ".join(lits) + ")")
    return " ∧ ".join(clauses) if clauses else "1"


def build_sdnf_with_steps(rows: List[Dict[str, int]], variables: List[str]) -> Tuple[str, List[str], List[int]]:
    """
    Строит СДНФ и подробные шаги:
    - какие наборы дают 1;
    - какие конституенты сформированы.
    """
    terms: List[str] = []
    steps: List[str] = []
    minterm_indices: List[int] = []
    n = len(variables)

    for idx, row in enumerate(rows):
        if row["f"] != 1:
            continue
        bits = "".join(str(row[v]) for v in variables)
        lits = [var if row[var] == 1 else f"¬{var}" for var in variables]
        term = "(" + " ∧ ".join(lits) + ")"
        terms.append(term)
        minterm_indices.append(idx)
        steps.append(
            f"m{idx:>2} (bin={bits.zfill(n)}) -> {term}"
        )

    return (" ∨ ".join(terms) if terms else "0"), steps, minterm_indices


def build_sknf_with_steps(rows: List[Dict[str, int]], variables: List[str]) -> Tuple[str, List[str], List[int]]:
    """
    Строит СКНФ и подробные шаги:
    - какие наборы дают 0;
    - какие макстермы сформированы.
    """
    clauses: List[str] = []
    steps: List[str] = []
    maxterm_indices: List[int] = []
    n = len(variables)

    for idx, row in enumerate(rows):
        if row["f"] != 0:
            continue
        bits = "".join(str(row[v]) for v in variables)
        lits = [var if row[var] == 0 else f"¬{var}" for var in variables]
        clause = "(" + " ∨ ".join(lits) + ")"
        clauses.append(clause)
        maxterm_indices.append(idx)
        steps.append(
            f"M{idx:>2} (bin={bits.zfill(n)}) -> {clause}"
        )

    return (" ∧ ".join(clauses) if clauses else "1"), steps, maxterm_indices


def count_ones(bits: str) -> int:
    """Считает число единиц в паттерне импликанты."""
    return bits.count("1")


def can_combine(a: str, b: str) -> Optional[str]:
    """
    Проверяет, можно ли склеить две импликанты.

    Склейка возможна, если они различаются ровно в одном бите 0/1
    и полностью совпадают в остальных позициях (включая '-').
    """
    diff = 0
    out: List[str] = []
    for ca, cb in zip(a, b):
        if ca == cb:
            out.append(ca)
            continue
        if ca == "-" or cb == "-":
            return None
        diff += 1
        out.append("-")
        if diff > 1:
            return None
    if diff == 1:
        return "".join(out)
    return None


def bits_to_term(bits: str, variables: List[str]) -> str:
    """Преобразует паттерн импликанты в конъюнкцию."""
    parts: List[str] = []
    for bit, var in zip(bits, variables):
        if bit == "1":
            parts.append(var)
        elif bit == "0":
            parts.append(f"¬{var}")
    if not parts:
        return "1"
    return " ∧ ".join(parts)


def term_literals_count(bits: str) -> int:
    """Число литералов в импликанте."""
    return sum(1 for ch in bits if ch in ("0", "1"))


def unique_implicants(items: List[Implicant]) -> List[Implicant]:
    """Удаляет дубликаты импликант по паттерну bits (с объединением covers)."""
    by_bits: Dict[str, Set[int]] = {}
    for imp in items:
        by_bits.setdefault(imp.bits, set()).update(imp.covers)
    out = [Implicant(bits=b, covers=frozenset(sorted(cov))) for b, cov in by_bits.items()]
    out.sort(key=lambda x: (x.bits.count("-"), x.bits))
    return out


def quine_mccluskey_minimize(
    minterms: List[int], n: int, variables: List[str]
) -> Tuple[List[Implicant], List[str], List[Implicant]]:
    """
    Минимизирует СДНФ методом Квайна–Мак-Класки.

    Возвращает:
    - выбранные импликанты МДНФ;
    - пошаговые комментарии;
    - все простые импликанты.
    """
    steps: List[str] = []
    if not minterms:
        return [], ["Функция тождественно равна 0: МДНФ = 0."], []
    if len(minterms) == (1 << n):
        one = Implicant(bits="-" * n, covers=frozenset(minterms))
        return [one], ["Функция тождественно равна 1: МДНФ = 1."], [one]

    current = [
        Implicant(bits=format(m, f"0{n}b"), covers=frozenset({m}))
        for m in sorted(minterms)
    ]
    current = unique_implicants(current)
    prime_implicants: List[Implicant] = []
    round_no = 0

    while current:
        round_no += 1
        steps.append(f"Раунд склейки №{round_no}:")
        grouped: Dict[int, List[Implicant]] = {}
        for imp in current:
            grouped.setdefault(count_ones(imp.bits), []).append(imp)
        for ones in sorted(grouped):
            lst = ", ".join(f"{g.bits}({sorted(g.covers)})" for g in grouped[ones])
            steps.append(f"  Группа {ones} единиц: {lst}")

        used = [False] * len(current)
        new_items: List[Implicant] = []
        combo_count = 0

        index_map = {id(imp): idx for idx, imp in enumerate(current)}
        for g in sorted(grouped):
            if g + 1 not in grouped:
                continue
            for a in grouped[g]:
                for b in grouped[g + 1]:
                    combined = can_combine(a.bits, b.bits)
                    if combined is None:
                        continue
                    combo_count += 1
                    used[index_map[id(a)]] = True
                    used[index_map[id(b)]] = True
                    new_items.append(
                        Implicant(
                            bits=combined,
                            covers=frozenset(sorted(set(a.covers) | set(b.covers))),
                        )
                    )
                    steps.append(
                        f"    Склейка: {a.bits} + {b.bits} -> {combined}"
                    )

        for idx, imp in enumerate(current):
            if not used[idx]:
                prime_implicants.append(imp)
                steps.append(f"    Простая импликанта: {imp.bits} покрывает {sorted(imp.covers)}")

        if combo_count == 0:
            break
        current = unique_implicants(new_items)

    prime_implicants = unique_implicants(prime_implicants)
    steps.append("Список простых импликант:")
    for imp in prime_implicants:
        steps.append(f"  {imp.bits} -> {bits_to_term(imp.bits, variables)} ; покрывает {sorted(imp.covers)}")

    # Таблица покрытия минтермов простыми импликантами
    covers_by_minterm: Dict[int, List[int]] = {m: [] for m in minterms}
    for pi, imp in enumerate(prime_implicants):
        for m in minterms:
            if m in imp.covers:
                covers_by_minterm[m].append(pi)

    chosen: Set[int] = set()
    covered: Set[int] = set()

    # Существенные импликанты
    for m in sorted(minterms):
        candidates = covers_by_minterm[m]
        if len(candidates) == 1:
            chosen.add(candidates[0])
    if chosen:
        steps.append("Существенные простые импликанты:")
        for pi in sorted(chosen):
            imp = prime_implicants[pi]
            steps.append(f"  {imp.bits} -> {bits_to_term(imp.bits, variables)}")

    for pi in chosen:
        covered.update(prime_implicants[pi].covers)

    remaining = sorted(set(minterms) - covered)
    if remaining:
        steps.append(f"Остались непокрытые минтермы: {remaining}")
        candidates = [
            idx for idx in range(len(prime_implicants))
            if idx not in chosen and any(m in prime_implicants[idx].covers for m in remaining)
        ]

        best_subset: Optional[Tuple[int, int, Tuple[int, ...]]] = None
        # Полный перебор для умеренного числа кандидатов
        if len(candidates) <= 18:
            for r in range(1, len(candidates) + 1):
                for comb in combinations(candidates, r):
                    cov: Set[int] = set()
                    lit_count = 0
                    for idx in comb:
                        cov.update(prime_implicants[idx].covers)
                        lit_count += term_literals_count(prime_implicants[idx].bits)
                    if all(m in cov for m in remaining):
                        key = (r, lit_count, comb)
                        if best_subset is None or key < best_subset:
                            best_subset = key
                if best_subset is not None:
                    break
        else:
            # Жадный запасной вариант
            rem = set(remaining)
            picked: List[int] = []
            while rem:
                best_idx = max(
                    candidates,
                    key=lambda idx: (
                        len(rem & set(prime_implicants[idx].covers)),
                        -term_literals_count(prime_implicants[idx].bits),
                    ),
                )
                picked.append(best_idx)
                rem -= set(prime_implicants[best_idx].covers)
                candidates = [x for x in candidates if x != best_idx]
            lit_count = sum(term_literals_count(prime_implicants[idx].bits) for idx in picked)
            best_subset = (len(picked), lit_count, tuple(sorted(picked)))

        if best_subset is not None:
            add_idxs = set(best_subset[2])
            chosen.update(add_idxs)
            steps.append("Добавленные импликанты для полного покрытия:")
            for pi in sorted(add_idxs):
                imp = prime_implicants[pi]
                steps.append(f"  {imp.bits} -> {bits_to_term(imp.bits, variables)}")

    selected = [prime_implicants[idx] for idx in sorted(chosen)]
    return selected, steps, prime_implicants


def mdnf_to_string(implicants: List[Implicant], variables: List[str]) -> str:
    """Собирает строку МДНФ из импликант."""
    if not implicants:
        return "0"
    terms = ["(" + bits_to_term(imp.bits, variables) + ")" for imp in implicants]
    return " ∨ ".join(terms)


# ------------------------------------------------------------
# Полином Жегалкина
# ------------------------------------------------------------


def truth_vector_for_anf(root: Node, variables: List[str]) -> List[int]:
    """
    Формирует вектор значений f(mask) для mask=0..2^n-1,
    где бит i (LSB) соответствует variables[i].
    """
    n = len(variables)
    total = 1 << n
    out: List[int] = []
    for mask in range(total):
        env = {variables[i]: ((mask >> i) & 1) for i in range(n)}
        out.append(eval_node(root, env, {}))
    return out


def mobius_transform_xor(values: List[int], n: int) -> Tuple[List[int], List[List[int]]]:
    """
    Быстрое преобразование Мёбиуса по XOR.
    Возвращает коэффициенты алгебраической нормальной формы (ANF)
    и снимки после каждого шага.
    """
    coeff = values[:]
    stages: List[List[int]] = [coeff[:]]
    total = 1 << n
    for i in range(n):
        for mask in range(total):
            if mask & (1 << i):
                coeff[mask] ^= coeff[mask ^ (1 << i)]
        stages.append(coeff[:])
    return coeff, stages


def anf_to_string(coeff: List[int], variables: List[str]) -> str:
    """Строит строку полинома Жегалкина по коэффициентам ANF."""
    terms: List[str] = []
    n = len(variables)
    for mask, c in enumerate(coeff):
        if c == 0:
            continue
        if mask == 0:
            terms.append("1")
            continue
        factors: List[str] = []
        for i in range(n):
            if mask & (1 << i):
                factors.append(variables[i])
        terms.append("·".join(factors))
    return " ⊕ ".join(terms) if terms else "0"


def build_triangle_table(values: List[int]) -> List[List[int]]:
    """
    Строит "треугольник Жегалкина":
    каждая следующая строка — XOR соседних элементов предыдущей.
    """
    tri: List[List[int]] = [values[:]]
    while len(tri[-1]) > 1:
        prev = tri[-1]
        nxt = [prev[i] ^ prev[i + 1] for i in range(len(prev) - 1)]
        tri.append(nxt)
    return tri


# ------------------------------------------------------------
# Главный анализ
# ------------------------------------------------------------


def analyze_expression(expression: str) -> None:
    """Печатает полный разбор выражения."""
    root, var_order = parse_expression(expression)
    variables = var_order[:]

    print("=== Входное выражение ===")
    print(expression)
    print("\nКанонический вид:")
    print(node_to_str(root))
    print("\nПеременные:")
    print(", ".join(variables) if variables else "(нет переменных)")

    rows, inter_labels = build_truth_rows(root, variables)
    headers = variables + inter_labels + ["f"]
    table_rows: List[List[str]] = []
    for row in rows:
        table_rows.append([str(row[h]) for h in headers])

    print("\n=== Таблица истинности (с промежуточными столбцами) ===")
    print(format_table(headers, table_rows))

    sdnf, sdnf_steps, minterms = build_sdnf_with_steps(rows, variables)
    sknf, sknf_steps, _ = build_sknf_with_steps(rows, variables)

    print("\n=== СДНФ ===")
    print(sdnf)
    print("\nПошаговое построение СДНФ:")
    if sdnf_steps:
        for line in sdnf_steps:
            print("  " + line)
    else:
        print("  Функция не имеет единичных наборов (f=0 всегда).")

    print("\n=== СКНФ ===")
    print(sknf)
    print("\nПошаговое построение СКНФ:")
    if sknf_steps:
        for line in sknf_steps:
            print("  " + line)
    else:
        print("  Функция не имеет нулевых наборов (f=1 всегда).")

    selected_imps, min_steps, _ = quine_mccluskey_minimize(minterms, len(variables), variables)
    mdnf = mdnf_to_string(selected_imps, variables)

    print("\n=== Минимизация ДНФ (МДНФ) ===")
    print(mdnf)
    print("\nПошаговая минимизация (склейка/покрытие):")
    for line in min_steps:
        print("  " + line)

    n = len(variables)
    anf_values = truth_vector_for_anf(root, variables)
    coeff, stages = mobius_transform_xor(anf_values, n)
    anf = anf_to_string(coeff, variables)

    print("\n=== Полином Жегалкина ===")
    print(anf)

    print("\nПромежуточная таблица преобразования Мёбиуса (по шагам):")
    stage_headers = ["mask", "bin"] + [f"s{i}" for i in range(len(stages))]
    stage_rows: List[List[str]] = []
    for mask in range(1 << n):
        stage_rows.append(
            [
                str(mask),
                format(mask, f"0{n}b"),
                *[str(st[mask]) for st in stages],
            ]
        )
    print(format_table(stage_headers, stage_rows))

    print("\nПромежуточная 'треугольная' таблица Жегалкина:")
    triangle = build_triangle_table(anf_values)
    tri_rows = [[str(v) for v in row] for row in triangle]
    # Для печати "рваной" таблицы выравниваем вручную:
    for i, row in enumerate(tri_rows):
        indent = " " * i
        print(indent + " ".join(row))


def run_example() -> None:
    """Демонстрационный запуск на насыщенном выражении."""
    demo = "((A and B) -> (C xor D)) <-> (not A or (B and C))"
    analyze_expression(demo)


def main() -> None:
    """
    Если выражение передано аргументами командной строки (CLI) — анализируем его.
    Иначе запускаем демонстрационный пример.
    """
    if len(sys.argv) > 1:
        expression = " ".join(sys.argv[1:])
        analyze_expression(expression)
    else:
        run_example()


if __name__ == "__main__":
    main()
