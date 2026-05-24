from __future__ import annotations

import argparse
from .sorter import run_sort


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="project-sorter",
        description="Sort Gemini Takeout chats into project folders",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    sort_parser = subparsers.add_parser("sort", help="Parse chats and build project output")
    sort_parser.add_argument("--input", required=True, help="Path to a Takeout JSON, HTML, or extracted folder")
    sort_parser.add_argument("--output", required=True, help="Destination folder")
    sort_parser.add_argument("--dry-run", action="store_true", help="Skip Gemini API calls")
    sort_parser.add_argument("--limit", type=int, default=None, help="Only process the first N chats")
    sort_parser.add_argument("--model", default=None, help="Override GEMINI_MODEL env var")

    args = parser.parse_args()

    if args.command == "sort":
        run_sort(
            input_path=args.input,
            output_path=args.output,
            dry_run=args.dry_run,
            limit=args.limit,
            model=args.model,
        )


if __name__ == "__main__":
    main()
