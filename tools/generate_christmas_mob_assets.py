#!/usr/bin/env python3
import argparse
import copy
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


def find_part(parts, identifier):
    for part in parts:
        if part.get("id") == identifier:
            return part
        found = find_part(part.get("submodels", []), identifier)
        if found is not None:
            return found
    return None


def vector3(value):
    value = value if isinstance(value, list) and len(value) == 3 else [0, 0, 0]
    return [float(component) for component in value]


def max_box_edge_y(part):
    values = []
    for box in part.get("boxes", []):
        coordinates = box.get("coordinates")
        require(isinstance(coordinates, list) and len(coordinates) == 6,
                f"Invalid CEM box coordinates for head anchor: {part.get('id', part.get('part', '<unnamed>'))}")
        values.append(float(coordinates[1]) + float(coordinates[4]))
    require(values,
            f"CEM part has no box geometry for vertical head anchoring: {part.get('id', part.get('part', '<unnamed>'))}")
    return max(values)


def merge_christmas_head_decorations(fresh_document, christmas_document, decoration_ids, head_anchor_to_body=(0, 0, 0)):
    fresh_body = next((part for part in fresh_document["models"] if part.get("part") == "body"), None)
    old_head = next((part for part in christmas_document["models"] if part.get("part") == "head"), None)
    require(fresh_body is not None and old_head is not None,
            "Cannot merge Christmas head decorations: body/head anchor missing")
    fresh_head = find_part(fresh_body.get("submodels", []), "head2")
    require(fresh_head is not None,
            "Cannot merge Christmas head decorations: Fresh Animations has no animated head2 part")
    old_parent = [a + b for a, b in zip(vector3(old_head.get("translate")), vector3(list(head_anchor_to_body)))]
    new_parent = [a + b for a, b in zip(vector3(fresh_body.get("translate")), vector3(fresh_head.get("translate")))]
    old_head_edge_y = max_box_edge_y(old_head)
    fresh_head_edge_y = max_box_edge_y(fresh_head)
    available = {part.get("id"): part for part in old_head.get("submodels", [])}
    for identifier in decoration_ids:
        require(identifier in available,
                f"Christmas source model is missing the expected head decoration: {identifier}")
        decoration = copy.deepcopy(available[identifier])
        old_child = vector3(decoration.get("translate"))
        decoration_edge_y = max_box_edge_y(decoration)
        old_edge_offset = old_child[1] + decoration_edge_y - old_head_edge_y
        decoration["translate"] = [
            round(old_parent[0] + old_child[0] - new_parent[0], 4),
            round(old_child[1] + fresh_head_edge_y - old_head_edge_y, 4),
            round(old_parent[2] + old_child[2] - new_parent[2], 4),
        ]
        new_edge_offset = decoration["translate"][1] + decoration_edge_y - fresh_head_edge_y
        require(abs(old_edge_offset - new_edge_offset) < 0.0001,
                f"Christmas head decoration {identifier} lost its offset from the upper head geometry edge")
        fresh_head.setdefault("submodels", []).append(decoration)
    return fresh_document


