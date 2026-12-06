import argparse
import base64
import copy
import json
from pathlib import Path

MOD_ID = "christmas_leaves"
BLOCK_ID = "christmas_garland"
CONTINUATION_BLOCK_ID = f"{BLOCK_ID}_continuation"
CONTINUATION_SHORT_MODEL_ID = f"{BLOCK_ID}_with_continuation"
CONTINUATION_SHORT_OFFSET_8_MODEL_ID = f"{CONTINUATION_SHORT_MODEL_ID}_offset_8"
CONTINUATION_SHORT_OFFSET_13_MODEL_ID = f"{CONTINUATION_SHORT_MODEL_ID}_offset_13"
CONTINUATION_MODEL_ID = CONTINUATION_BLOCK_ID
CONTINUATION_OFFSET_8_MODEL_ID = f"{CONTINUATION_BLOCK_ID}_offset_8"
CONTINUATION_OFFSET_13_MODEL_ID = f"{CONTINUATION_BLOCK_ID}_offset_13"
DUAL_MODEL_ID = f"{BLOCK_ID}_dual"
TWO_VODNOI_MODEL_ID = f"{BLOCK_ID}_2vodnoi"
TWO_VODNOI_FOR_STAIRS_MODEL_ID = f"{BLOCK_ID}_2vodnoiforstairs"
TWO_VODNOI_FOR_STAIRS_REVERSED_MODEL_ID = f"{TWO_VODNOI_FOR_STAIRS_MODEL_ID}_reversed"
CORNER_BLOCK_ID = "christmas_garland_outer_corner"
TEXTURE_ID = f"{MOD_ID}:block/{BLOCK_ID}"
CORNER_TEXTURE_ID = f"{MOD_ID}:block/{CORNER_BLOCK_ID}"
CORNER_REVERSED_MODEL_ID = f"{CORNER_BLOCK_ID}_reversed"
STAIR_MODEL_ID = f"{BLOCK_ID}_stypenka"
STAIR_REVERSED_MODEL_ID = f"{STAIR_MODEL_ID}_reversed"
STAIR_FORP_MODEL_ID = f"{STAIR_MODEL_ID}_forp"
STAIR_FORP_REVERSED_MODEL_ID = f"{STAIR_FORP_MODEL_ID}_reversed"
REMOVED_STYPENKA_FORP_LIGHT_UUIDS = {
    "770b9a83-0f81-b006-ad15-07159ebbef61",
    "c22f2999-2050-293c-7052-68574ba896d6",
    "df7d6da3-01ea-b253-17ca-7626cf71b0a3",
    "2eb7f0be-8b5e-8b6b-2917-821e717c6fc9",
}
STAIR_TEXTURE_ID = f"{MOD_ID}:block/{STAIR_MODEL_ID}"
STYPENKA_CONTINUATION_MODEL_ID = f"{BLOCK_ID}_stypenka_continuation"
STYPENKA_CONTINUATION_REVERSED_MODEL_ID = f"{STYPENKA_CONTINUATION_MODEL_ID}_reversed"
AIR_MODEL_ID = f"{BLOCK_ID}_air"
AIR_TEXTURE_ID = f"{MOD_ID}:block/{AIR_MODEL_ID}"
STYPENKA2_MODEL_ID = f"{BLOCK_ID}_stypenka2"
STYPENKA2_TEXTURE_ID = f"{MOD_ID}:block/{STYPENKA2_MODEL_ID}"
STYPENKA2_REVERSED_MODEL_ID = f"{STYPENKA2_MODEL_ID}_reversed"
STYPENKA2_FORP_MODEL_ID = f"{STYPENKA2_MODEL_ID}_forp"
STYPENKA2_FORP_REVERSED_MODEL_ID = f"{STYPENKA2_FORP_MODEL_ID}_reversed"
STYPENKA2_CONTINUATION_MODEL_ID = f"{BLOCK_ID}_stypenka2_continuation"
STYPENKA2_CONTINUATION_REVERSED_MODEL_ID = f"{STYPENKA2_CONTINUATION_MODEL_ID}_reversed"
CONTINUATION_REAR_AIR_MODEL_ID = f"{CONTINUATION_MODEL_ID}_rear_air"
CONTINUATION_REAR_AIR_OFFSET_8_MODEL_ID = f"{CONTINUATION_REAR_AIR_MODEL_ID}_offset_8"
CONTINUATION_REAR_AIR_OFFSET_13_MODEL_ID = f"{CONTINUATION_REAR_AIR_MODEL_ID}_offset_13"
STYPENKA_CONTINUATION_REAR_AIR_MODEL_ID = f"{STYPENKA_CONTINUATION_MODEL_ID}_rear_air"
STYPENKA_CONTINUATION_REAR_AIR_REVERSED_MODEL_ID = f"{STYPENKA_CONTINUATION_REAR_AIR_MODEL_ID}_reversed"
STYPENKA2_CONTINUATION_REAR_AIR_MODEL_ID = f"{STYPENKA2_CONTINUATION_MODEL_ID}_rear_air"
STYPENKA2_CONTINUATION_REAR_AIR_REVERSED_MODEL_ID = f"{STYPENKA2_CONTINUATION_REAR_AIR_MODEL_ID}_reversed"
REMOVED_STYPENKA2_FORP_LIGHT_UUIDS = {
    "28ddd719-1f74-aaff-bef2-5791288068d7",
    "e6874160-31a4-21aa-4c61-57df032e28ba",
    "5e3d55be-4d75-78c7-4a8f-c2ad0f33230d",
    "ca88c936-011a-2380-cdf7-936e0c67c1d6",
}
OFFSET_8_MODEL_ID = f"{BLOCK_ID}_offset_8"
OFFSET_13_MODEL_ID = f"{BLOCK_ID}_offset_13"
CORNER_OFFSET_8_MODEL_ID = f"{CORNER_BLOCK_ID}_offset_8"
CORNER_OFFSET_8_REVERSED_MODEL_ID = f"{CORNER_OFFSET_8_MODEL_ID}_reversed"
CORNER_OFFSET_13_MODEL_ID = f"{CORNER_BLOCK_ID}_offset_13"
CORNER_OFFSET_13_REVERSED_MODEL_ID = f"{CORNER_OFFSET_13_MODEL_ID}_reversed"
CORNER_OFFSET_15_75_MODEL_ID = f"{CORNER_BLOCK_ID}_offset_15_75"
CORNER_OFFSET_15_75_REVERSED_MODEL_ID = f"{CORNER_OFFSET_15_75_MODEL_ID}_reversed"
BASE_TEXTURE_NAME = "texture"
LABPBR_TEXTURE_NAME = "texture_s.png"


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

def validate_rear_air_continuation_source(base_source, rear_air_source, label, expected_extra_lights):
    base_elements = base_source.get("elements", [])
    rear_elements = rear_air_source.get("elements", [])
    base_ids = [element.get("uuid") for element in base_elements]
    rear_ids = [element.get("uuid") for element in rear_elements]
    if None in base_ids or len(set(base_ids)) != len(base_ids):
        raise SystemExit(f"The base {label} continuation has missing or duplicate element UUIDs")
    if None in rear_ids or len(set(rear_ids)) != len(rear_ids):
        raise SystemExit(f"The rear-air {label} continuation has missing or duplicate element UUIDs")
    if rear_ids[:len(base_ids)] != base_ids:
        raise SystemExit(f"The rear-air {label} continuation must retain all original elements in their original order")
    added_elements = rear_elements[len(base_elements):]
    if len(added_elements) != expected_extra_lights or any(
        element.get("name") != "light" or element.get("type") != "cube"
        or element.get("from", [None])[0] != -1 or element.get("to", [None])[0] != 0
        for element in added_elements
    ):
        raise SystemExit(
            f"The rear-air {label} continuation must append exactly {expected_extra_lights} back-facing light cubes"
        )
    for base_element, rear_element in zip(base_elements, rear_elements):
        base_core = {key: value for key, value in base_element.items() if key != "faces"}
        rear_core = {key: value for key, value in rear_element.items() if key != "faces"}
        if base_core != rear_core:
            raise SystemExit(f"The rear-air {label} continuation changes existing cube geometry: {base_element.get('uuid')}")
        base_faces = base_element.get("faces", {})
        rear_faces = rear_element.get("faces", {})
        if set(base_faces) != set(rear_faces):
            raise SystemExit(f"The rear-air {label} continuation changes existing face coverage: {base_element.get('uuid')}")
        for face_name in base_faces:
            base_face, rear_face = base_faces[face_name], rear_faces[face_name]
            if base_face == rear_face:
                continue
            if face_name != "west" or {
                key: value for key, value in base_face.items() if key != "uv"
            } != {
                key: value for key, value in rear_face.items() if key != "uv"
            }:
                raise SystemExit(f"The rear-air {label} continuation has an unexpected existing face change: {base_element.get('uuid')} {face_name}")
    base_textures, rear_textures = base_source.get("textures", []), rear_air_source.get("textures", [])
    if len(base_textures) != 2 or [t.get("name") for t in base_textures] != [t.get("name") for t in rear_textures]:
        raise SystemExit(f"The rear-air {label} continuation must retain the two original texture slots")
    for index, (base_texture, rear_texture) in enumerate(zip(base_textures, rear_textures)):
        if texture_bytes(base_texture, f"{label} base continuation texture {index}", (128, 128)) != texture_bytes(
            rear_texture, f"{label} rear-air continuation texture {index}", (128, 128)
        ):
            raise SystemExit(f"The rear-air {label} continuation must reuse both original texture maps byte-for-byte")


