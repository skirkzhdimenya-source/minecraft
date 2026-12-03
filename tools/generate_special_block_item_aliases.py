import argparse
import json
from pathlib import Path

MOD_ID = "christmas_leaves"
ALIASES = {
    # The Christmas cocoa block uses one canonical, placeable cocoa-beans item.
    "christmas_cocoa_beans": "cocoa_beans",
    # The potted spruce sapling is a block state without its own item.
    "christmas_potted_spruce_sapling": "flower_pot",
}
BLOCK_MODEL_ALIASES = {
    # Use the pack's bookshelf model instead of the vanilla bookshelf icon.
    "christmas_bookshelf": "bookshelf/bookshelf",
    # The Christmas lily pad is a frozen floe in-world.
    "christmas_lily_pad": "lily_pad/floe_2",
}


def write_item_definition(item_definitions, item_id, model_id):
    definition = {
        "model": {
            "type": "minecraft:model",
            "model": model_id,
        }
    }
    target = item_definitions / f"{item_id}.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        json.dumps(definition, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--assets", required=True, help="Path to generated resources/assets")
    args = parser.parse_args()
    assets = Path(args.assets)
    item_definitions = assets / MOD_ID / "items"
    item_models = assets / MOD_ID / "models/item"
    block_models = assets / MOD_ID / "models/block"

    for obsolete in (
        item_definitions / "christmas_cocoa.json",
        item_models / "christmas_cocoa.json",
    ):
        if obsolete.is_file():
            obsolete.unlink()
            print(f"Removed obsolete duplicate cocoa item asset: {obsolete.relative_to(assets)}")

    for item_id, model_id in ALIASES.items():
        model_path = item_models / f"{model_id}.json"
        if not model_path.is_file():
            raise SystemExit(f"Required source item model is missing: {model_path}")
        write_item_definition(item_definitions, item_id, f"{MOD_ID}:item/{model_id}")
        print(f"Generated {item_id} -> {MOD_ID}:item/{model_id}")

    for item_id, model_id in BLOCK_MODEL_ALIASES.items():
        model_path = block_models / f"{model_id}.json"
        if not model_path.is_file():
            raise SystemExit(f"Required source block model is missing: {model_path}")
        write_item_definition(item_definitions, item_id, f"{MOD_ID}:block/{model_id}")
        print(f"Generated {item_id} -> {MOD_ID}:block/{model_id}")

    leaf_litter_model_id = "christmas_leaf_litter"
    leaf_litter_model = item_models / f"{leaf_litter_model_id}.json"
    leaf_litter_model.parent.mkdir(parents=True, exist_ok=True)
    leaf_litter_model.write_text(
        json.dumps({
            "parent": "minecraft:item/generated",
            "textures": {"layer0": f"{MOD_ID}:block/leaf_litter"},
        }, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    write_item_definition(
        item_definitions,
        leaf_litter_model_id,
        f"{MOD_ID}:item/{leaf_litter_model_id}",
    )
    print(f"Generated {leaf_litter_model_id} with the custom leaf-litter texture")


if __name__ == "__main__":
    main()
