import argparse
import json
from pathlib import Path

MOD_ID = "christmas_leaves"
CANONICAL_ITEM = f"{MOD_ID}:christmas_cocoa_beans"
OBSOLETE_ITEMS = {
    "minecraft:cocoa_beans",
    f"{MOD_ID}:christmas_cocoa",
}


def normalize(value, counts):
    if isinstance(value, dict):
        for key, child in list(value.items()):
            if key == "name" and isinstance(child, str) and child in OBSOLETE_ITEMS:
                value[key] = CANONICAL_ITEM
                counts[child] = counts.get(child, 0) + 1
            else:
                normalize(child, counts)
    elif isinstance(value, list):
        for child in value:
            normalize(child, counts)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True, type=Path)
    args = parser.parse_args()

    loot_path = args.data / MOD_ID / "loot_table" / "blocks" / "christmas_cocoa.json"
    if not loot_path.is_file():
        raise SystemExit(f"Generated Christmas cocoa loot table is missing: {loot_path}")

    loot = json.loads(loot_path.read_text(encoding="utf-8"))
    counts = {}
    normalize(loot, counts)
    item_names = set()

    def collect_names(value):
        if isinstance(value, dict):
            for key, child in value.items():
                if key == "name" and isinstance(child, str):
                    item_names.add(child)
                else:
                    collect_names(child)
        elif isinstance(value, list):
            for child in value:
                collect_names(child)

    collect_names(loot)
    if CANONICAL_ITEM not in item_names:
        raise SystemExit(
            "Christmas cocoa loot table does not drop the unified Christmas cocoa beans item"
        )

    loot_path.write_text(
        json.dumps(loot, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(
        f"Normalized {sum(counts.values())} cocoa loot entries to {CANONICAL_ITEM}"
    )


if __name__ == "__main__":
    main()
