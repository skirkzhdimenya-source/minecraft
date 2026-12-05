#!/usr/bin/env python3
import argparse
import json
import zipfile
from pathlib import Path

MOD_ID = "christmas_leaves"
GUI_PREFIX = "assets/minecraft/textures/gui/"
TITLE_PREFIX = GUI_PREFIX + "title/"
WIDGET_PREFIX = GUI_PREFIX + "sprites/widget/"
HUD_PREFIX = GUI_PREFIX + "sprites/hud/"
SOCIAL_PREFIX = GUI_PREFIX + "sprites/social_interactions/"
ROOT_RESOURCES = {
    GUI_PREFIX + "options_background.png",
    GUI_PREFIX + "light_dirt_background.png",
    GUI_PREFIX + "header_separator.png",
    GUI_PREFIX + "footer_separator.png",
}
REQUIRED_RESOURCES = ROOT_RESOURCES | {
    TITLE_PREFIX + "edition.png",
    *(TITLE_PREFIX + f"background/panorama_{index}.png" for index in range(6)),
    WIDGET_PREFIX + "button.png",
    WIDGET_PREFIX + "button_highlighted.png",
    WIDGET_PREFIX + "button_disabled.png",
    WIDGET_PREFIX + "button.png.mcmeta",
    WIDGET_PREFIX + "button_highlighted.png.mcmeta",
    WIDGET_PREFIX + "button_disabled.png.mcmeta",
}
PAINTINGS = {
    "christmas_graham": {
        "source": "assets/minecraft/textures/painting/graham.png",
        "width": 1,
        "height": 2,
        "en": "Christmas Graham",
        "ru": "Рождественский Грэм",
    },
    "christmas_skeleton": {
        "source": "assets/minecraft/textures/painting/skeleton.png",
        "width": 4,
        "height": 3,
        "en": "Christmas Skeleton",
        "ru": "Рождественский скелет",
    },
    "christmas_wither": {
        "source": "assets/minecraft/textures/painting/wither.png",
        "width": 2,
        "height": 2,
        "en": "Christmas Wither",
        "ru": "Рождественский иссушитель",
    },
}
SPLASHES_SOURCE = "assets/minecraft/texts/splashes.txt"


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def png_dimensions(data, name):
    require(len(data) >= 24 and data[:8] == bytes.fromhex("89504e470d0a1a0a")
            and data[12:16] == b"IHDR", f"Invalid PNG in resource pack: {name}")
    return int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")


def selected_resources(names):
    return sorted(
        name for name in names
        if name in ROOT_RESOURCES
        or name.startswith(TITLE_PREFIX)
        or name.startswith(WIDGET_PREFIX)
        or name.startswith(HUD_PREFIX)
        or name.startswith(SOCIAL_PREFIX)
        if not name.endswith("/")
    )


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def painting_variant(painting_id, spec):
    return {
        "asset_id": f"{MOD_ID}:{painting_id}",
        "height": spec["height"],
        "title": {"translate": f"painting.{MOD_ID}.{painting_id}.title"},
        "width": spec["width"],
    }


