import argparse
import base64
import json
from pathlib import Path

MOD_ID = "christmas_leaves"
BLOCK_ID = "christmas_garland"
CORNER_BLOCK_ID = f"{BLOCK_ID}_outer_corner"
TEXTURE_ID = f"{MOD_ID}:block/{BLOCK_ID}"
CORNER_TEXTURE_ID = f"{MOD_ID}:block/{CORNER_BLOCK_ID}"
BASE_TEXTURE_NAME = "texture"
LABPBR_TEXTURE_NAME = "texture_s.png"


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def texture_bytes(texture, label, expected_size=None):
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
            raise SystemExit(f"Could not decode embedded {label} PNG: {error}") from error
        if len(content) < 24 or content[:8] != bytes.fromhex("89504e470d0a1a0a") or content[12:16] != b"IHDR":
            raise SystemExit(f"Embedded {label} texture is not a valid PNG")
        width = int.from_bytes(content[16:20], "big")
        height = int.from_bytes(content[20:24], "big")
        if expected_size is not None and (width, height) != expected_size:
            raise SystemExit(
                f"Embedded {label} texture must be {expected_size[0]}x{expected_size[1]}, "
                f"found {width}x{height}"
            )
        return content

    raise SystemExit(f"The Blockbench project does not contain an embedded {label} PNG")


