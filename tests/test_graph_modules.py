from discr import incidence_matrix_directed as inc
from discr import letters_matrix_graph as lmg
from discr import max_flow_edmonds_karp as mf
from discr import mst_prim as prim
from discr import planarity_left_right as plan
from discr import shortest_path_pape as pape
from discr import spanning_trees_kirchhoff as kir
from discr import stability_graph as st


def test_maxflow_study_example_value() -> None:
    n = 7
    cap = mf.parse_edges_to_capacity("ab12,ac6,bc6,bd6,bf4,cf8,de5,eg11,fe6,fg7,", n)
    max_flow, _, _ = mf.edmonds_karp_verbose(cap, 0, 6)
    assert max_flow == 17


def test_maxflow_classic_clrs_example() -> None:
    # Классический пример сети из учебников по потокам (ожидается max flow = 23).
    n = 6
    cap = mf.parse_edges_to_capacity(
        "ab16,ac13,bc10,cb4,bd12,dc9,ce14,ed7,df20,ef4,",
        n,
    )
    max_flow, _, _ = mf.edmonds_karp_verbose(cap, 0, 5)
    assert max_flow == 23


def test_letters_matrix_roundtrip_study() -> None:
    edges = lmg.parse_letter_edges("ab,bc,ca,", size=3, weighted=False)
    matrix = lmg.edges_to_matrix(edges, size=3, directed=True, weighted=False)
    assert matrix == [[0, 1, 0], [0, 0, 1], [1, 0, 0]]
    assert lmg.matrix_to_letter_edges(matrix, directed=True, weighted=False) == "ab,bc,ca,"


def test_letters_matrix_weighted_roundtrip() -> None:
    edges = lmg.parse_letter_edges("ab5,bc2,ca7,", size=3, weighted=True)
    matrix = lmg.edges_to_matrix(edges, size=3, directed=True, weighted=True)
    assert matrix == [[0, 5, 0], [0, 0, 2], [7, 0, 0]]
    assert lmg.matrix_to_letter_edges(matrix, directed=True, weighted=True) == "ab5,bc2,ca7,"


def test_incidence_matrix_study_like_example() -> None:
    matrix = inc.build_incidence_matrix(3, "ab1,bc2,ac3,", edge_count=3, verbose=False)
    assert matrix == [
        [-1, 0, -1],
        [1, -1, 0],
        [0, 1, 1],
    ]


def test_shortest_path_pape_study_example() -> None:
    n = 8
    graph = pape.parse_graph_from_string(
        "ac1,ad7,ae6,af2,bc16,bd1,bh2,cb1,dc4,de2,fg5,gh-5,ga2,hd-1,",
        n,
    )
    dist, parent = pape.pape_shortest_paths(graph, source=0, verbose=False)
    assert dist == [0, 2, 1, 1, 3, 2, 7, 2]
    assert parent == [-1, 2, 0, 7, 3, 0, 5, 6]


def test_shortest_path_pape_classic_positive_graph() -> None:
    # Классический небольшой пример без отрицательных циклов.
    n = 5
    graph = pape.parse_graph_from_string("ab10,ac3,cb1,bc4,cd2,bd2,be8,de7,ed9,", n)
    dist, _ = pape.pape_shortest_paths(graph, source=0, verbose=False)
    assert dist == [0, 4, 3, 5, 12]


def test_spanning_trees_kirchhoff_k4() -> None:
    adj = kir.parse_undirected_graph_to_adjacency("ab,ac,ad,bc,bd,cd,", size=4)
    assert kir.count_spanning_trees_kirchhoff(adj, verbose=False) == 16


def test_spanning_trees_kirchhoff_cycle_c5() -> None:
    adj = kir.parse_undirected_graph_to_adjacency("ab,bc,cd,de,ea,", size=5)
    assert kir.count_spanning_trees_kirchhoff(adj, verbose=False) == 5


def test_prim_study_example_graph() -> None:
    matrix = prim.parse_weighted_edges_to_matrix("ab1,ac4,bc2,bd5,cd1,", size=4, undirected=True)
    edges, total = prim.prim_mst(matrix, start=0, verbose=False)
    assert total == 4
    assert prim.canonical_tree_signature(edges) == ((0, 1, 1), (1, 2, 2), (2, 3, 1))


def test_prim_same_mst_weight_from_all_starts() -> None:
    matrix = prim.parse_weighted_edges_to_matrix("ab1,ac4,bc2,bd5,cd1,", size=4, undirected=True)
    results = prim.run_prim_from_all_starts(matrix, verbose_first=False, print_each=False)
    weights = {res[1] for res in results.values()}
    assert weights == {4}


def test_planarity_cycle_planar() -> None:
    solver = plan.LeftRightPlanarity()
    solver.read_graph_from_lines("a b\nb c\nc d\nd a\n".splitlines())
    assert solver.solve(verbose=False) is True


def test_planarity_k33_nonplanar() -> None:
    solver = plan.LeftRightPlanarity()
    solver.read_graph_from_lines(
        "u1 v1\nu1 v2\nu1 v3\nu2 v1\nu2 v2\nu2 v3\nu3 v1\nu3 v2\nu3 v3\n".splitlines()
    )
    assert solver.solve(verbose=False) is False


def test_stability_cycle_c5_alpha_2() -> None:
    n = 5
    directed = st.parse_letter_edges_to_directed_matrix("ab,bc,cd,de,ea,", n)
    matrix = st.to_undirected_simple(directed)

    stable_sets = []
    for mask in range(1 << n):
        vertices = st.mask_to_vertices(mask, n)
        if st.is_independent(vertices, matrix):
            stable_sets.append(vertices)

    alpha = max(len(s) for s in stable_sets)
    assert alpha == 2


def test_stability_complete_k4_alpha_1() -> None:
    n = 4
    directed = st.parse_letter_edges_to_directed_matrix("ab,ac,ad,bc,bd,cd,", n)
    matrix = st.to_undirected_simple(directed)

    stable_sets = []
    for mask in range(1 << n):
        vertices = st.mask_to_vertices(mask, n)
        if st.is_independent(vertices, matrix):
            stable_sets.append(vertices)

    alpha = max(len(s) for s in stable_sets)
    assert alpha == 1
