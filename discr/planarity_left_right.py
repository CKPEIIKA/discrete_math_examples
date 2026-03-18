"""
Проверка планарности неориентированного графа:
алгоритм лево-правого теста планарности.

Источник:
Ulrik Brandes, "The Left-Right Planarity Test".
https://arxiv.org/abs/0907.1170
"""

from dataclasses import dataclass, field
from typing import Dict, List, Tuple
import sys


Edge = Tuple[int, int]
OrientedEdge = Tuple[int, int]
NO_EDGE: Edge = (-1, -1)
INF = 10**9


# ------------------------------------------------------------
# СЛУЖЕБНЫЕ СТРУКТУРЫ
# ------------------------------------------------------------


@dataclass(eq=True)
class Interval:
    """Интервал конфликтов в стеке ограничений."""

    low: Edge = NO_EDGE
    high: Edge = NO_EDGE

    def is_empty(self) -> bool:
        """Проверяет, что интервал пустой."""
        return self.low == NO_EDGE and self.high == NO_EDGE


@dataclass(eq=True)
class ConflictPair:
    """Пара конфликтных интервалов: левый и правый."""

    left: Interval = field(default_factory=Interval)
    right: Interval = field(default_factory=Interval)


# ------------------------------------------------------------
# АЛГОРИТМ ПРОВЕРКИ ПЛАНАРНОСТИ
# ------------------------------------------------------------


