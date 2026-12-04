#!/usr/bin/env python3
import argparse
import json
import zipfile
from pathlib import Path

MOD_ID = "christmas_leaves"
SOURCE_TEXTURE = "assets/minecraft/textures/block/piston_top_sticky.png"


def make_blockstate():
    facings = (
        ("down", {"x": 90}),
        ("east", {"y": 90}),
        ("north", {}),
        ("south", {"y": 180}),
        ("up", {"x": 270}),
        ("west", {"y": 270}),
    )
    variants = {}
    for facing, rotation in facings:
        for short in (False, True):
            for piston_type in ("normal", "sticky"):
                suffix = "_short" if short else ""
                if piston_type == "sticky":
                    model = f"{MOD_ID}:block/christmas_piston_head{suffix}_sticky"
                else:
                    model = f"minecraft:block/piston_head{suffix}"
                variant = {"model": model}
                variant.update(rotation)
                variants[f"facing={facing},short={str(short).lower()},type={piston_type}"] = variant
    return {"variants": variants}


def make_sticky_model(short=False):
    parent = "minecraft:block/piston_head_short_sticky" if short else "minecraft:block/piston_head_sticky"
    return {
        "parent": parent,
        "textures": {"platform": f"{MOD_ID}:block/piston_top_sticky"},
    }


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def generate(pack_path, assets_path):
    with zipfile.ZipFile(pack_path) as pack:
        texture = pack.read(SOURCE_TEXTURE)

    texture_path = assets_path / MOD_ID / "textures/block/piston_top_sticky.png"
    texture_path.parent.mkdir(parents=True, exist_ok=True)
    texture_path.write_bytes(texture)

    write_json(
        assets_path / MOD_ID / "blockstates/christmas_sticky_piston_head.json",
        make_blockstate(),
    )
    write_json(
        assets_path / MOD_ID / "models/block/christmas_piston_head_sticky.json",
        make_sticky_model(),
    )
    write_json(
        assets_path / MOD_ID / "models/block/christmas_piston_head_short_sticky.json",
        make_sticky_model(short=True),
    )
    print("Generated Christmas sticky piston head states/models and copied its source texture byte-for-byte")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pack", required=True, type=Path)
    parser.add_argument("--assets", required=True, type=Path)
    args = parser.parse_args()
    generate(args.pack, args.assets)


if __name__ == "__main__":
    main()