def offset_model_y(model, pixels, label):
    shifted = copy.deepcopy(model)
    for element in shifted.get("elements", []):
        for key in ("from", "to"):
            if key in element:
                element[key][1] -= pixels
        rotation = element.get("rotation")
        if rotation and "origin" in rotation:
            rotation["origin"][1] -= pixels
    shifted["credit"] = f"Generated from the main garland/corner model, shifted down {pixels} pixels for {label}"
    return shifted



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


REMOVED_CONTINUATION_LIGHT_UUIDS = {
    "cd4cd8e5-d7bf-0813-73f4-80fe578099e9",
    "eea96ff3-831e-3fdb-36d4-3d5e9aef22d0",
    "a992c591-511d-62ba-7c29-37926e6890d9",
    "6c0b912d-495a-37d0-7598-e9f4404213c8",
    "c1ba5330-4f6f-1931-3093-9734e45bf071",
}


def validate_continuation_parent_source(main_source, short_source):
    main_elements = main_source.get("elements", [])
    short_elements = short_source.get("elements", [])
    main_by_uuid = {element.get("uuid"): element for element in main_elements}
    if None in main_by_uuid or len(main_by_uuid) != len(main_elements):
        raise SystemExit("The original garland source has missing or duplicate element UUIDs")
    removed = {uuid: main_by_uuid.get(uuid) for uuid in REMOVED_CONTINUATION_LIGHT_UUIDS}
    if any(element is None or element.get("name") != "light" for element in removed.values()):
        raise SystemExit("The continuation parent source does not match the five approved removed light elements")
    expected = [element for element in main_elements if element.get("uuid") not in REMOVED_CONTINUATION_LIGHT_UUIDS]
    if short_elements != expected:
        raise SystemExit("The continuation parent must be an exact copy of oeoqf.bbmodel with only the five approved light elements removed")
    main_textures = {texture.get("name"): texture for texture in main_source.get("textures", [])}
    short_textures = {texture.get("name"): texture for texture in short_source.get("textures", [])}
    if main_textures != short_textures:
        raise SystemExit("The continuation parent must reuse both original garland textures and UV metadata byte-for-byte")


def validate_stypenka_forp_source(main_source, short_source):
    main_elements = main_source.get("elements", [])
    short_elements = short_source.get("elements", [])
    main_by_uuid = {element.get("uuid"): element for element in main_elements}
    if None in main_by_uuid or len(main_by_uuid) != len(main_elements):
        raise SystemExit("The original stypenka source has missing or duplicate element UUIDs")
    removed = {uuid: main_by_uuid.get(uuid) for uuid in REMOVED_STYPENKA_FORP_LIGHT_UUIDS}
    if any(element is None or element.get("name") != "light" for element in removed.values()):
        raise SystemExit("The stypenkaforp source does not match the four approved removed lower light elements")
    expected = [element for element in main_elements if element.get("uuid") not in REMOVED_STYPENKA_FORP_LIGHT_UUIDS]
    if short_elements != expected:
        raise SystemExit("stypenkaforp.bbmodel must be an exact copy of stypenka.bbmodel with only the four approved lower light elements removed")
    if main_source.get("textures", []) != short_source.get("textures", []):
        raise SystemExit("stypenkaforp must reuse both original stypenka texture maps and UV metadata byte-for-byte")


def validate_stypenka2_forp_source(main_source, short_source):
    main_elements = main_source.get("elements", [])
    short_elements = short_source.get("elements", [])
    main_by_uuid = {element.get("uuid"): element for element in main_elements}
    if None in main_by_uuid or len(main_by_uuid) != len(main_elements):
        raise SystemExit("The original stypenka2 source has missing or duplicate element UUIDs")
    removed = {uuid: main_by_uuid.get(uuid) for uuid in REMOVED_STYPENKA2_FORP_LIGHT_UUIDS}
    if any(element is None or element.get("name") != "light" for element in removed.values()):
        raise SystemExit("The stypenka2forp source does not match the four approved removed lower light elements")
    expected = [element for element in main_elements if element.get("uuid") not in REMOVED_STYPENKA2_FORP_LIGHT_UUIDS]
    if short_elements != expected:
        raise SystemExit("stypenka2forp.bbmodel must be an exact copy of stypenka2.bbmodel with only the four approved lower light elements removed")
    if main_source.get("textures", []) != short_source.get("textures", []):
        raise SystemExit("stypenka2forp must reuse both original stypenka2 texture maps and UV metadata byte-for-byte")


def make_garland_item_display(source_display=None, gui_translation=None):
    display = copy.deepcopy(source_display or {})
    third_person_source = display.get("thirdperson_righthand", {})
    hand_rotation = third_person_source.get("rotation", [32.51, 0.01, 0.0])
    hand_translation = third_person_source.get("translation", [3.5, 0.5, 0.0])
    compact_scale = [0.25, 0.25, 0.25]

    third_person = {
        "rotation": copy.deepcopy(hand_rotation),
        "translation": copy.deepcopy(hand_translation),
        "scale": compact_scale,
    }
    for context in (
        "thirdperson_righthand", "thirdperson_lefthand",
        "firstperson_righthand", "firstperson_lefthand",
    ):
        display[context] = copy.deepcopy(third_person)

    display["ground"] = {
        "rotation": [0.0, 0.0, 0.0],
        "translation": [0.0, 0.0, 0.0],
        "scale": compact_scale,
    }
    display["gui"] = {
        "rotation": [22.5, 300.0, 0.0],
        "translation": copy.deepcopy(gui_translation if gui_translation is not None else [0.0, 0.0, 0.0]),
        "scale": [0.7, 0.7, 0.7],
    }
    return display


def convert_model(source, expected_elements=59, expected_lights=35, expected_y_bounds=(2.75, 16)):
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

    if len(elements) != expected_elements:
        raise SystemExit(f"Expected {expected_elements} exported cubes, found {len(elements)}")
    exported_lights = sum(
        1 for element in source["elements"]
        if element.get("name") == "light" and element.get("export", True)
    )
    if exported_lights != expected_lights:
        raise SystemExit(f"Expected {expected_lights} exported elements named light, found {exported_lights}")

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
    if (min_y, max_y) != expected_y_bounds:
        raise SystemExit(
            "Garland vertical bounds changed unexpectedly: "
            f"expected Y={expected_y_bounds[0]}..{expected_y_bounds[1]}, "
            f"found Y={min_y}..{max_y}"
        )

    model = {
        "credit": f"Generated from the Blockbench project {source.get('name', 'oeoqf')}.bbmodel",
        "ambientocclusion": bool(source.get("ambientocclusion", True)),
        "textures": {"0": TEXTURE_ID, "particle": "#0"},
        "elements": elements,
    }
    model["display"] = make_garland_item_display(source.get("display"))
    return model, base_texture, labpbr_texture




