import argparse
import json
import zipfile
from pathlib import Path

MOD_ID = "christmas_leaves"
CHESTS = [
    ("chest", "normal", "minecraft:item/chest", "Christmas Chest", "Рождественский сундук"),
    ("trapped_chest", "trapped", "minecraft:item/trapped_chest", "Christmas Trapped Chest", "Рождественский сундук-ловушка"),
    ("ender_chest", "ender", "minecraft:item/ender_chest", "Christmas Ender Chest", "Рождественский эндер-сундук"),
]
TEXTURES = ("normal", "normal_left", "normal_right", "trapped", "trapped_left", "trapped_right", "ender")


def read_json(path):
    if not path.exists():
        return {}
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)
        file.write("\n")


def make_blockstate(block_id):
    return {"variants": {"": {"model": f"minecraft:block/{block_id}"}}}


def make_ender_loot_table():
    return {
        "type": "minecraft:block",
        "pools": [{
            "rolls": 1.0,
            "entries": [{
                "type": "minecraft:alternatives",
                "children": [
                    {
                        "type": "minecraft:item",
                        "condition": "minecraft:tool/can_silk_touch",
                        "name": f"{MOD_ID}:christmas_ender_chest",
                    },
                    {
                        "type": "minecraft:item",
                        "name": "minecraft:obsidian",
                        "modifier": [
                            {"type": "minecraft:set_count", "count": 8},
                            {"type": "minecraft:explosion_decay"},
                        ],
                    },
                ],
            }],
        }],
        "random_sequence": f"{MOD_ID}:blocks/christmas_ender_chest",
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pack", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    output = Path(args.output)
    assets = output / "assets"
    data = output / "data"

    with zipfile.ZipFile(args.pack) as archive:
        names = set(archive.namelist())
        for texture in TEXTURES:
            source = f"assets/minecraft/textures/entity/chest/{texture}.png"
            if source not in names:
                raise SystemExit(f"Required chest texture is missing: {source}")
            target = assets / MOD_ID / "textures/entity/chest" / f"{texture}.png"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(archive.read(source))

    atlas_path = assets / "minecraft/atlases/chest.json"
    atlas = read_json(atlas_path)
    sources = atlas.setdefault("sources", [])
    if not any(
        isinstance(source, dict)
        and source.get("type") == "minecraft:directory"
        and source.get("source") == "entity/chest"
        and source.get("prefix") == "entity/chest/"
        for source in sources
    ):
        sources.insert(0, {
            "type": "minecraft:directory",
            "source": "entity/chest",
            "prefix": "entity/chest/",
        })
    existing = {
        source.get("sprite") or source.get("resource")
        for source in sources
        if isinstance(source, dict)
    }
    for texture in TEXTURES:
        sprite = f"{MOD_ID}:entity/chest/{texture}"
        if sprite not in existing:
            sources.append({"type": "minecraft:single", "resource": sprite, "sprite": sprite})
    write_json(atlas_path, atlas)

    english_path = assets / MOD_ID / "lang/en_us.json"
    english = read_json(english_path)
    russian_path = assets / MOD_ID / "lang/ru_ru.json"
    russian = read_json(russian_path)

    for block_id, texture, base_item, english_name, russian_name in CHESTS:
        custom_id = f"christmas_{block_id}"
        write_json(assets / MOD_ID / "items" / f"{custom_id}.json", {
            "model": {
                "type": "minecraft:special",
                "base": base_item,
                "model": {
                    "type": "minecraft:chest",
                    "texture": f"{MOD_ID}:{texture}",
                },
            },
        })
        write_json(assets / MOD_ID / "blockstates" / f"{custom_id}.json", make_blockstate(block_id))

        if block_id == "ender_chest":
            loot = make_ender_loot_table()
        else:
            loot = {
                "type": "minecraft:block",
                "pools": [{
                    "condition": {"type": "minecraft:survives_explosion"},
                    "rolls": 1.0,
                    "entries": [{
                        "type": "minecraft:item",
                        "modifier": {
                            "type": "minecraft:copy_components",
                            "include": ["minecraft:custom_name"],
                            "source": "block_entity",
                        },
                        "name": f"{MOD_ID}:{custom_id}",
                    }],
                }],
                "random_sequence": f"{MOD_ID}:blocks/{custom_id}",
            }
        write_json(data / MOD_ID / "loot_table/blocks" / f"{custom_id}.json", loot)

        translation_key = f"block.{MOD_ID}.{custom_id}"
        english[translation_key] = english_name
        russian[translation_key] = russian_name

    write_json(english_path, english)
    write_json(russian_path, russian)
    print(f"Generated 3 custom chest blocks/items and {len(TEXTURES)} chest textures")


if __name__ == "__main__":
    main()
