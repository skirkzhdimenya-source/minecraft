import argparse
import json
from pathlib import Path

MOD_ID = "christmas_leaves"
JAVA_DIR = Path(__file__).resolve().parents[1] / "src/main/java/com/den919191/christmasleaves"


def java_array(source, name):
    import re
    match = re.search(
        rf"public static final String\[\] {re.escape(name)}\s*=\s*\{{(.*?)\}};",
        source,
        re.S,
    )
    if match is None:
        raise SystemExit(f"Java registration array not found: {name}")
    return re.findall(r'"([a-z0-9_]+)"', match.group(1))


def add_values(path, item_ids, label):
    if not path.is_file():
        raise SystemExit(f"Vanilla {label} item tag from the committed pack is missing: {path}")

    try:
        tag = json.loads(path.read_text(encoding="utf-8"))
    except Exception as error:
        raise SystemExit(f"Invalid vanilla item tag {path}: {error}") from error

    values = tag.get("values")
    if not isinstance(values, list):
        raise SystemExit(f"Vanilla {label} item tag has no values list: {path}")

    existing = set()
    for entry in values:
        if isinstance(entry, str):
            existing.add(entry)
        elif isinstance(entry, dict) and isinstance(entry.get("id"), str):
            existing.add(entry["id"])

    added = []
    for item_id in item_ids:
        custom_id = f"{MOD_ID}:christmas_{item_id}"
        if custom_id not in existing:
            values.append(custom_id)
            existing.add(custom_id)
            added.append(custom_id)

    tag["replace"] = False
    path.write_text(
        json.dumps(tag, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Added {len(added)} Christmas {label} to vanilla tag; preserved {len(values) - len(added)} existing entries")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True, type=Path)
    args = parser.parse_args()
    data = args.data if args.data.is_absolute() else Path(__file__).resolve().parents[1] / args.data

    blocks_source = (JAVA_DIR / "ModBlocks.java").read_text(encoding="utf-8")
    items_source = (JAVA_DIR / "ModItems.java").read_text(encoding="utf-8")
    bundle_ids = [
        item_id for item_id in java_array(items_source, "CLONED_ITEMS")
        if item_id == "bundle" or item_id.endswith("_bundle")
    ]
    shulker_ids = java_array(blocks_source, "SHULKER_BOXES")

    tags = data / "minecraft/tags/item"
    add_values(tags / "bundles.json", bundle_ids, "stockings")
    add_values(tags / "shulker_boxes.json", shulker_ids, "gift boxes")


if __name__ == "__main__":
    main()
