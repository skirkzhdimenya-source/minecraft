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



def make_gift_item_model(item_id):
    display = {
        "gui": {"rotation": [30, 45, 0], "translation": [0, 0, 0], "scale": [0.625, 0.625, 0.625]},
        "ground": {"rotation": [0, 0, 0], "translation": [0, 3, 0], "scale": [0.25, 0.25, 0.25]},
        "head": {"rotation": [0, 180, 0], "translation": [0, 0, 0], "scale": [1, 1, 1]},
        "fixed": {"rotation": [0, 180, 0], "translation": [0, 0, 0], "scale": [0.5, 0.5, 0.5]},
        "thirdperson_righthand": {"rotation": [75, 315, 0], "translation": [0, 2.5, 0], "scale": [0.375, 0.375, 0.375]},
        "firstperson_righthand": {"rotation": [0, 315, 0], "translation": [0, 0, 0], "scale": [0.4, 0.4, 0.4]},
    }

    def uv16(values):
        return [round(value / 4.0, 4) for value in values]

    def faces(mapping):
        return {
            face: {"uv": uv16(uv), "texture": "#all"}
            for face, uv in mapping.items()
        }

    elements = [
        {
            "from": [1, 0, 1], "to": [15, 11, 15],
            "faces": faces({
                "north": [17, 41, 31, 52], "east": [1, 41, 15, 52],
                "south": [49, 41, 63, 52], "west": [33, 41, 47, 52],
                "up": [31, 43, 17, 29], "down": [47, 29, 33, 43],
            }),
        },
        {
            "from": [0, 11, 0], "to": [16, 16, 16],
            "faces": faces({
                "north": [16, 16, 32, 21], "east": [0, 16, 16, 21],
                "south": [48, 16, 64, 21], "west": [32, 16, 48, 21],
                "up": [32, 16, 16, 0], "down": [32, 28, 16, 44],
            }),
        },
    ]

    ribbon_uvs = faces({
        "down": [51, 56, 55, 61], "up": [55, 61, 59, 56],
        "west": [46, 61, 51, 64], "north": [51, 61, 55, 64],
        "east": [55, 61, 60, 64], "south": [60, 61, 64, 64],
    })

    ribbons = [
        ([6, 15, 9], [10, 18, 14], [8, 17, 11], "x", 22.5),
        ([3, 15.25, 5], [7, 18.25, 10], [5, 17, 8], "z", -22.5),
        ([6, 15, 3], [10, 18, 8], [8, 17, 5], "x", -22.5),
        ([9, 15.25, 5], [13, 18.25, 10], [11, 17, 8], "z", 22.5),
    ]

    for start, end, origin, axis, angle in ribbons:
        elements.append({
            "from": start,
            "to": end,
            "rotation": {
                "origin": origin,
                "axis": axis,
                "angle": angle,
                "rescale": True,
            },
            "faces": ribbon_uvs,
        })

    return {
        "textures": {"all": f"{MOD_ID}:item/{item_id}"},
        "display": display,
        "elements": elements,
    }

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
            alternate_source = f"assets/minecraft/optifine/random/entity/shulker/{texture_id}2.png"
            properties_source = f"assets/minecraft/optifine/random/entity/shulker/{texture_id}.properties"
            if source not in names:
                raise SystemExit(f"Required shulker texture is missing: {source}")
            if alternate_source not in names:
                raise SystemExit(f"Required Random Entities texture is missing: {alternate_source}")
            if properties_source not in names:
                raise SystemExit(f"Required Random Entities rule is missing: {properties_source}")
            properties = archive.read(properties_source).decode("utf-8").strip()
            if properties != "textures.1=2":
                raise SystemExit(
                    f"Unexpected Random Entities rule in {properties_source}: {properties!r}"
                )

            texture_path = output / "assets" / MOD_ID / "textures/entity/shulker" / f"{texture_id}.png"
            texture_path.parent.mkdir(parents=True, exist_ok=True)
            texture_path.write_bytes(archive.read(source))

            alternate_texture_path = (
                output / "assets" / MOD_ID / "textures/entity/shulker" / f"{texture_id}2.png"
            )
            alternate_texture_path.write_bytes(archive.read(alternate_source))

            particle_texture_path = (
                output / "assets" / MOD_ID / "textures" / "block" / f"christmas_{vanilla_id}.png"
            )
            particle_texture_path.parent.mkdir(parents=True, exist_ok=True)
            particle_texture_path.write_bytes(archive.read(alternate_source))

            sprite_id = f"{MOD_ID}:entity/shulker/{texture_id}"
            alternate_sprite_id = f"{MOD_ID}:entity/shulker/{texture_id}2"
            atlas_sources.extend([
                {
                    "type": "minecraft:single",
                    "resource": sprite_id,
                    "sprite": sprite_id,
                },
                {
                    "type": "minecraft:single",
                    "resource": alternate_sprite_id,
                    "sprite": alternate_sprite_id,
                },
            ])

            item_id = f"christmas_{vanilla_id}"
            item_texture = output / "assets" / MOD_ID / "textures/item" / f"{item_id}.png"
            item_texture.parent.mkdir(parents=True, exist_ok=True)
            item_texture.write_bytes(archive.read(source))

            item_definition = {
                "model": {
                    "type": "minecraft:model",
                    "model": f"{MOD_ID}:item/{item_id}",
                }
            }
            write_json(output / "assets" / MOD_ID / "items" / f"{item_id}.json", item_definition)
            write_json(output / "assets" / MOD_ID / "models/item" / f"{item_id}.json", make_gift_item_model(item_id))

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