class LeftRightPlanarity:
    """Учебная реализация теста планарности и построения укладки."""

    def __init__(self) -> None:
        self.n = 0
        self.m = 0
        self.current_vertex_id = 0

        self.names: List[str] = []
        self.name_to_id: Dict[str, int] = {}

        # Для каждой вершины: список пар (глубина_вложения, сосед)
        self.adj: List[List[Tuple[int, int]]] = []

        self.edges: List[Edge] = []
        self.roots: List[int] = []

        self.height: List[int] = []
        self.parent_edge: List[Edge] = []
        self.left_ref: List[Edge] = []
        self.right_ref: List[Edge] = []

        self.orientation: Dict[Edge, OrientedEdge] = {}
        self.lowpt: Dict[Edge, int] = {}
        self.lowpt2: Dict[Edge, int] = {}
        self.nesting_depth: Dict[Edge, int] = {}

        self.stack: List[ConflictPair] = []
        self.stack_bottom: Dict[Edge, ConflictPair] = {}

        self.ref: Dict[Edge, Edge] = {}
        self.lowpt_edge: Dict[Edge, Edge] = {}
        self.side: Dict[Edge, int] = {}

        self.embedding_adj: List[List[Edge]] = []

    # ------------------------------
    # Вспомогательные методы
    # ------------------------------

    def normalize_edge(self, a: int, b: int) -> Edge:
        """Каноническое представление неориентированного ребра."""
        return (a, b) if a < b else (b, a)

    def source(self, edge: Edge) -> int:
        """Источник ориентированного представления ребра."""
        return self.orientation[edge][0]

    def target(self, edge: Edge) -> int:
        """Цель ориентированного представления ребра."""
        return self.orientation[edge][1]

    def add_vertex(self, name: str) -> int:
        """Добавляет вершину по имени, если её ещё нет."""
        if name in self.name_to_id:
            return self.name_to_id[name]

        vid = self.current_vertex_id
        self.current_vertex_id += 1
        self.name_to_id[name] = vid
        self.names.append(name)
        self.adj.append([])
        return vid

    def read_graph_from_lines(self, lines: List[str]) -> None:
        """
        Читает граф из строк.

        Формат строки:
        - два имени вершин через пробел: "u v"
        - пустые строки и строки, начинающиеся с '#', игнорируются.
        """
        for raw_line in lines:
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue

            parts = line.split()
            if len(parts) < 2:
                raise ValueError(f"Некорректная строка: {raw_line!r}")

            s1, s2 = parts[0], parts[1]
            a = self.add_vertex(s1)
            b = self.add_vertex(s2)

            if a == b:
                raise ValueError("Петли не поддерживаются в этой учебной реализации.")

            self.adj[a].append((INF, b))
            self.adj[b].append((INF, a))

            edge = self.normalize_edge(a, b)
            self.edges.append(edge)
            self.side[edge] = 1
            self.ref[edge] = NO_EDGE
            self.m += 1

        self.n = len(self.name_to_id)
        self.height = [INF] * self.n
        self.parent_edge = [NO_EDGE] * self.n
        self.left_ref = [NO_EDGE] * self.n
        self.right_ref = [NO_EDGE] * self.n
        self.embedding_adj = [[] for _ in range(self.n)]

    def update_nesting_depth_in_adj(self) -> None:
        """Переписывает в списках смежности актуальные значения глубины вложения (nesting depth)."""
        for v in range(self.n):
            for i, (_, to) in enumerate(self.adj[v]):
                e = self.normalize_edge(v, to)
                self.adj[v][i] = (self.nesting_depth[e], to)

    def top(self) -> ConflictPair:
        """Возвращает верх стека конфликтов или пустую пару."""
        if not self.stack:
            return ConflictPair()
        return self.stack[-1]

    # ------------------------------
    # Первый обход в глубину
    # ------------------------------

    def dfs1(self, v: int) -> None:
        """Ориентирует ребра дерева обхода в глубину и вычисляет lowpt / lowpt2 (нижние достижимые высоты)."""
        e = self.parent_edge[v]

        for _, to in self.adj[v]:
            vw = self.normalize_edge(v, to)
            if vw in self.orientation:
                continue

            self.orientation[vw] = (v, to)
            self.lowpt[vw] = self.height[v]
            self.lowpt2[vw] = self.height[v]

            if self.height[to] == INF:
                self.parent_edge[to] = vw
                self.height[to] = self.height[v] + 1
                self.dfs1(to)
            else:
                self.lowpt[vw] = self.height[to]

            self.nesting_depth[vw] = 2 * self.lowpt[vw]
            if self.lowpt2[vw] < self.height[v]:
                self.nesting_depth[vw] += 1

            # Обновление параметров у ребра предка
            if e != NO_EDGE:
                if self.lowpt[vw] < self.lowpt[e]:
                    self.lowpt2[e] = min(self.lowpt[e], self.lowpt2[vw])
                    self.lowpt[e] = self.lowpt[vw]
                elif self.lowpt[vw] > self.lowpt[e]:
                    self.lowpt2[e] = min(self.lowpt2[e], self.lowpt[vw])
                else:
                    self.lowpt2[e] = min(self.lowpt2[e], self.lowpt2[vw])

    # ------------------------------
    # Второй обход в глубину: проверка ограничений
    # ------------------------------

    def conflicting(self, interval: Interval, edge_b: Edge) -> bool:
        """Проверяет, конфликтует ли интервал с ребром."""
        return (not interval.is_empty()) and self.lowpt[interval.high] > self.lowpt[edge_b]

    def add_constraints(self, edge_i: Edge, edge_parent: Edge) -> bool:
        """
        Сливает ограничения из стека.
        Возвращает False, если обнаружен конфликт (граф непланарен).
        """
        p = ConflictPair()

        # Объединяем обратные рёбра в правый интервал
        while True:
            if not self.stack:
                break

            q = self.stack.pop()

            if not q.left.is_empty():
                q.left, q.right = q.right, q.left
            if not q.left.is_empty():
                return False

            if self.lowpt[q.right.low] > self.lowpt[edge_parent]:
                if p.right.is_empty():
                    p.right.high = q.right.high
                else:
                    self.ref[p.right.low] = q.right.high
                p.right.low = q.right.low
            else:
                if edge_parent in self.lowpt_edge:
                    self.ref[q.right.low] = self.lowpt_edge[edge_parent]

            if self.top() == self.stack_bottom[edge_i]:
                break

        # Объединяем предыдущие рёбра в левый интервал
        while self.conflicting(self.top().left, edge_i) or self.conflicting(self.top().right, edge_i):
            q = self.top()
            self.stack.pop()

            if self.conflicting(q.right, edge_i):
                q.left, q.right = q.right, q.left
            if self.conflicting(q.right, edge_i):
                return False

            # Сливаем нижний интервал в правый
            self.ref[p.right.low] = q.right.high
            if q.right.low != NO_EDGE:
                p.right.low = q.right.low

            if p.left.is_empty():
                p.left.high = q.left.high
            else:
                self.ref[p.left.low] = q.left.high
            p.left.low = q.left.low

        if not (p.left.is_empty() and p.right.is_empty()):
            self.stack.append(p)

        return True

    def lowest(self, pair: ConflictPair) -> int:
        """Минимальное значение нижней достижимой высоты (lowpoint) для пары конфликтов."""
        if pair.left.is_empty():
            return self.lowpt[pair.right.low]
        if pair.right.is_empty():
            return self.lowpt[pair.left.low]
        return min(self.lowpt[pair.left.low], self.lowpt[pair.right.low])

    def trim_back_edges(self, u: int) -> None:
        """Убирает обработанные обратные ребра на высоте u."""
        while self.stack and self.lowest(self.top()) == self.height[u]:
            p = self.stack.pop()
            if p.left.low != NO_EDGE:
                self.side[p.left.low] = -1

        if self.stack:
            p = self.stack.pop()

            while p.left.high != NO_EDGE and self.target(p.left.high) == u:
                p.left.high = self.ref[p.left.high]

            if p.left.high == NO_EDGE and p.left.low != NO_EDGE:
                self.ref[p.left.low] = p.right.low
                self.side[p.left.low] = -1
                p.left.low = NO_EDGE

            self.stack.append(p)

    def dfs2(self, v: int) -> bool:
        """
        Проверяет выполнимость лево-правых ограничений.
        Возвращает False, если найдено противоречие.
        """
        e = self.parent_edge[v]

        for _, to in self.adj[v]:
            vw = self.normalize_edge(v, to)

            # Берем только ориентированные рёбра, выходящие из текущей вершины
            if self.orientation[vw] != (v, to):
                continue

            self.stack_bottom[vw] = self.top()

            if vw == self.parent_edge[to]:
                if not self.dfs2(to):
                    return False
            else:
                self.lowpt_edge[vw] = vw
                pair = ConflictPair()
                pair.right = Interval(vw, vw)
                self.stack.append(pair)

            if self.lowpt[vw] < self.height[v]:
                first_edge = self.normalize_edge(v, self.adj[v][0][1])
                if vw == first_edge:
                    self.lowpt_edge[e] = self.lowpt_edge[first_edge]
                else:
                    ok = self.add_constraints(vw, e)
                    if not ok:
                        return False

        if e != NO_EDGE:
            u = self.source(e)
            self.trim_back_edges(u)

            if self.lowpt[e] < self.height[u]:
                high_left = self.top().left.high
                high_right = self.top().right.high

                if high_left != NO_EDGE and (
                    high_right == NO_EDGE or self.lowpt[high_left] > self.lowpt[high_right]
                ):
                    self.ref[e] = high_left
                else:
                    self.ref[e] = high_right

        return True

    # ------------------------------
    # Третий обход в глубину: построение укладки
    # ------------------------------

    def dfs3(self, v: int) -> None:
        """Формирует циклический порядок рёбер вокруг вершин."""
        for _, to in self.adj[v]:
            vw = self.normalize_edge(v, to)

            if vw == self.parent_edge[to]:
                self.embedding_adj[to].append(vw)
                self.left_ref[v] = vw
                self.right_ref[v] = vw
                self.dfs3(to)
            else:
                if self.side[vw] == 1:
                    inserted = False
                    for i, edge in enumerate(self.embedding_adj[to]):
                        if edge == self.right_ref[to]:
                            self.embedding_adj[to].insert(i + 1, vw)
                            inserted = True
                            break
                    if not inserted:
                        self.embedding_adj[to].append(vw)
                else:
                    insert_pos = -1
                    for i, edge in enumerate(self.embedding_adj[to]):
                        if edge == self.left_ref[to]:
                            insert_pos = i
                            break

                    if insert_pos <= 0:
                        self.embedding_adj[to].insert(0, vw)
                    else:
                        self.embedding_adj[to].insert(insert_pos - 1, vw)

                    self.left_ref[to] = vw

    def sign(self, edge: Edge) -> int:
        """Вычисляет знак стороны ребра с учетом ссылок ref."""
        if self.ref[edge] != NO_EDGE:
            self.side[edge] = self.side[edge] * self.sign(self.ref[edge])
            self.ref[edge] = NO_EDGE
        return self.side[edge]

    # ------------------------------
    # Внешний интерфейс решения
    # ------------------------------

    def solve(self, verbose: bool = True) -> bool:
        """
        Выполняет тест планарности.

        Возвращает:
        - True, если граф планарен;
        - False, если граф непланарен.
        """
        if self.n == 0:
            if verbose:
                print("Граф пустой: считаем его планарным.")
            return True

        # Быстрая проверка Эйлера для простых графов.
        if self.n >= 3 and self.m > 3 * self.n - 6:
            if verbose:
                print("Граф непланарен: нарушено неравенство m <= 3n - 6.")
            return False

        if verbose:
            print("Этап 1: сортировка списков смежности (перед первым обходом в глубину).")
        for i in range(self.n):
            self.adj[i].sort()

        if verbose:
            print("Этап 2: ориентация рёбер и вычисление нижних достижимых высот (lowpoint).")
        for i in range(self.n):
            if self.height[i] == INF:
                self.height[i] = 0
                self.roots.append(i)
                self.dfs1(i)

        self.update_nesting_depth_in_adj()
        for i in range(self.n):
            self.adj[i].sort()

        if verbose:
            print("Этап 3: проверка лево-правых ограничений.")
        for root in self.roots:
            if not self.dfs2(root):
                if verbose:
                    print("Обнаружен конфликт ограничений: граф непланарен.")
                return False

        if verbose:
            print("Этап 4: построение укладки ребер вокруг вершин.")
        for i in range(self.n):
            for _, to in self.adj[i]:
                cur = self.normalize_edge(i, to)
                self.nesting_depth[cur] = self.nesting_depth[cur] * self.sign(cur)

        self.update_nesting_depth_in_adj()
        for i in range(self.n):
            self.adj[i].sort()

        for root in self.roots:
            self.dfs3(root)

        if verbose:
            print("Граф планарен.")
        return True

    def format_embedding(self) -> str:
        """Формирует текст укладки в формате: вершина: сосед1 сосед2 ..."""
        lines: List[str] = []
        for i in range(self.n):
            neighbors: List[str] = []
            for edge in self.embedding_adj[i]:
                a, b = edge
                neighbors.append(self.names[b] if a == i else self.names[a])
            lines.append(f"{self.names[i]}: {' '.join(neighbors)}")
        return "\n".join(lines)


