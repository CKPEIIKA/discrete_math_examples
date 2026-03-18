from discr import hungarian_assignment_calculator as hun
from discr import pert_cpm_calculator as pert


def test_pert_example_2_duration_and_critical_path() -> None:
    activities = pert.build_example_2_network()
    metrics = pert.analyze_cpm(activities)
    critical_paths = pert.find_critical_paths(activities, metrics)

    project_duration = next(iter(metrics.values()))["project_duration"]
    assert project_duration == 42
    assert critical_paths == [["A", "B", "C", "D", "K", "J", "L", "I"]]


def test_pert_noncritical_floats_example_2() -> None:
    activities = pert.build_example_2_network()
    metrics = pert.analyze_cpm(activities)

    assert metrics["M"]["critical"] == 0
    assert metrics["M"]["TF"] == 1
    assert metrics["M"]["FF"] == 1
    assert metrics["M"]["IF"] == 1


def test_hungarian_example_1_min() -> None:
    result = hun.solve_hungarian_detailed(
        raw=[[6, 3, 5], [5, 9, 2], [5, 7, 8]],
        row_labels=["Prog1", "Prog2", "Prog3"],
        col_labels=["A", "B", "C"],
        objective="min",
        title="pytest-example-1",
    )

    assert result.total_value == 10
    assert sorted(result.assignments) == sorted([
        ("Prog1", "B", 3),
        ("Prog2", "C", 2),
        ("Prog3", "A", 5),
    ])


def test_hungarian_example_2_max_with_forbidden() -> None:
    result = hun.solve_hungarian_detailed(
        raw=[
            [8, 2, None, 5, 4],
            [10, 9, 2, 8, 4],
            [5, 4, 9, 6, None],
            [3, 6, 2, 8, 7],
            [5, 6, 10, 4, 3],
        ],
        row_labels=["A", "B", "C", "D", "E"],
        col_labels=["I", "II", "III", "IV", "V"],
        objective="max",
        title="pytest-example-2",
    )

    assert result.total_value == 40
    assert sorted(result.assignments) == sorted([
        ("A", "I", 8),
        ("B", "II", 9),
        ("C", "IV", 6),
        ("D", "V", 7),
        ("E", "III", 10),
    ])


def test_hungarian_example_3_min_classic_table() -> None:
    result = hun.solve_hungarian_detailed(
        raw=[
            [10, 5, 13, 15, 16],
            [3, 9, 18, 13, 6],
            [10, 7, 2, 2, 2],
            [7, 11, 9, 7, 12],
            [7, 9, 10, 4, 12],
        ],
        row_labels=["A", "B", "C", "D", "E"],
        col_labels=["I", "II", "III", "IV", "V"],
        objective="min",
        title="pytest-example-3",
    )

    assert result.total_value == 23
    assert sorted(result.assignments) == sorted([
        ("A", "II", 5),
        ("B", "I", 3),
        ("C", "V", 2),
        ("D", "III", 9),
        ("E", "IV", 4),
    ])
