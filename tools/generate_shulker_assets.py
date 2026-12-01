import argparse
import json
import zipfile
from pathlib import Path

MOD_ID = "christmas_leaves"
RUSSIAN_NAMES = {
    "shulker_box": "шалкеровый ящик",
    "black_shulker_box": "чёрный шалкеровый ящик",
    "blue_shulker_box": "синий шалкеровый ящик",
    "brown_shulker_box": "коричневый шалкеровый ящик",
    "cyan_shulker_box": "бирюзовый шалкеровый ящик",
    "gray_shulker_box": "серый шалкеровый ящик",
    "green_shulker_box": "зелёный шалкеровый ящик",
    "light_blue_shulker_box": "голубой шалкеровый ящик",
    "light_gray_shulker_box": "светло-серый шалкеровый ящик",
    "lime_shulker_box": "лаймовый шалкеровый ящик",
    "magenta_shulker_box": "пурпурный шалкеровый ящик",
    "orange_shulker_box": "оранжевый шалкеровый ящик",
    "pink_shulker_box": "розовый шалкеровый ящик",
    "purple_shulker_box": "фиолетовый шалкеровый ящик",
    "red_shulker_box": "красный шалкеровый ящик",
    "white_shulker_box": "белый шалкеровый ящик",
    "yellow_shulker_box": "жёлтый шалкеровый ящик",
}

