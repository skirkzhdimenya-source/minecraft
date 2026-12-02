import argparse
import json
import queue
import re
import runpy
import subprocess
import threading
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MOD_ID = "christmas_leaves"
BLOCK_ARRAYS = ("LEAVES", "SAPLINGS", "DOORS", "CHESTS", "SHULKER_BOXES", "FLOWERS", "OTHER_BLOCKS")
SHULKER_COLORS = ("", "white", "orange", "magenta", "light_blue", "yellow", "lime", "pink", "gray", "light_gray", "cyan", "purple", "blue", "brown", "green", "red", "black")
CHEST_TEXTURES = ("normal", "normal_left", "normal_right", "trapped", "trapped_left", "trapped_right", "ender")
TRANSMUTE_BLOCK_ITEM_ID_OVERRIDES = {
    "cocoa": "cocoa_beans",
}
TRANSMUTE_BLOCKS_WITHOUT_STANDALONE_ITEM = {"potted_spruce_sapling"}
TRANSMUTE_ITEMS_SHARED_WITH_BLOCKS = {"cocoa_beans"}
TRANSMUTE_SINGLE_INPUT_VANILLA_RECIPES = {
    "cocoa_beans",
    "sugar_cane",
    "slime_block",
    "sunflower",
    "wildflowers",
    "peony",
    "lilac",
    "rose_bush",
    "pink_petals",
}
LEAF_SAPLING_DROPS = {
    "oak_leaves": "oak_sapling",
    "spruce_leaves": "spruce_sapling",
    "birch_leaves": "birch_sapling",
    "jungle_leaves": "jungle_sapling",
    "acacia_leaves": "acacia_sapling",
    "dark_oak_leaves": "dark_oak_sapling",
    "cherry_leaves": "cherry_sapling",
    "pale_oak_leaves": "pale_oak_sapling",
}
RU_LEAF_NAMES = {
    "oak_leaves": "Рождественская дубовая листва",
    "spruce_leaves": "Рождественская хвоя",
    "birch_leaves": "Рождественская берёзовая листва",
    "jungle_leaves": "Рождественская тропическая листва",
    "acacia_leaves": "Рождественская акациевая листва",
    "dark_oak_leaves": "Рождественская листва тёмного дуба",
    "mangrove_leaves": "Рождественская мангровая листва",
    "cherry_leaves": "Рождественская вишнёвая листва",
    "pale_oak_leaves": "Рождественская листва бледного дуба",
}
RU_SAPLING_NAMES = {
    "oak_sapling": "Саженец рождественского дуба",
    "spruce_sapling": "Саженец рождественской ели",
    "birch_sapling": "Саженец рождественской берёзы",
    "jungle_sapling": "Саженец рождественского тропического дерева",
    "acacia_sapling": "Саженец рождественской акации",
    "dark_oak_sapling": "Саженец рождественского тёмного дуба",
    "cherry_sapling": "Саженец рождественской вишни",
    "pale_oak_sapling": "Саженец рождественского бледного дуба",
}
RU_DOOR_NAMES = {
    "oak_door": "Рождественская дубовая дверь",
    "spruce_door": "Рождественская еловая дверь",
    "birch_door": "Рождественская берёзовая дверь",
    "jungle_door": "Рождественская дверь из тропического дерева",
    "acacia_door": "Рождественская акациевая дверь",
    "dark_oak_door": "Рождественская дверь из тёмного дуба",
    "mangrove_door": "Рождественская мангровая дверь",
    "cherry_door": "Рождественская вишнёвая дверь",
    "bamboo_door": "Рождественская бамбуковая дверь",
    "iron_door": "Рождественская железная дверь",
}


