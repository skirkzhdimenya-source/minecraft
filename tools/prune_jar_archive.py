from __future__ import annotations

import argparse
import re
from pathlib import Path

JAR_PATTERN = re.compile(r"^christmas-collection-(\d+(?:\.\d+)*)\.jar$")


def version_key(path: Path) -> tuple[int, ...]:
    match = JAR_PATTERN.fullmatch(path.name)
    if match is None:
        raise ValueError(f"Unexpected production JAR filename: {path.name}")
    return tuple(int(part) for part in match.group(1).split("."))


def prune_archive(root: Path, keep_total: int = 10, dry_run: bool = False) -> tuple[list[Path], list[Path]]:
    if keep_total < 1:
        raise ValueError("keep_total must be at least 1")

    root = root.resolve()
    archive_dir = root / "archive"
    archive_dir.mkdir(parents=True, exist_ok=True)

    root_jars = sorted(root.glob("christmas-collection-*.jar"), key=version_key)
    if len(root_jars) > 1:
        raise ValueError("Expected at most one current production JAR in the repository root")
    if len(root_jars) > keep_total:
        raise ValueError("The number of root JARs already exceeds keep_total")

    root_versions = {version_key(path) for path in root_jars}
    all_archive_jars = list(archive_dir.glob("christmas-collection-*.jar"))
    for path in all_archive_jars:
        version_key(path)

    duplicate_archives = [path for path in all_archive_jars if version_key(path) in root_versions]
    archive_jars = [path for path in all_archive_jars if version_key(path) not in root_versions]
    archive_jars.sort(key=version_key)

    archive_slots = keep_total - len(root_jars)
    older_archives = archive_jars[:-archive_slots] if archive_slots else archive_jars[:]
    to_remove = duplicate_archives + older_archives
    to_keep = archive_jars[-archive_slots:] if archive_slots else []

    for path in to_remove:
        print(f"Removing old production JAR: {path.relative_to(root)}")
        if not dry_run:
            path.unlink()

    retained = root_jars + to_keep
    print(f"Retained {len(retained)} production JAR(s): {len(root_jars)} current, {len(to_keep)} archived.")
    return retained, to_remove


def main() -> int:
    parser = argparse.ArgumentParser(description="Keep only the newest production JARs in the repository.")
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--keep-total", type=int, default=10)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        prune_archive(args.root, args.keep_total, args.dry_run)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
