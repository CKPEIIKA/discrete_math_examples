import contextlib
import importlib
import inspect
import io


MODULES = [
    "combinations_lex_alex_shift",
    "combinations_rank_unrank",
    "gray_code_step_converter",
    "hungarian_assignment_calculator",
    "incidence_matrix_directed",
    "letters_matrix_graph",
    "logic_truth_sdnf_sknf_zhegalkin",
    "max_flow_edmonds_karp",
    "mixed_radix_combinatorics",
    "mst_prim",
    "permutation_johnson_trotter_shift",
    "permutation_lex_alex_shift",
    "pert_cpm_calculator",
    "planarity_left_right",
    "relation_closures_analysis",
    "relation_transitive_plus_minus",
    "shortest_path_pape",
    "spanning_trees_kirchhoff",
    "stability_graph",
]


def test_all_modules_have_docstrings() -> None:
    for module_name in MODULES:
        mod = importlib.import_module(f"discr.{module_name}")
        assert inspect.getdoc(mod), f"Нет module docstring: {module_name}"

        functions = [obj for _, obj in inspect.getmembers(mod, inspect.isfunction) if obj.__module__ == mod.__name__]
        for fn in functions:
            assert inspect.getdoc(fn), f"Нет docstring у функции {module_name}.{fn.__name__}"


def test_all_modules_have_study_example_output() -> None:
    # Проверяем, что каждый модуль умеет показать учебный пример
    # и выдает достаточно подробный многострочный вывод.
    for module_name in MODULES:
        mod = importlib.import_module(f"discr.{module_name}")

        runner_name = "run_example" if hasattr(mod, "run_example") else "run_examples"
        assert hasattr(mod, runner_name), f"Нет функции учебного запуска в {module_name}"

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            getattr(mod, runner_name)()

        out = buf.getvalue().strip()
        lines = [line for line in out.splitlines() if line.strip()]

        assert out, f"Пустой учебный вывод в {module_name}"
        assert len(lines) >= 3, f"Слишком короткий учебный вывод в {module_name}: {len(lines)} строк"

        markers = [
            "Шаг",
            "Итерац",
            "Пошаг",
            "===",
            "Результат",
            "Таблица",
            "Демонстрац",
            "Старт",
            "Разбор",
            "Параметры",
            "Исход",
        ]
        assert any(marker in out for marker in markers), (
            f"Не найден маркер учебного пошагового представления в {module_name}"
        )