RU_FLOWER_NAMES = {
    "allium": "Рождественский лук-батун",
    "azure_bluet": "Рождественская хаустония серая",
    "blue_orchid": "Рождественская синяя орхидея",
    "cornflower": "Рождественский синий василёк",
    "dandelion": "Рождественский одуванчик",
    "lily_of_the_valley": "Рождественский ландыш",
    "oxeye_daisy": "Рождественская ромашка",
    "poppy": "Рождественский мак",
    "orange_tulip": "Рождественский оранжевый тюльпан",
    "pink_tulip": "Рождественский розовый тюльпан",
    "red_tulip": "Рождественский красный тюльпан",
    "white_tulip": "Рождественский белый тюльпан",
}


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def json_file(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as error:
        raise SystemExit(f"Invalid JSON {path}: {error}") from error


def java_array(source, name):
    match = re.search(rf"public static final String\[\] {re.escape(name)}\s*=\s*\{{(.*?)\}};", source, re.S)
    require(match is not None, f"Java registration array not found: {name}")
    return re.findall(r'"([a-z0-9_]+)"', match.group(1))


def transmute_recipe_specs(block_ids, item_ids):
    specs = {}

    def add(name, ingredients, result):
        specs[f"00_transmute_{name}.json"] = {
            "type": "minecraft:crafting_shapeless",
            "category": "misc",
            "group": f"{MOD_ID}:transmute_{name}",
            "ingredients": ingredients,
            "result": {"id": result, "count": 1},
        }

    def forward_ingredients(vanilla_item):
        ingredients = []
        if vanilla_item in TRANSMUTE_SINGLE_INPUT_VANILLA_RECIPES:
            ingredients.append("minecraft:snowball")
        ingredients.append(f"minecraft:{vanilla_item}")
        return ingredients

    for block_id in block_ids:
        if block_id in TRANSMUTE_BLOCKS_WITHOUT_STANDALONE_ITEM:
            continue
        vanilla_item = TRANSMUTE_BLOCK_ITEM_ID_OVERRIDES.get(block_id, block_id)
        christmas_item = f"{MOD_ID}:christmas_{TRANSMUTE_BLOCK_ITEM_ID_OVERRIDES.get(block_id, block_id)}"
        add(
            f"block_{block_id}_to_christmas",
            forward_ingredients(vanilla_item),
            christmas_item,
        )
        add(
            f"block_{block_id}_to_vanilla",
            [christmas_item],
            f"minecraft:{vanilla_item}",
        )

    for item_id in item_ids:
        if item_id in TRANSMUTE_ITEMS_SHARED_WITH_BLOCKS:
            continue
        vanilla_item = f"minecraft:{item_id}"
        christmas_item = f"{MOD_ID}:christmas_{item_id}"
        add(
            f"item_{item_id}_to_christmas",
            forward_ingredients(item_id),
            christmas_item,
        )
        add(
            f"item_{item_id}_to_vanilla",
            [christmas_item],
            vanilla_item,
        )

    return specs


def nested(value):
    if isinstance(value, dict):
        yield value
        for child in value.values():
            yield from nested(child)
    elif isinstance(value, list):
        for child in value:
            yield from nested(child)


def validate(args):
    assets = (ROOT / args.assets).resolve()
    data = (ROOT / args.data).resolve()
    java = ROOT / "src/main/java/com/den919191/christmasleaves"
    resources = ROOT / "src/main/resources"
    blocks_source = (java / "ModBlocks.java").read_text(encoding="utf-8")
    items_source = (java / "ModItems.java").read_text(encoding="utf-8")
    block_ids = [value for group in BLOCK_ARRAYS for value in java_array(blocks_source, group)]
    item_ids = java_array(items_source, "CLONED_ITEMS")
    require(len(block_ids) == len(set(block_ids)), "Duplicate block IDs in Java registration")
    require(len(item_ids) == len(set(item_ids)), "Duplicate item IDs in Java registration")

    json_paths = list(assets.rglob("*.json")) + list(data.rglob("*.json"))
    for path in json_paths:
        json_file(path)
    png_paths = list(assets.rglob("*.png"))
    for path in png_paths:
        require(path.read_bytes().startswith(bytes.fromhex("89504e470d0a1a0a")), f"Invalid PNG: {path}")

    item_defs = assets / MOD_ID / "items"
    blockstates = assets / MOD_ID / "blockstates"
    item_models = assets / MOD_ID / "models/item"
    loot_tables = data / MOD_ID / "loot_table/blocks"

    for vanilla_id in block_ids:
        custom_id = f"christmas_{vanilla_id}"
        require((blockstates / f"{custom_id}.json").is_file(), f"Missing blockstate: {custom_id}")
        require((loot_tables / f"{custom_id}.json").is_file(), f"Missing loot table: {custom_id}")
        block_item_id = TRANSMUTE_BLOCK_ITEM_ID_OVERRIDES.get(vanilla_id, vanilla_id)
        block_item_model_id = f"christmas_{block_item_id}"
        require((item_defs / f"{block_item_model_id}.json").is_file()
                or (item_models / f"{block_item_model_id}.json").is_file(),
                f"Missing registered block item model: {block_item_model_id}")
        state = json_file(blockstates / f"{custom_id}.json")
        models = [node["model"] for node in nested(state) if isinstance(node.get("model"), str)]
        require(bool(models), f"Blockstate has no model: {custom_id}")
        for identifier in models:
            namespace, path = identifier.split(":", 1) if ":" in identifier else ("minecraft", identifier)
            if namespace == MOD_ID:
                require((assets / namespace / "models" / f"{path}.json").is_file(),
                        f"Blockstate refers to missing model {identifier}: {custom_id}")

    for vanilla_id in item_ids:
        custom_id = f"christmas_{vanilla_id}"
        require((item_defs / f"{custom_id}.json").is_file() or (item_models / f"{custom_id}.json").is_file(),
                f"Missing item model definition: {custom_id}")

    cocoa_item_definition = json_file(item_defs / "christmas_cocoa_beans.json")
    require(
        cocoa_item_definition.get("model", {}).get("model") == f"{MOD_ID}:item/cocoa_beans",
        "The unified Christmas cocoa beans item does not use the cocoa-bean item model",
    )
    require(not (item_defs / "christmas_cocoa.json").exists(),
            "Duplicate Christmas cocoa item definition must not be generated")
    require(not (item_models / "christmas_cocoa.json").exists(),
            "Duplicate Christmas cocoa item model must not be generated")
    cocoa_loot = json_file(loot_tables / "christmas_cocoa.json")
    cocoa_loot_items = {
        node["name"] for node in nested(cocoa_loot)
        if isinstance(node.get("name"), str)
    }
    require(f"{MOD_ID}:christmas_cocoa_beans" in cocoa_loot_items,
            "Christmas cocoa plant must drop the unified Christmas cocoa beans item")
    require("minecraft:cocoa_beans" not in cocoa_loot_items
            and f"{MOD_ID}:christmas_cocoa" not in cocoa_loot_items,
            "Christmas cocoa loot table still refers to a duplicate or vanilla cocoa item")

    model_count = 0
    for path in (assets / MOD_ID / "models").rglob("*.json"):
        model_count += 1
        doc = json_file(path)
        for node in nested(doc):
            parent = node.get("parent")
            if isinstance(parent, str) and parent.startswith(MOD_ID + ":"):
                model_path = assets / MOD_ID / "models" / (parent.split(":", 1)[1] + ".json")
                require(model_path.is_file(), f"Missing custom model parent {parent}: {path}")
            textures = node.get("textures")
            if isinstance(textures, dict):
                for texture in textures.values():
                    if not isinstance(texture, str) or texture.startswith("#"):
                        continue
                    namespace, texture_path = texture.split(":", 1) if ":" in texture else ("minecraft", texture)
                    if namespace == MOD_ID:
                        image_path = assets / namespace / "textures" / (texture_path + ".png")
                        require(image_path.is_file(), f"Missing custom texture {texture}: {path}")

    chest_atlas = json_file(assets / "minecraft/atlases/chest.json")
    shulker_atlas = json_file(assets / "minecraft/atlases/shulker_boxes.json")
    chest_sources = chest_atlas.get("sources", [])
    shulker_sources = shulker_atlas.get("sources", [])
    require(any(isinstance(x, dict) and x.get("type") == "minecraft:directory" and x.get("source") == "entity/chest" for x in chest_sources),
            "Chest atlas lost vanilla entity/chest source")
    require(any(isinstance(x, dict) and x.get("type") == "minecraft:directory" and x.get("source") == "entity/shulker" for x in shulker_sources),
            "Shulker atlas lost vanilla entity/shulker source")

    for texture in CHEST_TEXTURES:
        require((assets / MOD_ID / "textures/entity/chest" / f"{texture}.png").is_file(),
                f"Missing chest entity texture: {texture}")
    for color in SHULKER_COLORS:
        texture = "shulker" if not color else f"shulker_{color}"
        require((assets / MOD_ID / "textures/entity/shulker" / f"{texture}.png").is_file(),
                f"Missing shulker entity texture: {texture}")

    for block_id in block_ids:
        key = f"block.{MOD_ID}.christmas_{block_id}"
        for language in ("en_us", "ru_ru"):
            lang = json_file(assets / MOD_ID / f"lang/{language}.json")
            require(isinstance(lang.get(key), str) and lang[key].strip(), f"Missing {language} translation: {key}")
    for item_id in item_ids:
        key = f"item.{MOD_ID}.christmas_{item_id}"
        for language in ("en_us", "ru_ru"):
            lang = json_file(assets / MOD_ID / f"lang/{language}.json")
            require(isinstance(lang.get(key), str) and lang[key].strip(), f"Missing {language} translation: {key}")

    name_maps = runpy.run_path(str(ROOT / "tools/set_christmas_names.py"))
    for language, name_index in (("en_us", 0), ("ru_ru", 1)):
        lang = json_file(assets / MOD_ID / f"lang/{language}.json")
        for block_id in block_ids:
            key = f"block.{MOD_ID}.christmas_{block_id}"
            require(lang.get(key) == name_maps["BLOCK_NAMES"][block_id][name_index],
                    f"Incorrect {language} display name: {key}")
        for item_id in item_ids:
            key = f"item.{MOD_ID}.christmas_{item_id}"
            require(lang.get(key) == name_maps["ITEM_NAMES"][item_id][name_index],
                    f"Incorrect {language} display name: {key}")
        require(f"item.{MOD_ID}.christmas_cocoa" not in lang,
                f"Obsolete duplicate cocoa item translation remains in {language}")

    registered_leaves = set(java_array(blocks_source, "LEAVES"))
    registered_saplings = set(java_array(blocks_source, "SAPLINGS"))
    ru_language = json_file(assets / MOD_ID / "lang/ru_ru.json")
    for leaf_id, sapling_id in LEAF_SAPLING_DROPS.items():
        require(leaf_id in registered_leaves, f"Leaf drop source is not registered: {leaf_id}")
        require(sapling_id in registered_saplings, f"Custom sapling is not registered: {sapling_id}")
        loot = json_file(loot_tables / f"christmas_{leaf_id}.json")
        loot_items = {
            node["name"] for node in nested(loot)
            if isinstance(node.get("name"), str)
        }
        custom_sapling = f"{MOD_ID}:christmas_{sapling_id}"
        vanilla_sapling = f"minecraft:{sapling_id}"
        require(custom_sapling in loot_items,
                f"Christmas leaf loot table does not drop its custom sapling: {leaf_id}")
        require(vanilla_sapling not in loot_items,
                f"Christmas leaf loot table still drops the vanilla sapling: {leaf_id}")
        translation_key = f"block.{MOD_ID}.christmas_{leaf_id}"
        require(ru_language.get(translation_key) == RU_LEAF_NAMES[leaf_id],
                f"Incorrect Russian leaf name: {translation_key}")

    for sapling_id, expected_name in RU_SAPLING_NAMES.items():
        translation_key = f"block.{MOD_ID}.christmas_{sapling_id}"
        require(ru_language.get(translation_key) == expected_name,
                f"Incorrect Russian sapling name: {translation_key}")

    registered_doors = set(java_array(blocks_source, "DOORS"))
    for door_id, expected_name in RU_DOOR_NAMES.items():
        require(door_id in registered_doors, f"Christmas door is not registered: {door_id}")
        translation_key = f"block.{MOD_ID}.christmas_{door_id}"
        require(ru_language.get(translation_key) == expected_name,
                f"Incorrect Russian door name: {translation_key}")

    registered_flowers = set(java_array(blocks_source, "FLOWERS"))
    for flower_id, expected_name in RU_FLOWER_NAMES.items():
        require(flower_id in registered_flowers, f"Christmas flower is not registered: {flower_id}")
        translation_key = f"block.{MOD_ID}.christmas_{flower_id}"
        require(ru_language.get(translation_key) == expected_name,
                f"Incorrect Russian flower name: {translation_key}")
        recipe_path = data / MOD_ID / "recipe" / f"christmas_{flower_id}.json"
        recipe = json_file(recipe_path)
        require(recipe.get("type") == "minecraft:crafting_shapeless",
                f"Christmas flower recipe is not shapeless: {flower_id}")
        require(recipe.get("category") == "misc",
                f"Christmas flower recipe has the wrong category: {flower_id}")
        require(recipe.get("ingredients") == [
            "minecraft:snowball",
            f"minecraft:{flower_id}",
        ], f"Christmas flower recipe has incorrect ingredients: {flower_id}")
        require(recipe.get("result") == {
            "id": f"{MOD_ID}:christmas_{flower_id}",
            "count": 1,
        }, f"Christmas flower recipe has an incorrect result: {flower_id}")

        reverse_recipe_path = data / MOD_ID / "recipe" / f"christmas_{flower_id}_to_vanilla.json"
        reverse_recipe = json_file(reverse_recipe_path)
        require(reverse_recipe.get("type") == "minecraft:crafting_shapeless",
                f"Christmas flower reverse recipe is not shapeless: {flower_id}")
        require(reverse_recipe.get("ingredients") == [f"{MOD_ID}:christmas_{flower_id}"],
                f"Christmas flower reverse recipe has incorrect ingredients: {flower_id}")
        require(reverse_recipe.get("result") == {
            "id": f"minecraft:{flower_id}",
            "count": 1,
        }, f"Christmas flower reverse recipe has an incorrect result: {flower_id}")

    transmute_specs = transmute_recipe_specs(
        java_array(blocks_source, "SAPLINGS") + java_array(blocks_source, "OTHER_BLOCKS"),
        item_ids,
    )
    transmute_recipe_dir = data / MOD_ID / "recipe"
    actual_transmute_recipes = {
        path.name for path in transmute_recipe_dir.glob("00_transmute_*.json")
    }
    require(actual_transmute_recipes == set(transmute_specs),
            "Generated one-to-one transmutation recipe set is incomplete or contains stale files")
    for filename, expected_recipe in transmute_specs.items():
        actual_recipe = json_file(transmute_recipe_dir / filename)
        require(actual_recipe == expected_recipe,
                f"Incorrect one-to-one transmutation recipe: {filename}")

    axe_tag_path = data / "minecraft/tags/block/mineable/axe.json"
    pickaxe_tag_path = data / "minecraft/tags/block/mineable/pickaxe.json"
    axe_tag = json_file(axe_tag_path)
    pickaxe_tag = json_file(pickaxe_tag_path)
    require(axe_tag.get("replace") is False, "Axe mining tag must merge with the vanilla tag")
    require(pickaxe_tag.get("replace") is False, "Pickaxe mining tag must merge with the vanilla tag")
    require({"christmas_leaves:christmas_chest", "christmas_leaves:christmas_trapped_chest"}.issubset(set(axe_tag.get("values", []))),
            "Christmas normal/trapped chests are missing from the axe mining tag")
    require("christmas_leaves:christmas_ender_chest" in pickaxe_tag.get("values", []),
            "Christmas ender chest is missing from the pickaxe mining tag")

    recipe_path = resources / "data" / MOD_ID / "recipe/transmute.json"
    recipe = json_file(recipe_path)
    require(recipe.get("type") == MOD_ID + ":transmute", "The 1:1 recipe has an incorrect serializer ID")
    unique_item_copies = len(item_ids) - len(TRANSMUTE_ITEMS_SHARED_WITH_BLOCKS)
    print(f"Validated {len(block_ids)} block copies, {unique_item_copies} standalone item copies "
          f"plus one shared cocoa block item, {model_count} custom models, "
          f"{len(json_paths)} generated JSON files and {len(png_paths)} PNGs, "
          "plus English/Russian names, tags/loot/atlas and recipe data")


def check_jar(args):
    jar = (ROOT / args.jar).resolve()
    require(jar.is_file(), f"Built JAR not found: {jar}")
    with zipfile.ZipFile(jar) as archive:
        bad = archive.testzip()
        require(bad is None, f"Corrupt JAR entry: {bad}")
        names = set(archive.namelist())
        for required in (
            "fabric.mod.json",
            f"data/{MOD_ID}/recipe/transmute.json",
            f"assets/{MOD_ID}/lang/en_us.json",
            f"assets/{MOD_ID}/lang/ru_ru.json",
            "christmas-collection.mixins.json",
            "com/den919191/christmasleaves/mixin/ShulkerBoxBlockEntityMixin.class",
            "com/den919191/christmasleaves/mixin/SaplingBlockMixin.class",
            "com/den919191/christmasleaves/mixin/TreeFeatureMixin.class",
            "com/den919191/christmasleaves/mixin/EnderChestBlockEntityMixin.class",
            "com/den919191/christmasleaves/mixin/SpreadingSnowyBlockMixin.class",
            "com/den919191/christmasleaves/mixin/ShapelessRecipeMixin.class",
            "data/minecraft/tags/block/mineable/axe.json",
            "data/minecraft/tags/block/mineable/pickaxe.json",
            "com/den919191/christmasleaves/TreeFoliageReplacement.class",
            "com/den919191/christmasleaves/TreeFoliageReplacement$ChristmasFoliageSetter.class",
        ):
            require(required in names, f"Built JAR is missing {required}")
        language_docs = {
            language: json.loads(archive.read(f"assets/{MOD_ID}/lang/{language}.json"))
            for language in ("en_us", "ru_ru")
        }
        name_maps = runpy.run_path(str(ROOT / "tools/set_christmas_names.py"))
        for language, name_index in (("en_us", 0), ("ru_ru", 1)):
            lang = language_docs[language]
            for block_id, display_names in name_maps["BLOCK_NAMES"].items():
                key = f"block.{MOD_ID}.christmas_{block_id}"
                require(lang.get(key) == display_names[name_index],
                        f"Built JAR has an incorrect {language} block name: {block_id}")
            for item_id, display_names in name_maps["ITEM_NAMES"].items():
                key = f"item.{MOD_ID}.christmas_{item_id}"
                require(lang.get(key) == display_names[name_index],
                        f"Built JAR has an incorrect {language} item name: {item_id}")
            require(f"item.{MOD_ID}.christmas_cocoa" not in lang,
                    f"Built JAR still has the obsolete cocoa item translation in {language}")
        flower_translations = language_docs["ru_ru"]
        for flower_id, expected_name in RU_FLOWER_NAMES.items():
            recipe_path = f"data/{MOD_ID}/recipe/christmas_{flower_id}.json"
            require(recipe_path in names, f"Built JAR is missing Christmas flower recipe: {flower_id}")
            recipe = json.loads(archive.read(recipe_path))
            require(recipe.get("type") == "minecraft:crafting_shapeless"
                    and recipe.get("ingredients") == [
                        "minecraft:snowball",
                        f"minecraft:{flower_id}",
                    ]
                    and recipe.get("result") == {
                        "id": f"{MOD_ID}:christmas_{flower_id}",
                        "count": 1,
                    }, f"Built JAR has an invalid Christmas flower recipe: {flower_id}")
            reverse_path = f"data/{MOD_ID}/recipe/christmas_{flower_id}_to_vanilla.json"
            require(reverse_path in names,
                    f"Built JAR is missing the reverse Christmas flower recipe: {flower_id}")
            reverse_recipe = json.loads(archive.read(reverse_path))
            require(reverse_recipe.get("type") == "minecraft:crafting_shapeless"
                    and reverse_recipe.get("ingredients") == [f"{MOD_ID}:christmas_{flower_id}"]
                    and reverse_recipe.get("result") == {
                        "id": f"minecraft:{flower_id}",
                        "count": 1,
                    }, f"Built JAR has an invalid reverse Christmas flower recipe: {flower_id}")
            translation_key = f"block.{MOD_ID}.christmas_{flower_id}"
            require(flower_translations.get(translation_key) == expected_name,
                    f"Built JAR has an incorrect Russian flower name: {flower_id}")

        blocks_source = (ROOT / "src/main/java/com/den919191/christmasleaves/ModBlocks.java").read_text(encoding="utf-8")
        items_source = (ROOT / "src/main/java/com/den919191/christmasleaves/ModItems.java").read_text(encoding="utf-8")
        transmute_specs = transmute_recipe_specs(
            java_array(blocks_source, "SAPLINGS") + java_array(blocks_source, "OTHER_BLOCKS"),
            java_array(items_source, "CLONED_ITEMS"),
        )
        expected_recipe_paths = {
            f"data/{MOD_ID}/recipe/{filename}" for filename in transmute_specs
        }
        actual_recipe_paths = {
            name for name in names
            if name.startswith(f"data/{MOD_ID}/recipe/00_transmute_") and name.endswith(".json")
        }
        require(actual_recipe_paths == expected_recipe_paths,
                "Built JAR does not contain the complete one-to-one transmutation recipe set")
        for filename, expected_recipe in transmute_specs.items():
            packaged = json.loads(archive.read(f"data/{MOD_ID}/recipe/{filename}"))
            require(packaged == expected_recipe,
                    f"Built JAR has an invalid one-to-one transmutation recipe: {filename}")

        meta = json.loads(archive.read("fabric.mod.json"))
        require(meta.get("id") == MOD_ID, "Built JAR has the wrong Fabric mod ID")
        require(meta.get("name") == "Christmas Collection", "Built JAR has the wrong display name")
        require("christmas-collection.mixins.json" in meta.get("mixins", []),
                "Built JAR does not register the mixin configuration")
        mixin_config = json.loads(archive.read("christmas-collection.mixins.json"))
        required_mixins = {
            "ShulkerBoxBlockEntityMixin",
            "SaplingBlockMixin",
            "TreeFeatureMixin",
            "EnderChestBlockEntityMixin",
            "SpreadingSnowyBlockMixin",
            "ShapelessRecipeMixin",
        }
        require(required_mixins.issubset(set(mixin_config.get("mixins", []))),
                "Built JAR does not register all required mixins")
        require(jar.name == "christmas-collection-2.0.10.jar",
                "Built JAR does not use the christmas-collection 2.0.10 release artifact name")
        cocoa_item_definition = f"assets/{MOD_ID}/items/christmas_cocoa_beans.json"
        require(cocoa_item_definition in names,
                "Built JAR is missing the canonical Christmas cocoa beans item definition")
        cocoa_definition = json.loads(archive.read(cocoa_item_definition))
        require(cocoa_definition.get("model", {}).get("model") == f"{MOD_ID}:item/cocoa_beans",
                "Built JAR maps the canonical Christmas cocoa beans item to the wrong model")
        require(f"assets/{MOD_ID}/items/christmas_cocoa.json" not in names,
                "Built JAR still contains the duplicate Christmas cocoa item definition")
        require(f"assets/{MOD_ID}/models/item/christmas_cocoa.json" not in names,
                "Built JAR still contains the duplicate Christmas cocoa item model")
        cocoa_loot_path = f"data/{MOD_ID}/loot_table/blocks/christmas_cocoa.json"
        require(cocoa_loot_path in names,
                "Built JAR is missing the Christmas cocoa plant loot table")
        cocoa_loot = json.loads(archive.read(cocoa_loot_path))
        cocoa_loot_items = {
            node["name"] for node in nested(cocoa_loot)
            if isinstance(node.get("name"), str)
        }
        require(f"{MOD_ID}:christmas_cocoa_beans" in cocoa_loot_items,
                "Built JAR cocoa plant loot does not drop the unified cocoa beans item")
        require("minecraft:cocoa_beans" not in cocoa_loot_items
                and f"{MOD_ID}:christmas_cocoa" not in cocoa_loot_items,
                "Built JAR cocoa plant loot still references a vanilla or duplicate cocoa item")

        shulker_texture_prefix = f"assets/{MOD_ID}/textures/entity/shulker/"
        expected_shulker_textures = {
            f"{shulker_texture_prefix}shulker{('_' + color) if color else ''}.png"
            for color in SHULKER_COLORS
        }
        actual_shulker_textures = {
            name for name in names
            if name.startswith(shulker_texture_prefix) and name.lower().endswith(".png")
        }
        require(
            actual_shulker_textures == expected_shulker_textures,
            "Built JAR does not contain exactly the 17 shulker textures from the committed pack",
        )
        for texture in expected_shulker_textures:
            require(
                archive.read(texture).startswith(bytes.fromhex("89504e470d0a1a0a")),
                f"Built JAR contains an invalid shulker PNG: {texture}",
            )
    print(f"Validated packaged JAR: {jar.name}, {jar.stat().st_size} bytes, including transmute recipe")


def smoke_server():
    run_dir = ROOT / "run"
    run_dir.mkdir(exist_ok=True)
    (run_dir / "eula.txt").write_text("eula=true\n", encoding="utf-8")
    properties = run_dir / "server.properties"
    properties.write_text("online-mode=false\nserver-port=0\n", encoding="utf-8")
    process = subprocess.Popen(
        ["gradle", "--no-daemon", "runServer", "--args=--nogui"],
        cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, text=True, bufsize=1
    )
    lines = queue.Queue()

    def collect():
        for line in process.stdout:
            lines.put(line)
        lines.put(None)

    threading.Thread(target=collect, daemon=True).start()
    deadline = time.monotonic() + 300
    output = []
    ready = False
    errors = ("failed to parse", "couldn't parse data file", "failed to load data pack",
              "errors in currently selected data packs", "failed to parse recipe")
    while time.monotonic() < deadline:
        try:
            line = lines.get(timeout=1)
        except queue.Empty:
            if process.poll() is not None:
                break
            continue
        if line is None:
            break
        print(line, end="", flush=True)
        output.append(line.rstrip())
        output = output[-300:]
        lower = line.lower()
        if any(value in lower for value in errors):
            process.terminate()
            process.wait(timeout=15)
            raise SystemExit("Datapack/recipe loading error detected in dedicated-server log")
        if "Done (" in line and "For help" in line:
            ready = True
            break

    if ready:
        process.stdin.write("stop\n")
        process.stdin.flush()
        try:
            code = process.wait(timeout=60)
        except subprocess.TimeoutExpired:
            process.terminate()
            try:
                code = process.wait(timeout=15)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
                raise SystemExit("Dedicated server did not stop after reaching ready state")
        require(code == 0, f"Dedicated server exited with status {code}")
        print("Dedicated server smoke test passed: mod registered and datapack loading reached Done")
        return

    if process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=15)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
    print("\nLast server output:\n" + "\n".join(output))
    raise SystemExit("Dedicated server failed to reach Done within 300 seconds")


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    validation = sub.add_parser("validate")
    validation.add_argument("--assets", required=True)
    validation.add_argument("--data", required=True)
    jar = sub.add_parser("jar")
    jar.add_argument("--jar", required=True)
    sub.add_parser("server")
    args = parser.parse_args()
    if args.command == "validate":
        validate(args)
    elif args.command == "jar":
        check_jar(args)
    elif args.command == "server":
        smoke_server()


if __name__ == "__main__":
    main()