SHULKERS = [
    ("shulker_box", "shulker", "Shulker Box"),
    ("black_shulker_box", "shulker_black", "Black Shulker Box"),
    ("blue_shulker_box", "shulker_blue", "Blue Shulker Box"),
    ("brown_shulker_box", "shulker_brown", "Brown Shulker Box"),
    ("cyan_shulker_box", "shulker_cyan", "Cyan Shulker Box"),
    ("gray_shulker_box", "shulker_gray", "Gray Shulker Box"),
    ("green_shulker_box", "shulker_green", "Green Shulker Box"),
    ("light_blue_shulker_box", "shulker_light_blue", "Light Blue Shulker Box"),
    ("light_gray_shulker_box", "shulker_light_gray", "Light Gray Shulker Box"),
    ("lime_shulker_box", "shulker_lime", "Lime Shulker Box"),
    ("magenta_shulker_box", "shulker_magenta", "Magenta Shulker Box"),
    ("orange_shulker_box", "shulker_orange", "Orange Shulker Box"),
    ("pink_shulker_box", "shulker_pink", "Pink Shulker Box"),
    ("purple_shulker_box", "shulker_purple", "Purple Shulker Box"),
    ("red_shulker_box", "shulker_red", "Red Shulker Box"),
    ("white_shulker_box", "shulker_white", "White Shulker Box"),
    ("yellow_shulker_box", "shulker_yellow", "Yellow Shulker Box"),
]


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


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pack", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    output = Path(args.output)
    atlas_sources = []
    english_names = {}
    copied = 0

    with zipfile.ZipFile(args.pack) as archive:
        names = set(archive.namelist())
        for vanilla_id, texture_id, display_name in SHULKERS:
            source = f"assets/minecraft/textures/entity/shulker/{texture_id}.png"
            if source not in names:
                raise SystemExit(f"Required shulker texture is missing: {source}")

            texture_path = output / "assets" / MOD_ID / "textures/entity/shulker" / f"{texture_id}.png"
            texture_path.parent.mkdir(parents=True, exist_ok=True)
            texture_path.write_bytes(archive.read(source))

            particle_texture_path = (
                output / "assets" / MOD_ID / "textures" / "block" / f"christmas_{vanilla_id}.png"
            )
            particle_texture_path.parent.mkdir(parents=True, exist_ok=True)
            particle_texture_path.write_bytes(archive.read(source))

            sprite_id = f"{MOD_ID}:entity/shulker/{texture_id}"
            atlas_sources.append({
                "type": "minecraft:single",
                "resource": sprite_id,
                "sprite": sprite_id,
            })

            item_id = f"christmas_{vanilla_id}"
            item_definition = {
                "model": {
                    "type": "minecraft:special",
                    "base": "minecraft:item/shulker_box",
                    "model": {
                        "type": "minecraft:shulker_box",
                        "texture": f"{MOD_ID}:{texture_id}",
                    },
                }
            }
            write_json(output / "assets" / MOD_ID / "items" / f"{item_id}.json", item_definition)

            loot_table = {
                "type": "minecraft:block",
                "pools": [
                    {
                        "entries": [
                            {
                                "type": "minecraft:item",
                                "modifier": {
                                    "type": "minecraft:copy_components",
                                    "include": [
                                        "minecraft:custom_name",
                                        "minecraft:container",
                                        "minecraft:lock",
                                        "minecraft:container_loot",
                                    ],
                                    "source": "block_entity",
                                },
                                "name": f"{MOD_ID}:{item_id}",
                            }
                        ],
                        "rolls": 1.0,
                    }
                ],
                "random_sequence": f"{MOD_ID}:blocks/{item_id}",
            }
            write_json(
                output / "data" / MOD_ID / "loot_table" / "blocks" / f"{item_id}.json",
                loot_table,
            )

            blockstate = {
                "variants": {
                    f"facing={direction}": {"model": f"{MOD_ID}:block/{item_id}"}
                    for direction in ("down", "up", "north", "south", "west", "east")
                }
            }
            write_json(
                output / "assets" / MOD_ID / "blockstates" / f"{item_id}.json",
                blockstate,
            )
            block_model = {
                "parent": "minecraft:block/block",
                "textures": {"particle": f"{MOD_ID}:block/{item_id}"},
            }
            write_json(
                output / "assets" / MOD_ID / "models" / "block" / f"{item_id}.json",
                block_model,
            )

            english_names[f"block.{MOD_ID}.{item_id}"] = f"Christmas {display_name}"
            copied += 1

    custom_ids = [f"{MOD_ID}:christmas_{vanilla_id}" for vanilla_id, _, _ in SHULKERS]
    for tag_type in ("block", "item"):
        tag_path = output / "data" / "minecraft" / "tags" / tag_type / "shulker_boxes.json"
        tag = read_json(tag_path)
        tag.setdefault("replace", False)
        values = tag.setdefault("values", [])
        for custom_id in custom_ids:
            if custom_id not in values:
                values.append(custom_id)
        write_json(tag_path, tag)

    atlas_path = output / "assets" / "minecraft" / "atlases" / "shulker_boxes.json"
    atlas = read_json(atlas_path)
    sources = atlas.setdefault("sources", [])
    vanilla_directory_source = {
        "type": "minecraft:directory",
        "source": "entity/shulker",
        "prefix": "entity/shulker/",
    }
    if not any(
        source.get("type") == "minecraft:directory"
        and source.get("source") == "entity/shulker"
        and source.get("prefix") == "entity/shulker/"
        for source in sources
        if isinstance(source, dict)
    ):
        sources.insert(0, vanilla_directory_source)
    existing = {
        source.get("sprite") or source.get("resource")
        for source in sources
        if isinstance(source, dict)
    }
    for source in atlas_sources:
        if source["sprite"] not in existing:
            sources.append(source)
    write_json(atlas_path, atlas)

    lang_path = output / "assets" / MOD_ID / "lang" / "en_us.json"
    language = read_json(lang_path)
    language.update(english_names)
    write_json(lang_path, language)

    russian_path = output / "assets" / MOD_ID / "lang" / "ru_ru.json"
    russian_language = read_json(russian_path)
    for vanilla_id, _, _ in SHULKERS:
        translation_key = f"block.{MOD_ID}.christmas_{vanilla_id}"
        russian_language[translation_key] = f"Christmas {RUSSIAN_NAMES[vanilla_id]}"
    write_json(russian_path, russian_language)

    print(f"Generated {copied} special shulker item definitions, loot tables and atlas sprites")


if __name__ == "__main__":
    main()
