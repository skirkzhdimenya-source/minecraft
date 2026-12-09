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
        self.assertIn("entity instanceof Cat", mixin)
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

