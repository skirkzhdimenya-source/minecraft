import argparse
import json
from pathlib import Path

from generate_shulker_assets import MOD_ID, SHULKERS


DIRECTIONS = ("down", "up", "north", "south", "west", "east")
REQUIRED_COMPONENTS = {
    "minecraft:custom_name",
    "minecraft:container",
    "minecraft:lock",
    "minecraft:container_loot",
}


def load_json(path):
    if not path.is_file():
        raise SystemExit(f"Missing generated JSON file: {path}")
    try:
        with path.open(encoding="utf-8") as file:
            return json.load(file)
    except json.JSONDecodeError as error:
        raise SystemExit(f"Invalid JSON in {path}: {error}") from error


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def validate_sodium_custom_cube():
    model_path = Path(__file__).resolve().parents[1] / "src/main/java/com/den919191/christmasleaves/ChristmasShulkerBoxModel.java"
    source = model_path.read_text(encoding="utf-8")

    require(
        "private abstract static class CemCube extends ModelPart.Cube" in source,
        "CEM cubes must share a Sodium-safe ModelPart.Cube subclass",
    )
    require(
        "private static final class CemFaceCube extends CemCube" in source
        and "private static final class CemTexturedCube extends CemCube" in source,
        "Both custom-UV faces and texture-offset ribbons must use the shared CEM cube path",
    )
    require(
        "public void compile(" in source and "for (ModelPart.Polygon polygon : this.polygons)" in source,
        "CemCube must render its actual ModelPart polygons instead of Sodium's constructor snapshot",
    )
    require(
        "pose.transformNormal(polygon.normal(), scratch)" in source
        and "builder.addVertex(" in source,
        "CemCube compile() must emit transformed positions, normals, light, overlay and UVs",
    )
    require(
        "result.add(new CemFaceCube(" in source,
        "Custom CEM faces are not being created with the Sodium-safe cube subclass",
    )
    ribbon_method = source.split("private static ModelPart ribbonPart(", 1)[1].split(
        "private static List<ModelPart.Cube> customBox(", 1
    )[0]
    require(
        "new CemTexturedCube(" in ribbon_method,
        "CEM ribbon boxes must use the same Sodium-safe compile path as the body and lid",
    )
    textured_cube = source.split("private static final class CemTexturedCube", 1)[1].split(
        "private static ModelPart.Vertex vertex", 1
    )[0]
    require(
        textured_cube.count("this.polygons[") == 6,
        "CEM texture-offset ribbon cubes must explicitly build all six EMF-compatible polygons",
    )
    require(
        "u0, v1u, u1, v2u, 64.0F, 64.0F, false, Direction.WEST" in textured_cube,
        "CEM ribbon west-face UVs must retain the EMF texture-offset range and orientation",
    )
    for vertex_order in (
        "new ModelPart.Vertex[]{v5, v4, v0, v1}",
        "new ModelPart.Vertex[]{v2, v3, v7, v6}",
        "new ModelPart.Vertex[]{v0, v4, v7, v3}",
        "new ModelPart.Vertex[]{v1, v0, v3, v2}",
        "new ModelPart.Vertex[]{v5, v1, v2, v6}",
        "new ModelPart.Vertex[]{v4, v5, v6, v7}",
    ):
        require(
            vertex_order in textured_cube,
            f"CEM texture-offset ribbon face does not match EMF vertex order: {vertex_order}",
        )


def validate_shulker_box_root_pivots():
    model_path = Path(__file__).resolve().parents[1] / "src/main/java/com/den919191/christmasleaves/ChristmasShulkerBoxModel.java"
    renderer_path = Path(__file__).resolve().parents[1] / "src/main/java/com/den919191/christmasleaves/ChristmasShulkerBoxRenderer.java"
    source = model_path.read_text(encoding="utf-8")
    renderer = renderer_path.read_text(encoding="utf-8")

    required = (
        "this.root().getChild(\"base\").setPos(0.0F, 24.0F, 0.0F);",
        "this.lid.setPos(0.0F, 24.0F - open * 8.0F, 0.0F);",
        "base.setPos(0.0F, 24.0F, 0.0F);",
        "lid.setPos(0.0F, 24.0F, 0.0F);",
        "super.setupAnim(progress);",
    )
    for statement in required:
        require(statement in source, f"Shulker-box model does not match vanilla SHULKER_BOX pivots: {statement}")

    require(
        "ShulkerBoxRenderer.modelTransform(state.direction)" in renderer,
        "Shulker-box renderer must preserve the vanilla model transform",
    )