def convert_dual_mount_model(source, main_source):
    if source.get("java_block_version") != "26.3" or source.get("meta", {}).get("model_format") != "java_block":
        raise SystemExit("The dual-mount garland Blockbench project must target Minecraft Java 26.3")
    textures = source.get("textures", [])
    if len(textures) != 2 or [texture.get("name") for texture in textures] != [BASE_TEXTURE_NAME, LABPBR_TEXTURE_NAME]:
        raise SystemExit("The dual-mount project must contain the base and LabPBR textures in the expected order")
    main_textures = {texture.get("name"): texture for texture in main_source.get("textures", [])}
    if set(main_textures) != {BASE_TEXTURE_NAME, LABPBR_TEXTURE_NAME}:
        raise SystemExit("The main garland model is missing its base or LabPBR texture")
    base_texture, labpbr_texture = textures
    base_uv_width = float(base_texture.get("uv_width", source["resolution"]["width"]))
    base_uv_height = float(base_texture.get("uv_height", source["resolution"]["height"]))
    labpbr_uv_width = float(labpbr_texture.get("uv_width", source["resolution"]["width"]))
    labpbr_uv_height = float(labpbr_texture.get("uv_height", source["resolution"]["height"]))
    if min(base_uv_width, base_uv_height, labpbr_uv_width, labpbr_uv_height) <= 0 or (base_uv_width, base_uv_height) != (labpbr_uv_width, labpbr_uv_height):
        raise SystemExit("The dual-mount texture UV dimensions must be positive and identical")
    if texture_bytes(base_texture, "dual-mount base", (128, 128)) != texture_bytes(main_textures[BASE_TEXTURE_NAME], "main garland base", (128, 128)):
        raise SystemExit("The dual-mount model must reuse the main garland base texture byte-for-byte")
    if texture_bytes(labpbr_texture, "dual-mount LabPBR", (128, 128)) != texture_bytes(main_textures[LABPBR_TEXTURE_NAME], "main garland LabPBR", (128, 128)):
        raise SystemExit("The dual-mount model must reuse the main garland LabPBR texture byte-for-byte")
    elements = []
    rotations = {"unrotated": 0, "y_minus_90": 0}
    for element in source.get("elements", []):
        if not element.get("export", True):
            continue
        if element.get("type") != "cube" or "from" not in element or "to" not in element:
            raise SystemExit(f"Unsupported dual-mount cube: {element.get('name')}")
        output = {"from": element["from"], "to": element["to"],
                  "light_emission": 15 if element.get("name") == "light" else 0, "faces": {}}
        rotation = element.get("rotation")
        if rotation not in (None, 0, 0.0, [0, 0, 0]):
            if not isinstance(rotation, list) or len(rotation) != 3:
                raise SystemExit(f"Unsupported dual-mount rotation on {element.get('name')}")
            nonzero = [(axis, angle) for axis, angle in zip(("x", "y", "z"), rotation) if angle != 0]
            if len(nonzero) != 1 or nonzero[0] != ("y", -90):
                raise SystemExit(f"Unexpected dual-mount rotation on {element.get('name')}: {rotation}")
            output["rotation"] = {"origin": element.get("origin", [8, 8, 8]), "axis": "y",
                                  "angle": -90, "rescale": bool(element.get("rescale", False))}
            rotations["y_minus_90"] += 1
        else:
            rotations["unrotated"] += 1
        if element.get("shade_direction_override"):
            output["shade_direction_override"] = element["shade_direction_override"]
        for face_name, face in element.get("faces", {}).items():
            if face.get("texture") is None:
                continue
            if face.get("texture") != 0:
                raise SystemExit(f"Dual-mount face must use base texture: {element.get('name')} ({face_name})")
            uv = face.get("uv")
            if not isinstance(uv, list) or len(uv) != 4:
                raise SystemExit(f"Invalid dual-mount UV mapping on {element.get('name')} ({face_name})")
            converted = {"uv": [uv[0] * 16.0 / base_uv_width, uv[1] * 16.0 / base_uv_height,
                                uv[2] * 16.0 / base_uv_width, uv[3] * 16.0 / base_uv_height],
                         "texture": "#0"}
            if face.get("rotation") not in (None, 0): converted["rotation"] = face["rotation"]
            if face.get("cullface"): converted["cullface"] = face["cullface"]
            if face.get("tintindex") is not None: converted["tintindex"] = face["tintindex"]
            output["faces"][face_name] = converted
        if not output["faces"]:
            raise SystemExit(f"Dual-mount element has no visible faces: {element.get('name')}")
        elements.append(output)
    lights = sum(1 for element in source["elements"] if element.get("name") == "light" and element.get("export", True))
    if len(elements) != 115 or lights != 67 or rotations != {"unrotated": 59, "y_minus_90": 56}:
        raise SystemExit(f"Unexpected dual-mount model: elements={len(elements)}, lights={lights}, rotations={rotations}")
    return {"credit": "Generated from stikblockov.bbmodel", "ambientocclusion": bool(source.get("ambientocclusion", True)),
            "textures": {"0": TEXTURE_ID, "particle": "#0"}, "elements": elements}


def convert_stair_model(source, expected_elements=63, expected_lights=26, expected_min_y=0):
    if source.get("java_block_version") != "26.3":
        raise SystemExit("The stair-side garland Blockbench project must target Minecraft Java 26.3")
    if source.get("meta", {}).get("model_format") != "java_block":
        raise SystemExit("The stair-side garland source must be a Minecraft Java Block model")

    textures = source.get("textures", [])
    if len(textures) != 2 or any(texture.get("name") != "texture" for texture in textures):
        raise SystemExit(
            "The stypenka project must contain exactly two embedded textures named 'texture' "
            "(base texture first, LabPBR map second)"
        )
    base_texture, labpbr_texture = textures
    base_uv_width = float(base_texture.get("uv_width", source["resolution"]["width"]))
    base_uv_height = float(base_texture.get("uv_height", source["resolution"]["height"]))
    labpbr_uv_width = float(labpbr_texture.get("uv_width", source["resolution"]["width"]))
    labpbr_uv_height = float(labpbr_texture.get("uv_height", source["resolution"]["height"]))
    if min(base_uv_width, base_uv_height, labpbr_uv_width, labpbr_uv_height) <= 0:
        raise SystemExit("The stypenka texture UV dimensions must be positive")
    if (base_uv_width, base_uv_height) != (labpbr_uv_width, labpbr_uv_height):
        raise SystemExit("The stypenka base and LabPBR textures must use identical UV dimensions")

    elements = []
    for element in source.get("elements", []):
        if not element.get("export", True):
            continue
        if element.get("type") != "cube" or "from" not in element or "to" not in element:
            raise SystemExit(f"Unsupported or incomplete stypenka element: {element.get('name')}")
        if element.get("rotation") not in (None, 0, 0.0):
            raise SystemExit(f"Rotated stypenka elements are not supported: {element.get('name')}")

        output = {
            "from": element["from"],
            "to": element["to"],
            "light_emission": 15 if element.get("name") == "light" else 0,
            "faces": {},
        }
        shade_override = element.get("shade_direction_override")
        if shade_override:
            output["shade_direction_override"] = shade_override

        for face_name, face in element.get("faces", {}).items():
            if face.get("texture") is None:
                continue
            if face.get("texture") != 0:
                raise SystemExit(
                    f"Stypenka face must use texture 0, not the LabPBR map: "
                    f"{element.get('name')} ({face_name})"
                )
            if face.get("rotation") not in (None, 0):
                raise SystemExit(
                    f"Rotated stypenka face UVs are not supported: {element.get('name')} ({face_name})"
                )
            uv = face.get("uv")
            if not isinstance(uv, list) or len(uv) != 4:
                raise SystemExit(f"Invalid stypenka UV mapping on {element.get('name')} ({face_name})")
            output["faces"][face_name] = {
                "uv": [
                    uv[0] * 16.0 / base_uv_width,
                    uv[1] * 16.0 / base_uv_height,
                    uv[2] * 16.0 / base_uv_width,
                    uv[3] * 16.0 / base_uv_height,
                ],
                "texture": "#0",
            }
        if not output["faces"]:
            raise SystemExit(f"Stypenka element has no visible faces: {element.get('name')}")
        elements.append(output)

    exported_lights = sum(
        1 for element in source["elements"]
        if element.get("name") == "light" and element.get("export", True)
    )
    if len(elements) != expected_elements or exported_lights != expected_lights:
        raise SystemExit(
            f"Expected {expected_elements} stair-side cubes with {expected_lights} light cubes, "
            f"found {len(elements)} and {exported_lights}"
        )
    bounds = (
        min(element["from"][0] for element in elements),
        max(element["to"][0] for element in elements),
        min(element["from"][1] for element in elements),
        max(element["to"][1] for element in elements),
        min(element["from"][2] for element in elements),
        max(element["to"][2] for element in elements),
    )
    if bounds != (0, 2, expected_min_y, 16, 0, 16):
        raise SystemExit(f"Stypenka attachment geometry changed: {bounds}")

    model = {
        "credit": f"Generated from {source.get('name', 'stypenka')}.bbmodel",
        "ambientocclusion": bool(source.get("ambientocclusion", True)),
        "textures": {"0": STAIR_TEXTURE_ID, "particle": "#0"},
        "elements": elements,
    }
    return model, base_texture, labpbr_texture


def reverse_stair_model(model):
    reversed_model = copy.deepcopy(model)
    reversed_model["credit"] = "Generated from stypenka.bbmodel with the downhill direction mirrored"
    for element in reversed_model["elements"]:
        original_from = element["from"]
        original_to = element["to"]
        element["from"] = [original_from[0], original_from[1], 16.0 - original_to[2]]
        element["to"] = [original_to[0], original_to[1], 16.0 - original_from[2]]
        rotation = element.get("rotation")
        if rotation and "origin" in rotation:
            rotation["origin"][2] = 16.0 - rotation["origin"][2]

        mirrored_faces = {}
        for face_name, original_face in element["faces"].items():
            face = copy.deepcopy(original_face)
            target_face = {"north": "south", "south": "north"}.get(face_name, face_name)
            uv = face["uv"]
            if face_name in ("east", "west"):
                face["uv"] = [uv[2], uv[1], uv[0], uv[3]]
            elif face_name in ("up", "down"):
                face["uv"] = [uv[0], uv[3], uv[2], uv[1]]
            mirrored_faces[target_face] = face
        element["faces"] = mirrored_faces
    return reversed_model


