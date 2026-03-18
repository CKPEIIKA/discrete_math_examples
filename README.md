# Дискретная математика: помощь студенту

Репозиторий содержит набор самостоятельных учебных модулей по дискретной математике.
Каждый модуль ориентирован на разбор алгоритма по шагам: с понятной структурой функций,
подробным выводом и примерами запуска. Назначение репозитория:
- подготовка к практикам и экзаменам по дискретной математике;
- демонстрация классических алгоритмов в читаемой форме.

## Состав 

Каталог  `discr/`:
- `max_flow_edmonds_karp.py` — максимальный поток (Эдмондс-Карп).
- `planarity_left_right.py` — лево-правый тест планарности.
- `shortest_path_pape.py` — кратчайшие пути (алгоритм Папе).
- `spanning_trees_kirchhoff.py` — число остовных деревьев (теорема Кирхгофа).
- `mst_prim.py` — минимальное остовное дерево (Прим).
- `incidence_matrix_directed.py` — матрица инцидентности ориентированного графа.
- `letters_matrix_graph.py` — преобразования «буквенные рёбра ↔ матрица».
- `stability_graph.py` — устойчивые множества и число устойчивости.
- `relation_closures_analysis.py` — свойства отношений и замыкания.
- `relation_transitive_plus_minus.py` — добавление/удаление пар при транзитивности.
- `hungarian_assignment_calculator.py` — задача о назначениях (метод Венгера).
- `pert_cpm_calculator.py` — сетевое планирование PERT/CPM: критический путь и резервы времени.
- `gray_code_step_converter.py` — преобразование двоичного кода и кода Грея.
- `logic_truth_sdnf_sknf_zhegalkin.py` — таблица истинности, СДНФ, СКНФ, МДНФ, полином Жегалкина.
- `permutation_lex_alex_shift.py` — сдвиги перестановок в лексикографическом/антилексикографическом порядке.
- `permutation_johnson_trotter_shift.py` — сдвиги перестановок в порядке Джонсона-Троттера.
- `combinations_rank_unrank.py` — ранжирование/разранжирование сочетаний.
- `combinations_lex_alex_shift.py` — сдвиги сочетаний.
- `mixed_radix_combinatorics.py` — смешанная система счисления, перестановки, размещения, сочетания, сочетания с повторениями.

## Требования

- Python 3.10+
- `pytest` для тестов


## Литература

Ниже перечислены базовые источники по реализованным алгоритмам.

1. Edmonds J., Karp R. M. Theoretical Improvements in Algorithmic Efficiency for Network Flow Problems. *Journal of the ACM*, 1972. DOI: https://doi.org/10.1145/321694.321699
2. Brandes U. The Left-Right Planarity Test. arXiv:0907.1170. URL: https://arxiv.org/abs/0907.1170
3. Pape U. Implementation and Efficiency of Moore-Algorithms for the Shortest Route Problem. *Mathematical Programming*, 1974. DOI: https://doi.org/10.1007/BF01585517
4. Prim R. C. Shortest Connection Networks and Some Generalizations. *Bell System Technical Journal*, 1957. DOI: https://doi.org/10.1002/j.1538-7305.1957.tb01515.x
5. Kirchhoff G. On the Solution of the Equations Obtained from the Investigation of the Linear Distribution of Galvanic Currents (англ. перевод). *IRE Transactions on Circuit Theory*, 1958. DOI: https://doi.org/10.1109/TCT.1958.1086426
6. Warshall S. A Theorem on Boolean Matrices. *Journal of the ACM*, 1962. DOI: https://doi.org/10.1145/321105.321107
7. Kuhn H. W. The Hungarian Method for the Assignment Problem. *Naval Research Logistics Quarterly*, 1955. DOI: https://doi.org/10.1002/nav.3800020109
8. Kelley J. E. Critical-Path Planning and Scheduling: Mathematical Basis. *Operations Research*, 1961. DOI: https://doi.org/10.1287/opre.9.3.296
9. Johnson S. M. Generation of Permutations by Adjacent Transposition. *Mathematics of Computation*, 1963. DOI: https://doi.org/10.1090/S0025-5718-1963-0159764-2
10. Tarjan R. E., Trojanowski A. E. Finding a Maximum Independent Set. *SIAM Journal on Computing*, 1977. DOI: https://doi.org/10.1137/0206038
11. Gray F. Pulse Code Communication. US Patent US2632058A, 1953. URL: https://patents.google.com/patent/US2632058A/en
12. Buckles B. P., Lybanon M. Algorithm 515: Generation of a Vector from the Lexicographical Index. *ACM Transactions on Mathematical Software*, 1977. (для модулей по сочетаниям)
13. Lehmer D. H. Teaching Combinatorial Tricks to a Computer. *Proceedings of Symposia in Applied Mathematics*, 1960. (для ранжирования перестановок)

## Лицензия

Проект распространяется по лицензии MIT.
