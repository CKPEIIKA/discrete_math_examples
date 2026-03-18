from discr import combinations_lex_alex_shift as cls
from discr import combinations_rank_unrank as cr
from discr import mixed_radix_combinatorics as mrc
from discr import permutation_johnson_trotter_shift as pjt
from discr import permutation_lex_alex_shift as plx


def test_combination_rank_unrank_study() -> None:
    combo = [3, 4, 5, 6]
    n = 8
    rank = cr.rank_combination(combo, n)
    assert rank == 65
    assert cr.unrank_combination(rank, len(combo), n) == combo


def test_combination_shift_classic() -> None:
    combo = [0, 2]
    n = 5
    shifted = cr.shift_combination(combo, n, place=3, cyclic=True)
    # Список сочетаний C(5,2) в lex: 01,02,03,04,12,13,14,23,24,34
    # rank(02)=1, +3 => rank=4 => 12.
    assert shifted == [1, 2]


def test_combination_lex_alex_shift_modes() -> None:
    combo = [3, 4, 5, 6]
    n = 8
    assert cls.rank_combination_lex(combo, n) == 65
    assert cls.shift_combination(combo, n, 13, anti=False, reverse=False, cyclic=True) == [0, 1, 3, 7]
    assert cls.shift_combination(combo, n, 13, anti=True, reverse=False, cyclic=True) == [1, 4, 5, 7]


def test_permutation_lex_rank_unrank() -> None:
    assert plx.rank_permutation_lex([1, 2, 3]) == 0
    assert plx.unrank_permutation_lex(5, [1, 2, 3]) == [3, 2, 1]


def test_permutation_lex_shift_study() -> None:
    result = plx.shift_permutation_lex_alex([6, 4, 7, 0, 5, 2, 1, 3], 47, anti=True, reverse=True, verbose=False)
    assert result == [4, 6, 5, 0, 7, 2, 1, 3]


def test_permutation_jt_rank_unrank() -> None:
    assert pjt.rank_permutation_jt([0, 1, 2, 3]) == 0
    assert pjt.unrank_permutation_jt(3, 3) == [2, 1, 0]


def test_permutation_jt_shift() -> None:
    result, old_rank, new_rank = pjt.shift_permutation_jt([0, 1, 2, 3], shift=5, verbose=False)
    assert old_rank == 0
    assert new_rank == 5
    assert result == [0, 3, 2, 1]


def test_mixed_radix_rank_unrank_orders() -> None:
    radices = [3, 2]
    vec = [2, 1]
    assert mrc.mixed_base_size(radices) == 6
    assert mrc.rank_mixed(vec, radices, "lex") == 5
    assert mrc.rank_mixed(vec, radices, "colex") == 5
    assert mrc.unrank_mixed(4, radices, "lex") == [2, 0]


def test_mixed_radix_permutation_inversion_roundtrip() -> None:
    perm = [4, 1, 0, 5, 3, 2]
    inv, _ = mrc.permutation_to_inversion_vector(perm)
    assert inv == [4, 1, 0, 2, 1, 0]
    restored, _ = mrc.inversion_vector_to_permutation(inv)
    assert restored == perm


def test_mixed_radix_arrangements_and_combinations() -> None:
    arr_rank, _ = mrc.arrangement_rank([3, 0, 7, 5, 1], 8)
    assert arr_rank == 2632

    comb_rank, _ = mrc.combination_rank([3, 4, 5, 6], 8)
    assert comb_rank == 65
    comb_unrank, _ = mrc.combination_unrank(17, 4, 8)
    assert comb_unrank == [0, 2, 3, 6]


def test_mixed_radix_multicombinations() -> None:
    rank, _ = mrc.multicomb_rank([0, 0, 2], 3)
    assert rank == 2
    unranked, _ = mrc.multicomb_unrank(4, 3, 3)
    assert unranked == [0, 1, 2]
