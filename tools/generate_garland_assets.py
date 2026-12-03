import argparse
import base64
import json
from pathlib import Path

MOD_ID = "christmas_leaves"
BLOCK_ID = "christmas_garland"
TEXTURE_ID = f"{MOD_ID}:block/{BLOCK_ID}"


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def texture_bytes(model):
    textures = model.get("textures", [])
    if len(textures) != 1:
        raise SystemExit(f"Expected exactly one embedded texture, found {len(textures)}")

    texture = textures[0]
    candidates = [
        texture.get("source"),
        *[layer.get("data_url") for layer in texture.get("layers", [])],
    ]
    for candidate in candidates:
        if not isinstance(candidate, str) or not candidate.startswith("data:image/png;base64,"):
            continue
        try:
            content = base64.b64decode(candidate.split(",", 1)[1], validate=True)
        except Exception as error:
            raise SystemExit(f"Could not decode embedded garland PNG: {error}") from error
        if not content.startswith(bytes.fromhex("89504e470d0a1a0a")):
            raise SystemExit("Embedded garland texture is not a valid PNG")
        return content

    raise SystemExit("The Blockbench project does not contain an embedded PNG texture")


def convert_model(source):
    if source.get("java_block_version") != "26.3":
        raise SystemExit("The garland Blockbench project must target Minecraft Java 26.3")
    if source.get("meta", {}).get("model_format") != "java_block":
        raise SystemExit("The garland source must be a Minecraft Java Block model")

    texture = source["textures"][0]
    uv_width = float(texture.get("uv_width", source["resolution"]["width"]))
    uv_height = float(texture.get("uv_height", source["resolution"]["height"]))
    if uv_width <= 0 or uv_height <= 0:
        raise SystemExit("The Blockbench texture UV dimensions must be positive")

    elements = []
    for element in source.get("elements", []):
        if not element.get("export", True):
            continue
        if element.get("type") != "cube":
            raise SystemExit(f"Unsupported exported element type: {element.get('type')}")
        if "from" not in element or "to" not in element:
            raise SystemExit(f"Element is missing its bounds: {element.get('name')}")

        output = {
            "from": element["from"],
            "to": element["to"],
            "light_emission": 15 if element.get("name") == "light" else 0,
            "faces": {},
        }

        rotation = element.get("rotation")
        if rotation not in (None, 0, 0.0):
            axis = element.get("rotation_axis")
            if axis not in ("x", "y", "z"):
                raise SystemExit(f"Element has an unsupported rotation axis: {element.get('name')}")
            output["rotation"] = {
                "origin": element.get("origin", [8, 8, 8]),
                "axis": axis,
                "angle": rotation,
                "rescale": bool(element.get("rescale", False)),
            }

        shade_override = element.get("shade_direction_override")
        if shade_override:
            output["shade_direction_override"] = shade_override

        for face_name, face in element.get("faces", {}).items():
            if face.get("texture") is None:
                continue
            if face.get("texture") != 0:
                raise SystemExit(f"Unexpected texture index on {element.get('name')}: {face.get('texture')}")

            uv = face.get("uv")
            if not isinstance(uv, list) or len(uv) != 4:
                raise SystemExit(f"Invalid UV mapping on {element.get('name')} ({face_name})")

            face_output = {
                "uv": [
                    uv[0] * 16.0 / uv_width,
                    uv[1] * 16.0 / uv_height,
                    uv[2] * 16.0 / uv_width,
                    uv[3] * 16.0 / uv_height,
                ],
                "texture": "#0",
            }
            if face.get("rotation") not in (None, 0):
                face_output["rotation"] = face["rotation"]
            if face.get("cullface"):
                face_output["cullface"] = face["cullface"]
            if face.get("tintindex") is not None:
                face_output["tintindex"] = face["tintindex"]
            output["faces"][face_name] = face_output

        if not output["faces"]:
            raise SystemExit(f"Exported element has no visible faces: {element.get('name')}")
        elements.append(output)

    if len(elements) != 59:
        raise SystemExit(f"Expected 59 exported cubes, found {len(elements)}")
    if sum(1 for element in source["elements"] if element.get("name") == "light" and element.get("export", True)) != 35:
        raise SystemExit("Expected 35 exported elements named light")

    min_x = min(element["from"][0] for element in elements)
    max_x = max(element["to"][0] for element in elements)
    min_y = min(element["from"][1] for element in elements)
    max_y = max(element["to"][1] for element in elements)
    min_z = min(element["from"][2] for element in elements)
    max_z = max(element["to"][2] for element in elements)
    if (min_x, max_x, min_z, max_z) != (0, 2, 0, 16):
        raise SystemExit(
            "Garland attachment side changed: expected the model to occupy X=0..2 and Z=0..16"
        )
    if min_y != 2.75 or max_y != 16:
        raise SystemExit("Garland vertical bounds changed unexpectedly")

    model = {
        "credit": "Generated from the Blockbench project oeoqf.bbmodel",
        "ambientocclusion": bool(source.get("ambientocclusion", True)),
        "textures": {"0": TEXTURE_ID},
        "elements": elements,
    }
    if source.get("display"):
        model["display"] = source["display"]
    return model


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="oeoqf.bbmodel")
    parser.add_argument("--output", required=True, help="Generated resources root")
    args = parser.parse_args()

    source_path = Path(args.model)
    output = Path(args.output)
    try:
        source = json.loads(source_path.read_text(encoding="utf-8"))
    except Exception as error:
        raise SystemExit(f"Could not read Blockbench project {source_path}: {error}") from error

    assets = output / "assets" / MOD_ID
    data = output / "data" / MOD_ID

    texture_path = assets / "textures" / "block" / f"{BLOCK_ID}.png"
    texture_path.parent.mkdir(parents=True, exist_ok=True)
    texture_path.write_bytes(texture_bytes(source))

    model = convert_model(source)
    write_json(assets / "models" / "block" / f"{BLOCK_ID}.json", model)

    blockstate = {
        "variants": {
            "facing=east": {"model": f"{MOD_ID}:block/{BLOCK_ID}"},
            "facing=south": {"model": f"{MOD_ID}:block/{BLOCK_ID}", "y": 90},
            "facing=west": {"model": f"{MOD_ID}:block/{BLOCK_ID}", "y": 180},
            "facing=north": {"model": f"{MOD_ID}:block/{BLOCK_ID}", "y": 270},
        }
    }
    write_json(assets / "blockstates" / f"{BLOCK_ID}.json", blockstate)

    item_definition = {
        "model": {
            "type": "minecraft:model",
            "model": f"{MOD_ID}:block/{BLOCK_ID}",
        }
    }
    write_json(assets / "items" / f"{BLOCK_ID}.json", item_definition)

    loot_table = {
        "type": "minecraft:block",
        "pools": [
            {
                "rolls": 1.0,
                "bonus_rolls": 0.0,
                "entries": [
                    {"type": "minecraft:item", "name": f"{MOD_ID}:{BLOCK_ID}"}
                ],
                "conditions": [{"condition": "minecraft:survives_explosion"}],
            }
        ],
    }
    write_json(data / "loot_table" / "blocks" / f"{BLOCK_ID}.json", loot_table)

    print(
        f"Generated {BLOCK_ID}: {len(model['elements'])} cubes, "
        "35 emissive light cubes at level 15, one embedded 128x128 texture, "
        "four wall-facing variants, block item and loot table"
    )


if __name__ == "__main__":
    main()