def generate(pack_path, fresh_pack_path, output):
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

    with zipfile.ZipFile(fresh_pack_path) as fresh_pack:
        fresh_names = set(fresh_pack.namelist())
        fresh_base = "assets/minecraft/optifine/cem/"
        required_fresh_files = (
            "pig.jem", "pig_animations.jpm", "pig.properties",
            "creeper.jem", "creeper_animations.jpm", "creeper_charge.jem",
            "iron_golem.jem", "iron_golem_animations.jpm",
        )
        for filename in required_fresh_files:
            source_path = fresh_base + filename
            require(source_path in fresh_names, f"Fresh Animations is missing required pig asset: {source_path}")

        pig_document = json.loads(fresh_pack.read(fresh_base + "pig.jem").decode("utf-8"))
        require(pig_document.get("textureSize") == [64, 64],
                "Fresh Animations adult pig model changed its expected 64x64 source atlas")
        require(pig_document.get("models"), "Fresh Animations pig model has no model parts")
        pig_document["textureSize"] = [64, 32]
        pig_parts = {part.get("part") for part in pig_document["models"] if isinstance(part, dict)}
        require({"head", "root", "body", "leg1", "leg2", "leg3", "leg4"}.issubset(pig_parts),
                "Fresh Animations pig CEM no longer has the expected vanilla OptiFine part identifiers")
        write_resource(
            output,
            "optifine/cem/pig.jem",
            (json.dumps(pig_document, indent=2, ensure_ascii=False) + "\n").encode("utf-8"),
        )
        write_resource(
            output, "optifine/cem/pig_animations.jpm",
            fresh_pack.read(fresh_base + "pig_animations.jpm"),
        )
        write_resource(
            output, "optifine/cem/pig.properties",
            fresh_pack.read(fresh_base + "pig.properties"),
        )

        for mob in ("creeper", "iron_golem"):
            fresh_document = json.loads(fresh_pack.read(fresh_base + mob + ".jem").decode("utf-8"))
            christmas_path = "assets/minecraft/optifine/cem/" + mob + ".jem"
            with zipfile.ZipFile(pack_path) as christmas_pack:
                christmas_document = json.loads(christmas_pack.read(christmas_path).decode("utf-8"))

            decoration_ids = ("hat", "bone") if mob == "creeper" else ("hat",)
            fresh_document = merge_christmas_head_decorations(
                fresh_document, christmas_document, decoration_ids,
                (0, 0, -2) if mob == "iron_golem" else (0, 0, 0)
            )
            if mob == "creeper":
                fresh_document["textureSize"] = [64, 64]
            write_resource(
                output,
                "optifine/cem/" + mob + ".jem",
                (json.dumps(fresh_document, indent=2, ensure_ascii=False) + "\n").encode("utf-8"),
            )
            write_resource(
                output,
                "optifine/cem/" + mob + "_animations.jpm",
                fresh_pack.read(fresh_base + mob + "_animations.jpm"),
            )

        charge_document = json.loads(fresh_pack.read(fresh_base + "creeper_charge.jem").decode("utf-8"))
        with zipfile.ZipFile(pack_path) as christmas_pack:
            christmas_creeper = json.loads(christmas_pack.read(
                "assets/minecraft/optifine/cem/creeper.jem"
            ).decode("utf-8"))
        charge_document = merge_christmas_head_decorations(
            charge_document, christmas_creeper, ("hat", "bone"), (0, 0, 0)
        )
        charge_document["textureSize"] = [64, 64]
        write_resource(
            output,
            "optifine/cem/creeper_charge.jem",
            (json.dumps(charge_document, indent=2, ensure_ascii=False) + "\n").encode("utf-8"),
        )

    for egg_id in EGGS:
        path = output / "assets" / MOD_ID / "items" / f"{egg_id}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        vanilla_model = egg_id.removeprefix("christmas_")
        if egg_id == "christmas_slime_spawn_egg":
            model_id = f"{MOD_ID}:item/christmas_slime_spawn_egg"
            model_path = output / "assets" / MOD_ID / "models/item/christmas_slime_spawn_egg.json"
            model_path.parent.mkdir(parents=True, exist_ok=True)
            model_path.write_text(json.dumps({
                "parent": "minecraft:item/generated",
                "textures": {"layer0": f"{MOD_ID}:item/slime_spawn_egg"},
            }, indent=2) + "\n", encoding="utf-8")
        else:
            model_id = f"minecraft:item/{vanilla_model}"
        item_definition = {
            "model": {
                "type": "minecraft:model",
                "model": model_id,
            }
        }
        path.write_text(json.dumps(item_definition, indent=2) + "\n", encoding="utf-8")
    print(f"Generated mob resources: 6 individual base textures, 4 bee + 17 shulker textures, "
          f"{len(CEM)} CEM models, {random_count} ETF files and {len(EGGS)} spawn-egg item models")
    print("CEM OptiFine part names remapped only where Minecraft model-part names differ")
    print("Fresh Animations pig, creeper and iron-golem CEM/JPM assets installed with Christmas textures and retained festive hats")
    print("Only the slime spawn egg uses the exact custom item texture supplied by the source pack")
    print("Creeper's pack rule selects texture index 2 unconditionally; that festive image is used as its default")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pack", required=True, type=Path)
    parser.add_argument("--fresh-pack", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    generate(args.pack, args.fresh_pack, args.output)


if __name__ == "__main__":
    main()
