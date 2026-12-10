import importlib.util
import shutil
import tempfile
import unittest
import zipfile
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GENERATOR_PATH = ROOT / "tools/generate_cat_hat_assets.py"
SPEC = importlib.util.spec_from_file_location("generate_cat_hat_assets", GENERATOR_PATH)
GENERATOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(GENERATOR)


class CatHatAssetTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.assets = self.root / "assets"
        self.java = self.root / "java"
        self.model = ROOT / "assets-source/accessories/cat_hat/ChristmasCat.bbmodel"
        self.baby_model = ROOT / "assets-source/accessories/cat_hat/cat_baby.bbmodel"
        self.wolf_model = ROOT / "assets-source/accessories/cat_hat/wolf.bbmodel"
        self.wolf_baby_model = ROOT / "assets-source/accessories/cat_hat/wolf_baby.bbmodel"
        self.texture = ROOT / "assets-source/accessories/cat_hat/christmas_hat_texture.png"
        self.icon = ROOT / "assets-source/accessories/cat_hat/christmas_hat_icon.png"

    def tearDown(self):
        self.temp.cleanup()

    def generate(self, texture=None):
        GENERATOR.generate(
            self.model,
            texture or self.texture,
            self.icon,
            self.assets,
            self.java,
            self.baby_model,
            self.wolf_model,
            self.wolf_baby_model,
        )

    def test_generates_model_icon_and_exact_blockbench_hat_geometry(self):
        self.generate()
        namespace = self.assets / "christmas_leaves"
        entity_texture = namespace / "textures/entity/accessories/christmas_hat.png"
        item_icon = namespace / "textures/item/christmas_hat.png"
        item_model = namespace / "models/item/christmas_hat.json"
        item_definition = namespace / "items/christmas_hat.json"
        java_model = (
            self.java
            / "com/den919191/christmasleaves/ChristmasCatHatModelData.java"
        )

        self.assertEqual(entity_texture.read_bytes(), self.texture.read_bytes())
        self.assertEqual(item_icon.read_bytes(), self.icon.read_bytes())
        self.assertEqual(GENERATOR.png_dimensions(entity_texture.read_bytes(), "test"), (128, 128))
        self.assertEqual(GENERATOR.png_dimensions(item_icon.read_bytes(), "test"), (32, 32))
        self.assertEqual(
            __import__("json").loads(item_model.read_text(encoding="utf-8")),
            {
                "parent": "minecraft:item/generated",
                "textures": {"layer0": "christmas_leaves:item/christmas_hat"},
            },
        )
        self.assertEqual(
            __import__("json").loads(item_definition.read_text(encoding="utf-8")),
            {
                "model": {
                    "type": "minecraft:model",
                    "model": "christmas_leaves:item/christmas_hat",
                }
            },
        )
        generated = java_model.read_text(encoding="utf-8")
        self.assertIn("UV_WIDTH = 32.0F", generated)
        self.assertIn("UV_HEIGHT = 32.0F", generated)
        self.assertIn("case UP -> new ModelPart.Vertex[]{v0, v1, v5, v4};", generated)
        self.assertIn('"hat"', generated)
        self.assertIn('"bone"', generated)
        self.assertIn('"hat1"', generated)
        self.assertIn('"hat2"', generated)
        self.assertIn('"hat3"', generated)
        self.assertIn('"hat5"', generated)
        self.assertEqual(generated.count("part.setInitialPose(part.storePose());"), 2)
        self.assertIn("public static ModelPart createBabyRoot()", generated)

        punchy_definition = namespace / "punchy/model_parts_items/definitions/christmas_hat.json"
        punchy_geometry = namespace / "punchy/model_parts_items/geo/christmas_hat.geo.json"
        definition = __import__("json").loads(punchy_definition.read_text(encoding="utf-8"))
        self.assertEqual(definition, {
            "items": ["christmas_leaves:christmas_hat"],
            "geo": "christmas_leaves:punchy/model_parts_items/geo/christmas_hat.geo.json",
            "texture": "christmas_leaves:textures/entity/accessories/christmas_hat",
            "display": {
                "firstperson_righthand": {
                    "rotation": [0, 200, 10],
                    "translation": [18.08, 51.2, 18.08],
                    "scale": [0.85, 0.85, 0.85],
                },
                "firstperson_lefthand": {
                    "rotation": [0, 200, 10],
                    "translation": [18.08, 51.2, 18.08],
                    "scale": [0.85, 0.85, 0.85],
                },
            },
        })
        self.assertFalse({"physics", "bone_physics", "animations", "animation", "modelPartsAnimation"} & set(definition))
        geometry = __import__("json").loads(punchy_geometry.read_text(encoding="utf-8"))
        geometry_entry = geometry["minecraft:geometry"][0]
        self.assertEqual(geometry_entry["description"]["texture_width"], 32)
        self.assertEqual(geometry_entry["description"]["texture_height"], 32)
        bones = geometry_entry["bones"]
        self.assertEqual({bone["name"] for bone in bones}, {"hat", "bone", "hat1", "hat2", "hat3", "hat5", "hat4"})
        self.assertEqual(sum(len(bone.get("cubes", [])) for bone in bones), 7)
        self.assertTrue(all(set(cube["uv"]) == set(GENERATOR.FACES) for bone in bones for cube in bone.get("cubes", [])))
        hat_root = next(bone for bone in bones if bone["name"] == "hat")
        base_cube = hat_root["cubes"][0]
        self.assertEqual(base_cube["origin"], [-3.0, -3.30411, -4.375])
        self.assertEqual(base_cube["size"], [6.0, 2.0, 6.0])
        self.assertEqual(base_cube["uv"]["up"], {"uv": [17.0, 2.0], "uv_size": [-6.0, -2.0]})
        first_rotated_bone = next(bone for bone in bones if bone["name"] == "bone")
        self.assertEqual(first_rotated_bone["pivot"], [-0.25, -1.80411, 2.125])
        self.assertEqual(first_rotated_bone["rotation"], [10.0, -0.0, 0.0])
        next_rotated_bone = next(bone for bone in bones if bone["name"] == "hat1")
        self.assertEqual(next_rotated_bone["rotation"], [-22.5, -0.0, 0.0])


    def test_kitten_source_uses_separate_hat_pivot_and_embedded_shared_texture(self):
        baby = __import__("json").loads(self.baby_model.read_text(encoding="utf-8"))
        groups = {entry["uuid"]: entry for entry in baby["groups"]}
        head_node = next(node for node in baby["outliner"] if groups[node["uuid"]]["name"] == "head")
        hat_node = next(node for node in head_node["children"] if isinstance(node, dict) and groups[node["uuid"]]["name"] == "hat")
        self.assertEqual(groups[head_node["uuid"]]["origin"], [0, 4, -3.125])
        self.assertEqual(groups[hat_node["uuid"]]["origin"], [0, 10.25, -3.25])
        self.assertEqual(GENERATOR.extract_entity_texture(baby), GENERATOR.extract_entity_texture(__import__("json").loads(self.model.read_text(encoding="utf-8"))))


    def test_wolf_and_puppy_sources_generate_separate_hat_models(self):
        self.generate()
        adult = json.loads(self.wolf_model.read_text(encoding="utf-8"))
        puppy = json.loads(self.wolf_baby_model.read_text(encoding="utf-8"))
        aligned = GENERATOR.align_hat_group_to_head(adult)
        aligned_groups = {entry["uuid"]: entry for entry in aligned["groups"]}
        head_node = next(node for node in aligned["outliner"] if aligned_groups[node["uuid"]]["name"] == "head")
        hat_node = next(node for node in head_node["children"] if isinstance(node, dict) and aligned_groups[node["uuid"]]["name"] == "hat")
        self.assertEqual(aligned_groups[hat_node["uuid"]]["origin"], aligned_groups[head_node["uuid"]]["origin"])
        self.assertEqual(GENERATOR.extract_entity_texture(adult), GENERATOR.extract_entity_texture(puppy))
        generated = (self.java / "com/den919191/christmasleaves/ChristmasWolfHatModelData.java").read_text(encoding="utf-8")
        self.assertIn("public final class ChristmasWolfHatModelData", generated)
        self.assertIn("public static ModelPart createRoot()", generated)
        self.assertIn("public static ModelPart createBabyRoot()", generated)
        self.assertEqual(generated.count("part.setInitialPose(part.storePose());"), 2)
        for group in ('"hat"', '"bone"', '"hat1"', '"hat2"', '"hat3"', '"hat5"', '"hat4"'):
            self.assertIn(group, generated)

    def test_wolf_hat_hides_only_ears_and_restores_the_original_model(self):
        mod_items = (ROOT / "src/main/java/com/den919191/christmasleaves/ModItems.java").read_text(encoding="utf-8")
        hat_item = (ROOT / "src/main/java/com/den919191/christmasleaves/ChristmasHatItem.java").read_text(encoding="utf-8")
        interaction = (ROOT / "src/main/java/com/den919191/christmasleaves/mixin/ChristmasHatPlayerInteractionMixin.java").read_text(encoding="utf-8")
        ear_mixin = (ROOT / "src/main/java/com/den919191/christmasleaves/mixin/ChristmasWolfModelMixin.java").read_text(encoding="utf-8")
        part_accessor = (ROOT / "src/main/java/com/den919191/christmasleaves/mixin/ChristmasModelPartAccessor.java").read_text(encoding="utf-8")
        mixins = json.loads((ROOT / "src/main/resources/christmas-collection.mixins.json").read_text(encoding="utf-8"))
        self.assertIn('"wolf"', mod_items)
        self.assertIn("target instanceof Wolf", hat_item)
        self.assertIn("target instanceof Wolf", interaction)
        self.assertIn("ChristmasWolfRenderStateAccess", ear_mixin)
        render_state = (ROOT / "src/main/java/com/den919191/christmasleaves/mixin/ChristmasWolfRenderStateMixin.java").read_text(encoding="utf-8")
        renderer_mixin = (ROOT / "src/main/java/com/den919191/christmasleaves/mixin/ChristmasWolfRendererMixin.java").read_text(encoding="utf-8")
        self.assertIn("christmas$hasHat", render_state)
        self.assertIn("getItemBySlot(EquipmentSlot.HEAD).is(ModItems.CHRISTMAS_HAT)", renderer_mixin)
        self.assertIn("ChristmasWolfRenderStateAccess", renderer_mixin)
        self.assertIn("left_ear", ear_mixin)
        self.assertIn("right_ear", ear_mixin)
        self.assertIn("christmas$originalEarVisibility.remove", ear_mixin)
        self.assertIn("christmas$originalAdultHeadCubes.remove", ear_mixin)
        self.assertIn("List.of(original.get(0), original.get(3))", ear_mixin)
        self.assertIn('@Accessor("children")', part_accessor)
        self.assertIn('@Accessor("cubes")', part_accessor)
        self.assertIn("ChristmasModelPartAccessor", mixins["client"])
        self.assertIn("ChristmasWolfModelMixin", mixins["client"])

    def test_rejects_entity_texture_that_differs_from_embedded_blockbench_texture(self):
        wrong_texture = self.root / "wrong.png"
        shutil.copyfile(self.icon, wrong_texture)
        with self.assertRaises(SystemExit):
            self.generate(wrong_texture)


    def test_tamed_cat_interaction_is_intercepted_before_vanilla_cat_interaction(self):
        mixin_path = (
            ROOT
            / "src/main/java/com/den919191/christmasleaves/mixin/ChristmasHatPlayerInteractionMixin.java"
        )
        mixin = mixin_path.read_text(encoding="utf-8")
        mixins = __import__("json").loads(
            (ROOT / "src/main/resources/christmas-collection.mixins.json").read_text(
                encoding="utf-8"
            )
        )
        self.assertIn('@Mixin(Player.class)', mixin)
        self.assertIn('method = "interactOn(Lnet/minecraft/world/entity/Entity;', mixin)
        self.assertIn("target instanceof Cat", mixin)
        self.assertIn("target instanceof Wolf", mixin)
        self.assertIn("player.isShiftKeyDown()", mixin)
        self.assertIn("heldStack.copy()", mixin)
        self.assertIn("GameEvent.ENTITY_INTERACT", mixin)
        self.assertIn("player.setItemInHand(hand, ItemStack.EMPTY)", mixin)
        self.assertIn("ChristmasHatPlayerInteractionMixin", mixins["mixins"])




    def test_fresh_animations_cat_hat_uses_the_animated_head_hierarchy(self):
        pack = ROOT / "assets-source/packs/FreshAnimations_v1.11.2_26.1+.zip"
        with zipfile.ZipFile(pack) as archive:
            cat_model = json.loads(
                archive.read("assets/minecraft/optifine/cem/cat.jem").decode("utf-8")
            )
            cat_animations = json.loads(
                archive.read("assets/minecraft/optifine/cem/cat_animations.jpm").decode("utf-8")
            )

        top_level_head = next(entry for entry in cat_model["models"] if entry.get("part") == "head")
        body = next(entry for entry in cat_model["models"] if entry.get("part") == "body")
        head2 = next(entry for entry in body["submodels"] if entry.get("id") == "head2")
        self.assertNotIn("boxes", top_level_head)
        self.assertIn("boxes", head2)
        self.assertEqual(body["translate"], [0, -6, -1])
        self.assertEqual(head2["translate"], [0, 9, -8])

        animation_keys = set().union(*(entry.keys() for entry in cat_animations["animations"]))
        for key in ("body.rx", "body.ty", "body.tz", "head2.rx", "head2.ry", "head2.rz", "head2.ty", "head2.tz", "head2.sx"):
            self.assertIn(key, animation_keys)

        render_layer = (
            ROOT
            / "src/main/java/com/den919191/christmasleaves/ChristmasCatHatRenderLayer.java"
        ).read_text(encoding="utf-8")
        hat_model = (
            ROOT
            / "src/main/java/com/den919191/christmasleaves/ChristmasCatHatModel.java"
        ).read_text(encoding="utf-8")
        self.assertIn('root.getChild("body")', render_layer)
        self.assertIn('body.getChild("EMF_body")', render_layer)
        self.assertIn('freshBody.getChild("EMF_head2")', render_layer)
        self.assertIn("body.translateAndRotate(poseStack)", render_layer)
        self.assertIn("freshBody.translateAndRotate(poseStack)", render_layer)
        self.assertIn("freshHead.translateAndRotate(poseStack)", render_layer)
        self.assertIn('root.getChild("head")', render_layer)
        self.assertIn("root.translateAndRotate(poseStack)", render_layer)
        self.assertNotIn("poseStack.scale(0.8F, 0.8F, 0.8F)", render_layer)
        self.assertIn("hat.setPos(0.0F, 9.0F, 8.0F)", hat_model)
        self.assertIn("if (this.baby)", hat_model)
        self.assertIn("state.isBaby ? this.babyHatModel : this.adultHatModel", render_layer)


