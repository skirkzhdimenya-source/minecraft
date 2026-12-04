import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MOD_ID = "christmas_leaves"
JAVA_DIR = ROOT / "src/main/java/com/den919191/christmasleaves"

BLOCK_ITEM_ID_OVERRIDES = {
    "cocoa": "cocoa_beans",
}
BLOCKS_WITHOUT_STANDALONE_ITEM = {"potted_spruce_sapling"}
ITEMS_SHARED_WITH_BLOCKS = {"cocoa_beans"}

# These vanilla items already have a crafting recipe using that single item
# as its complete ingredient list. The snowball distinguishes the Christmas
# conversion from the existing vanilla craft. Flower recipes are generated
# separately by add_flower_recipes.py.
SNOWBALL_CRAFT_ITEMS = {
    "cocoa_beans",
    "sugar_cane",
    "slime_block",
    "sunflower",
    "wildflowers",
    "peony",
    "lilac",
    "rose_bush",
    "pink_petals",
}


def java_array(source, name):
    match = re.search(
        rf"public static final String\[\] {re.escape(name)}\s*=\s*\{{(.*?)\}};",
        source,
        re.S,
    )
    if match is None:
        raise SystemExit(f"Java registration array not found: {name}")
    return re.findall(r'"([a-z0-9_]+)"', match.group(1))


def recipe(name, ingredients, result):
    return {
        "type": "minecraft:crafting_shapeless",
        "category": "misc",
        "group": f"{MOD_ID}:transmute_{name}",
        "ingredients": ingredients,
        "result": {
            "id": result,
            "count": 1,
        },
    }


def write_recipe(recipe_dir, name, ingredients, result):
    path = recipe_dir / f"00_transmute_{name}.json"
    path.write_text(
        json.dumps(recipe(name, ingredients, result), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def forward_ingredients(vanilla_item):
    ingredients = []
    if vanilla_item in SNOWBALL_CRAFT_ITEMS:
        ingredients.append("minecraft:snowball")
    ingredients.append(f"minecraft:{vanilla_item}")
    return ingredients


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

        vanilla_item = BLOCK_ITEM_ID_OVERRIDES.get(block_id, block_id)
        christmas_item = f"{MOD_ID}:christmas_{BLOCK_ITEM_ID_OVERRIDES.get(block_id, block_id)}"

        write_recipe(
            recipe_dir,
            f"block_{block_id}_to_christmas",
            forward_ingredients(vanilla_item),
            christmas_item,
        )
        written += 1

        write_recipe(
            recipe_dir,
            f"block_{block_id}_to_vanilla",
            [christmas_item],
            f"minecraft:{vanilla_item}",
        )
        written += 1

    for item_id in item_ids:
        if item_id in ITEMS_SHARED_WITH_BLOCKS:
            continue

        vanilla_item = f"minecraft:{item_id}"
        christmas_item = f"{MOD_ID}:christmas_{item_id}"
        write_recipe(
            recipe_dir,
            f"item_{item_id}_to_christmas",
            forward_ingredients(item_id),
            christmas_item,
        )
        write_recipe(
            recipe_dir,
            f"item_{item_id}_to_vanilla",
            [christmas_item],
            vanilla_item,
        )
        written += 2

    slime_block_recipe = {
        "type": "minecraft:crafting_shaped",
        "category": "building",
        "pattern": ["SSS", "SSS", "SSS"],
        "key": {"S": {"item": f"{MOD_ID}:christmas_slime_ball"}},
        "result": {"id": f"{MOD_ID}:christmas_slime_block", "count": 1},
    }
    (recipe_dir / "christmas_slime_block_from_balls.json").write_text(
        json.dumps(slime_block_recipe, ensure_ascii=False, indent=2) + "\\n",
        encoding="utf-8",
    )

    unique_block_items = len(block_ids) - len(BLOCKS_WITHOUT_STANDALONE_ITEM)
    unique_standalone_items = len(item_ids) - len(ITEMS_SHARED_WITH_BLOCKS)
    expected = (unique_block_items + unique_standalone_items) * 2
    if written != expected:
        raise SystemExit(f"Generated {written} recipes; expected {expected}")
    print(
        f"Generated {written} visible shapeless conversions for "
        f"{unique_block_items + unique_standalone_items} unique Christmas items "
        f"({unique_block_items} block items, {unique_standalone_items} standalone items)"
    )


if __name__ == "__main__":
    main()
