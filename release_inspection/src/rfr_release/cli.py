from __future__ import annotations

import argparse
import logging
from pathlib import Path

from rfr_release.inventory import build_inventory
from rfr_release.release_copy import create_exact_release_copy
from rfr_release.report import write_reports


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Inspect existing RFR release documents without modifying them.")
    parser.add_argument("command", choices=["inspect", "copy"])
    parser.add_argument("--source", type=Path, default=None, help="Directory containing the supplied documents.")
    parser.add_argument("--output", type=Path, default=None, help="Report directory for inspect.")
    parser.add_argument("--rfr", default="RFR-9999")
    parser.add_argument("--version", default="vX.10.0.314.4.0")
    parser.add_argument("--type", dest="release_type", default="minor")
    parser.add_argument("--date", default=None, help="Release date as dd-mm-yyyy. Defaults to today.")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    source = _source(args.source)
    if args.command == "copy":
        results = create_exact_release_copy(
            source, args.rfr, args.version, args.release_type, args.date
        )
        logging.info("Copies: %s", source / "output" / args.rfr)
        for result in results:
            logging.info("%s version=%s exact=%s", result.output_name or result.source, result.version_present, result.exact_bytes)
        copied = [item for item in results if item.output_name]
        return 0 if copied and all(item.source_unchanged for item in copied) else 1
    logging.info("Inspecting %s", source)
    inventory = build_inventory(source)
    output = args.output or Path("reports")
    json_path = output / "document-inventory.json"
    markdown_path = output / "document-inventory.md"
    write_reports(inventory, str(json_path), str(markdown_path))
    inspected = [item for item in inventory.documents if item.format != "zip"]
    failed = [item for item in inspected if item.error]
    logging.info("Inventoried %s document(s). Failures: %s.", len(inspected), len(failed))
    logging.info("Report: %s", markdown_path)
    return 1 if failed else 0


def _source(explicit: Path | None) -> Path:
    if explicit is not None:
        return explicit
    cwd = Path.cwd()
    if (cwd / "templates").is_dir():
        return cwd / "templates"
    if (cwd.parent / "templates").is_dir():
        return cwd.parent / "templates"
    return cwd


if __name__ == "__main__":
    raise SystemExit(main())
