import argparse
import json
import zipfile
from pathlib import Path

MOD_ID = "christmas_leaves"
DESIGNS = ("candycane", "creeper", "flannel", "gingerbread", "present", "spots", "snowflakes", "snowman")
FACING_ROTATIONS = {"west": 0, "north": 90, "east": 180, "south": 270}
FLOWERS = (
    "allium", "azure_bluet", "blue_orchid", "cornflower", "dandelion", "lily_of_the_valley",
    "oxeye_daisy", "poppy", "orange_tulip", "pink_tulip", "red_tulip", "white_tulip",
)
CROSS_ELEMENTS = [
    {
        "from": [2.6, 4, 8], "to": [13.4, 16, 8],
        "rotation": {"origin": [8, 8, 8], "axis": "y", "angle": 45, "rescale": True},
        "faces": {"north": {"uv": [0, 0, 16, 16], "texture": "#plant"},
                  "south": {"uv": [0, 0, 16, 16], "texture": "#plant"}},
    },
    {
        "from": [8, 4, 2.6], "to": [8, 16, 13.4],
        "rotation": {"origin": [8, 8, 8], "axis": "y", "angle": 45, "rescale": True},
        "faces": {"west": {"uv": [0, 0, 16, 16], "texture": "#plant"},
                  "east": {"uv": [0, 0, 16, 16], "texture": "#plant"}},
    },
]


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def mug_blockstate():
    variants = {}
    for design in DESIGNS:
        for facing, rotation in FACING_ROTATIONS.items():
            state = f"design={design},handle_facing={facing}"
            model = {"model": f"{MOD_ID}:block/pot_mugs/{design}"}
            if rotation:
                model["y"] = rotation
            variants[state] = model
    return {"variants": variants}


def potted_blockstate(flower):
    multipart = []
    for design in DESIGNS:
        for facing, rotation in FACING_ROTATIONS.items():
            model = {"model": f"{MOD_ID}:block/pot_mugs/{design}"}
            if rotation:
                model["y"] = rotation
            multipart.append({
                "when": {"design": design, "handle_facing": facing},
                "apply": model,
            })
    multipart.append({"apply": {"model": f"{MOD_ID}:block/potted_flower_overlay/{flower}"}})
    return {"multipart": multipart}


def paired_potted_loot(block_id, pot_item, flower_item):
    return {
        "type": "minecraft:block",
        "pools": [
            {"rolls": 1.0, "condition": {"type": "minecraft:survives_explosion"},
             "entries": [{"type": "minecraft:item", "name": pot_item}]},
            {"rolls": 1.0, "condition": {"type": "minecraft:survives_explosion"},
             "entries": [{"type": "minecraft:item", "name": flower_item}]},
        ],
        "random_sequence": f"{MOD_ID}:blocks/{block_id}",
    }


def potted_loot(flower):
    return paired_potted_loot(
        f"christmas_potted_{flower}",
        f"{MOD_ID}:christmas_flower_pot",
        f"{MOD_ID}:christmas_{flower}",
    )


def vanilla_mug_potted_loot(flower):
    return paired_potted_loot(
        f"christmas_mug_potted_{flower}",
        f"{MOD_ID}:christmas_flower_pot",
        f"minecraft:{flower}",
    )


def vanilla_potted_loot(flower):
    return paired_potted_loot(
        f"christmas_vanilla_potted_{flower}",
        "minecraft:flower_pot",
        f"{MOD_ID}:christmas_{flower}",
    )