def validate_cem_bow_transforms():
    model_path = Path(__file__).resolve().parents[1] / "src/main/java/com/den919191/christmasleaves/ChristmasShulkerBoxModel.java"
    source = model_path.read_text(encoding="utf-8")

    expected = (
        'setBowPose("bow1", 0.0F, -17.0F, 3.0F, 20.0F, 0.0F, 0.0F);',
        'setBowPose("bow2", -3.0F, -17.0F, 0.0F, 20.0F, -90.0F, 0.0F);',
        'setBowPose("bow3", 0.0F, -17.0F, -3.0F, -160.0F, 0.0F, 180.0F);',
        'setBowPose("bow4", 3.0F, -17.0F, 0.0F, 0.0F, 90.0F, -20.0F);',
    )
    for transform in expected:
        require(transform in source, f"CEM bow transform does not match shulker_box.jem: {transform}")


def validate_cem_geometry():
    model_path = Path(__file__).resolve().parents[1] / "src/main/java/com/den919191/christmasleaves/ChristmasShulkerBoxModel.java"
    source = model_path.read_text(encoding="utf-8")

    expected_faces = {
        "UP": ("DOWN", "v0, v1, v5, v4"),
        "DOWN": ("UP", "v7, v6, v2, v3"),
        "WEST": ("EAST", "v5, v1, v2, v6"),
        "NORTH": ("NORTH", "v1, v0, v3, v2"),
        "EAST": ("WEST", "v0, v4, v7, v3"),
        "SOUTH": ("SOUTH", "v4, v5, v6, v7"),
    }

    face_method = source.split("private static ModelPart.Vertex[] faceVertices(", 1)[1].split(
        "private static Map<Direction, float[]> uv(", 1
    )[0]
    render_method = source.split("private static Direction renderFace(", 1)[1].split(
        "private static ModelPart.Vertex[] faceVertices(", 1
    )[0]

    for cem_face, (render_face, vertices) in expected_faces.items():
        expected_vertex_case = f"case {cem_face} -> new ModelPart.Vertex[]{{{vertices}}};"
        require(
            expected_vertex_case in face_method,
            f"CEM {cem_face} face does not use the EMF vertex order",
        )
        expected_render_case = f"case {cem_face} -> Direction.{render_face};"
        if cem_face in ("UP", "DOWN", "WEST", "EAST"):
            require(
                expected_render_case in render_method,
                f"CEM {cem_face} face is not mapped to the EMF polygon direction",
            )
        else:
            require(
                "default -> cemFace;" in render_method,
                f"CEM {cem_face} face must retain its vanilla direction",
            )


