import argparse
import json
import runpy
import zipfile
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
        "private static final class CemFaceCube extends ModelPart.Cube" in source,
        "Custom CEM faces must use CemFaceCube rather than mutating vanilla Cube polygons",
    )
    require(
        "public void compile(" in source and "for (ModelPart.Polygon polygon : this.polygons)" in source,
        "CemFaceCube must override compile() and render its actual custom polygons",
    )
    require(
        "pose.transformNormal(polygon.normal(), scratch)" in source
        and ("builder.addVertex(" in source or "vertexConsumer.addVertex(" in source),
        "CemFaceCube compile() must emit transformed positions, normals, light, overlay and UVs",
    )
    require(
        "result.add(new CemFaceCube(" in source,
        "Custom CEM faces are not being created with the Sodium-compatible cube subclass",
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
        "WEST": ("EAST", "v0, v4, v7, v3"),
        "NORTH": ("NORTH", "v1, v0, v3, v2"),
        "EAST": ("WEST", "v5, v1, v2, v6"),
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


def validate(assets, pack):
    validate_cem_geometry()
    validate_cem_bow_transforms()
    validate_shulker_box_root_pivots()
    validate_sodium_custom_cube()

    texture_prefix = "assets/minecraft/textures/entity/shulker/"
    expected_source_files = {
        f"{texture_prefix}{texture_id}.png"
        for _, texture_id, _ in SHULKERS
    }
    texture_directory = assets / MOD_ID / "textures/entity/shulker"
    expected_texture_files = {Path(name).name for name in expected_source_files}
    actual_texture_files = {
        path.name for path in texture_directory.glob("*.png") if path.is_file()
    }
    require(
        actual_texture_files == expected_texture_files,
        "Embedded shulker texture files do not exactly match the 17 PNG files from the pack",
    )

    with zipfile.ZipFile(pack) as archive:
        source_files = {
            name for name in archive.namelist()
            if name.startswith(texture_prefix) and name.lower().endswith(".png")
        }
        require(
            source_files == expected_source_files,
            "The committed pack's shulker texture directory does not match the configured shulker colors",
        )
        for source in sorted(source_files):
            target = texture_directory / Path(source).name
            require(
                target.read_bytes() == archive.read(source),
                f"Embedded texture does not exactly match the committed pack: {source}",
            )

    modblocks_path = Path(__file__).resolve().parents[1] / "src/main/java/com/den919191/christmasleaves/ModBlocks.java"
    modblocks_source = modblocks_path.read_text(encoding="utf-8")
    texture_method = modblocks_source.split(
        "public static Identifier getChristmasShulkerTexture(", 1
    )[1].split("public static Map<String, Block> allBlocks()", 1)[0]
    require(
        'return ChristmasLeaves.id(textureId);' in texture_method
        and 'textureId + "2"' not in texture_method,
        "Placed Christmas shulker boxes must use the direct textures from the pack's shulker directory",
    )

    custom_ids = [f"{MOD_ID}:christmas_{vanilla_id}" for vanilla_id, _, _ in SHULKERS]
    expected_sprites = {
        f"{MOD_ID}:entity/shulker/{texture_id}"
        for _, texture_id, _ in SHULKERS
    }

    for vanilla_id, texture_id, _ in SHULKERS:
        item_id = f"christmas_{vanilla_id}"
        entity_texture = assets / MOD_ID / "textures/entity/shulker" / f"{texture_id}.png"
        particle_texture = assets / MOD_ID / "textures/block" / f"{item_id}.png"
        for texture in (entity_texture, particle_texture):
            require(
                texture.is_file() and texture.stat().st_size > 8
                and texture.read_bytes().startswith(bytes.fromhex("89504e470d0a1a0a")),
                f"Missing or invalid PNG: {texture}",
            )
        require(
            particle_texture.read_bytes() == entity_texture.read_bytes(),
            f"Block particle texture does not match the embedded shulker texture: {item_id}",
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
    require(expected_sprites.issubset(actual_sprites), "One or more embedded shulker sprites are missing from the atlas")
    obsolete_sprites = {
        f"{MOD_ID}:entity/shulker/{texture_id}2"
        for _, texture_id, _ in SHULKERS
    }
    require(not (obsolete_sprites & actual_sprites), "Obsolete alternate Random Entities shulker sprites remain in the atlas")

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

    name_maps = runpy.run_path(str(Path(__file__).resolve().with_name("set_christmas_names.py")))
    for language, name_index in (("en_us", 0), ("ru_ru", 1)):
        translations = load_json(assets / MOD_ID / "lang" / f"{language}.json")
        for vanilla_id, _, _ in SHULKERS:
            key = f"block.{MOD_ID}.christmas_{vanilla_id}"
            expected = name_maps["BLOCK_NAMES"][vanilla_id][name_index]
            require(
                translations.get(key) == expected,
                f"Incorrect {language} Christmas shulker name for {vanilla_id}: {translations.get(key)!r}",
            )
        expected_container = "Рождественский подарок" if language == "ru_ru" else "Christmas Gift"
        expected_tab = "Рождественская коллекция" if language == "ru_ru" else "Christmas Collection"
        require(
            translations.get("container.christmas_leaves.gift") == expected_container,
            f"Incorrect {language} shulker container title",
        )
        require(
            translations.get("itemGroup.christmas_leaves.collection") == expected_tab,
            f"Incorrect {language} creative-tab title",
        )

    mixin_config_path = Path(__file__).resolve().parents[1] / "src/main/resources/christmas-collection.mixins.json"
    mixin_config = load_json(mixin_config_path)
    require(
        "ShulkerBoxBlockEntityMixin" in mixin_config.get("mixins", []),
        "Shulker-box menu title mixin is not registered in its configuration",
    )
    require(
        mixin_config.get("compatibilityLevel") == "JAVA_25",
        "Shulker-box title mixin must declare the Java 25 bytecode compatibility level",
    )
    mixin_source_path = Path(__file__).resolve().parents[1] / "src/main/java/com/den919191/christmasleaves/mixin/ShulkerBoxBlockEntityMixin.java"
    mixin_source = mixin_source_path.read_text(encoding="utf-8")
    require(
        '@Mixin(ShulkerBoxBlockEntity.class)' in mixin_source
        and 'method = "getDefaultName"' in mixin_source
        and 'ModBlocks.isChristmasShulkerBox(' in mixin_source
        and 'Component.translatable("container.christmas_leaves.gift")' in mixin_source,
        "Shulker-box menu title mixin does not target only the mod's custom shulker blocks",
    )

    print(
        f"Validated all {len(expected_texture_files)} embedded shulker PNGs byte-for-byte, "
        f"plus {len(SHULKERS)} block/item definitions, atlas, tags and translations"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--assets", required=True, help="Path to generated resources/assets")
    parser.add_argument("--pack", required=True, help="Committed source resource-pack ZIP")
    args = parser.parse_args()
    validate(Path(args.assets), Path(args.pack))


if __name__ == "__main__":
    main()
