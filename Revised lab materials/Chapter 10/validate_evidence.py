import argparse
import json
from pathlib import Path

JSONL_FILES = (
    "application.jsonl",
    "configuration.jsonl",
    "gateway.jsonl",
    "inventory.jsonl",
    "postgres.jsonl",
    "retry.jsonl",
)
EVIDENCE_FILES = (*JSONL_FILES, "context.txt", "orders_handler.py")


def load_jsonl(path):
    records = []
    with path.open("rb") as source:
        for number, line in enumerate(source, start=1):
            try:
                record = json.loads(line.decode("utf-8"))
            except (ValueError, UnicodeError) as error:
                raise ValueError(f"{path}:{number}: {error}") from error
            if not isinstance(record, dict):
                raise ValueError(f"{path}:{number}: expected one JSON object")
            records.append(record)
    if not records:
        raise ValueError(f"{path}: no JSON records")
    return records


def main():
    parser = argparse.ArgumentParser(description="Validate the Chapter 10 evidence.")
    parser.add_argument("directory", type=Path, nargs="?", default=Path("evidence"))
    parser.add_argument("--manifest", type=Path, help="Write an exclusive SHA-256 baseline.")
    args = parser.parse_args()

    try:
        for name in EVIDENCE_FILES:
            if not (args.directory / name).is_file():
                raise ValueError(f"{args.directory / name}: missing required evidence")
        count = sum(len(load_jsonl(args.directory / name)) for name in JSONL_FILES)
        if args.manifest:
            from hashlib import sha256

            rows = [
                f"{sha256((args.directory / name).read_bytes()).hexdigest()}  {args.directory / name}\n"
                for name in EVIDENCE_FILES
            ]
            with args.manifest.open("x", encoding="utf-8") as manifest:
                manifest.writelines(rows)
    except (ValueError, OSError) as error:
        parser.exit(2, f"{error}\n")
    print(f"Validated {len(EVIDENCE_FILES)} files and {count} JSONL records.")


if __name__ == "__main__":
    main()
