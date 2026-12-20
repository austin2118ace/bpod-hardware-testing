"""Command-line interface for the Bpod hardware test framework."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from bpod_hardware_testing import __version__
from bpod_hardware_testing.protocol import DEFAULT_SCHEMA_PATH, write_json_schema

if TYPE_CHECKING:
    from collections.abc import Sequence


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser for the ``bpod_test`` CLI.

    Returns
    -------
    argparse.ArgumentParser
        Configured CLI argument parser.
    """
    parser = argparse.ArgumentParser(
        prog="bpod_test",
        description="Bpod hardware test framework CLI.",
    )
    parser.add_argument(
        "--generate-schema",
        action="store_true",
        help="Write the protocol JSON schema to ./schema/protocol.schema.json.",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the ``bpod_test`` command-line interface.

    Parameters
    ----------
    argv : Sequence[str] or None, optional
        Command-line arguments to parse. Defaults to ``sys.argv[1:]``.

    Returns
    -------
    int
        Process exit status code.
    """
    args = build_parser().parse_args(argv)
    print(f"Bpod Hardware Test Framework: v{__version__}")

    if args.generate_schema:
        output_path = write_json_schema(DEFAULT_SCHEMA_PATH)
        print(f"Schema written to {output_path}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
