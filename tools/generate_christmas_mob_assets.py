#!/usr/bin/env python3
import argparse
import json
import zipfile
from pathlib import Path

MOD_ID = "christmas_leaves"
BASE = {
    "assets/minecraft/textures/entity/witch.png": "textures/entity/witch.png",
    "assets/minecraft/textures/entity/iron_golem/iron_golem.png": "textures/entity/iron_golem/iron_golem.png",
    "assets/minecraft/textures/entity/pig/pig.png": "textures/entity/pig/pig.png",
    "assets/minecraft/textures/entity/enderman/enderman.png": "textures/entity/enderman/enderman.png",
    "assets/minecraft/textures/entity/slime/slime.png": "textures/entity/slime/slime.png",
    "assets/minecraft/optifine/random/entity/creeper/creeper2.png": "textures/entity/creeper/creeper.png",
}
DIRECTORIES = {
    "assets/minecraft/textures/entity/bee/": "textures/entity/bee/",
    "assets/minecraft/textures/entity/shulker/": "textures/entity/shulker/",
}
CEM = ("bee.jem", "creeper.jem", "iron_golem.jem", "shulker.jem")
RANDOM = ("bee", "shulker")
EGGS = (
    "christmas_witch_spawn_egg", "christmas_iron_golem_spawn_egg",
    "christmas_pig_spawn_egg", "christmas_enderman_spawn_egg",
    "christmas_slime_spawn_egg", "christmas_bee_spawn_egg",
    "christmas_creeper_spawn_egg", "christmas_shulker_spawn_egg",
)
CEM_PART_REMAPS = {
    "bee.jem": {"body": "bone", "torso": "body"},
    "creeper.jem": {
        "leg1": "right_hind_leg", "leg2": "left_hind_leg",
        "leg3": "right_front_leg", "leg4": "left_front_leg",
    },
}
EGG_TINTS = {
    "christmas_witch_spawn_egg": (0x4B1E59, 0xC19FE3),
    "christmas_iron_golem_spawn_egg": (0x8B9291, 0xB8C6B0),
    "christmas_pig_spawn_egg": (0xE7A8A8, 0x704C43),
    "christmas_enderman_spawn_egg": (0x30204A, 0xA67AE8),
    "christmas_slime_spawn_egg": (0x5C9935, 0xB2DD76),
    "christmas_bee_spawn_egg": (0xF5C542, 0x3E2A15),
    "christmas_creeper_spawn_egg": (0x3D9C46, 0x132A17),
    "christmas_shulker_spawn_egg": (0x9E7CB4, 0xD6B8DF),
}


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def validate_png(data, source_path):
    require(len(data) >= 24 and data[:8] == bytes.fromhex("89504e470d0a1a0a")
            and data[12:16] == b"IHDR", f"Invalid mob texture PNG: {source_path}")


def normalize_cem(data, filename):
    document = json.loads(data.decode("utf-8"))
    remaps = CEM_PART_REMAPS.get(filename, {})
    changed = 0
    for part in document.get("models", []):
        old_name = part.get("part") if isinstance(part, dict) else None
        if old_name in remaps:
            part["part"] = remaps[old_name]
            changed += 1
    return (json.dumps(document, indent=2, ensure_ascii=False) + "\n").encode("utf-8"), changed


def write_resource(output, relative, data):
    target = output / "assets" / MOD_ID / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)


def generate(pack_path, output):
    with zipfile.ZipFile(pack_path) as pack:
        names = set(pack.namelist())
        for source_path, target_path in BASE.items():
            require(source_path in names, f"Missing source mob texture: {source_path}")
            data = pack.read(source_path)
            validate_png(data, source_path)
            write_resource(output, target_path, data)
        for prefix, destination in DIRECTORIES.items():
            files = sorted(n for n in names if n.startswith(prefix) and n.endswith(".png"))
            expected = 4 if "/bee/" in prefix else 17
            require(len(files) == expected, f"Expected {expected} files under {prefix}, found {len(files)}")
            for source_path in files:
                data = pack.read(source_path)
                validate_png(data, source_path)
                write_resource(output, destination + source_path.removeprefix(prefix), data)
        for filename in CEM:
            source_path = "assets/minecraft/optifine/cem/" + filename
            require(source_path in names, f"Missing source mob CEM: {source_path}")
            source_data = pack.read(source_path)
            parsed = json.loads(source_data.decode("utf-8"))
            require(parsed.get("models"), f"Invalid empty CEM model: {filename}")
            data, remapped_count = normalize_cem(source_data, filename)
            if filename in CEM_PART_REMAPS:
                require(remapped_count > 0, f"Expected OptiFine part names were not found in {filename}")
            write_resource(output, "optifine/cem/" + filename, data)
        random_count = 0
        for mob in RANDOM:
            prefix = f"assets/minecraft/optifine/random/entity/{mob}/"
            files = sorted(n for n in names if n.startswith(prefix) and not n.endswith("/"))
            require(files, f"Missing ETF texture set: {mob}")
            for source_path in files:
                data = pack.read(source_path)
                if source_path.endswith(".png"):
                    validate_png(data, source_path)
                elif source_path.endswith(".properties"):
                    data.decode("utf-8")
                write_resource(output, source_path.removeprefix("assets/minecraft/"), data)
                random_count += 1
        props = pack.read("assets/minecraft/optifine/random/entity/creeper/creeper.properties").decode("utf-8").strip()
        require(props == "textures.1=2", "Creeper source texture rule changed; review base texture")

    for egg_id in EGGS:
        path = output / "assets" / MOD_ID / "items" / f"{egg_id}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        tint_values = EGG_TINTS[egg_id]
        item_definition = {
            "model": {
                "type": "minecraft:model",
                "model": "minecraft:item/template_spawn_egg",
                "tints": [
                    {"type": "minecraft:constant", "value": tint_values[0]},
                    {"type": "minecraft:constant", "value": tint_values[1]},
                ],
            }
        }
        path.write_text(json.dumps(item_definition, indent=2) + "\n", encoding="utf-8")
    print(f"Generated mob resources: 6 individual base textures, 4 bee + 17 shulker textures, "
          f"{len(CEM)} CEM models, {random_count} ETF files and {len(EGGS)} spawn-egg item models")
    print("CEM OptiFine part names remapped only where Minecraft model-part names differ")
    print("Spawn egg item definitions include two constant tint colors for the template layers")
    print("Creeper's pack rule selects texture index 2 unconditionally; that festive image is used as its default")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pack", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    generate(args.pack, args.output)


if __name__ == "__main__":
    main()
