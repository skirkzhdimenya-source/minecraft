import argparse
import json
from pathlib import Path

MOD_ID = "christmas_leaves"
ALIASES = {
    # CocoaBlock.asItem() is cocoa beans in vanilla.
    "christmas_cocoa": "cocoa_beans",
    # PottedSpruceSaplingBlock.asItem() is a flower pot in vanilla.
    "christmas_potted_spruce_sapling": "flower_pot",
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--assets", required=True, help="Path to generated resources/assets")
    args = parser.parse_args()
    assets = Path(args.assets)
    item_definitions = assets / MOD_ID / "items"
    item_models = assets / MOD_ID / "models/item"

    for item_id, model_id in ALIASES.items():
        model_path = item_models / f"{model_id}.json"
        if not model_path.is_file():
            raise SystemExit(f"Required source item model is missing: {model_path}")
        definition = {
            "model": {
                "type": "minecraft:model",
                "model": f"{MOD_ID}:item/{model_id}",
            }
        }
        target = item_definitions / f"{item_id}.json"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(
            json.dumps(definition, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print(f"Generated {target.relative_to(assets)} -> {MOD_ID}:item/{model_id}")


if __name__ == "__main__":
    main()
