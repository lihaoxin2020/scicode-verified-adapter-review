"""
Main entry point for the template adapter. Do not modify any of the existing flags.
You can add any additional flags you need.

Constructs the Adapter class defined in adapter.py and calls run() to generate tasks
in the Harbor format at the configured output directory.
"""

import argparse
from pathlib import Path

from .adapter import SciCodeVerifiedAdapter

# Default output dir: <repo>/datasets/<adapter_id>
DEFAULT_OUTPUT_DIR = (
    Path(__file__).resolve().parents[4] / "datasets" / "scicode-verified"
)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Directory to write generated tasks",
    )
    parser.add_argument(
        "--benchmark-dir",
        type=Path,
        default=None,
        help="Path to the SciCode-Verified checkout containing scicode_verified/ "
        "(defaults to $HARBOR_SCICODE_VERIFIED_BENCHMARK_DIR or a sibling "
        "'scicode-verified' of this repo)",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Generate only the first N tasks",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite existing tasks",
    )
    parser.add_argument(
        "--task-ids",
        nargs="+",
        default=None,
        help="Only generate these task IDs",
    )
    parser.add_argument(
        "--split",
        choices=["full", "oracle", "parity"],
        default="full",
        help="Which split to generate: 'full' (all 64 problems), 'oracle'/'parity' (20 problems with verified oracle solutions)",
    )
    parser.add_argument(
        "--require-oracle",
        action="store_true",
        help="Fail if an authored oracle solution does not exist for any generated task",
    )
    parser.add_argument(
        "--with-background",
        action="store_true",
        help="Include each step's scientific background in the instruction (default: off, as in the scicode adapter)",
    )
    parser.add_argument(
        "--agent-timeout-sec",
        type=float,
        default=None,
        help="Override the agent time limit written to task.toml (default 3600)",
    )
    parser.add_argument(
        "--agent-python-env",
        choices=["2024", "2025"],
        default=None,
        help="Make this grading environment the agent image's default python",
    )
    args = parser.parse_args()

    adapter = SciCodeVerifiedAdapter(
        args.output_dir,
        benchmark_dir=args.benchmark_dir,
        overwrite=args.overwrite,
        limit=args.limit,
        task_ids=args.task_ids,
        split=args.split,
        require_oracle=args.require_oracle,
        with_background=args.with_background,
        agent_timeout_sec=args.agent_timeout_sec,
        agent_python_env=args.agent_python_env,
    )

    adapter.run()


if __name__ == "__main__":
    main()
