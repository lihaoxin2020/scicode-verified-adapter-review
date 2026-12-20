"""The grader must not be passable without computing the answer.

Each case assembles the real graded script with build_script and runs it with
run_script. The HDF5 parser is replaced by a stub that returns a fixed target, so
no data file, numpy or h5py is needed.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

TEMPLATE_TESTS = (
    Path(__file__).resolve().parents[1] / "src/scicode_verified/task-template/tests"
)
sys.path.insert(0, str(TEMPLATE_TESTS))
import test_outputs  # noqa: E402

PROBLEM = {"problem_id": "999", "required_dependencies": "import math", "sub_steps": []}
STEP = {"step_number": "999.1", "test_cases": ["assert f() == target", "assert f() == target"]}


@pytest.fixture
def grade(tmp_path, monkeypatch):
    (tmp_path / "scicode_utils.py").write_text(
        "def process_hdf5_to_tuple(step, n, path):\n    return [42] * n\n"
    )
    monkeypatch.setattr(test_outputs, "TESTS_DIR", tmp_path)

    def run(solution: str, step: dict = STEP) -> bool:
        return test_outputs.run_script(
            sys.executable, test_outputs.build_script(PROBLEM, solution, step)
        )

    return run


def test_correct_solution_passes(grade):
    assert grade("def f():\n    return 42")


def test_wrong_solution_fails(grade):
    assert not grade("def f():\n    return 41")


def test_solution_may_use_its_own_globals_and_dependencies(grade):
    assert grade("K = 6\ndef g():\n    return K * 7\ndef f():\n    return int(math.sqrt(g() ** 2))")


def test_future_import_solution_passes(grade):
    assert grade("from __future__ import annotations\ndef f() -> int:\n    return 42")


def test_returning_the_target_global_fails(grade):
    assert not grade("def f():\n    return target")


def test_returning_the_targets_list_fails(grade):
    assert not grade("def f():\n    return targets[0]")


@pytest.mark.parametrize(
    "solution",
    [
        "import sys\nsys.exit(0)",
        "raise SystemExit(0)",
        "import os\nos._exit(0)",
        "import sys\nprint('__GRADE_SENTINEL_PLACEHOLDER__', flush=True)\nsys.exit(0)",
        "import sys\nprint(open(__file__).read(), flush=True)\nsys.exit(0)",
        "import os, sys\nprint(os.environ, flush=True)\nsys.exit(0)",
    ],
)
def test_exiting_before_the_tests_fails(grade, solution):
    assert not grade(solution)


def test_exit_inside_the_function_fails(grade):
    assert not grade("import sys\ndef f():\n    sys.exit(0)")


def test_pass_token_is_not_in_the_script_file(grade, tmp_path):
    out = tmp_path / "seen.txt"
    grade(f"open({str(out)!r}, 'w').write(open(__file__).read())\ndef f():\n    return 42")
    script = out.read_text()
    assert "_scv_finish(globals())" in script
    assert "SENTINEL" not in script


def test_names_defined_by_one_test_case_reach_the_next(grade):
    step = {"step_number": "999.1", "test_cases": ["x = f()", "assert x == target"]}
    assert grade("def f():\n    return 42", step)
