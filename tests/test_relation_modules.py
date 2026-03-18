from discr import relation_closures_analysis as rca
from discr import relation_transitive_plus_minus as rtp


def test_relation_properties_study_like() -> None:
    rel = rca.parse_relation_edges("ab,bc,", size=3)
    assert rca.is_reflexive(rel) is False
    assert rca.is_antireflexive(rel) is True
    assert rca.is_symmetric(rel) is False
    assert rca.is_asymmetric(rel) is True
    assert rca.is_functional(rel) is True


def test_relation_transitive_closure_warshall() -> None:
    rel = rca.parse_relation_edges("ab,bc,", size=3)
    added = rca.transitive_closure_warshall(rel)
    assert added == 1
    assert rel == [
        [0, 1, 1],
        [0, 0, 1],
        [0, 0, 0],
    ]


def test_relation_symmetric_reflexive_closure() -> None:
    rel = rca.parse_relation_edges("ab,", size=2)
    added = rca.symmetric_reflexive_closure(rel)
    assert added == 3
    assert rel == [
        [1, 1],
        [1, 1],
    ]


def test_transitive_plus_minus_on_small_relation() -> None:
    pairs = rtp.parse_relation_pairs("aa,ab,bb,", size=2)
    matrix = rtp.pairs_to_matrix(pairs, size=2)
    assert rtp.is_transitive_via_closure(matrix) is True

    deletable = rtp.find_deletable_pairs_keep_transitivity(pairs, size=2)
    addable = rtp.find_addable_pairs_keep_transitivity(pairs, size=2)

    assert deletable == [(0, 0), (0, 1), (1, 1)]
    assert addable == [(1, 0)]


def test_transitive_plus_minus_nontransitive_example() -> None:
    pairs = rtp.parse_relation_pairs("ab,bc,", size=3)
    matrix = rtp.pairs_to_matrix(pairs, size=3)
    assert rtp.is_transitive_via_closure(matrix) is False
