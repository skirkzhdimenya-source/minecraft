import argparse
import json
from pathlib import Path


TAG_VALUES = {
    "axe.json": (
        "christmas_leaves:christmas_chest",
        "christmas_leaves:christmas_trapped_chest",
    ),
    "pickaxe.json": (
        "christmas_leaves:christmas_ender_chest",
    ),
}


def update_tag(path, required_values):
    if path.exists():
        document = json.loads(path.read_text(encoding="utf-8"))
    else:
        document = {"replace": False, "values": []}

    if not isinstance(document, dict):
        raise SystemExit(f"Invalid block tag object: {path}")
    if document.get("replace", False):
        raise SystemExit(f"Refusing to replace vanilla block tag: {path}")

    values = document.setdefault("values", [])
    if not isinstance(values, list):
        raise SystemExit(f"Invalid values array in block tag: {path}")

    for value in required_values:
        if value not in values:
            values.append(value)

    document["replace"] = False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(document, ensure_ascii=False, indent=2) + "\\n",
        encoding="utf-8",
    )
    print(f"Updated {path}: {', '.join(required_values)}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True, type=Path)
    args = parser.parse_args()

    tag_dir = args.data / "minecraft" / "tags" / "block" / "mineable"
    for filename, values in TAG_VALUES.items():
        update_tag(tag_dir / filename, values)


if __name__ == "__main__":
    main()