def vanilla_potted_blockstate(flower):
    return {"variants": {"": {"model": f"{MOD_ID}:block/vanilla_potted_flowers/{flower}"}}}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pack", required=True, type=Path)
    parser.add_argument("--assets", required=True, type=Path)
    parser.add_argument("--data", required=True, type=Path)
    args = parser.parse_args()
    assets = args.assets / MOD_ID
    with zipfile.ZipFile(args.pack) as pack:
        for design in DESIGNS:
            model_path = f"assets/minecraft/models/block/pot_mugs/{design}.json"
            texture_path = f"assets/minecraft/textures/block/pot_mugs/{design}.png"
            model = json.loads(pack.read(model_path))
            model["textures"]["flowerpot"] = f"{MOD_ID}:block/pot_mugs/{design}"
            model["textures"]["particle"] = f"{MOD_ID}:block/pot_mugs/{design}"
            write_json(assets / "models/block/pot_mugs" / f"{design}.json", model)
            texture = pack.read(texture_path)
            if not texture.startswith(bytes.fromhex("89504e470d0a1a0a")):
                raise SystemExit(f"Invalid source mug texture: {texture_path}")
            target = assets / "textures/block/pot_mugs" / f"{design}.png"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(texture)

    write_json(assets / "blockstates/christmas_flower_pot.json", mug_blockstate())
    for flower in FLOWERS:
        overlay = {
            "ambientocclusion": False,
            "textures": {"particle": f"{MOD_ID}:block/{flower}", "plant": f"{MOD_ID}:block/{flower}"},
            "elements": CROSS_ELEMENTS,
        }
        write_json(assets / "models/block/potted_flower_overlay" / f"{flower}.json", overlay)
        write_json(assets / "blockstates" / f"christmas_potted_{flower}.json", potted_blockstate(flower))
        write_json(args.data / MOD_ID / "loot_table/blocks" / f"christmas_potted_{flower}.json", potted_loot(flower))

        vanilla_overlay = {
            "ambientocclusion": False,
            "textures": {"particle": f"minecraft:block/{flower}", "plant": f"minecraft:block/{flower}"},
            "elements": CROSS_ELEMENTS,
        }
        write_json(assets / "models/block/potted_flower_overlay" / f"vanilla_{flower}.json", vanilla_overlay)
        write_json(
            assets / "blockstates" / f"christmas_mug_potted_{flower}.json",
            potted_blockstate(f"vanilla_{flower}"),
        )
        write_json(
            args.data / MOD_ID / "loot_table/blocks" / f"christmas_mug_potted_{flower}.json",
            vanilla_mug_potted_loot(flower),
        )

        vanilla_potted_model = {
            "parent": "minecraft:block/flower_pot_cross",
            "textures": {"plant": f"{MOD_ID}:block/{flower}"},
        }
        write_json(
            assets / "models/block/vanilla_potted_flowers" / f"{flower}.json",
            vanilla_potted_model,
        )
        write_json(
            assets / "blockstates" / f"christmas_vanilla_potted_{flower}.json",
            vanilla_potted_blockstate(flower),
        )
        write_json(
            args.data / MOD_ID / "loot_table/blocks" / f"christmas_vanilla_potted_{flower}.json",
            vanilla_potted_loot(flower),
        )

    names = {
        "en_us": {f"block.{MOD_ID}.christmas_potted_{flower}": f"Christmas mug with {flower.replace('_', ' ').title()}" for flower in FLOWERS},
        "ru_ru": {f"block.{MOD_ID}.christmas_potted_{flower}": f"Рождественская кружка с цветком {flower.replace('_', ' ')}" for flower in FLOWERS},
    }
    for flower in FLOWERS:
        names["en_us"][f"block.{MOD_ID}.christmas_mug_potted_{flower}"] = f"Christmas mug with vanilla {flower.replace('_', ' ').title()}"
        names["ru_ru"][f"block.{MOD_ID}.christmas_mug_potted_{flower}"] = f"Рождественская кружка с обычным цветком {flower.replace('_', ' ')}"
        names["en_us"][f"block.{MOD_ID}.christmas_vanilla_potted_{flower}"] = f"Potted Christmas {flower.replace('_', ' ').title()}"
        names["ru_ru"][f"block.{MOD_ID}.christmas_vanilla_potted_{flower}"] = f"Рождественский {flower.replace('_', ' ')} в обычном горшке"
    for language, entries in names.items():
        path = assets / "lang" / f"{language}.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        data.update(entries)
        write_json(path, data)

    print("Generated 8 mug designs, 24 mug flower variants and 12 standard potted Christmas flowers")


if __name__ == "__main__":
    main()
