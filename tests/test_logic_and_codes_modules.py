from discr import gray_code_step_converter as gray
from discr import logic_truth_sdnf_sknf_zhegalkin as lg


def test_gray_binary_to_gray_and_back() -> None:
    g, steps_bg = gray.binary_to_gray_steps("1011")
    b, steps_gb = gray.gray_to_binary_steps(g)

    assert g == "1110"
    assert b == "1011"
    assert len(steps_bg) == 4
    assert len(steps_gb) == 4


def test_gray_known_sequence_for_3_bits() -> None:
    # Классическая последовательность Грея для 0..7.
    binaries = [format(i, "03b") for i in range(8)]
    expected = ["000", "001", "011", "010", "110", "111", "101", "100"]
    got = [gray.binary_to_gray_steps(b)[0] for b in binaries]
    assert got == expected


def test_logic_sdnf_sknf_and_mdnf_for_known_expression() -> None:
    expr = "( not x equ y ) xor (z or not y)"
    root, variables = lg.parse_expression(expr)
    rows, _ = lg.build_truth_rows(root, variables)

    sdnf, _, minterms = lg.build_sdnf_with_steps(rows, variables)
    sknf, _, maxterms = lg.build_sknf_with_steps(rows, variables)
    selected, _, _ = lg.quine_mccluskey_minimize(minterms, len(variables), variables)
    mdnf = lg.mdnf_to_string(selected, variables)

    assert variables == ["x", "y", "z"]
    assert minterms == [0, 1, 2, 7]
    assert maxterms == [3, 4, 5, 6]
    assert sdnf == "(¬x ∧ ¬y ∧ ¬z) ∨ (¬x ∧ ¬y ∧ z) ∨ (¬x ∧ y ∧ ¬z) ∨ (x ∧ y ∧ z)"
    assert sknf == "(x ∨ ¬y ∨ ¬z) ∧ (¬x ∨ y ∨ z) ∧ (¬x ∨ y ∨ ¬z) ∧ (¬x ∨ ¬y ∨ z)"
    assert mdnf in {
        "(x ∧ y ∧ z) ∨ (¬x ∧ ¬z) ∨ (¬x ∧ ¬y)",
        "(¬x ∧ ¬z) ∨ (¬x ∧ ¬y) ∨ (x ∧ y ∧ z)",
    }


def test_logic_zhegalkin_coefficients_known_expression() -> None:
    expr = "( not x equ y ) xor (z or not y)"
    root, variables = lg.parse_expression(expr)

    truth = lg.truth_vector_for_anf(root, variables)
    coeff, snapshots = lg.mobius_transform_xor(truth, len(variables))
    anf = lg.anf_to_string(coeff, variables)

    assert truth == [1, 0, 1, 0, 1, 0, 0, 1]
    assert snapshots, "Должны быть промежуточные таблицы Мёбиуса"
    assert anf == "1 ⊕ x ⊕ y·z"