# ------------------------------------------------------------
# ЗАПУСК И ДЕМОНСТРАЦИЯ
# ------------------------------------------------------------


def run_from_text(text: str, verbose: bool = True) -> None:
    """Запускает алгоритм на тексте с ребрами."""
    solver = LeftRightPlanarity()
    solver.read_graph_from_lines(text.splitlines())

    if verbose:
        print(f"Вершин: {solver.n}, ребер: {solver.m}")
        print("Запуск теста планарности...")

    is_planar = solver.solve(verbose=verbose)

    if is_planar:
        print("\nРезультат: граф планарен.")
        print("Один из корректных порядков обхода ребер вокруг вершин:")
        print(solver.format_embedding())
    else:
        print("\nРезультат: граф непланарен.")


def run_example() -> None:
    """Показывает два примера: планарный и непланарный."""
    print("=== Пример 1: планарный граф (цикл из 4 вершин) ===")
    planar_text = """
    a b
    b c
    c d
    d a
    """
    run_from_text(planar_text, verbose=True)

    print("\n=== Пример 2: непланарный граф K3,3 ===")
    non_planar_text = """
    u1 v1
    u1 v2
    u1 v3
    u2 v1
    u2 v2
    u2 v3
    u3 v1
    u3 v2
    u3 v3
    """
    run_from_text(non_planar_text, verbose=True)


def main() -> None:
    """
    Если вход передан через stdin, читаем его как список ребер.
    Иначе запускаем встроенную демонстрацию.
    """
    data = sys.stdin.read()
    if data.strip():
        run_from_text(data, verbose=True)
    else:
        run_example()


if __name__ == "__main__":
    main()
