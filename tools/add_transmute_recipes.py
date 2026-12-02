import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MOD_ID = "christmas_leaves"
JAVA_DIR = ROOT / "src/main/java/com/den919191/christmasleaves"

VANILLA_ITEM_OVERRIDES = {
    "cocoa": "cocoa_beans",
}
BLOCKS_WITH_SHARED_ITEM = set(VANILLA_ITEM_OVERRIDES)
BLOCKS_WITHOUT_STANDALONE_ITEM = {"potted_spruce_sapling"}


def java_array(source, name):
    match = re.search(
        rf"public static final String\[\] {re.escape(name)}\s*=\s*\{{(.*?)\}};",
        source,
        re.S,
    )
    if match is None:
        raise SystemExit(f"Java registration array not found: {name}")
    return re.findall(r'"([a-z0-9_]+)"', match.group(1))


def recipe(name, ingredient, result):
    return {
        "type": "minecraft:crafting_shapeless",
        "category": "misc",
        "group": f"{MOD_ID}:transmute_{name}",
        "ingredients": [ingredient],
        "result": {
            "id": result,
            "count": 1,
        },
    }


def write_recipe(recipe_dir, name, ingredient, result):
    path = recipe_dir / f"00_transmute_{name}.json"
    path.write_text(
        json.dumps(recipe(name, ingredient, result), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True, type=Path)
    args = parser.parse_args()
    data_dir = args.data if args.data.is_absolute() else ROOT / args.data
    recipe_dir = data_dir / MOD_ID / "recipe"
    recipe_dir.mkdir(parents=True, exist_ok=True)

    for stale_recipe in recipe_dir.glob("00_transmute_*.json"):
        stale_recipe.unlink()

    blocks_source = (JAVA_DIR / "ModBlocks.java").read_text(encoding="utf-8")
    items_source = (JAVA_DIR / "ModItems.java").read_text(encoding="utf-8")
    block_ids = java_array(blocks_source, "SAPLINGS") + java_array(blocks_source, "OTHER_BLOCKS")
    item_ids = java_array(items_source, "CLONED_ITEMS")

    written = 0
    for block_id in block_ids:
        if block_id in BLOCKS_WITHOUT_STANDALONE_ITEM:
            continue

        vanilla_item = VANILLA_ITEM_OVERRIDES.get(block_id, block_id)
        christmas_item = f"{MOD_ID}:christmas_{block_id}"

        if block_id not in BLOCKS_WITH_SHARED_ITEM:
            name = f"block_{block_id}_to_christmas"
            write_recipe(
                recipe_dir,
                name,
                f"minecraft:{vanilla_item}",
                christmas_item,
            )
            written += 1

        name = f"block_{block_id}_to_vanilla"
        write_recipe(
            recipe_dir,
            name,
            christmas_item,
            f"minecraft:{vanilla_item}",
        )
        written += 1

        if block_id in BLOCKS_WITH_SHARED_ITEM:
            source_item = f"{MOD_ID}:christmas_{VANILLA_ITEM_OVERRIDES[block_id]}"
            name = f"block_{block_id}_from_shared_item_copy"
            write_recipe(recipe_dir, name, source_item, christmas_item)
            written += 1

    for item_id in item_ids:
        vanilla_item = f"minecraft:{item_id}"
        christmas_item = f"{MOD_ID}:christmas_{item_id}"
        write_recipe(
            recipe_dir,
            f"item_{item_id}_to_christmas",
            vanilla_item,
            christmas_item,
        )
        write_recipe(
            recipe_dir,
            f"item_{item_id}_to_vanilla",
            christmas_item,
            vanilla_item,
        )
        written += 2

    expected = (len(block_ids) - len(BLOCKS_WITHOUT_STANDALONE_ITEM)) * 2 + len(item_ids) * 2
    if written != expected:
        raise SystemExit(f"Generated {written} recipes; expected {expected}")
    print(
        f"Generated {written} one-to-one shapeless transmutation recipes "
        f"for {len(block_ids) - len(BLOCKS_WITHOUT_STANDALONE_ITEM) + len(item_ids)} unchecked copies with standalone items"
    )


if __name__ == "__main__":
    main()
