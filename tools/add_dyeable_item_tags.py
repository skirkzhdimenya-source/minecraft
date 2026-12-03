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


def entry_id(entry):
    if isinstance(entry, str):
        return entry
    if isinstance(entry, dict) and isinstance(entry.get("id"), str):
        return entry["id"]
    return None


def add_values(path, vanilla_ids, christmas_ids, label):
    if path.is_file():
        try:
            tag = json.loads(path.read_text(encoding="utf-8"))
        except Exception as error:
            raise SystemExit(f"Invalid vanilla {label} item tag {path}: {error}") from error
    else:
        tag = {"replace": False, "values": []}

    values = tag.get("values")
    if not isinstance(values, list):
        raise SystemExit(f"Vanilla {label} item tag has no values list: {path}")

    existing = {value for value in (entry_id(entry) for entry in values) if value}
    added_vanilla = []
    for item_id in vanilla_ids:
        vanilla_id = f"minecraft:{item_id}"
        if vanilla_id not in existing:
            values.append(vanilla_id)
            existing.add(vanilla_id)
            added_vanilla.append(vanilla_id)

    added_christmas = []
    for item_id in christmas_ids:
        custom_id = f"{MOD_ID}:christmas_{item_id}"
        if custom_id not in existing:
            values.append(custom_id)
            existing.add(custom_id)
            added_christmas.append(custom_id)

    tag["replace"] = False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(tag, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(
        f"{label}: added {len(added_vanilla)} missing vanilla entries and "
        f"{len(added_christmas)} Christmas items; total values={len(values)}"
    )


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
    add_values(tags / "bundles.json", bundle_ids, bundle_ids, "bundles")
    add_values(tags / "shulker_boxes.json", shulker_ids, shulker_ids, "shulker boxes")


if __name__ == "__main__":
    main()