def convert_auxiliary_model(source, label, texture_names, expected_elements, expected_lights, expected_bounds, texture_id):
    if source.get("java_block_version") != "26.3" or source.get("meta", {}).get("model_format") != "java_block":
        raise SystemExit(f"The {label} Blockbench project must target Minecraft Java 26.3")
    textures = source.get("textures", [])
    if len(textures) != 2 or [texture.get("name") for texture in textures] != texture_names:
        raise SystemExit(f"The {label} project must contain its expected base and LabPBR textures")
    base_texture, labpbr_texture = textures
    base_uv_width = float(base_texture.get("uv_width", source["resolution"]["width"]))
    base_uv_height = float(base_texture.get("uv_height", source["resolution"]["height"]))
    labpbr_uv_width = float(labpbr_texture.get("uv_width", source["resolution"]["width"]))
    labpbr_uv_height = float(labpbr_texture.get("uv_height", source["resolution"]["height"]))
    if min(base_uv_width, base_uv_height, labpbr_uv_width, labpbr_uv_height) <= 0 or (base_uv_width, base_uv_height) != (labpbr_uv_width, labpbr_uv_height):
        raise SystemExit(f"The {label} base and LabPBR UV dimensions must be positive and identical")
    elements = []
    for element in source.get("elements", []):
        if not element.get("export", True):
            continue
        if element.get("type") != "cube" or "from" not in element or "to" not in element:
            raise SystemExit(f"Unsupported or incomplete {label} element: {element.get('name')}")
        output = {"from": element["from"], "to": element["to"],
                  "light_emission": 15 if element.get("name") == "light" else 0, "faces": {}}
        rotation = element.get("rotation")
        if rotation not in (None, 0, 0.0, [0, 0, 0]):
            origin = element.get("origin", [8, 8, 8])
            rescale = bool(element.get("rescale", False))
            if isinstance(rotation, list):
                if len(rotation) != 3 or any(not isinstance(angle, (int, float)) for angle in rotation):
                    raise SystemExit(f"{label} element has an invalid three-axis rotation: {element.get('name')}")
                output["rotation"] = {
                    "origin": origin,
                    "x": rotation[0],
                    "y": rotation[1],
                    "z": rotation[2],
                    "rescale": rescale,
                }
            elif isinstance(rotation, (int, float)):
                axis = element.get("rotation_axis")
                if axis not in ("x", "y", "z"):
                    raise SystemExit(f"{label} element has a scalar rotation but no valid x/y/z axis: {element.get('name')}")
                output["rotation"] = {
                    "origin": origin,
                    "axis": axis,
                    "angle": rotation,
                    "rescale": rescale,
                }
            else:
                raise SystemExit(f"{label} element has an unsupported rotation value: {element.get('name')}")
        for face_name, face in element.get("faces", {}).items():
            if face.get("texture") is None:
                continue
            if face.get("texture") != 0:
                raise SystemExit(f"{label} faces must use the base texture ({element.get('name')} {face_name})")
            uv = face.get("uv")
            if not isinstance(uv, list) or len(uv) != 4:
                raise SystemExit(f"Invalid {label} UV mapping on {element.get('name')} ({face_name})")
            item = {"uv": [uv[0] * 16.0 / base_uv_width, uv[1] * 16.0 / base_uv_height,
                           uv[2] * 16.0 / base_uv_width, uv[3] * 16.0 / base_uv_height], "texture": "#0"}
            if face.get("rotation") not in (None, 0): item["rotation"] = face["rotation"]
            if face.get("cullface"): item["cullface"] = face["cullface"]
            if face.get("tintindex") is not None: item["tintindex"] = face["tintindex"]
            output["faces"][face_name] = item
        if not output["faces"]:
            raise SystemExit(f"{label} element has no visible faces: {element.get('name')}")
        elements.append(output)
    lights = sum(1 for e in source["elements"] if e.get("name") == "light" and e.get("export", True))
    if len(elements) != expected_elements or lights != expected_lights:
        raise SystemExit(f"Expected {expected_elements} {label} cubes and {expected_lights} lights; found {len(elements)} and {lights}")
    bounds = (min(e["from"][0] for e in elements), max(e["to"][0] for e in elements),
              min(e["from"][1] for e in elements), max(e["to"][1] for e in elements),
              min(e["from"][2] for e in elements), max(e["to"][2] for e in elements))
    if bounds != expected_bounds:
        raise SystemExit(f"{label} geometry bounds changed: {bounds}")
    return {"credit": f"Generated from {source.get('name', label)}.bbmodel",
            "ambientocclusion": bool(source.get("ambientocclusion", True)),
            "textures": {"0": texture_id, "particle": "#0"}, "elements": elements}, base_texture, labpbr_texture


def convert_two_vodnoi_model(source, stypenka2_source):
    prepared = copy.deepcopy(source)
    rotated_elements = 0
    for element in prepared.get("elements", []):
        rotation = element.get("rotation")
        if rotation in (None, 0, 0.0, [0, 0, 0]):
            continue
        if rotation != [180, 0, 180]:
            raise SystemExit(f"Unexpected 2vodnoi Euler rotation on {element.get('name')}: {rotation}")
        element["rotation"] = 180
        element["rotation_axis"] = "y"
        rotated_elements += 1
    if rotated_elements != 64:
        raise SystemExit(f"Expected 64 mirrored 2vodnoi elements, found {rotated_elements}")
    model, base_texture, labpbr_texture = convert_auxiliary_model(
        prepared, "2vodnoi", ["texture", "texture"], 130, 50,
        (0, 5, -10, 16, 0, 16), STYPENKA2_TEXTURE_ID
    )
    if texture_bytes(base_texture, "2vodnoi base", (128, 128)) != texture_bytes(stypenka2_source["textures"][0], "stypenka2 base", (128, 128)):
        raise SystemExit("The 2vodnoi base texture must match stypenka2 byte-for-byte")
    if texture_bytes(labpbr_texture, "2vodnoi LabPBR", (128, 128)) != texture_bytes(stypenka2_source["textures"][1], "stypenka2 LabPBR", (128, 128)):
        raise SystemExit("The 2vodnoi LabPBR texture must match stypenka2 byte-for-byte")
    return model, base_texture, labpbr_texture


def convert_two_vodnoi_for_stairs_model(source, stypenka2_source):
    prepared = copy.deepcopy(source)
    rotated_elements = 0
    for element in prepared.get("elements", []):
        rotation = element.get("rotation")
        if rotation in (None, 0, 0.0, [0, 0, 0]):
            continue
        if rotation != [180, 0, 180]:
            raise SystemExit(f"Unexpected 2vodnoiforstairs Euler rotation on {element.get('name')}: {rotation}")
        element["rotation"] = 180
        element["rotation_axis"] = "y"
        rotated_elements += 1
    if rotated_elements != 37:
        raise SystemExit(f"Expected 37 mirrored 2vodnoiforstairs elements, found {rotated_elements}")
    model, base_texture, labpbr_texture = convert_auxiliary_model(
        prepared, "2vodnoiforstairs", ["texture", "texture"], 103, 41,
        (0, 5, -10, 16, 0, 16), STYPENKA2_TEXTURE_ID
    )
    if texture_bytes(base_texture, "2vodnoiforstairs base", (128, 128)) != texture_bytes(stypenka2_source["textures"][0], "stypenka2 base", (128, 128)):
        raise SystemExit("The 2vodnoiforstairs base texture must match stypenka2 byte-for-byte")
    if texture_bytes(labpbr_texture, "2vodnoiforstairs LabPBR", (128, 128)) != texture_bytes(stypenka2_source["textures"][1], "stypenka2 LabPBR", (128, 128)):
        raise SystemExit("The 2vodnoiforstairs LabPBR texture must match stypenka2 byte-for-byte")
    return model, base_texture, labpbr_texture


def crop_particle_texture(texture, crop_box):
    try:
        from PIL import Image
        import io
        image_data = base64.b64decode(texture["source"].split(",", 1)[1], validate=True)
        with Image.open(io.BytesIO(image_data)) as image:
            output = io.BytesIO()
            image.convert("RGBA").crop(crop_box).save(output, format="PNG")
            return output.getvalue()
    except Exception as error:
        raise SystemExit(f"Could not crop the original garland particle texture: {error}") from error


def make_garland_particles(output, source):
    base_texture = next(texture for texture in source["textures"] if texture.get("name") == "texture")
    wire_png = crop_particle_texture(base_texture, (0, 0, 64, 4))
    bulb_png = crop_particle_texture(base_texture, (84, 24, 88, 28))
    assets = output / "assets" / MOD_ID
    (assets / "textures" / "particle").mkdir(parents=True, exist_ok=True)
    (assets / "particles").mkdir(parents=True, exist_ok=True)
    (assets / "textures" / "particle" / "garland_wire.png").write_bytes(wire_png)
    (assets / "textures" / "particle" / "garland_bulb.png").write_bytes(bulb_png)
    write_json(assets / "particles" / "garland_wire.json", {"textures": [f"{MOD_ID}:garland_wire"]})
    write_json(assets / "particles" / "garland_bulb.json", {"textures": [f"{MOD_ID}:garland_bulb"]})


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

    faces = {}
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
        faces[face_name] = face_output
    if set(faces) != {"north", "east", "south", "west", "up", "down"}:
        raise SystemExit("The outer-corner cube must have all six textured faces")
    return {
        "credit": "Generated from the Blockbench project garland_outer_corner.bbmodel",
        "ambientocclusion": bool(source.get("ambientocclusion", True)),
        "textures": {"0": CORNER_TEXTURE_ID, "particle": "#0"},
        "elements": [{
            "from": element["from"],
            "to": element["to"],
            "light_emission": 0,
            "faces": faces,
        }],
    }, texture


def mirror_corner_model(model):
    mirrored_model = copy.deepcopy(model)
    mirrored_model["credit"] = "Generated from garland_outer_corner.bbmodel with the corner mirrored to the opposite side"
    for element in mirrored_model["elements"]:
        original_from = element["from"]
        original_to = element["to"]
        element["from"] = [original_from[0], original_from[1], 16.0 - original_to[2]]
        element["to"] = [original_to[0], original_to[1], 16.0 - original_from[2]]
        mirrored_faces = {}
        for face_name, original_face in element["faces"].items():
            face = copy.deepcopy(original_face)
            target_face = {"north": "south", "south": "north"}.get(face_name, face_name)
            uv = face["uv"]
            if face_name in ("east", "west"):
                face["uv"] = [uv[2], uv[1], uv[0], uv[3]]
            elif face_name in ("up", "down"):
                face["uv"] = [uv[0], uv[3], uv[2], uv[1]]
            mirrored_faces[target_face] = face
        element["faces"] = mirrored_faces
    return mirrored_model