def validate(assets):
    validate_cem_geometry()
    validate_cem_bow_transforms()
    validate_shulker_box_root_pivots()
    validate_sodium_custom_cube()
    custom_ids = [f"{MOD_ID}:christmas_{vanilla_id}" for vanilla_id, _, _ in SHULKERS]
    expected_sprites = {
        sprite
        for _, texture_id, _ in SHULKERS
        for sprite in (
            f"{MOD_ID}:entity/shulker/{texture_id}",
            f"{MOD_ID}:entity/shulker/{texture_id}2",
        )
    }

    for vanilla_id, texture_id, _ in SHULKERS:
        item_id = f"christmas_{vanilla_id}"
        entity_texture = assets / MOD_ID / "textures/entity/shulker" / f"{texture_id}.png"
        alternate_texture = assets / MOD_ID / "textures/entity/shulker" / f"{texture_id}2.png"
        particle_texture = assets / MOD_ID / "textures/block" / f"{item_id}.png"
        for texture in (entity_texture, alternate_texture, particle_texture):
            require(
                texture.is_file() and texture.stat().st_size > 8
                and texture.read_bytes().startswith(bytes.fromhex("89504e470d0a1a0a")),
                f"Missing or invalid PNG: {texture}",
            )
        require(
            particle_texture.read_bytes() == alternate_texture.read_bytes(),
            f"Block particle texture does not match the selected Random Entities variant: {item_id}",
        )

        item_definition = load_json(assets / MOD_ID / "items" / f"{item_id}.json")
        item_model = item_definition.get("model", {})
        require(
            item_model.get("type") == "minecraft:model"
            and item_model.get("model") == f"{MOD_ID}:item/{item_id}",
            f"Incorrect 3D item-model definition for {item_id}",
        )
        baked_item_model = load_json(assets / MOD_ID / "models/item" / f"{item_id}.json")
        require(
            len(baked_item_model.get("elements", [])) >= 6
            and baked_item_model.get("textures", {}).get("all") == f"{MOD_ID}:item/{item_id}",
            f"Gift item model is missing the 3D body, lid, bow parts or texture for {item_id}",
        )
        item_texture = assets / MOD_ID / "textures/item" / f"{item_id}.png"
        require(
            item_texture.is_file() and item_texture.read_bytes().startswith(bytes.fromhex("89504e470d0a1a0a")),
            f"Missing custom 3D item texture for {item_id}",
        )
        for element in baked_item_model.get("elements", []):
            for face_name, face in element.get("faces", {}).items():
                uv = face.get("uv")
                require(
                    isinstance(uv, list) and len(uv) == 4
                    and all(isinstance(value, (int, float)) and 0 <= value <= 16 for value in uv),
                    f"Out-of-range item UV for {item_id} face {face_name}: {uv}",
                )

        blockstate = load_json(assets / MOD_ID / "blockstates" / f"{item_id}.json")
        variants = blockstate.get("variants", {})
        require(
            set(variants) == {f"facing={direction}" for direction in DIRECTIONS}
            and all(value.get("model") == f"{MOD_ID}:block/{item_id}" for value in variants.values()),
            f"Incorrect facing variants for {item_id}",
        )

        block_model = load_json(assets / MOD_ID / "models/block" / f"{item_id}.json")
        require(
            block_model.get("parent") == "minecraft:block/block"
            and block_model.get("textures", {}).get("particle") == f"{MOD_ID}:block/{item_id}",
            f"Incorrect block model for {item_id}",
        )

        loot_table = load_json(assets.parent / "data" / MOD_ID / "loot_table/blocks" / f"{item_id}.json")
        entries = [
            entry
            for pool in loot_table.get("pools", [])
            for entry in pool.get("entries", [])
        ]
        matching_entries = [
            entry for entry in entries
            if entry.get("name") == f"{MOD_ID}:{item_id}"
        ]
        require(bool(matching_entries), f"Missing custom loot entry for {item_id}")
        modifier = matching_entries[0].get("modifier", {})
        require(
            modifier.get("type") == "minecraft:copy_components"
            and modifier.get("source") == "block_entity"
            and REQUIRED_COMPONENTS.issubset(set(modifier.get("include", []))),
            f"Loot table does not preserve all required shulker components: {item_id}",
        )

    atlas_path = assets / "minecraft/atlases/shulker_boxes.json"
    atlas = load_json(atlas_path)
    sources = atlas.get("sources", [])
    has_vanilla_directory = any(
        source.get("type") == "minecraft:directory"
        and source.get("source") == "entity/shulker"
        and source.get("prefix") == "entity/shulker/"
        for source in sources
        if isinstance(source, dict)
    )
    actual_sprites = {
        source.get("sprite") or source.get("resource")
        for source in sources
        if isinstance(source, dict)
    }
    require(has_vanilla_directory, "Vanilla shulker texture directory source is missing from the atlas")
    require(expected_sprites.issubset(actual_sprites), "One or more custom shulker sprites are missing from the atlas")

    for tag_type in ("block", "item"):
        tag = load_json(assets.parent / "data/minecraft/tags" / tag_type / "shulker_boxes.json")
        values = set(tag.get("values", []))
        require(
            tag.get("replace") is False and set(custom_ids).issubset(values),
            f"Custom shulker IDs are missing from the minecraft:{tag_type}/shulker_boxes tag",
        )

    for language in ("en_us", "ru_ru"):
        translations = load_json(assets / MOD_ID / "lang" / f"{language}.json")
        missing = [
            f"block.{MOD_ID}.christmas_{vanilla_id}"
            for vanilla_id, _, _ in SHULKERS
            if not isinstance(translations.get(f"block.{MOD_ID}.christmas_{vanilla_id}"), str)
            or not translations.get(f"block.{MOD_ID}.christmas_{vanilla_id}").strip()
        ]
        require(not missing, f"Missing {language} translations: {', '.join(missing)}")

    require(len(custom_ids) == len(set(custom_ids)), "Duplicate custom shulker IDs in generator configuration")
    print(
        f"Validated {len(SHULKERS)} shulker copies: textures, item definitions, "
        "blockstates, models, loot tables, atlas, tags and translations"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--assets", required=True, help="Path to generated resources/assets")
    args = parser.parse_args()
    validate(Path(args.assets))


if __name__ == "__main__":
    main()
