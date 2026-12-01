import argparse
import json
from pathlib import Path

MOD_ID = "christmas_leaves"
CHESTS = {
    "chest": ("normal", "minecraft:item/chest"),
    "trapped_chest": ("trapped", "minecraft:item/trapped_chest"),
    "ender_chest": ("ender", "minecraft:item/ender_chest"),
}
TEXTURES = ("normal", "normal_left", "normal_right", "trapped", "trapped_left", "trapped_right", "ender")


def load_json(path):
    if not path.is_file():
        raise SystemExit(f"Missing generated JSON file: {path}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise SystemExit(f"Invalid JSON in {path}: {error}") from error


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def validate(assets):
    sprites = set()
    for texture in TEXTURES:
        path = assets / MOD_ID / "textures/entity/chest" / f"{texture}.png"
        require(
            path.is_file() and path.read_bytes().startswith(bytes.fromhex("89504e470d0a1a0a")),
            f"Missing or invalid chest texture: {path}",
        )
        sprites.add(f"{MOD_ID}:entity/chest/{texture}")

    atlas = load_json(assets / "minecraft/atlases/chest.json")
    sources = atlas.get("sources", [])
    require(any(
        source.get("type") == "minecraft:directory"
        and source.get("source") == "entity/chest"
        and source.get("prefix") == "entity/chest/"
        for source in sources if isinstance(source, dict)
    ), "Vanilla chest directory atlas source is missing")
    actual = {
        source.get("sprite") or source.get("resource")
        for source in sources if isinstance(source, dict)
    }
    require(sprites.issubset(actual), "One or more Christmas chest sprites are missing from the chest atlas")

    for block_id, (texture, base_item) in CHESTS.items():
        custom_id = f"christmas_{block_id}"
        definition = load_json(assets / MOD_ID / "items" / f"{custom_id}.json").get("model", {})
        special = definition.get("model", {})
        require(
            definition.get("type") == "minecraft:special"
            and definition.get("base") == base_item
            and special.get("type") == "minecraft:chest"
            and special.get("texture") == f"{MOD_ID}:{texture}",
            f"Incorrect special chest item definition: {custom_id}",
        )
        state = load_json(assets / MOD_ID / "blockstates" / f"{custom_id}.json")
        require(
            state.get("variants", {}).get("") == {"model": f"minecraft:block/{block_id}"},
            f"Incorrect blockstate for {custom_id}",
        )
        loot = load_json(assets.parent / "data" / MOD_ID / "loot_table/blocks" / f"{custom_id}.json")
        pools = loot.get("pools", [])
        require(loot.get("type") == "minecraft:block" and bool(pools), f"Missing block loot table: {custom_id}")
        if block_id == "ender_chest":
            ender_entry = pools[0].get("entries", [{}])[0]
            require(
                ender_entry.get("type") == "minecraft:alternatives"
                and ender_entry.get("children", [{}])[0].get("condition") == "minecraft:tool/can_silk_touch",
                "Ender chest must use the Minecraft 26.3 can_silk_touch condition",
            )
        else:
            ordinary_entry = pools[0].get("entries", [{}])[0]
            modifier = ordinary_entry.get("modifier", {})
            require(
                pools[0].get("condition") == {"type": "minecraft:survives_explosion"}
                and modifier.get("type") == "minecraft:copy_components"
                and modifier.get("source") == "block_entity"
                and "minecraft:custom_name" in modifier.get("include", []),
                f"Chest loot table does not match the Minecraft 26.3 component-copy structure: {custom_id}",
            )

        translation_key = f"block.{MOD_ID}.{custom_id}"
        for language in ("en_us", "ru_ru"):
            translations = load_json(assets / MOD_ID / "lang" / f"{language}.json")
            require(
                isinstance(translations.get(translation_key), str) and translations[translation_key].strip(),
                f"Missing {language} translation: {translation_key}",
            )

    ender_loot = load_json(assets.parent / "data" / MOD_ID / "loot_table/blocks/christmas_ender_chest.json")
    entry = ender_loot["pools"][0]["entries"][0]
    names = {child.get("name") for child in entry.get("children", [])}
    modifiers = entry["children"][1].get("modifier", [])
    require(
        entry.get("type") == "minecraft:alternatives"
        and names == {f"{MOD_ID}:christmas_ender_chest", "minecraft:obsidian"}
        and entry["children"][0].get("condition") == "minecraft:tool/can_silk_touch"
        and [modifier.get("type") for modifier in modifiers] == [
            "minecraft:set_count", "minecraft:explosion_decay"
        ]
        and modifiers[0].get("count") == 8,
        "Ender chest must drop the custom block with Silk Touch and 8 obsidian otherwise",
    )
    print("Validated 3 chest copies, 7 textures, chest atlas, item definitions, blockstates, loot tables and translations")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--assets", required=True)
    args = parser.parse_args()
    validate(Path(args.assets))


if __name__ == "__main__":
    main()