def make_garland_blockstate():
    multipart = []
    for facing, rotation in (("east", 0), ("south", 90), ("west", 180), ("north", 270)):
        def apply(model, y_rotation=None):
            result = {"model": f"{MOD_ID}:block/{model}"}
            selected_rotation = rotation if y_rotation is None else y_rotation
            if selected_rotation:
                result["y"] = selected_rotation
            return result
        multipart.append({"when": {"facing": facing, "mode": "9"}, "apply": apply(DUAL_MODEL_ID)})
        for two_vodnoi_mode in ("10", "11"):
            multipart.append({"when": {"facing": facing, "mode": two_vodnoi_mode},
                              "apply": apply(TWO_VODNOI_MODEL_ID)})
        for two_vodnoi_stairs_mode, stairs_model in (
            ("12", TWO_VODNOI_FOR_STAIRS_MODEL_ID),
            ("14", TWO_VODNOI_FOR_STAIRS_MODEL_ID),
            ("13", TWO_VODNOI_FOR_STAIRS_REVERSED_MODEL_ID),
            ("15", TWO_VODNOI_FOR_STAIRS_REVERSED_MODEL_ID),
        ):
            multipart.append({"when": {"facing": facing, "mode": two_vodnoi_stairs_mode},
                              "apply": apply(stairs_model)})
        entries = [
            ({"mode": "0", "diagonal_pair": "true", "slab_support": "false", "trapdoor_support": "false", "pair_reversed": "false", "pair_up": "false"}, STYPENKA2_MODEL_ID),
            ({"mode": "0", "diagonal_pair": "true", "slab_support": "false", "trapdoor_support": "false", "pair_reversed": "true", "pair_up": "false"}, STYPENKA2_REVERSED_MODEL_ID),
            ({"mode": "0", "diagonal_pair": "true", "slab_support": "false", "trapdoor_support": "false", "pair_reversed": "false", "pair_up": "true"}, STYPENKA2_FORP_MODEL_ID),
            ({"mode": "0", "diagonal_pair": "true", "slab_support": "false", "trapdoor_support": "false", "pair_reversed": "true", "pair_up": "true"}, STYPENKA2_FORP_REVERSED_MODEL_ID),
            ({"mode": "0", "diagonal_pair": "false", "slab_support": "true", "pair_up": "false"}, OFFSET_8_MODEL_ID),
            ({"mode": "0", "diagonal_pair": "false", "slab_support": "false", "trapdoor_support": "true", "pair_up": "false"}, OFFSET_13_MODEL_ID),
            ({"mode": "0", "diagonal_pair": "false", "slab_support": "false", "trapdoor_support": "false", "stair_side": "true", "stair_reversed": "false", "pair_up": "false"}, STAIR_MODEL_ID),
            ({"mode": "0", "diagonal_pair": "false", "slab_support": "false", "trapdoor_support": "false", "stair_side": "true", "stair_reversed": "true", "pair_up": "false"}, STAIR_REVERSED_MODEL_ID),
            ({"mode": "0", "diagonal_pair": "false", "slab_support": "false", "trapdoor_support": "false", "stair_side": "true", "stair_reversed": "false", "pair_up": "true"}, STAIR_FORP_MODEL_ID),
            ({"mode": "0", "diagonal_pair": "false", "slab_support": "false", "trapdoor_support": "false", "stair_side": "true", "stair_reversed": "true", "pair_up": "true"}, STAIR_FORP_REVERSED_MODEL_ID),
            ({"mode": "0", "diagonal_pair": "false", "slab_support": "false", "trapdoor_support": "false", "stair_side": "false", "air_support": "true"}, AIR_MODEL_ID),
            ({"mode": "0", "diagonal_pair": "false", "slab_support": "false", "trapdoor_support": "false", "stair_side": "false", "air_support": "false", "pair_up": "false"}, BLOCK_ID),
            ({"mode": "1", "pair_up": "false"}, BLOCK_ID),
            ({"mode": "1", "diagonal_pair": "true", "pair_up": "true"}, BLOCK_ID),
            ({"mode": "2", "pair_up": "false"}, OFFSET_8_MODEL_ID),
            ({"mode": "2", "diagonal_pair": "true", "pair_up": "true"}, OFFSET_8_MODEL_ID),
            ({"mode": "3", "pair_up": "false"}, OFFSET_13_MODEL_ID),
            ({"mode": "3", "diagonal_pair": "true", "pair_up": "true"}, OFFSET_13_MODEL_ID),
            ({"mode": "4"}, AIR_MODEL_ID),
            ({"mode": "5", "pair_up": "false"}, STAIR_MODEL_ID),
            ({"mode": "6", "pair_up": "false"}, STAIR_REVERSED_MODEL_ID),
            ({"mode": "5", "pair_up": "true"}, STAIR_FORP_MODEL_ID),
            ({"mode": "6", "pair_up": "true"}, STAIR_FORP_REVERSED_MODEL_ID),
            ({"mode": "7", "pair_up": "false"}, STYPENKA2_MODEL_ID),
            ({"mode": "8", "pair_up": "false"}, STYPENKA2_REVERSED_MODEL_ID),
            ({"mode": "7", "pair_up": "true"}, STYPENKA2_FORP_MODEL_ID),
            ({"mode": "8", "pair_up": "true"}, STYPENKA2_FORP_REVERSED_MODEL_ID),
        ]
        for when, model in entries:
            multipart.append({"when": {"facing": facing, **when}, "apply": apply(model)})
        continuation_parent_variants = [
            ({"mode": "0", "diagonal_pair": "false", "slab_support": "false", "trapdoor_support": "false",
              "stair_side": "false", "air_support": "false", "pair_up": "true"}, CONTINUATION_SHORT_MODEL_ID),
            ({"mode": "0", "diagonal_pair": "false", "slab_support": "true", "pair_up": "true"},
             CONTINUATION_SHORT_OFFSET_8_MODEL_ID),
            ({"mode": "0", "diagonal_pair": "false", "slab_support": "false", "trapdoor_support": "true",
              "pair_up": "true"}, CONTINUATION_SHORT_OFFSET_13_MODEL_ID),
            ({"mode": "1", "diagonal_pair": "false", "pair_up": "true"}, CONTINUATION_SHORT_MODEL_ID),
            ({"mode": "2", "diagonal_pair": "false", "pair_up": "true"}, CONTINUATION_SHORT_OFFSET_8_MODEL_ID),
            ({"mode": "3", "diagonal_pair": "false", "pair_up": "true"}, CONTINUATION_SHORT_OFFSET_13_MODEL_ID),
        ]
        for when, model in continuation_parent_variants:
            multipart.append({"when": {"facing": facing, **when}, "apply": apply(model)})
        corner_variants = [
            ({"mode": "0", "diagonal_pair": "true", "slab_support": "false",
              "trapdoor_support": "false", "pair_reversed": "false"},
             CORNER_BLOCK_ID, CORNER_OFFSET_15_75_REVERSED_MODEL_ID),
            ({"mode": "0", "diagonal_pair": "true", "slab_support": "false",
              "trapdoor_support": "false", "pair_reversed": "true"},
             CORNER_OFFSET_15_75_MODEL_ID, CORNER_REVERSED_MODEL_ID),
            ({"mode": "0", "diagonal_pair": "false", "slab_support": "true"},
             CORNER_OFFSET_8_MODEL_ID, CORNER_OFFSET_8_REVERSED_MODEL_ID),
            ({"mode": "0", "diagonal_pair": "false", "slab_support": "false",
              "trapdoor_support": "true"},
             CORNER_OFFSET_13_MODEL_ID, CORNER_OFFSET_13_REVERSED_MODEL_ID),
            ({"mode": "0", "diagonal_pair": "false", "slab_support": "false",
              "trapdoor_support": "false", "stair_side": "true", "stair_reversed": "false"},
             CORNER_BLOCK_ID, CORNER_OFFSET_8_REVERSED_MODEL_ID),
            ({"mode": "0", "diagonal_pair": "false", "slab_support": "false",
              "trapdoor_support": "false", "stair_side": "true", "stair_reversed": "true"},
             CORNER_OFFSET_8_MODEL_ID, CORNER_REVERSED_MODEL_ID),
            ({"mode": "0", "diagonal_pair": "false", "slab_support": "false",
              "trapdoor_support": "false", "stair_side": "false", "air_support": "true"},
             CORNER_BLOCK_ID, CORNER_REVERSED_MODEL_ID),
            ({"mode": "0", "diagonal_pair": "false", "slab_support": "false",
              "trapdoor_support": "false", "stair_side": "false", "air_support": "false"},
             CORNER_BLOCK_ID, CORNER_REVERSED_MODEL_ID),
            ({"mode": "1"}, CORNER_BLOCK_ID, CORNER_REVERSED_MODEL_ID),
            ({"mode": "2"}, CORNER_OFFSET_8_MODEL_ID, CORNER_OFFSET_8_REVERSED_MODEL_ID),
            ({"mode": "3"}, CORNER_OFFSET_13_MODEL_ID, CORNER_OFFSET_13_REVERSED_MODEL_ID),
            ({"mode": "4"}, CORNER_BLOCK_ID, CORNER_REVERSED_MODEL_ID),
            ({"mode": "5"}, CORNER_BLOCK_ID, CORNER_OFFSET_8_REVERSED_MODEL_ID),
            ({"mode": "6"}, CORNER_OFFSET_8_MODEL_ID, CORNER_REVERSED_MODEL_ID),
            ({"mode": "7"}, CORNER_BLOCK_ID, CORNER_OFFSET_15_75_REVERSED_MODEL_ID),
            ({"mode": "8"}, CORNER_OFFSET_15_75_MODEL_ID, CORNER_REVERSED_MODEL_ID),
            ({"mode": "9"}, CORNER_BLOCK_ID, CORNER_REVERSED_MODEL_ID),
            ({"mode": "10"}, CORNER_BLOCK_ID, CORNER_REVERSED_MODEL_ID),
            ({"mode": "11"}, CORNER_BLOCK_ID, CORNER_REVERSED_MODEL_ID),
            ({"mode": "12"}, CORNER_BLOCK_ID, CORNER_REVERSED_MODEL_ID),
            ({"mode": "13"}, CORNER_BLOCK_ID, CORNER_REVERSED_MODEL_ID),
            ({"mode": "14"}, CORNER_BLOCK_ID, CORNER_REVERSED_MODEL_ID),
            ({"mode": "15"}, CORNER_BLOCK_ID, CORNER_REVERSED_MODEL_ID),
        ]
        for when, normal, reversed_model in corner_variants:
            multipart.extend([
                {"when": {"facing": facing, **when, "outer_corner": "true"}, "apply": apply(normal)},
                {"when": {"facing": facing, **when, "outer_corner_reversed": "true"}, "apply": apply(reversed_model)},
            ])
        for two_vodnoi_mode in ("10", "11", "12", "13", "14", "15"):
            multipart.extend([
                {"when": {"facing": facing, "mode": two_vodnoi_mode, "pair_up": "true"},
                 "apply": apply(CORNER_OFFSET_15_75_MODEL_ID)},
                {"when": {"facing": facing, "mode": two_vodnoi_mode, "pair_reversed": "true"},
                 "apply": apply(CORNER_OFFSET_15_75_REVERSED_MODEL_ID)},
            ])
        dual_corner_rotation = (rotation + 90) % 360
        multipart.extend([
            {"when": {"facing": facing, "mode": "9", "pair_up": "true"},
             "apply": apply(CORNER_BLOCK_ID, dual_corner_rotation)},
            {"when": {"facing": facing, "mode": "9", "pair_reversed": "true"},
             "apply": apply(CORNER_REVERSED_MODEL_ID, dual_corner_rotation)},
        ])
    for layers, model in enumerate((
        "snow_height2", "snow_height4", "snow_height6", "snow_height8",
        "snow_height10", "snow_height12", "snow_height14", "snow_block",
    ), start=1):
        multipart.append({
            "when": {"snow_layers": str(layers)},
            "apply": {"model": f"minecraft:block/{model}"},
        })
    return {"multipart": multipart}



