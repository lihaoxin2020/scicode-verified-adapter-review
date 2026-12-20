"""Grade one sub-step of a SciCode-Verified submission. Run by test_outputs.py, once
per sub-step and grading environment:

    python step_runner.py <result_fd> <step_index>      (pass token on stdin)

The submission is executed as the ``__main__`` module, as upstream does when it runs
the cumulative script: required dependencies, gold code of the official skip steps,
/app/solution.py, then the gold code again so it takes precedence. The step's test
cases then run in a copy of that module's namespace with ``target`` bound, so the
targets are not globals of the submitted code.

The verdict does not travel on stdout or in the exit status alone: this runner reads
a one-time token from stdin before any submitted code runs, and after the last test
case writes it to the pipe <result_fd> that test_outputs.py is reading. Whatever the
submission prints, and however the process exits, a step passes only if that write
happened.

This separates the grader's values from ordinary submitted code. It is not a sandbox:
code that inspects the interpreter, or reads the mounted target file itself, runs in
the same process and container as the grader.
"""

import json
import os
import sys
import types
from pathlib import Path


def main() -> None:
    result_fd, step_index = int(sys.argv[1]), int(sys.argv[2])
    token = sys.stdin.readline().strip()

    tests_dir = Path(os.environ.get("SCV_TESTS_DIR", "/tests"))
    app_dir = Path(os.environ.get("SCV_APP_DIR", "/app"))
    h5_path = os.environ.get("SCV_H5_PATH", str(app_dir / "test_data.h5"))
    solution_path = app_dir / "solution.py"

    problem = json.loads((tests_dir / "problem_data.json").read_text())
    step = problem["sub_steps"][step_index]
    test_cases = list(step.get("test_cases", []))
    gold = [s["gold_code"] for s in problem["sub_steps"] if s.get("skipped") and s.get("gold_code")]

    sys.path.insert(0, str(tests_dir))
    from scicode_utils import process_hdf5_to_tuple

    targets = process_hdf5_to_tuple(step["step_number"], len(test_cases), h5_path)

    module = types.ModuleType("__main__")
    module.__file__ = str(solution_path)
    sys.modules["__main__"] = module
    namespace = module.__dict__

    def run(source: str, name: str) -> None:
        exec(compile(source, name, "exec"), namespace)

    run(problem.get("required_dependencies") or "", "<required dependencies>")
    for code in gold:
        run(code, "<gold code of a skip step>")
    run(solution_path.read_text(), str(solution_path))
    for code in gold:
        run(code, "<gold code of a skip step>")

    test_namespace = dict(namespace)
    for i, test_case in enumerate(test_cases):
        test_namespace["target"] = targets[i]
        exec(compile(test_case, f"<test case {i}>", "exec"), test_namespace)

    os.write(result_fd, token.encode())


if __name__ == "__main__":
    main()
