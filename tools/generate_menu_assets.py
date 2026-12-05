#!/usr/bin/env python3
import argparse
import json
import zipfile
from pathlib import Path

GUI_PREFIX = "assets/minecraft/textures/gui/"
TITLE_PREFIX = GUI_PREFIX + "title/"
WIDGET_PREFIX = GUI_PREFIX + "sprites/widget/"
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
        if not name.endswith("/")
    )


def generate(pack_path, output_path):
    with zipfile.ZipFile(pack_path) as pack:
        names = set(pack.namelist())
        missing = sorted(REQUIRED_RESOURCES - names)
        require(not missing, "Resource pack is missing required menu assets: " + ", ".join(missing))
        resources = selected_resources(names)
        require(len(resources) >= len(REQUIRED_RESOURCES),
                "Resource pack does not contain the expected main-menu theme resources")
        source_bytes = {name: pack.read(name) for name in resources}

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

    print(f"Copied {len(resources)} main-menu GUI resources byte-for-byte from {Path(pack_path).name}")
    print(f"Title panorama: six {panorama_width}x{panorama_height} faces")
    print("Button sprites: normal, highlighted and disabled; source nine-slice metadata preserved")
    for name in resources:
        print(f"  {name}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pack", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    generate(args.pack, args.output)


if __name__ == "__main__":
    main()