def make_continuation_blockstate():
    variants = {}
    model_pairs = (
        (CONTINUATION_MODEL_ID, CONTINUATION_REAR_AIR_MODEL_ID),
        (CONTINUATION_OFFSET_8_MODEL_ID, CONTINUATION_REAR_AIR_OFFSET_8_MODEL_ID),
        (CONTINUATION_OFFSET_13_MODEL_ID, CONTINUATION_REAR_AIR_OFFSET_13_MODEL_ID),
        (STYPENKA_CONTINUATION_MODEL_ID, STYPENKA_CONTINUATION_REAR_AIR_MODEL_ID),
        (STYPENKA_CONTINUATION_REVERSED_MODEL_ID, STYPENKA_CONTINUATION_REAR_AIR_REVERSED_MODEL_ID),
        (STYPENKA2_CONTINUATION_MODEL_ID, STYPENKA2_CONTINUATION_REAR_AIR_MODEL_ID),
        (STYPENKA2_CONTINUATION_REVERSED_MODEL_ID, STYPENKA2_CONTINUATION_REAR_AIR_REVERSED_MODEL_ID),
    )
    for facing, rotation in (("east", 0), ("south", 90), ("west", 180), ("north", 270)):
        for offset, (normal_model, rear_air_model) in enumerate(model_pairs):
            for rear_air in (False, True):
                entry = {"model": f"{MOD_ID}:block/{rear_air_model if rear_air else normal_model}"}
                if rotation:
                    entry["y"] = rotation
                variants[f"facing={facing},offset={offset},rear_air={str(rear_air).lower()}"] = entry
    return {"variants": variants}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="assets-source/blockbench/oeoqf.bbmodel")
    parser.add_argument("--continuation-parent-model", default="assets-source/blockbench/oeoqfforp.bbmodel")
    parser.add_argument("--continuation-model", default="assets-source/blockbench/prodolzhenie.bbmodel")
    parser.add_argument("--continuation-rear-air-model", default="assets-source/blockbench/prodolzhenieinair.bbmodel")
    parser.add_argument("--corner-model", default="assets-source/blockbench/garland_outer_corner.bbmodel")
    parser.add_argument("--stair-model", default="assets-source/blockbench/stypenka.bbmodel")
    parser.add_argument("--stair-forp-model", default="assets-source/blockbench/stypenkaforp.bbmodel")
    parser.add_argument("--stair-continuation-model", default="assets-source/blockbench/stypenkaprodolzhenie.bbmodel")
    parser.add_argument("--stair-continuation-rear-air-model", default="assets-source/blockbench/stypenkaprodolzhenieinair.bbmodel")
    parser.add_argument("--stair2-model", default="assets-source/blockbench/stypenka2.bbmodel")
    parser.add_argument("--stair2-forp-model", default="assets-source/blockbench/stypenka2forp.bbmodel")
    parser.add_argument("--stair2-continuation-model", default="assets-source/blockbench/stypenka2prodolzhenie.bbmodel")
    parser.add_argument("--stair2-continuation-rear-air-model", default="assets-source/blockbench/stypenka2prodolzhenieinair.bbmodel")
    parser.add_argument("--air-model", default="assets-source/blockbench/garlandinair.bbmodel")
    parser.add_argument("--dual-model", default="assets-source/blockbench/stikblockov.bbmodel")
    parser.add_argument("--two-vodnoi-model", default="assets-source/blockbench/2vodnoi.bbmodel")
    parser.add_argument("--two-vodnoi-for-stairs-model", default="assets-source/blockbench/2vodnoiforstairs.bbmodel")
    parser.add_argument("--output", required=True, help="Generated resources root")
    args = parser.parse_args()

    source_path = Path(args.model)
    output = Path(args.output)
    try:
        source = json.loads(source_path.read_text(encoding="utf-8"))
    except Exception as error:
        raise SystemExit(f"Could not read Blockbench project {source_path}: {error}") from error

    model, base_texture, labpbr_texture = convert_model(source)
    short_parent_path = Path(args.continuation_parent_model)
    continuation_path = Path(args.continuation_model)
    try:
        short_parent_source = json.loads(short_parent_path.read_text(encoding="utf-8"))
        continuation_source = json.loads(continuation_path.read_text(encoding="utf-8"))
    except Exception as error:
        raise SystemExit(f"Could not read a garland continuation Blockbench project: {error}") from error
    validate_continuation_parent_source(source, short_parent_source)
    short_parent_model, short_base_texture, short_labpbr_texture = convert_model(
        short_parent_source, expected_elements=54, expected_lights=30, expected_y_bounds=(3.75, 16)
    )
    short_parent_model["display"] = make_garland_item_display(source.get("display"))
    if short_base_texture != base_texture or short_labpbr_texture != labpbr_texture:
        raise SystemExit("The continuation parent must reuse the original garland textures")
    continuation_model, continuation_base_texture, continuation_labpbr_texture = convert_auxiliary_model(
        continuation_source, "garland continuation", ["texture", "texture_s.png"], 92, 58,
        (0, 2, 2.75, 23.25, 0, 16), TEXTURE_ID
    )
    continuation_model["display"] = make_garland_item_display(
        source.get("display"), gui_translation=[1.0, -1.0, 0.0]
    )
    if texture_bytes(continuation_base_texture, "continuation base", (128, 128)) != texture_bytes(base_texture, "base", (128, 128)):
        raise SystemExit("The continuation Blockbench project must reuse the original base texture bytes")
    if texture_bytes(continuation_labpbr_texture, "continuation LabPBR", (128, 128)) != texture_bytes(labpbr_texture, "LabPBR", (128, 128)):
        raise SystemExit("The continuation Blockbench project must reuse the original LabPBR texture bytes")
    continuation_rear_air_source = json.loads(Path(args.continuation_rear_air_model).read_text(encoding="utf-8"))
    validate_rear_air_continuation_source(continuation_source, continuation_rear_air_source, "regular", 24)
    continuation_rear_air_model, _, _ = convert_auxiliary_model(
        continuation_rear_air_source, "regular rear-air garland continuation", ["texture", "texture_s.png"], 116, 82,
        (-1, 2, 2.75, 23.25, 0, 16), TEXTURE_ID
    )
    continuation_rear_air_model["display"] = continuation_model["display"]
    continuation_rear_air_offset_8 = offset_model_y(continuation_rear_air_model, 8, "rear-air continuation above a bottom slab")
    continuation_rear_air_offset_13 = offset_model_y(continuation_rear_air_model, 13, "rear-air continuation above a closed bottom trapdoor")
    short_parent_offset_8 = offset_model_y(short_parent_model, 8, "continuation parent above a bottom slab")
    short_parent_offset_13 = offset_model_y(short_parent_model, 13, "continuation parent above a closed bottom trapdoor")
    continuation_offset_8 = offset_model_y(continuation_model, 8, "continuation above a bottom slab")
    continuation_offset_13 = offset_model_y(continuation_model, 13, "continuation above a closed bottom trapdoor")
    dual_source_path = Path(args.dual_model)
    try:
        dual_source = json.loads(dual_source_path.read_text(encoding="utf-8"))
    except Exception as error:
        raise SystemExit(f"Could not read dual-mount Blockbench project {dual_source_path}: {error}") from error
    dual_model = convert_dual_mount_model(dual_source, source)
    offset_8_model = offset_model_y(model, 8, "lower half-block and lower stair face")
    offset_13_model = offset_model_y(model, 13, "closed bottom trapdoor")
    base_png = texture_bytes(base_texture, "base", (128, 128))
    labpbr_png = texture_bytes(labpbr_texture, "LabPBR", (128, 128))

    stair_source_path = Path(args.stair_model)
    stair_forp_source_path = Path(args.stair_forp_model)
    try:
        stair_source = json.loads(stair_source_path.read_text(encoding="utf-8"))
        stair_forp_source = json.loads(stair_forp_source_path.read_text(encoding="utf-8"))
    except Exception as error:
        raise SystemExit(f"Could not read a stypenka Blockbench project: {error}") from error
    stair_model, stair_base_texture, stair_labpbr_texture = convert_stair_model(stair_source)
    stair_reversed_model = reverse_stair_model(stair_model)
    stair_base_png = texture_bytes(stair_base_texture, "stypenka base", (128, 128))
    stair_labpbr_png = texture_bytes(stair_labpbr_texture, "stypenka LabPBR", (128, 128))
    validate_stypenka_forp_source(stair_source, stair_forp_source)
    stair_forp_model, stair_forp_base_texture, stair_forp_labpbr_texture = convert_stair_model(
        stair_forp_source, expected_elements=59, expected_lights=22, expected_min_y=1
    )
    stair_forp_reversed_model = reverse_stair_model(stair_forp_model)
    stair_forp_reversed_model["credit"] = "Generated from stypenkaforp.bbmodel with the downhill direction mirrored"
    if texture_bytes(stair_forp_base_texture, "stypenkaforp base", (128, 128)) != stair_base_png or texture_bytes(stair_forp_labpbr_texture, "stypenkaforp LabPBR", (128, 128)) != stair_labpbr_png:
        raise SystemExit("The shortened stypenka parent must reuse both full stypenka texture maps byte-for-byte")
    stair_continuation_source_path = Path(args.stair_continuation_model)
    try:
        stair_continuation_source = json.loads(stair_continuation_source_path.read_text(encoding="utf-8"))
    except Exception as error:
        raise SystemExit(f"Could not read the stypenka continuation Blockbench project: {error}") from error
    stair_continuation_model, stair_continuation_base_texture, stair_continuation_labpbr_texture = convert_auxiliary_model(
        stair_continuation_source, "stypenka continuation", ["texture", "texture"], 117, 77,
        (0, 2, 0, 18.5, 0, 17), STAIR_TEXTURE_ID
    )
    stair_continuation_reversed_model = reverse_stair_model(stair_continuation_model)
    stair_continuation_reversed_model["credit"] = "Generated from stypenkaprodolzhenie.bbmodel with the downhill direction mirrored"
    stair_continuation_base_png = texture_bytes(stair_continuation_base_texture, "stypenka continuation base", (128, 128))
    stair_continuation_labpbr_png = texture_bytes(stair_continuation_labpbr_texture, "stypenka continuation LabPBR", (128, 128))
    if stair_continuation_base_png != stair_base_png or stair_continuation_labpbr_png != stair_labpbr_png:
        raise SystemExit("The stypenka continuation model must reuse the replacement stypenka base and LabPBR textures byte-for-byte")
    stair_continuation_rear_air_source = json.loads(Path(args.stair_continuation_rear_air_model).read_text(encoding="utf-8"))
    validate_rear_air_continuation_source(stair_continuation_source, stair_continuation_rear_air_source, "stypenka", 29)
    stair_continuation_rear_air_model, _, _ = convert_auxiliary_model(
        stair_continuation_rear_air_source, "stypenka rear-air continuation", ["texture", "texture"], 146, 106,
        (-1, 2, 0, 18.5, 0, 17), STAIR_TEXTURE_ID
    )
    stair_continuation_rear_air_reversed_model = reverse_stair_model(stair_continuation_rear_air_model)
    stair_continuation_rear_air_reversed_model["credit"] = "Generated from stypenkaprodolzhenieinair.bbmodel with the downhill direction mirrored"
    stair2_source = json.loads(Path(args.stair2_model).read_text(encoding="utf-8"))
    stair2_model, stair2_base_texture, stair2_labpbr_texture = convert_auxiliary_model(
        stair2_source, "stypenka2", ["texture", "texture"], 85, 37,
        (0, 2, -10, 16, 0, 16), STYPENKA2_TEXTURE_ID
    )
    stair2_forp_source = json.loads(Path(args.stair2_forp_model).read_text(encoding="utf-8"))
    validate_stypenka2_forp_source(stair2_source, stair2_forp_source)
    stair2_forp_model, stair2_forp_base_texture, stair2_forp_labpbr_texture = convert_auxiliary_model(
        stair2_forp_source, "stypenka2forp", ["texture", "texture"], 81, 33,
        (0, 2, -9, 16, 0, 16), STYPENKA2_TEXTURE_ID
    )
    stair2_forp_reversed_model = reverse_stair_model(stair2_forp_model)
    stair2_forp_reversed_model["credit"] = "Generated from stypenka2forp.bbmodel with the downhill direction mirrored"
    stair2_base_png = texture_bytes(stair2_base_texture, "stypenka2 base", (128, 128))
    stair2_labpbr_png = texture_bytes(stair2_labpbr_texture, "stypenka2 LabPBR", (128, 128))
    if (texture_bytes(stair2_forp_base_texture, "stypenka2forp base", (128, 128)) != stair2_base_png
        or texture_bytes(stair2_forp_labpbr_texture, "stypenka2forp LabPBR", (128, 128)) != stair2_labpbr_png):
        raise SystemExit("The shortened stypenka2 parent must reuse both full stypenka2 texture maps byte-for-byte")
    stair2_continuation_source = json.loads(Path(args.stair2_continuation_model).read_text(encoding="utf-8"))
    stair2_continuation_model, stair2_continuation_base_texture, stair2_continuation_labpbr_texture = convert_auxiliary_model(
        stair2_continuation_source, "stypenka2 continuation", ["texture", "texture"], 119, 73,
        (-0.5, 2, -10, 17.5, 0.25, 16), STYPENKA2_TEXTURE_ID
    )
    stair2_continuation_reversed_model = reverse_stair_model(stair2_continuation_model)
    stair2_continuation_reversed_model["credit"] = "Generated from stypenka2prodolzhenie.bbmodel with the downhill direction mirrored"
    if (texture_bytes(stair2_continuation_base_texture, "stypenka2 continuation base", (128, 128)) != stair2_base_png
        or texture_bytes(stair2_continuation_labpbr_texture, "stypenka2 continuation LabPBR", (128, 128)) != stair2_labpbr_png):
        raise SystemExit("The stypenka2 continuation model must reuse both full stypenka2 texture maps byte-for-byte")
    stair2_continuation_rear_air_source = json.loads(Path(args.stair2_continuation_rear_air_model).read_text(encoding="utf-8"))
    validate_rear_air_continuation_source(stair2_continuation_source, stair2_continuation_rear_air_source, "stypenka2", 26)
    stair2_continuation_rear_air_model, _, _ = convert_auxiliary_model(
        stair2_continuation_rear_air_source, "stypenka2 rear-air continuation", ["texture", "texture"], 145, 99,
        (-1, 2, -10, 17.5, 0.25, 16), STYPENKA2_TEXTURE_ID
    )
    stair2_continuation_rear_air_reversed_model = reverse_stair_model(stair2_continuation_rear_air_model)
    stair2_continuation_rear_air_reversed_model["credit"] = "Generated from stypenka2prodolzhenieinair.bbmodel with the downhill direction mirrored"
    two_vodnoi_source = json.loads(Path(args.two_vodnoi_model).read_text(encoding="utf-8"))
    two_vodnoi_model, _, _ = convert_two_vodnoi_model(two_vodnoi_source, stair2_source)
    two_vodnoi_for_stairs_source = json.loads(Path(args.two_vodnoi_for_stairs_model).read_text(encoding="utf-8"))
    two_vodnoi_for_stairs_model, _, _ = convert_two_vodnoi_for_stairs_model(two_vodnoi_for_stairs_source, stair2_source)
    two_vodnoi_for_stairs_reversed_model = reverse_stair_model(two_vodnoi_for_stairs_model)
    stair2_reversed_model = reverse_stair_model(stair2_model)
    air_source = json.loads(Path(args.air_model).read_text(encoding="utf-8"))
    air_model, air_base_texture, air_labpbr_texture = convert_auxiliary_model(
        air_source, "garlandinair", ["texture", "texture_s.png"], 70, 46,
        (-1, 2, 2.75, 16, 0, 16), AIR_TEXTURE_ID
    )
    air_base_png = texture_bytes(air_base_texture, "garlandinair base", (128, 128))
    air_labpbr_png = texture_bytes(air_labpbr_texture, "garlandinair LabPBR", (128, 128))

    make_garland_particles(output, source)

    corner_source_path = Path(args.corner_model)
    try:
        corner_source = json.loads(corner_source_path.read_text(encoding="utf-8"))
    except Exception as error:
        raise SystemExit(f"Could not read outer-corner Blockbench project {corner_source_path}: {error}") from error
    corner_model, corner_texture = convert_corner_model(corner_source)
    corner_reversed_model = mirror_corner_model(corner_model)
    corner_offset_8_model = offset_model_y(corner_model, 8, "lower corner")
    corner_offset_8_reversed_model = mirror_corner_model(corner_offset_8_model)
    corner_offset_13_model = offset_model_y(corner_model, 13, "trapdoor-height corner")
    corner_offset_13_reversed_model = mirror_corner_model(corner_offset_13_model)
    corner_offset_15_75_model = offset_model_y(corner_model, 15.75, "lower stypenka2 endpoint")
    corner_offset_15_75_reversed_model = mirror_corner_model(corner_offset_15_75_model)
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
    (texture_dir / f"{STAIR_MODEL_ID}.png").write_bytes(stair_base_png)
    (texture_dir / f"{STAIR_MODEL_ID}_s.png").write_bytes(stair_labpbr_png)
    (texture_dir / f"{AIR_MODEL_ID}.png").write_bytes(air_base_png)
    (texture_dir / f"{AIR_MODEL_ID}_s.png").write_bytes(air_labpbr_png)
    (texture_dir / f"{STYPENKA2_MODEL_ID}.png").write_bytes(stair2_base_png)
    (texture_dir / f"{STYPENKA2_MODEL_ID}_s.png").write_bytes(stair2_labpbr_png)
    (texture_dir / f"{CORNER_BLOCK_ID}.png").write_bytes(corner_png)
    write_json(assets / "models" / "block" / f"{DUAL_MODEL_ID}.json", dual_model)
    write_json(assets / "models" / "block" / f"{TWO_VODNOI_MODEL_ID}.json", two_vodnoi_model)
    write_json(assets / "models" / "block" / f"{TWO_VODNOI_FOR_STAIRS_MODEL_ID}.json", two_vodnoi_for_stairs_model)
    write_json(assets / "models" / "block" / f"{TWO_VODNOI_FOR_STAIRS_REVERSED_MODEL_ID}.json", two_vodnoi_for_stairs_reversed_model)
    write_json(assets / "models" / "block" / f"{BLOCK_ID}.json", model)
    write_json(assets / "models" / "block" / f"{CONTINUATION_SHORT_MODEL_ID}.json", short_parent_model)
    write_json(assets / "models" / "block" / f"{CONTINUATION_SHORT_OFFSET_8_MODEL_ID}.json", short_parent_offset_8)
    write_json(assets / "models" / "block" / f"{CONTINUATION_SHORT_OFFSET_13_MODEL_ID}.json", short_parent_offset_13)
    write_json(assets / "models" / "block" / f"{CONTINUATION_MODEL_ID}.json", continuation_model)
    write_json(assets / "models" / "block" / f"{CONTINUATION_OFFSET_8_MODEL_ID}.json", continuation_offset_8)
    write_json(assets / "models" / "block" / f"{CONTINUATION_OFFSET_13_MODEL_ID}.json", continuation_offset_13)
    write_json(assets / "models" / "block" / f"{CONTINUATION_REAR_AIR_MODEL_ID}.json", continuation_rear_air_model)
    write_json(assets / "models" / "block" / f"{CONTINUATION_REAR_AIR_OFFSET_8_MODEL_ID}.json", continuation_rear_air_offset_8)
    write_json(assets / "models" / "block" / f"{CONTINUATION_REAR_AIR_OFFSET_13_MODEL_ID}.json", continuation_rear_air_offset_13)
    write_json(assets / "blockstates" / f"{CONTINUATION_BLOCK_ID}.json", make_continuation_blockstate())
    write_json(assets / "models" / "block" / f"{STAIR_MODEL_ID}.json", stair_model)
    write_json(assets / "models" / "block" / f"{STAIR_REVERSED_MODEL_ID}.json", stair_reversed_model)
    write_json(assets / "models" / "block" / f"{STAIR_FORP_MODEL_ID}.json", stair_forp_model)
    write_json(assets / "models" / "block" / f"{STAIR_FORP_REVERSED_MODEL_ID}.json", stair_forp_reversed_model)
    write_json(assets / "models" / "block" / f"{STYPENKA_CONTINUATION_MODEL_ID}.json", stair_continuation_model)
    write_json(assets / "models" / "block" / f"{STYPENKA_CONTINUATION_REVERSED_MODEL_ID}.json", stair_continuation_reversed_model)
    write_json(assets / "models" / "block" / f"{STYPENKA_CONTINUATION_REAR_AIR_MODEL_ID}.json", stair_continuation_rear_air_model)
    write_json(assets / "models" / "block" / f"{STYPENKA_CONTINUATION_REAR_AIR_REVERSED_MODEL_ID}.json", stair_continuation_rear_air_reversed_model)
    write_json(assets / "models" / "block" / f"{AIR_MODEL_ID}.json", air_model)
    write_json(assets / "models" / "block" / f"{STYPENKA2_MODEL_ID}.json", stair2_model)
    write_json(assets / "models" / "block" / f"{STYPENKA2_REVERSED_MODEL_ID}.json", stair2_reversed_model)
    write_json(assets / "models" / "block" / f"{STYPENKA2_FORP_MODEL_ID}.json", stair2_forp_model)
    write_json(assets / "models" / "block" / f"{STYPENKA2_FORP_REVERSED_MODEL_ID}.json", stair2_forp_reversed_model)
    write_json(assets / "models" / "block" / f"{STYPENKA2_CONTINUATION_MODEL_ID}.json", stair2_continuation_model)
    write_json(assets / "models" / "block" / f"{STYPENKA2_CONTINUATION_REVERSED_MODEL_ID}.json", stair2_continuation_reversed_model)
    write_json(assets / "models" / "block" / f"{STYPENKA2_CONTINUATION_REAR_AIR_MODEL_ID}.json", stair2_continuation_rear_air_model)
    write_json(assets / "models" / "block" / f"{STYPENKA2_CONTINUATION_REAR_AIR_REVERSED_MODEL_ID}.json", stair2_continuation_rear_air_reversed_model)
    write_json(assets / "models" / "block" / f"{CORNER_BLOCK_ID}.json", corner_model)
    write_json(assets / "models" / "block" / f"{CORNER_REVERSED_MODEL_ID}.json", corner_reversed_model)
    write_json(assets / "models" / "block" / f"{OFFSET_8_MODEL_ID}.json", offset_8_model)
    write_json(assets / "models" / "block" / f"{OFFSET_13_MODEL_ID}.json", offset_13_model)
    write_json(assets / "models" / "block" / f"{CORNER_OFFSET_8_MODEL_ID}.json", corner_offset_8_model)
    write_json(assets / "models" / "block" / f"{CORNER_OFFSET_8_REVERSED_MODEL_ID}.json", corner_offset_8_reversed_model)
    write_json(assets / "models" / "block" / f"{CORNER_OFFSET_13_MODEL_ID}.json", corner_offset_13_model)
    write_json(assets / "models" / "block" / f"{CORNER_OFFSET_13_REVERSED_MODEL_ID}.json", corner_offset_13_reversed_model)
    write_json(assets / "models" / "block" / f"{CORNER_OFFSET_15_75_MODEL_ID}.json", corner_offset_15_75_model)
    write_json(assets / "models" / "block" / f"{CORNER_OFFSET_15_75_REVERSED_MODEL_ID}.json", corner_offset_15_75_reversed_model)
    write_json(assets / "blockstates" / f"{BLOCK_ID}.json", make_garland_blockstate())

    item_definition = {
        "model": {
            "type": "minecraft:model",
            "model": f"{MOD_ID}:block/{BLOCK_ID}",
        }
    }
    write_json(assets / "items" / f"{BLOCK_ID}.json", item_definition)
    continuation_item_definition = {
        "model": {
            "type": "minecraft:model",
            "model": f"{MOD_ID}:block/{CONTINUATION_MODEL_ID}",
        }
    }
    write_json(assets / "items" / f"{CONTINUATION_BLOCK_ID}.json", continuation_item_definition)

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
    continuation_loot_table = copy.deepcopy(loot_table)
    continuation_loot_table["pools"][0]["entries"][0]["name"] = f"{MOD_ID}:{CONTINUATION_BLOCK_ID}"
    write_json(data / "loot_table" / "blocks" / f"{CONTINUATION_BLOCK_ID}.json", continuation_loot_table)

    recipe = {
        "type": "minecraft:crafting_shaped",
        "category": "building",
        "pattern": ["III", "G G"],
        "key": {
            "I": "minecraft:iron_ingot",
            "G": "minecraft:glass",
        },
        "result": {
            "id": f"{MOD_ID}:{BLOCK_ID}",
            "count": 16,
        },
    }
    write_json(data / "recipe" / f"{BLOCK_ID}.json", recipe)

    print(
        f"Generated {BLOCK_ID}: {len(model['elements'])} main cubes, {len(stair_model['elements'])} stair-side cubes plus 8px/13px lowered models, "
        "35/26 emissive cubes at level 15, base and LabPBR textures for both variants, "
        "four horizontal player-facing orientations, both downhill directions, conditional outer-corner geometry, eight snow-layer overlays, "
        "particle texture, angled inventory display, block item and loot table"
    )


if __name__ == "__main__":
    main()
