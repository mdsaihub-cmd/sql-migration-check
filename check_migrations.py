"""Check that SQL migration filenames define an unambiguous order."""

import argparse
from collections import defaultdict
from pathlib import Path
import re
import sys


MIGRATION_NAME = re.compile(r"([0-9]+)_[A-Za-z0-9][A-Za-z0-9_-]*\.sql")


def check_migrations(directory: Path) -> tuple[int, list[str]]:
    migrations = sorted(
        path for path in directory.iterdir()
        if path.is_file() and path.suffix.lower() == ".sql"
    )
    if not migrations:
        return 0, ["No SQL migrations found."]

    errors = []
    versions = defaultdict(list)
    widths = set()
    for migration in migrations:
        match = MIGRATION_NAME.fullmatch(migration.name)
        if match is None:
            errors.append(f"Invalid migration filename: {migration.name}")
            continue
        version = match.group(1)
        widths.add(len(version))
        versions[version.lstrip("0") or "0"].append(migration.name)

    if len(widths) > 1:
        errors.append("Use prefixes of equal width so filename and numeric ordering agree.")
    for version, names in versions.items():
        if len(names) > 1:
            errors.append(f"Duplicate migration version {version}: {', '.join(names)}")
    return len(migrations), errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="Directory containing SQL migrations")
    args = parser.parse_args()
    try:
        count, errors = check_migrations(args.directory)
    except OSError as error:
        print(f"Cannot read migration directory {args.directory}: {error.strerror}", file=sys.stderr)
        return 2

    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    print(f"Checked {count} SQL migration file(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