def generate(pack_path, output_path):
    with zipfile.ZipFile(pack_path) as pack:
        names = set(pack.namelist())
        missing = sorted(REQUIRED_RESOURCES - names)
        require(not missing, "Resource pack is missing required GUI assets: " + ", ".join(missing))
        resources = selected_resources(names)
        require(len(resources) >= len(REQUIRED_RESOURCES),
                "Resource pack does not contain the expected GUI theme resources")
        hud_resources = [name for name in resources if name.startswith(HUD_PREFIX)]
        social_resources = [name for name in resources if name.startswith(SOCIAL_PREFIX)]
        require(len(hud_resources) == 47,
                f"Expected 47 HUD sprites, found {len(hud_resources)}")
        require(len(social_resources) == 7,
                f"Expected 7 social-interaction sprites, found {len(social_resources)}")
        source_bytes = {name: pack.read(name) for name in resources}
        painting_bytes = {
            painting_id: pack.read(spec["source"])
            for painting_id, spec in PAINTINGS.items()
        }
        splashes_bytes = pack.read(SPLASHES_SOURCE)

    panorama_sizes = {
        png_dimensions(source_bytes[TITLE_PREFIX + f"background/panorama_{index}.png"],
                       f"panorama_{index}.png")
        for index in range(6)
    }
    require(len(panorama_sizes) == 1, "The six title panorama faces must have identical dimensions")
    panorama_width, panorama_height = next(iter(panorama_sizes))
    require(panorama_width == panorama_height and panorama_width >= 512,
            f"Unexpected title panorama dimensions: {panorama_width}x{panorama_height}")

    for name in ("button.png", "button_highlighted.png", "button_disabled.png"):
        path = WIDGET_PREFIX + name
        require(png_dimensions(source_bytes[path], name) == (200, 20),
                f"Unexpected dimensions for menu button sprite {name}")
        metadata_path = path + ".mcmeta"
        metadata = json.loads(source_bytes[metadata_path].decode("utf-8"))
        scaling = metadata.get("gui", {}).get("scaling", {})
        require(scaling.get("type") == "nine_slice"
                and scaling.get("width") == 200 and scaling.get("height") == 20,
                f"Menu button sprite is missing its 200x20 nine-slice metadata: {name}")

    for name, content in source_bytes.items():
        relative = name[len("assets/"):]
        target = output_path / "assets" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)

    paintings_dir = output_path / "assets" / MOD_ID / "textures" / "painting"
    for painting_id, spec in PAINTINGS.items():
        image = painting_bytes[painting_id]
        expected_size = (spec["width"] * 16, spec["height"] * 16)
        require(png_dimensions(image, spec["source"]) == expected_size,
                f"Painting {painting_id} must be {expected_size[0]}x{expected_size[1]} pixels")
        paintings_dir.mkdir(parents=True, exist_ok=True)
        (paintings_dir / f"{painting_id}.png").write_bytes(image)

        variant_path = output_path / "data" / MOD_ID / "painting_variant" / f"{painting_id}.json"
        write_json(variant_path, painting_variant(painting_id, spec))

    placeable_tag_path = output_path / "data" / "minecraft" / "tags" / "painting_variant" / "placeable.json"
    if placeable_tag_path.is_file():
        placeable_tag = json.loads(placeable_tag_path.read_text(encoding="utf-8"))
    else:
        placeable_tag = {}
    values = placeable_tag.setdefault("values", [])
    require(isinstance(values, list), "Painting placeable tag values must be a JSON array")
    for painting_id in PAINTINGS:
        if f"{MOD_ID}:{painting_id}" not in values:
            values.append(f"{MOD_ID}:{painting_id}")
    placeable_tag["replace"] = False
    write_json(placeable_tag_path, placeable_tag)

    splashes_path = output_path / "assets" / MOD_ID / "texts" / "splashes.txt"
    splashes_path.parent.mkdir(parents=True, exist_ok=True)
    splashes_path.write_bytes(splashes_bytes)
    splash_lines = [
        line.strip() for line in splashes_bytes.decode("utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]
    require(len(splash_lines) == 54,
            f"Expected 54 Christmas splash texts, found {len(splash_lines)}")

    for language, key in (("en_us", "en"), ("ru_ru", "ru")):
        lang_path = output_path / "assets" / MOD_ID / "lang" / f"{language}.json"
        require(lang_path.is_file(), f"Generated language file is missing: {lang_path}")
        translations = json.loads(lang_path.read_text(encoding="utf-8"))
        for painting_id, spec in PAINTINGS.items():
            translations[f"painting.{MOD_ID}.{painting_id}.title"] = spec[key]
        write_json(lang_path, translations)

    print(f"Copied {len(resources)} GUI resources byte-for-byte, including {len(hud_resources)} HUD and {len(social_resources)} social sprites")
    print(f"Title panorama: six {panorama_width}x{panorama_height} faces")
    print(f"Added {len(PAINTINGS)} new painting variants to the vanilla placeable pool; no item was registered")
    print(f"Added {len(splash_lines)} holiday splash texts while keeping vanilla splashes")
    print("Button sprites: normal, highlighted and disabled; source nine-slice metadata preserved")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pack", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    generate(args.pack, args.output)


if __name__ == "__main__":
    main()