def convert_model(source):
    if source.get("java_block_version") != "26.3":
        raise SystemExit("The garland Blockbench project must target Minecraft Java 26.3")
    if source.get("meta", {}).get("model_format") != "java_block":
        raise SystemExit("The garland source must be a Minecraft Java Block model")

    textures = source.get("textures", [])
    texture_by_name = {texture.get("name"): (index, texture) for index, texture in enumerate(textures)}
    if set(texture_by_name) != {BASE_TEXTURE_NAME, LABPBR_TEXTURE_NAME} or len(textures) != 2:
        raise SystemExit(
            "The Blockbench project must contain exactly two embedded textures: "
            "'texture' and 'texture_s.png'"
        )

    base_index, base_texture = texture_by_name[BASE_TEXTURE_NAME]
    _, labpbr_texture = texture_by_name[LABPBR_TEXTURE_NAME]
    base_uv_width = float(base_texture.get("uv_width", source["resolution"]["width"]))
    base_uv_height = float(base_texture.get("uv_height", source["resolution"]["height"]))
    labpbr_uv_width = float(labpbr_texture.get("uv_width", source["resolution"]["width"]))
    labpbr_uv_height = float(labpbr_texture.get("uv_height", source["resolution"]["height"]))
    if base_uv_width <= 0 or base_uv_height <= 0:
        raise SystemExit("The Blockbench base texture UV dimensions must be positive")
    if (base_uv_width, base_uv_height) != (labpbr_uv_width, labpbr_uv_height):
        raise SystemExit("The base and LabPBR textures must use identical UV dimensions")

    elements = []
    for element in source.get("elements", []):
        if not element.get("export", True):
            continue
        if element.get("type") != "cube":
            raise SystemExit(f"Unsupported exported element type: {element.get('name')}")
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
            if face.get("texture") != base_index:
                raise SystemExit(
                    f"Model face must use the base texture, not the LabPBR map: "
                    f"{element.get('name')} ({face_name})"
                )

            uv = face.get("uv")
            if not isinstance(uv, list) or len(uv) != 4:
                raise SystemExit(f"Invalid UV mapping on {element.get('name')} ({face_name})")

            face_output = {
                "uv": [
                    uv[0] * 16.0 / base_uv_width,
                    uv[1] * 16.0 / base_uv_height,
                    uv[2] * 16.0 / base_uv_width,
                    uv[3] * 16.0 / base_uv_height,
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
        "textures": {"0": TEXTURE_ID, "particle": "#0"},
        "elements": elements,
    }
    display = dict(source.get("display") or {})
    display.setdefault("gui", {
        "rotation": [22.5, 45.0, 0.0],
        "translation": [0.0, 0.0, 0.0],
        "scale": [0.7, 0.7, 0.7],
    })
    model["display"] = display
    return model, base_texture, labpbr_texture



def convert_corner_model(source):
    if source.get("java_block_version") != "26.3":
        raise SystemExit("The outer-corner Blockbench project must target Minecraft Java 26.3")
    if source.get("meta", {}).get("model_format") != "java_block":
        raise SystemExit("The outer-corner source must be a Minecraft Java Block model")

    textures = source.get("textures", [])
    if len(textures) != 1 or textures[0].get("name") != "texture":
        raise SystemExit("The outer-corner project must contain exactly one texture named 'texture'")
    texture = textures[0]
    uv_width = float(texture.get("uv_width", source["resolution"]["width"]))
    uv_height = float(texture.get("uv_height", source["resolution"]["height"]))
    if uv_width <= 0 or uv_height <= 0:
        raise SystemExit("The outer-corner Blockbench texture UV dimensions must be positive")

    elements = [element for element in source.get("elements", []) if element.get("export", True)]
    if len(elements) != 1:
        raise SystemExit(f"Expected one exported outer-corner cube, found {len(elements)}")
    element = elements[0]
    if element.get("type") != "cube" or element.get("name") != "cube":
        raise SystemExit("The outer-corner project must contain one exported cube named 'cube'")
    if element.get("from") != [0, 15, -1] or element.get("to") != [1, 16, 0]:
        raise SystemExit("The outer-corner cube bounds changed; expected [0,15,-1] to [1,16,0]")

    output = {"from": element["from"], "to": element["to"], "light_emission": 0, "faces": {}}
    for face_name, face in element.get("faces", {}).items():
        if face.get("texture") is None:
            continue
        if face.get("texture") != 0:
            raise SystemExit(f"Outer-corner face must use its single texture ({face_name})")
        uv = face.get("uv")
        if not isinstance(uv, list) or len(uv) != 4:
            raise SystemExit(f"Invalid outer-corner UV mapping on {face_name}")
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

    if set(output["faces"]) != {"north", "east", "south", "west", "up", "down"}:
        raise SystemExit("The outer-corner cube must have all six textured faces")

    model = {
        "credit": "Generated from the Blockbench project garland_outer_corner.bbmodel",
        "ambientocclusion": bool(source.get("ambientocclusion", True)),
        "textures": {"0": CORNER_TEXTURE_ID, "particle": "#0"},
        "elements": [output],
    }
    return model, texture


def make_garland_blockstate():
    multipart = []
    rotations = (("east", 0), ("south", 90), ("west", 180), ("north", 270))
    for facing, rotation in rotations:
        main_apply = {"model": f"{MOD_ID}:block/{BLOCK_ID}"}
        corner_apply = {"model": f"{MOD_ID}:block/{CORNER_BLOCK_ID}"}
        if rotation:
            main_apply["y"] = rotation
            corner_apply["y"] = rotation
        multipart.append({"when": {"facing": facing}, "apply": main_apply})
        multipart.append({
            "when": {"facing": facing, "outer_corner": "true"},
            "apply": corner_apply,
        })
    return {"multipart": multipart}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="oeoqf.bbmodel")
    parser.add_argument("--corner-model", default="garland_outer_corner.bbmodel")
    parser.add_argument("--output", required=True, help="Generated resources root")
    args = parser.parse_args()

    source_path = Path(args.model)
    output = Path(args.output)
    try:
        source = json.loads(source_path.read_text(encoding="utf-8"))
    except Exception as error:
        raise SystemExit(f"Could not read Blockbench project {source_path}: {error}") from error

    model, base_texture, labpbr_texture = convert_model(source)
    base_png = texture_bytes(base_texture, "base", (128, 128))
    labpbr_png = texture_bytes(labpbr_texture, "LabPBR", (128, 128))

    corner_source_path = Path(args.corner_model)
    try:
        corner_source = json.loads(corner_source_path.read_text(encoding="utf-8"))
    except Exception as error:
        raise SystemExit(f"Could not read outer-corner Blockbench project {corner_source_path}: {error}") from error
    corner_model, corner_texture = convert_corner_model(corner_source)
    corner_size = (int(corner_texture.get("width", 0)), int(corner_texture.get("height", 0)))
    if min(corner_size) <= 0:
        raise SystemExit("The outer-corner Blockbench texture has invalid dimensions")
    corner_png = texture_bytes(corner_texture, "outer-corner", corner_size)

    assets = output / "assets" / MOD_ID
    data = output / "data" / MOD_ID
    texture_dir = assets / "textures" / "block"
    texture_dir.mkdir(parents=True, exist_ok=True)
    (texture_dir / f"{BLOCK_ID}.png").write_bytes(base_png)
    (texture_dir / f"{BLOCK_ID}_s.png").write_bytes(labpbr_png)
    (texture_dir / f"{CORNER_BLOCK_ID}.png").write_bytes(corner_png)

    write_json(assets / "models" / "block" / f"{BLOCK_ID}.json", model)
    write_json(assets / "models" / "block" / f"{CORNER_BLOCK_ID}.json", corner_model)
    write_json(assets / "blockstates" / f"{BLOCK_ID}.json", make_garland_blockstate())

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
        "35 emissive model cubes at level 15, "
        "embedded 128x128 base and LabPBR _s textures, "
        "four horizontal player-facing orientations, conditional outer-corner model, "
        "particle texture, angled GUI display, block item and loot table"
    )


if __name__ == "__main__":
    main()
