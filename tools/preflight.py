import argparse
import base64
import copy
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
CHEST_BOAT_TEXTURES = ("oak", "spruce", "birch", "jungle", "acacia", "dark_oak", "mangrove", "cherry")
CHEST_RAFT_TEXTURE = "bamboo"
CEM_PART_REMAPS = {
    "bee.jem": {"body": "bone", "torso": "body"},
}
FRESH_ANIMATIONS_PACK = ROOT / "assets-source/packs/FreshAnimations_v1.11.2_26.1+.zip"
EGG_IDS = (
    "christmas_witch_spawn_egg", "christmas_iron_golem_spawn_egg",
    "christmas_pig_spawn_egg", "christmas_enderman_spawn_egg",
    "christmas_slime_spawn_egg", "christmas_bee_spawn_egg",
    "christmas_creeper_spawn_egg", "christmas_shulker_spawn_egg",
)
MENU_GUI_PREFIX = "assets/minecraft/textures/gui/"
MENU_GUI_TITLE_PREFIX = MENU_GUI_PREFIX + "title/"
MENU_GUI_WIDGET_PREFIX = MENU_GUI_PREFIX + "sprites/widget/"
MENU_GUI_HUD_PREFIX = MENU_GUI_PREFIX + "sprites/hud/"
MENU_GUI_SOCIAL_PREFIX = MENU_GUI_PREFIX + "sprites/social_interactions/"
MENU_GUI_ROOT_RESOURCES = {
    MENU_GUI_PREFIX + "options_background.png",
    MENU_GUI_PREFIX + "light_dirt_background.png",
    MENU_GUI_PREFIX + "header_separator.png",
    MENU_GUI_PREFIX + "footer_separator.png",
}
MENU_GUI_REQUIRED_RESOURCES = MENU_GUI_ROOT_RESOURCES | {
    MENU_GUI_TITLE_PREFIX + "edition.png",
    *(MENU_GUI_TITLE_PREFIX + f"background/panorama_{index}.png" for index in range(6)),
    MENU_GUI_WIDGET_PREFIX + "button.png",
    MENU_GUI_WIDGET_PREFIX + "button_highlighted.png",
    MENU_GUI_WIDGET_PREFIX + "button_disabled.png",
    MENU_GUI_WIDGET_PREFIX + "button.png.mcmeta",
    MENU_GUI_WIDGET_PREFIX + "button_highlighted.png.mcmeta",
    MENU_GUI_WIDGET_PREFIX + "button_disabled.png.mcmeta",
}
PAINTINGS = {
    "christmas_graham": {
        "source": "assets/minecraft/textures/painting/graham.png",
        "width": 1,
        "height": 2,
        "en": "Christmas Graham",
        "ru": "Рождественский Грэм",
    },
    "christmas_skeleton": {
        "source": "assets/minecraft/textures/painting/skeleton.png",
        "width": 4,
        "height": 3,
        "en": "Christmas Skeleton",
        "ru": "Рождественский скелет",
    },
    "christmas_wither": {
        "source": "assets/minecraft/textures/painting/wither.png",
        "width": 2,
        "height": 2,
        "en": "Christmas Wither",
        "ru": "Рождественский иссушитель",
    },
}
SPLASHES_SOURCE = "assets/minecraft/texts/splashes.txt"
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
def normalize_cem_document(document, filename):
    normalized = copy.deepcopy(document)
    remaps = CEM_PART_REMAPS.get(filename, {})
    changed = 0
    for part in normalized.get("models", []):
        old_name = part.get("part") if isinstance(part, dict) else None
        if old_name in remaps:
            part["part"] = remaps[old_name]
            changed += 1
    return normalized, changed


def find_cem_part(parts, identifier):
    for part in parts:
        if part.get("id") == identifier:
            return part
        found = find_cem_part(part.get("submodels", []), identifier)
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
            "Cannot validate Christmas head decorations: body/head anchor missing")
    fresh_head = find_cem_part(fresh_body.get("submodels", []), "head2")
    require(fresh_head is not None,
            "Cannot validate Christmas head decorations: Fresh Animations has no animated head2 part")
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


def first_json_difference(actual, expected, path="$"):
    if type(actual) is not type(expected):
        return f"{path}: types {type(actual).__name__} != {type(expected).__name__}"
    if isinstance(actual, dict):
        for key in sorted(set(actual) | set(expected)):
            if key not in actual:
                return f"{path}.{key}: missing in generated"
            if key not in expected:
                return f"{path}.{key}: unexpected in generated"
            found = first_json_difference(actual[key], expected[key], f"{path}.{key}")
            if found:
                return found
    elif isinstance(actual, list):
        if len(actual) != len(expected):
            return f"{path}: lengths {len(actual)} != {len(expected)}"
        for index, (left, right) in enumerate(zip(actual, expected)):
            found = first_json_difference(left, right, f"{path}[{index}]")
            if found:
                return found
    elif actual != expected:
        return f"{path}: {actual!r} != {expected!r}"
    return None


def expected_spawn_egg_model(egg_id):
    if egg_id == "christmas_slime_spawn_egg":
        return f"{MOD_ID}:item/christmas_slime_spawn_egg"
    return f"minecraft:item/{egg_id.removeprefix('christmas_')}"


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def menu_gui_resources(names):
    return sorted(
        name for name in names
        if (name in MENU_GUI_ROOT_RESOURCES
            or name.startswith(MENU_GUI_TITLE_PREFIX)
            or name.startswith(MENU_GUI_WIDGET_PREFIX)
            or name.startswith(MENU_GUI_HUD_PREFIX)
            or name.startswith(MENU_GUI_SOCIAL_PREFIX))
        and not name.endswith("/")
    )


def painting_variant_document(painting_id, spec):
    return {
        "asset_id": f"{MOD_ID}:{painting_id}",
        "height": spec["height"],
        "title": {"translate": f"painting.{MOD_ID}.{painting_id}.title"},
        "width": spec["width"],
    }


def json_file(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as error:
        raise SystemExit(f"Invalid JSON {path}: {error}") from error


def embedded_texture_bytes(project, texture_name):
    textures = [texture for texture in project.get("textures", [])
                if texture.get("name") == texture_name]
    require(len(textures) == 1,
            f"Blockbench project must contain exactly one texture named {texture_name}")
    texture = textures[0]
    candidates = [
        texture.get("source"),
        *[layer.get("data_url") for layer in texture.get("layers", [])],
    ]
    for candidate in candidates:
        if isinstance(candidate, str) and candidate.startswith("data:image/png;base64,"):
            try:
                return base64.b64decode(candidate.split(",", 1)[1], validate=True)
            except Exception as error:
                raise SystemExit(f"Invalid embedded Blockbench texture {texture_name}: {error}") from error
    raise SystemExit(f"Blockbench project is missing embedded PNG data for {texture_name}")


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


def christmas_slime_block_recipe():
    return {
        "type": "minecraft:crafting_shaped",
        "category": "building",
        "pattern": ["SSS", "SSS", "SSS"],
        "key": {"S": f"{MOD_ID}:christmas_slime_ball"},
        "result": {"id": f"{MOD_ID}:christmas_slime_block", "count": 1},
    }


def christmas_garland_recipe():
    return {
        "type": "minecraft:crafting_shaped",
        "category": "building",
        "pattern": ["III", "G G"],
        "key": {
            "I": "minecraft:iron_ingot",
            "G": "minecraft:glass",
        },
        "result": {
            "id": f"{MOD_ID}:christmas_garland",
            "count": 16,
        },
    }


def christmas_garland_loot_table():
    return {
        "type": "minecraft:block",
        "pools": [
            {
                "rolls": 1.0,
                "bonus_rolls": 0.0,
                "entries": [
                    {"type": "minecraft:item", "name": f"{MOD_ID}:christmas_garland"}
                ],
                "conditions": [{"condition": "minecraft:survives_explosion"}],
            }
        ],
    }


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
    spreading_snowy_source = (java / "mixin/SpreadingSnowyBlockMixin.java").read_text(encoding="utf-8")
    require(
        '@Mixin(SpreadingSnowyBlock.class)' in spreading_snowy_source
        and 'if (self != christmasGrass && self != christmasMycelium)' in spreading_snowy_source
        and 'Blocks.GRASS_BLOCK' not in spreading_snowy_source
        and 'Blocks.MYCELIUM' not in spreading_snowy_source
        and '@Invoker("canStayAlive")' in spreading_snowy_source
        and 'public static boolean christmas$invokeCanStayAlive' in spreading_snowy_source
        and spreading_snowy_source.count('christmas$invokeCanStayAlive(state, level, pos)') == 2
        and 'SnowLayerBlock.LAYERS' not in spreading_snowy_source
        and 'LightEngine.getLightDampeningInto' not in spreading_snowy_source,
        "Christmas grass/mycelium ticks must be scoped to Christmas copies and delegate survival checks to Minecraft's patched canStayAlive method",
    )
    block_ids = [value for group in BLOCK_ARRAYS for value in java_array(blocks_source, group)]
    item_ids = java_array(items_source, "CLONED_ITEMS")
    require(len(block_ids) == len(set(block_ids)), "Duplicate block IDs in Java registration")
    require(len(item_ids) == len(set(item_ids)), "Duplicate item IDs in Java registration")

    bundle_ids = [item_id for item_id in item_ids if item_id == "bundle" or item_id.endswith("_bundle")]
    shulker_ids = java_array(blocks_source, "SHULKER_BOXES")
    minecraft_item_tags = data / "minecraft/tags/item"
    for tag_name, expected_ids, label in (
        ("bundles.json", bundle_ids, "Christmas stockings"),
        ("shulker_boxes.json", shulker_ids, "Christmas gift boxes"),
    ):
        tag_path = minecraft_item_tags / tag_name
        tag_doc = json_file(tag_path)
        expected_values = {f"{MOD_ID}:christmas_{item_id}" for item_id in expected_ids}
        require(tag_doc.get("replace") is False,
                f"Minecraft {label} item tag must merge with the vanilla tag")
        actual_values = {
            entry if isinstance(entry, str) else entry.get("id")
            for entry in tag_doc.get("values", [])
            if isinstance(entry, str) or (isinstance(entry, dict) and isinstance(entry.get("id"), str))
        }
        expected_vanilla_values = {f"minecraft:{item_id}" for item_id in expected_ids}
        require(expected_vanilla_values.issubset(actual_values),
                f"Minecraft {label} item tag lost vanilla entries: "
                + ", ".join(sorted(expected_vanilla_values - actual_values)))
        require(expected_values.issubset(actual_values),
                f"Minecraft {label} item tag is missing Christmas dyeable items: "
                + ", ".join(sorted(expected_values - actual_values)))

    mob_names = ("witch", "iron_golem", "pig", "enderman", "slime", "bee", "creeper", "shulker")
    mob_source = (java / "ModChristmasMobs.java").read_text(encoding="utf-8")
    mob_spawner_source = (java / "mixin/ChristmasNaturalSpawnerMixin.java").read_text(encoding="utf-8")
    require('copyPlacement(placementData, "shulker", SHULKER)' not in mob_source
            and 'addIfMissing(builder, entries, "shulker")' not in mob_spawner_source
            and 'isVanilla(baseType, "shulker")' not in mob_spawner_source,
            "Christmas shulkers must not be registered for natural spawning or added to biome spawn lists")
    christmas_spawn_source = (java / "ChristmasMobSpawns.java").read_text(encoding="utf-8")
    require("DEFAULT_CHRISTMAS_CHANCE_PERCENT = 50" in christmas_spawn_source
            and "COLD_BIOME_CHRISTMAS_CHANCE_PERCENT = 70" in christmas_spawn_source
            and "random.nextInt(100) < chancePercent" in christmas_spawn_source,
            "Christmas mob spawn chances must be 50% by default and 70% in cold biomes")
    require('@Inject(method = "mobsAt"' in mob_spawner_source
            and "Weighted<" in mob_spawner_source
            and "weighted.weight()" in mob_spawner_source
            and "Math.multiplyExact(weight, 10)" in mob_spawner_source
            and "Math.multiplyExact(weight, variantSharePerTen)" in mob_spawner_source
            and "variantSharePerTen = winter && christmasType != ModChristmasMobs.SLIME ? 7 : 5" in mob_spawner_source
            and "new MobSpawnSettings.SpawnerData(christmasType, spawnData.count())" in mob_spawner_source
            and 'addIfMissing(candidates, entries, "bee")' not in mob_spawner_source
            and 'addIfMissing(candidates, entries, "pig")' in mob_spawner_source
            and '@Inject(method = "getRandomSpawnMobAt"' not in mob_spawner_source,
            "Natural spawn variants must exist in the weighted candidate list with a 70/30 or 50/50 weight split; bees must not be added as standalone winter spawns")
    village_golem_source = (java / "mixin/ChristmasVillageGolemMixin.java").read_text(encoding="utf-8")
    require("ChristmasMobSpawns.rollSpawnChance(level.getRandom(), christmasChancePercent)" in village_golem_source
            and "ChristmasMobSpawns.COLD_BIOME_CHRISTMAS_CHANCE_PERCENT" in village_golem_source
            and "ChristmasMobSpawns.DEFAULT_CHRISTMAS_CHANCE_PERCENT" in village_golem_source,
            "Village golems must use 70/30 in cold biomes and 50/50 in all other biomes")
    require("@ModifyArg" in village_golem_source
            and "method = \"spawnGolemIfNeeded\"" in village_golem_source
            and "SpawnUtil;trySpawnMob(" in village_golem_source
            and "index = 0" in village_golem_source
            and "ChristmasMobSpawns.isWinterBiome" in village_golem_source
            and "@Redirect" not in village_golem_source,
            "Winter village golems must replace only the EntityType argument of Villager.spawnGolemIfNeeded SpawnUtil.trySpawnMob")
    mob_items_source = (java / "ChristmasMobSpawnEggs.java").read_text(encoding="utf-8")
    mod_items_source = (java / "ModItems.java").read_text(encoding="utf-8")
    require("slime_spawn_egg" in java_array(mod_items_source, "CLONED_ITEMS")
            and '"slime_spawn_egg".equals(vanillaId)' in mod_items_source
            and "properties.spawnEgg(ModChristmasMobs.SLIME)" in mod_items_source
            and 'ModItems.addCustomItem("christmas_slime_spawn_egg"' not in mob_items_source,
            "Christmas slime spawn egg must reuse the single item registered by ModItems without a duplicate creative-tab alias")
    for mob_id in mob_names:
        require(f'"christmas_{mob_id}"' in mob_source, f"Missing Christmas mob registration: {mob_id}")
        egg_id = f"christmas_{mob_id}_spawn_egg"
        require(egg_id in mob_items_source or mob_id == "slime", f"Missing mob spawn egg: {egg_id}")
        item_path = assets / MOD_ID / "items" / f"{egg_id}.json"
        require(item_path.is_file(), f"Missing generated mob spawn egg model: {egg_id}")
        item_definition = json.loads(item_path.read_text(encoding="utf-8"))
        model_definition = item_definition.get("model", {})
        require(model_definition.get("type") == "minecraft:model"
                and model_definition.get("model") == expected_spawn_egg_model(egg_id),
                f"Spawn egg does not use its dedicated vanilla 26.3 model: {egg_id}")
        if egg_id == "christmas_slime_spawn_egg":
            custom_model = json_file(assets / MOD_ID / "models/item/christmas_slime_spawn_egg.json")
            require(custom_model.get("parent") == "minecraft:item/generated"
                    and custom_model.get("textures", {}).get("layer0") == f"{MOD_ID}:item/slime_spawn_egg",
                    "Christmas slime spawn egg must use the exact custom texture supplied by the source pack")
    for relative in (
        "textures/entity/witch.png", "textures/entity/iron_golem/iron_golem.png",
        "textures/entity/pig/pig.png", "textures/entity/enderman/enderman.png",
        "textures/entity/slime/slime.png", "textures/entity/creeper/creeper.png",
        "textures/entity/bee/bee.png", "textures/entity/bee/bee_angry.png",
        "textures/entity/bee/bee_nectar.png", "textures/entity/bee/bee_angry_nectar.png",
        "textures/entity/shulker/shulker.png",
    ):
        require((assets / MOD_ID / relative).is_file(), f"Missing mob texture: {relative}")
    for filename in ("bee.jem", "creeper.jem", "iron_golem.jem", "shulker.jem", "pig.jem", "creeper_charge.jem"):
        require((assets / MOD_ID / "optifine/cem" / filename).is_file(), f"Missing CEM file: {filename}")
    for filename in ("pig_animations.jpm", "pig.properties", "creeper_animations.jpm", "iron_golem_animations.jpm"):
        require((assets / MOD_ID / "optifine/cem" / filename).is_file(), f"Missing Fresh Animations pig companion asset: {filename}")
    require((assets / MOD_ID / "optifine/random/entity/bee/bee18.png").is_file()
            and (assets / MOD_ID / "optifine/random/entity/shulker/shulker_red.properties").is_file(),
            "Missing Bee/Shulker ETF random texture data")
    json_paths = list(assets.rglob("*.json")) + list(data.rglob("*.json"))
    for path in json_paths:
        json_file(path)
    png_paths = list(assets.rglob("*.png"))
    for path in png_paths:
        require(path.read_bytes().startswith(bytes.fromhex("89504e470d0a1a0a")), f"Invalid PNG: {path}")

    with zipfile.ZipFile(ROOT / "assets-source/packs/ChristmasPack_26.3_v3.3.zip") as source_pack:
        source_pack_paths = set(source_pack.namelist())

        mob_base_textures = {
            "assets/minecraft/textures/entity/witch.png": "textures/entity/witch.png",
            "assets/minecraft/textures/entity/iron_golem/iron_golem.png": "textures/entity/iron_golem/iron_golem.png",
            "assets/minecraft/textures/entity/pig/pig.png": "textures/entity/pig/pig.png",
            "assets/minecraft/textures/entity/enderman/enderman.png": "textures/entity/enderman/enderman.png",
            "assets/minecraft/textures/entity/slime/slime.png": "textures/entity/slime/slime.png",
            "assets/minecraft/optifine/random/entity/creeper/creeper2.png": "textures/entity/creeper/creeper.png",
        }
        for source_path, relative_path in mob_base_textures.items():
            require(source_path in source_pack_paths, f"Source pack is missing mob texture: {source_path}")
            generated_path = assets / MOD_ID / relative_path
            require(generated_path.is_file(), f"Generated mob texture is missing: {relative_path}")
            source_bytes = source_pack.read(source_path)
            generated_bytes = generated_path.read_bytes()
            require(generated_bytes == source_bytes,
                    f"Generated mob texture differs from the exact source-pack image: {relative_path}")
            if relative_path == "textures/entity/pig/pig.png":
                require(len(generated_bytes) >= 24
                        and int.from_bytes(generated_bytes[16:20], "big") == 64
                        and int.from_bytes(generated_bytes[20:24], "big") == 32,
                        "The Christmas pig texture must preserve its exact 64x32 source UV atlas")

        for mob_id, expected_count in (("bee", 4), ("shulker", 17)):
            source_prefix = f"assets/minecraft/textures/entity/{mob_id}/"
            source_paths = sorted(
                path for path in source_pack_paths
                if path.startswith(source_prefix) and path.endswith(".png")
            )
            require(len(source_paths) == expected_count,
                    f"Expected {expected_count} base {mob_id} textures, found {len(source_paths)}")
            for source_path in source_paths:
                relative_path = source_path.removeprefix("assets/minecraft/")
                generated_path = assets / MOD_ID / relative_path
                require(generated_path.is_file()
                        and generated_path.read_bytes() == source_pack.read(source_path),
                        f"Generated {mob_id} texture differs from the exact source-pack image: {relative_path}")

        for filename in ("bee.jem", "shulker.jem"):
            source_path = f"assets/minecraft/optifine/cem/{filename}"
            generated_path = assets / MOD_ID / "optifine/cem" / filename
            require(source_path in source_pack_paths, f"Source pack is missing mob CEM: {filename}")
            source_document = json.loads(source_pack.read(source_path).decode("utf-8"))
            require(source_document.get("models"), f"Source mob CEM has no model parts: {filename}")
            expected_document, remapped_count = normalize_cem_document(source_document, filename)
            generated_document = json.loads(generated_path.read_text(encoding="utf-8")) if generated_path.is_file() else None
            if filename in CEM_PART_REMAPS:
                require(remapped_count > 0,
                        f"Source CEM does not contain expected OptiFine part names for {filename}")
            require(generated_document == expected_document,
                    f"Generated CEM must preserve source geometry/UVs and change only the required part names: {filename}")

        require(FRESH_ANIMATIONS_PACK.is_file(), f"Missing committed Fresh Animations archive: {FRESH_ANIMATIONS_PACK.name}")
        with zipfile.ZipFile(FRESH_ANIMATIONS_PACK) as fresh_pack:
            fresh_paths = set(fresh_pack.namelist())
            fresh_base = "assets/minecraft/optifine/cem/"
            pig_source_member = fresh_base + "pig.jem"
            pig_source = json.loads(fresh_pack.read(pig_source_member).decode("utf-8"))
            require(pig_source.get("textureSize") == [64, 64],
                    "Fresh Animations pig.jem source atlas changed; review pig UV compatibility")
            expected_pig, remapped_count = normalize_cem_document(pig_source, "pig.jem")
            require(remapped_count == 0
                    and {"head", "root", "body", "leg1", "leg2", "leg3", "leg4"}.issubset(
                        {part.get("part") for part in expected_pig.get("models", []) if isinstance(part, dict)}),
                    "Fresh Animations pig model must preserve its vanilla OptiFine part identifiers for the EMF model alias")
            expected_pig["textureSize"] = [64, 32]
            packaged_pig_path = assets / MOD_ID / "optifine/cem/pig.jem"
            require(json_file(packaged_pig_path) == expected_pig,
                    "Christmas pig CEM must preserve Fresh Animations geometry/UVs, remap only the four leg parts, and use the 64x32 Christmas skin atlas")
            for filename in ("pig_animations.jpm", "pig.properties"):
                source_member = fresh_base + filename
                require(source_member in fresh_paths, f"Fresh Animations archive is missing {filename}")
                generated_path = assets / MOD_ID / "optifine/cem" / filename
                require(generated_path.is_file()
                        and generated_path.read_bytes() == fresh_pack.read(source_member),
                        f"Christmas pig Fresh Animations companion differs from its source: {filename}")
            require(not (assets / MOD_ID / "optifine/cem" / "pig_baby.jem").exists(),
                    "Do not apply the 32x32 Fresh Animations baby model to the 64x32 Christmas pig texture")

            for mob, decoration_ids in (("creeper", ("hat", "bone")), ("iron_golem", ("hat",))):
                fresh_document = json.loads(fresh_pack.read(fresh_base + mob + ".jem").decode("utf-8"))
                source_document = json.loads(source_pack.read(f"assets/minecraft/optifine/cem/{mob}.jem").decode("utf-8"))
                expected_document = merge_christmas_head_decorations(
                    fresh_document, source_document, decoration_ids,
                    (0, 0, -2) if mob == "iron_golem" else (0, 0, 0)
                )
                if mob == "creeper":
                    expected_document["textureSize"] = [64, 64]
                generated_path = assets / MOD_ID / "optifine/cem" / (mob + ".jem")
                generated_document = json_file(generated_path)
                difference = first_json_difference(generated_document, expected_document)
                require(difference is None,
                        f"Christmas {mob} CEM must retain Fresh Animations rig and attach pack decorations to animated head2; first difference: {difference}")
                animation_path = assets / MOD_ID / "optifine/cem" / (mob + "_animations.jpm")
                require(animation_path.is_file()
                        and animation_path.read_bytes() == fresh_pack.read(fresh_base + mob + "_animations.jpm"),
                        f"Christmas {mob} animation companion must be copied byte-for-byte from Fresh Animations")
            fresh_charge = json.loads(fresh_pack.read(fresh_base + "creeper_charge.jem").decode("utf-8"))
            source_creeper = json.loads(source_pack.read("assets/minecraft/optifine/cem/creeper.jem").decode("utf-8"))
            expected_charge = merge_christmas_head_decorations(
                fresh_charge, source_creeper, ("hat", "bone"), (0, 0, 0)
            )
            expected_charge["textureSize"] = [64, 64]
            require(json_file(assets / MOD_ID / "optifine/cem/creeper_charge.jem") == expected_charge,
                    "Charged Christmas creeper must retain its Fresh Animations rig and festive head decorations")

        for excluded_model in ("head_creeper.jem", "shulker_box.jem"):
            require(not (assets / MOD_ID / "optifine/cem" / excluded_model).exists(),
                    f"Non-mob CEM must not be copied as a mob model: {excluded_model}")

        for mob_id, expected_count in (("bee", 72), ("shulker", 34)):
            source_prefix = f"assets/minecraft/optifine/random/entity/{mob_id}/"
            source_paths = sorted(
                path for path in source_pack_paths
                if path.startswith(source_prefix) and not path.endswith("/")
            )
            require(len(source_paths) == expected_count,
                    f"Expected {expected_count} {mob_id} ETF files, found {len(source_paths)}")
            for source_path in source_paths:
                relative_path = source_path.removeprefix("assets/minecraft/")
                generated_path = assets / MOD_ID / relative_path
                require(generated_path.is_file()
                        and generated_path.read_bytes() == source_pack.read(source_path),
                        f"Generated {mob_id} ETF file differs from the exact source-pack file: {relative_path}")

        mob_renderers_source = (java / "ChristmasMobRenderers.java").read_text(encoding="utf-8")
        renderer_specs = {
            "WITCH": "ChristmasWitchRenderer",
            "IRON_GOLEM": "ChristmasIronGolemRenderer",
            "PIG": "ChristmasPigRenderer",
            "ENDERMAN": "ChristmasEndermanRenderer",
            "SLIME": "ChristmasSlimeRenderer",
            "BEE": "ChristmasBeeRenderer",
            "CREEPER": "ChristmasCreeperRenderer",
            "SHULKER": "ChristmasShulkerRenderer",
        }
        for mob_id, renderer in renderer_specs.items():
            require(f"EntityRenderers.register(ModChristmasMobs.{mob_id}, {renderer}::new)" in mob_renderers_source,
                    f"Missing isolated renderer registration for Christmas {mob_id.lower()}")
        for model_id in ("bee", "creeper", "iron_golem", "shulker"):
            require(f'ModelLayerLocation(ChristmasLeaves.id("{model_id}"), "main")' in mob_renderers_source,
                    f"Missing namespaced CEM model layer for {model_id}")
        pig_accessor_source = (java / "mixin/PigRendererAccessor.java").read_text(encoding="utf-8")
        mixin_config_source = json_file(resources / "christmas-collection.mixins.json")
        require(all(f'ModelLayerLocation(ChristmasLeaves.id("pig"), "{layer}")' in mob_renderers_source
                    for layer in ("main", "baby"))
                and "ChristmasPigRenderer" in mob_renderers_source
                and "PigVariant.ModelType.NORMAL" in mob_renderers_source
                and "PigVariant.ModelType.COLD" in mob_renderers_source
                and "ChristmasPigModel extends PigModel" in mob_renderers_source
                and "LayerDefinition.create(createBasePigModel(deformation), 64, 32)" in mob_renderers_source
                and "createBabyBodyLayer" in mob_renderers_source
                and "ChristmasPigEmfModelMappingMixin" in mixin_config_source.get("client", [])
                and '@Pseudo' in (java / "mixin/ChristmasPigEmfModelMappingMixin.java").read_text(encoding="utf-8")
                and 'traben.entity_model_features.models.EMFModelMappings' in (java / "mixin/ChristmasPigEmfModelMappingMixin.java").read_text(encoding="utf-8")
                and '"christmas_leaves:pig" -> "pig"' in (java / "mixin/ChristmasPigEmfModelMappingMixin.java").read_text(encoding="utf-8")
                and '"christmas_leaves:creeper", "christmas_leaves:creeper_charge" -> "creeper"' in (java / "mixin/ChristmasPigEmfModelMappingMixin.java").read_text(encoding="utf-8")
                and '"christmas_leaves:iron_golem" -> "iron_golem"' in (java / "mixin/ChristmasPigEmfModelMappingMixin.java").read_text(encoding="utf-8")
                and "new ChristmasPigModel(c.bakeLayer(PIG_LAYER))" in mob_renderers_source
                and "new ChristmasPigModel(c.bakeLayer(PIG_BABY_LAYER))" in mob_renderers_source
                and "ColdPigModel" not in mob_renderers_source
                and "BabyPigModel" not in mob_renderers_source
                and "christmas$setModels" in mob_renderers_source
                and '@Accessor("models")' in pig_accessor_source
                and "@Mutable" in pig_accessor_source
                and "PigRendererAccessor" in mixin_config_source.get("client", []),
                "Christmas pig renderer must use the 64x64-compatible classic pig UV model for both variants and its baby transform")

        source_menu_paths = menu_gui_resources(source_pack.namelist())
        require(MENU_GUI_REQUIRED_RESOURCES.issubset(source_menu_paths),
                "Source resource pack is missing required main-menu GUI resources")
        hud_paths = [path for path in source_menu_paths if path.startswith(MENU_GUI_HUD_PREFIX)]
        social_paths = [path for path in source_menu_paths if path.startswith(MENU_GUI_SOCIAL_PREFIX)]
        require(len(hud_paths) == 47 and len(social_paths) == 7,
                f"Expected 47 HUD and 7 social GUI sprites, found {len(hud_paths)} and {len(social_paths)}")
        for source_path in source_menu_paths:
            generated_path = assets / source_path[len("assets/"):]
            require(generated_path.is_file(),
                    f"Generated resources are missing GUI file: {source_path}")
            require(generated_path.read_bytes() == source_pack.read(source_path),
                    f"Generated GUI file differs from source pack: {source_path}")

        for painting_id, spec in PAINTINGS.items():
            image = source_pack.read(spec["source"])
            expected_dimensions = (spec["width"] * 16, spec["height"] * 16)
            require(len(image) >= 24 and image[:8] == bytes.fromhex("89504e470d0a1a0a")
                    and image[12:16] == b"IHDR"
                    and (int.from_bytes(image[16:20], "big"), int.from_bytes(image[20:24], "big")) == expected_dimensions,
                    f"Source painting {painting_id} must be a valid {expected_dimensions[0]}x{expected_dimensions[1]} PNG")
            generated_image = assets / MOD_ID / "textures/painting" / f"{painting_id}.png"
            require(generated_image.is_file() and generated_image.read_bytes() == image,
                    f"Generated painting texture differs from source pack: {painting_id}")
            variant_path = data / MOD_ID / "painting_variant" / f"{painting_id}.json"
            require(json_file(variant_path) == painting_variant_document(painting_id, spec),
                    f"Incorrect painting variant definition: {painting_id}")

        placeable_tag = json_file(data / "minecraft/tags/painting_variant/placeable.json")
        placeable_values = {
            entry if isinstance(entry, str) else entry.get("id")
            for entry in placeable_tag.get("values", [])
            if isinstance(entry, str) or (isinstance(entry, dict) and isinstance(entry.get("id"), str))
        }
        require(placeable_tag.get("replace") is False
                and {f"{MOD_ID}:{painting_id}" for painting_id in PAINTINGS}.issubset(placeable_values),
                "Christmas paintings must be added to minecraft:painting_variant/placeable without replacing vanilla entries")

        source_splashes = source_pack.read(SPLASHES_SOURCE)
        generated_splashes = assets / MOD_ID / "texts/splashes.txt"
        require(generated_splashes.is_file() and generated_splashes.read_bytes() == source_splashes,
                "Holiday splash texts differ from the committed resource-pack source")
        splash_lines = [
            line.strip() for line in source_splashes.decode("utf-8").splitlines()
            if line.strip() and not line.lstrip().startswith("#")
        ]
        require(len(splash_lines) == 54,
                f"Expected 54 holiday splash texts, found {len(splash_lines)}")

    mixin_config = json_file(resources / "christmas-collection.mixins.json")
    require("SplashManagerMixin" in mixin_config.get("client", []),
            "SplashManagerMixin must be registered as a client-only mixin")
    splash_mixin_source = (java / "mixin/SplashManagerMixin.java").read_text(encoding="utf-8")
    require("SplashManager.class" in splash_mixin_source
            and 'method = "apply"' in splash_mixin_source
            and "openAsReader" in splash_mixin_source
            and ("Component.literal" in splash_mixin_source or "Component::literal" in splash_mixin_source),
            "SplashManagerMixin must append custom lines after vanilla splash loading")

    snowman_blockstate_path = assets / MOD_ID / "blockstates/christmas_peony.json"
    snowman_blockstate = json_file(snowman_blockstate_path)
    snowman_rotations = {"north": 0, "east": 90, "south": 180, "west": 270}
    expected_snowman_variants = {}
    for half, model in (("lower", "snowman_bottom"), ("upper", "snowman_top")):
        for facing, rotation in snowman_rotations.items():
            variant = {"model": f"{MOD_ID}:block/peony/{model}"}
            if rotation:
                variant["y"] = rotation
            expected_snowman_variants[f"half={half},facing={facing}"] = variant
    require(snowman_blockstate == {"variants": expected_snowman_variants},
            "Christmas snowman must use the player-facing BlockState variants and original Blockbench models")
    snowman_source = (java / "ChristmasSnowmanBlock.java").read_text(encoding="utf-8")
    require("extends DoublePlantBlock" in snowman_source
            and "BlockStateProperties.HORIZONTAL_FACING" in snowman_source
            and "context.getHorizontalDirection().getOpposite()" in snowman_source
            and 'case "peony" -> new ChristmasSnowmanBlock(properties)' in blocks_source
            and "ChristmasSnowmanBlock(properties)" in blocks_source,
            "Christmas peony must face the player on placement without changing the vanilla peony")

    mug_designs = ("candycane", "creeper", "flannel", "gingerbread", "present", "spots", "snowflakes", "snowman")
    mug_facings = ("south", "west", "north", "east")
    mug_state = json_file(assets / MOD_ID / "blockstates/christmas_flower_pot.json")
    mug_rotations = {"west": 0, "north": 90, "east": 180, "south": 270}
    expected_mug_states = {}
    for design in mug_designs:
        for facing, rotation in mug_rotations.items():
            state = f"design={design},handle_facing={facing}"
            expected = {"model": f"{MOD_ID}:block/pot_mugs/{design}"}
            if rotation:
                expected["y"] = rotation
            expected_mug_states[state] = expected
    require(mug_state.get("variants") == expected_mug_states,
            "Christmas mug must map the model's original west-facing handle to the player's right for all eight designs")
    mug_java_source = (java / "ChristmasMugBlock.java").read_text(encoding="utf-8")
    mug_item_source = (java / "ChristmasMugItem.java").read_text(encoding="utf-8")
    potted_java_source = (java / "ChristmasPottedFlowerBlock.java").read_text(encoding="utf-8")
    potted_registry_source = (java / "ModPottedFlowers.java").read_text(encoding="utf-8")
    require("context.getHorizontalDirection().getClockWise()" in mug_java_source
            and "context.getLevel().getRandom().nextInt(designs.length)" in mug_java_source
            and "getClickedPos().asLong()" not in mug_java_source
            and "getUUID()" not in mug_java_source
            and "context.getLevel().isClientSide()" in mug_item_source
            and "return InteractionResult.SUCCESS;" in mug_item_source
            and "return super.useOn(context);" in mug_item_source
            and "new ChristmasMugItem(copy, itemProperties)" in blocks_source
            and "ModPottedFlowers.getForFlower(blockItem.getBlock())" in mug_java_source
            and "level.setBlockAndUpdate(pos, emptyMug)" in potted_java_source
            and "Block.column(6.0, 0.0, 6.0)" in potted_java_source
            and "getShape(" in potted_java_source
            and "extends Block" in potted_java_source
            and "extends FlowerPotBlock" not in potted_java_source
            and "new ChristmasPottedFlowerBlock(flower, properties)" in potted_registry_source
            and "new FlowerPotBlock(flower, properties)" in potted_registry_source,
            "Mugs must use server-authoritative random designs without client ghost placement and match the vanilla pot outline")
    for flower in java_array(blocks_source, "FLOWERS"):
        potted_state = json_file(assets / MOD_ID / "blockstates" / f"christmas_potted_{flower}.json")
        require(len(potted_state.get("multipart", [])) == 33,
                f"Christmas potted mug must contain 32 design/facing choices and one flower overlay: {flower}")
        require((assets / MOD_ID / "models/block/potted_flower_overlay" / f"{flower}.json").is_file(),
                f"Missing Christmas potted flower overlay model: {flower}")
        loot = json_file(data / MOD_ID / "loot_table/blocks" / f"christmas_potted_{flower}.json")
        loot_items = {node.get("name") for node in nested(loot) if isinstance(node.get("name"), str)}
        require(all(pool.get("condition") == {"type": "minecraft:survives_explosion"} for pool in loot.get("pools", []))
                and len(loot.get("pools", [])) == 2,
                f"Christmas potted flower loot must use two valid survival-conditioned pools: {flower}")
        require({f"{MOD_ID}:christmas_flower_pot", f"{MOD_ID}:christmas_{flower}"}.issubset(loot_items),
                f"Christmas potted flower loot must return the mug and matching flower: {flower}")

        vanilla_overlay_path = assets / MOD_ID / "models/block/potted_flower_overlay" / f"vanilla_{flower}.json"
        vanilla_overlay = json_file(vanilla_overlay_path)
        require(vanilla_overlay.get("textures", {}).get("plant") == f"minecraft:block/{flower}",
                f"Vanilla flower mug overlay must use the vanilla {flower} texture")
        vanilla_mug_state = json_file(assets / MOD_ID / "blockstates" / f"christmas_mug_potted_{flower}.json")
        require(len(vanilla_mug_state.get("multipart", [])) == 33,
                f"Mug with vanilla {flower} must contain 32 mug variants and one flower overlay")
        vanilla_mug_loot = json_file(data / MOD_ID / "loot_table/blocks" / f"christmas_mug_potted_{flower}.json")
        vanilla_mug_items = {node.get("name") for node in nested(vanilla_mug_loot) if isinstance(node.get("name"), str)}
        require({f"{MOD_ID}:christmas_flower_pot", f"minecraft:{flower}"}.issubset(vanilla_mug_items),
                f"Mug with vanilla {flower} must drop the mug and the original vanilla flower")

        vanilla_potted_state = json_file(assets / MOD_ID / "blockstates" / f"christmas_vanilla_potted_{flower}.json")
        vanilla_potted_model = json_file(assets / MOD_ID / "models/block/vanilla_potted_flowers" / f"{flower}.json")
        require(vanilla_potted_state.get("variants") == {
                    "": {"model": f"{MOD_ID}:block/vanilla_potted_flowers/{flower}"}
                }
                and vanilla_potted_model.get("parent") == "minecraft:block/flower_pot_cross"
                and vanilla_potted_model.get("textures", {}).get("plant") == f"{MOD_ID}:block/{flower}",
                f"Vanilla flowerpot must render Christmas {flower} in a standard pot")
        vanilla_potted_loot = json_file(data / MOD_ID / "loot_table/blocks" / f"christmas_vanilla_potted_{flower}.json")
        vanilla_potted_items = {node.get("name") for node in nested(vanilla_potted_loot) if isinstance(node.get("name"), str)}
        require({"minecraft:flower_pot", f"{MOD_ID}:christmas_{flower}"}.issubset(vanilla_potted_items),
                f"Standard pot with Christmas {flower} must drop a vanilla flower pot and the flower")
    for design in mug_designs:
        mug_model = json_file(assets / MOD_ID / "models/block/pot_mugs" / f"{design}.json")
        require(mug_model.get("textures", {}).get("flowerpot") == f"{MOD_ID}:block/pot_mugs/{design}"
                and (assets / MOD_ID / "textures/block/pot_mugs" / f"{design}.png").is_file(),
                f"Missing or incorrectly referenced Christmas mug model/texture: {design}")

    for lily_model_name in ("floe", "floe_2"):
        lily_model_path = assets / MOD_ID / "models/block/lily_pad" / f"{lily_model_name}.json"
        lily_model = json_file(lily_model_path)
        require("minecraft:block/packed_ice" in lily_model.get("textures", {}).values()
                and "block/packed_ice" not in lily_model.get("textures", {}).values(),
                f"Christmas lily-pad model must reference the vanilla packed-ice texture explicitly: {lily_model_name}")

    tree_replacement_source = (java / "TreeFoliageReplacement.java").read_text(encoding="utf-8")
    tree_decorator_mixin_path = java / "mixin/TreeDecoratorContextMixin.java"
    tree_decorator_mixin_source = tree_decorator_mixin_path.read_text(encoding="utf-8")
    mixin_config_source = json_file(resources / "christmas-collection.mixins.json")
    beacon_menu_mixin_source = (java / "mixin/BeaconMenuMixin.java").read_text(encoding="utf-8")
    piston_head_mixin_source = (java / "mixin/PistonHeadBlockMixin.java").read_text(encoding="utf-8")
    piston_base_mixin_source = (java / "mixin/PistonBaseBlockMixin.java").read_text(encoding="utf-8")
    require("BeaconMenuMixin" in mixin_config_source.get("mixins", [])
            and "@Mixin(BeaconMenu.class)" in beacon_menu_mixin_source
            and "ContainerLevelAccess" in beacon_menu_mixin_source
            and "isWithinBlockInteractionRange(pos, 4.0)" in beacon_menu_mixin_source,
            "Christmas beacon menu must accept the Christmas beacon while preserving vanilla distance checks")
    require("PistonHeadBlockMixin" in mixin_config_source.get("mixins", [])
            and "@Mixin(PistonHeadBlock.class)" in piston_head_mixin_source
            and 'method = "isFittingBase"' in piston_head_mixin_source
            and 'ModBlocks.getChristmasBlock("sticky_piston")' in piston_head_mixin_source
            and "PistonType.STICKY" in piston_head_mixin_source
            and "BlockStateProperties.EXTENDED" in piston_head_mixin_source
            and "DirectionalBlock.FACING" in piston_head_mixin_source
            and "cir.setReturnValue(true)" in piston_head_mixin_source,
            "Christmas sticky piston head must accept only its matching extended Christmas base")
    require("PistonBaseBlockMixin" in mixin_config_source.get("mixins", [])
            and "@Mixin(PistonBaseBlock.class)" in piston_base_mixin_source
            and 'method = "moveBlocks"' in piston_base_mixin_source
            and "Blocks;PISTON_HEAD" in piston_base_mixin_source
            and "PISTON_HEAD:Lnet/minecraft/world/level/block/Block;" in piston_base_mixin_source
            and "ModBlocks.getChristmasStickyPistonHead()" in piston_base_mixin_source
            and "registerChristmasStickyPistonHead()" in blocks_source,
            "Only the Christmas sticky piston must create its dedicated Christmas head block")
    require("Blocks.VINE" in tree_replacement_source
            and 'ModBlocks.getChristmasBlock("vine")' in tree_replacement_source
            and "withPropertiesOf(originalState)" in tree_replacement_source
            and "@Mixin(TreeDecorator.Context.class)" in tree_decorator_mixin_source
            and 'method = "setBlock"' in tree_decorator_mixin_source
            and "TreeDecoratorContextMixin" in mixin_config_source.get("mixins", []),
            "Christmas sapling growth must replace decorator-placed vanilla vines with Christmas vines")

    piston_generator = runpy.run_path(str(ROOT / "tools/generate_piston_head_assets.py"))
    piston_head_state_path = assets / MOD_ID / "blockstates/christmas_sticky_piston_head.json"
    piston_head_model_path = assets / MOD_ID / "models/block/christmas_piston_head_sticky.json"
    piston_head_short_model_path = assets / MOD_ID / "models/block/christmas_piston_head_short_sticky.json"
    piston_head_texture_path = assets / MOD_ID / "textures/block/piston_top_sticky.png"
    for required_path in (piston_head_state_path, piston_head_model_path, piston_head_short_model_path, piston_head_texture_path):
        require(required_path.is_file(), f"Missing generated Christmas sticky piston head asset: {required_path.relative_to(ROOT)}")
    require(json_file(piston_head_state_path) == piston_generator["make_blockstate"](),
            "Christmas sticky piston head blockstate does not cover every facing/short/type combination")
    require(json_file(piston_head_model_path) == piston_generator["make_sticky_model"]()
            and json_file(piston_head_short_model_path) == piston_generator["make_sticky_model"](short=True),
            "Christmas sticky piston head models must preserve vanilla geometry and override only the sticky platform texture")
    with zipfile.ZipFile(ROOT / "assets-source/packs/ChristmasPack_26.3_v3.3.zip") as source_pack:
        require(piston_head_texture_path.read_bytes() == source_pack.read(piston_generator["SOURCE_TEXTURE"]),
                "Christmas sticky piston head texture must match the committed source pack byte-for-byte")

    garland_block_id = "christmas_garland"
    garland_model_path = assets / MOD_ID / "models/block" / f"{garland_block_id}.json"
    garland_texture_path = assets / MOD_ID / "textures/block" / f"{garland_block_id}.png"
    garland_specular_texture_path = assets / MOD_ID / "textures/block" / f"{garland_block_id}_s.png"
    garland_corner_model_path = assets / MOD_ID / "models/block/christmas_garland_outer_corner.json"
    garland_corner_texture_path = assets / MOD_ID / "textures/block/christmas_garland_outer_corner.png"
    garland_blockstate_path = assets / MOD_ID / "blockstates" / f"{garland_block_id}.json"
    garland_item_path = assets / MOD_ID / "items" / f"{garland_block_id}.json"
    garland_loot_path = data / MOD_ID / "loot_table/blocks" / f"{garland_block_id}.json"
    for required_path in (
        garland_model_path, garland_texture_path, garland_specular_texture_path,
        assets / MOD_ID / "models/block/christmas_garland_offset_8.json",
        assets / MOD_ID / "models/block/christmas_garland_offset_13.json",
        assets / MOD_ID / "models/block/christmas_garland_outer_corner_offset_8.json",
        assets / MOD_ID / "models/block/christmas_garland_outer_corner_offset_8_reversed.json",
        assets / MOD_ID / "models/block/christmas_garland_outer_corner_offset_13.json",
        assets / MOD_ID / "models/block/christmas_garland_outer_corner_offset_13_reversed.json",
        assets / MOD_ID / "models/block/christmas_garland_outer_corner_offset_15_75.json",
        assets / MOD_ID / "models/block/christmas_garland_outer_corner_offset_15_75_reversed.json",
        assets / MOD_ID / "models/block/christmas_garland_stypenka.json",
        assets / MOD_ID / "models/block/christmas_garland_dual.json",
        assets / MOD_ID / "models/block/christmas_garland_2vodnoi.json",
        assets / MOD_ID / "models/block/christmas_garland_2vodnoiforstairs.json",
        assets / MOD_ID / "models/block/christmas_garland_2vodnoiforstairs_reversed.json",
        assets / MOD_ID / "models/block/christmas_garland_stypenka_reversed.json",
        assets / MOD_ID / "models/block/christmas_garland_air.json",
        *[assets / MOD_ID / "models/block" / f"christmas_garland_stypenka2{suffix}.json"
          for suffix in ("", "_reversed")],
        assets / MOD_ID / "textures/block/christmas_garland_air.png",
        assets / MOD_ID / "textures/block/christmas_garland_air_s.png",
        assets / MOD_ID / "textures/block/christmas_garland_stypenka2.png",
        assets / MOD_ID / "textures/block/christmas_garland_stypenka2_s.png",
        assets / MOD_ID / "textures/particle/garland_wire.png",
        assets / MOD_ID / "textures/particle/garland_bulb.png",
        assets / MOD_ID / "particles/garland_wire.json",
        assets / MOD_ID / "particles/garland_bulb.json",
        assets / MOD_ID / "textures/block/christmas_garland_stypenka.png",
        assets / MOD_ID / "textures/block/christmas_garland_stypenka_s.png",
        garland_corner_model_path, garland_corner_texture_path,
        assets / MOD_ID / "models/block/christmas_garland_outer_corner_reversed.json",
        garland_blockstate_path, garland_item_path, garland_loot_path,
    ):
        require(required_path.is_file(),
                f"Missing generated wall-garland asset: {required_path.relative_to(ROOT)}")

    garland_recipe_path = data / MOD_ID / "recipe" / f"{garland_block_id}.json"
    require(garland_recipe_path.is_file(),
            "Missing generated wall-garland crafting recipe")
    require(json_file(garland_recipe_path) == christmas_garland_recipe(),
            "Wall-garland recipe must use three iron ingots, side glass blocks and yield 16 garlands")
    require(json_file(garland_loot_path) == christmas_garland_loot_table(),
            "Wall-garland loot must drop itself without a tool requirement, including when broken by hand")

    garland_model = json_file(garland_model_path)
    garland_elements = garland_model.get("elements", [])
    require(len(garland_elements) == 59,
            f"Wall-garland model must contain 59 cubes, found {len(garland_elements)}")
    emission_counts = {}
    for element in garland_elements:
        emission = element.get("light_emission", 0)
        emission_counts[emission] = emission_counts.get(emission, 0) + 1
    require(emission_counts == {15: 35, 0: 24},
            f"Wall-garland per-cube light emission mismatch: {emission_counts}")
    require(garland_model.get("textures") == {
                "0": f"{MOD_ID}:block/{garland_block_id}",
                "particle": "#0",
            },
            "Wall-garland model must keep its original texture and use it for break particles")
    require(garland_model.get("display", {}).get("gui", {}).get("rotation") == [22.5, 300.0, 0.0]
            and garland_model["display"]["gui"].get("scale") == [0.7, 0.7, 0.7],
            "Wall-garland item must use the opposite, more side-on GUI angle")
    element_from = [element["from"] for element in garland_elements]
    element_to = [element["to"] for element in garland_elements]
    bounds = (
        min(value[0] for value in element_from), max(value[0] for value in element_to),
        min(value[1] for value in element_from), max(value[1] for value in element_to),
        min(value[2] for value in element_from), max(value[2] for value in element_to),
    )
    require(bounds == (0, 2, 2.75, 16, 0, 16),
            f"Wall-garland attachment geometry changed: {bounds}")

    garland_blockstate = json_file(garland_blockstate_path)
    garland_generator = runpy.run_path(str(ROOT / "tools/generate_garland_assets.py"))

    original_garland_project = json_file(ROOT / "assets-source/blockbench/oeoqf.bbmodel")
    short_garland_project = json_file(ROOT / "assets-source/blockbench/oeoqfforp.bbmodel")
    continuation_project = json_file(ROOT / "assets-source/blockbench/prodolzhenie.bbmodel")
    continuation_rear_air_project = json_file(ROOT / "assets-source/blockbench/prodolzhenieinair.bbmodel")
    garland_generator["validate_continuation_parent_source"](original_garland_project, short_garland_project)
    garland_generator["validate_rear_air_continuation_source"](continuation_project, continuation_rear_air_project, "regular", 24)
    expected_item_display = garland_generator["make_garland_item_display"](original_garland_project.get("display"))
    require(garland_model.get("display") == expected_item_display,
            "Wall-garland item must use compact first/third-person and ground transforms with its side-on GUI angle")
    expected_short_garland = garland_generator["convert_model"](
        short_garland_project, expected_elements=54, expected_lights=30, expected_y_bounds=(3.75, 16)
    )[0]
    expected_short_garland["display"] = expected_item_display
    expected_short_offset_8 = garland_generator["offset_model_y"](
        expected_short_garland, 8, "continuation parent above a bottom slab"
    )
    expected_short_offset_13 = garland_generator["offset_model_y"](
        expected_short_garland, 13, "continuation parent above a closed bottom trapdoor"
    )
    expected_continuation, continuation_base_texture, continuation_labpbr_texture = garland_generator[
        "convert_auxiliary_model"
    ](continuation_project, "garland continuation", ["texture", "texture_s.png"], 92, 58,
      (0, 2, 2.75, 23.25, 0, 16), f"{MOD_ID}:block/christmas_garland")
    expected_continuation["display"] = garland_generator["make_garland_item_display"](
        original_garland_project.get("display"), gui_translation=[1.0, -1.0, 0.0]
    )
    continuation_rotated_source = [
        element for element in continuation_project["elements"]
        if element.get("rotation") not in (None, 0, 0.0, [0, 0, 0])
    ]
    require(len(continuation_rotated_source) == 6
            and all(element.get("rotation") == [0, -180, 0] for element in continuation_rotated_source),
            "Garland continuation source must retain its six 180-degree Y-rotated cubes")
    continuation_rotated_ids = {element["uuid"] for element in continuation_rotated_source}
    continuation_exported_pairs = zip(
        (element for element in continuation_project["elements"] if element.get("export", True)),
        expected_continuation["elements"],
    )
    for source_element, generated_element in continuation_exported_pairs:
        if source_element.get("uuid") in continuation_rotated_ids:
            require(generated_element.get("rotation") == {
                        "origin": source_element.get("origin", [8, 8, 8]),
                        "x": 0, "y": -180, "z": 0, "rescale": bool(source_element.get("rescale", False))
                    },
                    f"Garland continuation cube rotation was not preserved: {source_element['uuid']}")
    original_base_texture = next(texture for texture in original_garland_project["textures"] if texture["name"] == "texture")
    original_labpbr_texture = next(texture for texture in original_garland_project["textures"] if texture["name"] == "texture_s.png")
    require(garland_generator["texture_bytes"](continuation_base_texture, "continuation base", (128, 128))
            == garland_generator["texture_bytes"](original_base_texture, "original base", (128, 128))
            and garland_generator["texture_bytes"](continuation_labpbr_texture, "continuation LabPBR", (128, 128))
            == garland_generator["texture_bytes"](original_labpbr_texture, "original LabPBR", (128, 128)),
            "Garland continuation must reuse both original base and LabPBR texture bytes")
    expected_continuation_offset_8 = garland_generator["offset_model_y"](
        expected_continuation, 8, "continuation above a bottom slab"
    )
    expected_continuation_offset_13 = garland_generator["offset_model_y"](
        expected_continuation, 13, "continuation above a closed bottom trapdoor"
    )
    expected_continuation_rear_air = garland_generator["convert_auxiliary_model"](
        continuation_rear_air_project, "regular rear-air garland continuation", ["texture", "texture_s.png"], 116, 82,
        (-1, 2, 2.75, 23.25, 0, 16), f"{MOD_ID}:block/christmas_garland"
    )[0]
    expected_continuation_rear_air["display"] = expected_continuation["display"]
    expected_continuation_rear_air_offset_8 = garland_generator["offset_model_y"](expected_continuation_rear_air, 8, "rear-air continuation above a bottom slab")
    expected_continuation_rear_air_offset_13 = garland_generator["offset_model_y"](expected_continuation_rear_air, 13, "rear-air continuation above a closed bottom trapdoor")
    for model_name, expected_model in (
        ("christmas_garland_with_continuation", expected_short_garland),
        ("christmas_garland_with_continuation_offset_8", expected_short_offset_8),
        ("christmas_garland_with_continuation_offset_13", expected_short_offset_13),
        ("christmas_garland_continuation", expected_continuation),
        ("christmas_garland_continuation_offset_8", expected_continuation_offset_8),
        ("christmas_garland_continuation_offset_13", expected_continuation_offset_13),
        ("christmas_garland_continuation_rear_air", expected_continuation_rear_air),
        ("christmas_garland_continuation_rear_air_offset_8", expected_continuation_rear_air_offset_8),
        ("christmas_garland_continuation_rear_air_offset_13", expected_continuation_rear_air_offset_13),
    ):
        require(json_file(assets / MOD_ID / "models/block" / f"{model_name}.json") == expected_model,
                f"Generated garland continuation model differs from its verified Blockbench source: {model_name}")
    continuation_blockstate_path = assets / MOD_ID / "blockstates/christmas_garland_continuation.json"
    continuation_blockstate = json_file(continuation_blockstate_path)
    require(continuation_blockstate == garland_generator["make_continuation_blockstate"]()
            and len(continuation_blockstate.get("variants", {})) == 56,
            "Garland continuation blockstate must cover four facings, seven offsets and the rear_air state")
    continuation_item_path = assets / MOD_ID / "items/christmas_garland_continuation.json"
    require(json_file(continuation_item_path) == {
                "model": {"type": "minecraft:model", "model": f"{MOD_ID}:block/christmas_garland_continuation"}
            }, "Garland continuation item must point to its block model")
    continuation_loot_path = data / MOD_ID / "loot_table/blocks/christmas_garland_continuation.json"
    expected_continuation_loot = christmas_garland_loot_table()
    expected_continuation_loot["pools"][0]["entries"][0]["name"] = f"{MOD_ID}:christmas_garland_continuation"
    require(json_file(continuation_loot_path) == expected_continuation_loot,
            "Garland continuation must drop its own item when broken")
    garland_java = (java / "ChristmasGarlandBlock.java").read_text(encoding="utf-8")
    continuation_java = (java / "ChristmasGarlandContinuationBlock.java").read_text(encoding="utf-8")
    require("static void spawnGarlandParticles(" in garland_java
            and "static VoxelShape getGarlandShape(" in garland_java
            and 'OFFSET = IntegerProperty.create("offset", 0, 6)' in continuation_java
            and "state.getValue(OFFSET) >= 3" in continuation_java
            and "ChristmasGarlandBlock.getGarlandShape(state.getValue(FACING)" in continuation_java
            and "spawnDestroyByEntityParticles" in continuation_java
            and "spawnDestroyParticles" in continuation_java
            and "ChristmasGarlandBlock.spawnGarlandParticles(level, pos, entity)" in continuation_java
            and "ChristmasGarlandBlock.spawnGarlandParticles(level, pos, null)" in continuation_java
            and 'BooleanProperty.create("rear_air")' in continuation_java
            and "builder.add(FACING, OFFSET, REAR_AIR)" in continuation_java
            and "isRearAir(context.getLevel(), context.getClickedPos(), facing)" in continuation_java
            and "isRearAir(level, pos, facing)" in continuation_java
            and "pos.relative(facing.getOpposite())).isAir()" in continuation_java,
            "Continuation must dynamically select the rear-air model from the block behind its mounting face")
    mod_garland_java = (java / "ModGarland.java").read_text(encoding="utf-8")
    creative_tab_java = (java / "ModCreativeTab.java").read_text(encoding="utf-8")
    require("supportsContinuation" in continuation_java and "pos.above()" in continuation_java
            and "Direction facing = parent.getValue(FACING);" in continuation_java
            and "setValue(FACING, facing)" in continuation_java
            and "canSurvive" in continuation_java
            and "MODE_STAIR || mode == MODE_STAIR_REVERSED" in garland_java
            and "mode == MODE_STYPENKA2 || mode == MODE_STYPENKA2_REVERSED" in garland_java
            and "usesContinuationPairFlag" in garland_java
            and "STAIR_SIDE" in garland_java
            and "return 3;" in garland_java and "return 4;" in garland_java
            and "return 5;" in garland_java and "return 6;" in garland_java
            and "if (!(state.getBlock() instanceof ChristmasGarlandBlock)) return false;" in garland_java
            and garland_java.index("if (mode == MODE_STAIR || mode == MODE_STAIR_REVERSED) return true;")
                < garland_java.index("if (mode == MODE_STYPENKA2 || mode == MODE_STYPENKA2_REVERSED) return true;")
                < garland_java.index("if (mode == MODE_AUTO && state.getValue(DIAGONAL_PAIR)")
                < garland_java.index("if (state.getValue(DIAGONAL_PAIR)) return false;"),
            "Garland continuation must inherit facing and allow manual stypenka before rejecting other diagonal-pair modes")
    require("new ChristmasGarlandContinuationBlock" in mod_garland_java
            and "christmas_garland_continuation" in mod_garland_java
            and "stypenka_continuation" not in mod_garland_java
            and "ModGarland.CONTINUATION_ITEM" in creative_tab_java,
            "Garland continuation block/item must be registered and visible in the Christmas creative tab")
    snow_models = {int(entry["when"]["snow_layers"]): entry["apply"]["model"]
                   for entry in garland_blockstate.get("multipart", []) if "snow_layers" in entry.get("when", {})}
    require(snow_models == {
                1: "minecraft:block/snow_height2", 2: "minecraft:block/snow_height4",
                3: "minecraft:block/snow_height6", 4: "minecraft:block/snow_height8",
                5: "minecraft:block/snow_height10", 6: "minecraft:block/snow_height12",
                7: "minecraft:block/snow_height14", 8: "minecraft:block/snow_block",
            }, "Garland blockstate must overlay the correct vanilla snow model at all eight layer heights")
    for facing in ("east", "south", "west", "north"):
        for mode in ("10", "11"):
            require(any(entry.get("when", {}).get("facing") == facing
                        and entry.get("when", {}).get("mode") == mode
                        and entry.get("apply", {}).get("model") == f"{MOD_ID}:block/christmas_garland_2vodnoi"
                        for entry in garland_blockstate.get("multipart", [])),
                    f"2vodnoi automatic/manual mode {mode} must render on facing {facing}")
        for mode, model_name in (("12", "christmas_garland_2vodnoiforstairs"),
                                 ("14", "christmas_garland_2vodnoiforstairs"),
                                 ("13", "christmas_garland_2vodnoiforstairs_reversed"),
                                 ("15", "christmas_garland_2vodnoiforstairs_reversed")):
            require(any(entry.get("when", {}).get("facing") == facing
                        and entry.get("when", {}).get("mode") == mode
                        and entry.get("apply", {}).get("model") == f"{MOD_ID}:block/{model_name}"
                        for entry in garland_blockstate.get("multipart", [])),
                    f"2vodnoiforstairs mode {mode} must render {model_name} on facing {facing}")
    require(garland_blockstate == garland_generator["make_garland_blockstate"](),
            "Garland blockstate must select the correct support, diagonal, snow and corner models")
    corner_multipart = garland_blockstate.get("multipart", [])
    corner_expectations = {
        "5": ("christmas_garland_outer_corner", "christmas_garland_outer_corner_offset_8_reversed"),
        "6": ("christmas_garland_outer_corner_offset_8", "christmas_garland_outer_corner_reversed"),
        "7": ("christmas_garland_outer_corner", "christmas_garland_outer_corner_offset_15_75_reversed"),
        "8": ("christmas_garland_outer_corner_offset_15_75", "christmas_garland_outer_corner_reversed"),
        "9": ("christmas_garland_outer_corner", "christmas_garland_outer_corner_reversed"),
        "10": ("christmas_garland_outer_corner", "christmas_garland_outer_corner_reversed"),
        "11": ("christmas_garland_outer_corner", "christmas_garland_outer_corner_reversed"),
        "12": ("christmas_garland_outer_corner", "christmas_garland_outer_corner_reversed"),
        "13": ("christmas_garland_outer_corner", "christmas_garland_outer_corner_reversed"),
        "14": ("christmas_garland_outer_corner", "christmas_garland_outer_corner_reversed"),
        "15": ("christmas_garland_outer_corner", "christmas_garland_outer_corner_reversed"),
    }
    dual_corner_expectations = {
        "east": ("south", 90),
        "south": ("west", 180),
        "west": ("north", 270),
        "north": ("east", 0),
    }
    for facing, (secondary_facing, secondary_rotation) in dual_corner_expectations.items():
        for property_name, model_name in (
            ("pair_up", "christmas_garland_outer_corner"),
            ("pair_reversed", "christmas_garland_outer_corner_reversed"),
        ):
            require(any(entry.get("when", {}).get("facing") == facing
                        and entry.get("when", {}).get("mode") == "9"
                        and entry.get("when", {}).get(property_name) == "true"
                        and entry.get("apply", {}).get("model") == f"{MOD_ID}:block/{model_name}"
                        and entry.get("apply", {}).get("y", 0) == secondary_rotation
                        for entry in corner_multipart),
                    f"Dual-mount {property_name} must rotate its corner overlay with secondary facing {secondary_facing}")
    for facing in ("east", "south", "west", "north"):
        for mode, models in corner_expectations.items():
            for property_name, model_name in zip(("outer_corner", "outer_corner_reversed"), models):
                require(any(entry.get("when", {}).get("facing") == facing
                            and entry.get("when", {}).get("mode") == mode
                            and entry.get("when", {}).get(property_name) == "true"
                            and entry.get("apply", {}).get("model") == f"{MOD_ID}:block/{model_name}"
                            for entry in corner_multipart),
                        f"Corner overlay {property_name} for mode {mode} must use endpoint-aligned model {model_name}")
        for reversed_pair, models in (
            ("false", ("christmas_garland_outer_corner", "christmas_garland_outer_corner_offset_15_75_reversed")),
            ("true", ("christmas_garland_outer_corner_offset_15_75", "christmas_garland_outer_corner_reversed")),
        ):
            for property_name, model_name in zip(("outer_corner", "outer_corner_reversed"), models):
                require(any(entry.get("when", {}).get("facing") == facing
                            and entry.get("when", {}).get("mode") == "0"
                            and entry.get("when", {}).get("diagonal_pair") == "true"
                            and entry.get("when", {}).get("pair_reversed") == reversed_pair
                            and entry.get("when", {}).get(property_name) == "true"
                            and entry.get("apply", {}).get("model") == f"{MOD_ID}:block/{model_name}"
                            for entry in corner_multipart),
                        f"Automatic stypenka2 corner for pair_reversed={reversed_pair} must match its source endpoint")
        for reversed_stair, models in (
            ("false", ("christmas_garland_outer_corner", "christmas_garland_outer_corner_offset_8_reversed")),
            ("true", ("christmas_garland_outer_corner_offset_8", "christmas_garland_outer_corner_reversed")),
        ):
            for property_name, model_name in zip(("outer_corner", "outer_corner_reversed"), models):
                require(any(entry.get("when", {}).get("facing") == facing
                            and entry.get("when", {}).get("mode") == "0"
                            and entry.get("when", {}).get("stair_side") == "true"
                            and entry.get("when", {}).get("stair_reversed") == reversed_stair
                            and entry.get("when", {}).get(property_name) == "true"
                            and entry.get("apply", {}).get("model") == f"{MOD_ID}:block/{model_name}"
                            for entry in corner_multipart),
                        f"Automatic stypenka corner for stair_reversed={reversed_stair} must match its source endpoint")
        for mode in ("10", "11", "12", "13", "14", "15"):
            for property_name, model_name in (
                ("pair_up", "christmas_garland_outer_corner_offset_15_75"),
                ("pair_reversed", "christmas_garland_outer_corner_offset_15_75_reversed"),
            ):
                require(any(entry.get("when", {}).get("facing") == facing
                            and entry.get("when", {}).get("mode") == mode
                            and entry.get("when", {}).get(property_name) == "true"
                            and entry.get("apply", {}).get("model") == f"{MOD_ID}:block/{model_name}"
                            for entry in corner_multipart),
                        f"2vodnoi lower-strand corner {property_name} for mode {mode} must use {model_name}")

    def endpoint_y_bounds(project, endpoint):
        elements = [element for element in project.get("elements", []) if element.get("export", True)]
        if endpoint == "start":
            elements = [element for element in elements if element["from"][2] < 1.001]
        else:
            elements = [element for element in elements if element["to"][2] > 14.999]
        require(bool(elements), f"Missing {endpoint} geometry in a garland source model")
        return (min(element["from"][1] for element in elements),
                max(element["to"][1] for element in elements))

    endpoint_projects = {
        "main": json_file(ROOT / "assets-source/blockbench/oeoqf.bbmodel"),
        "stair": json_file(ROOT / "assets-source/blockbench/stypenka.bbmodel"),
        "stypenka2": json_file(ROOT / "assets-source/blockbench/stypenka2.bbmodel"),
        "air": json_file(ROOT / "assets-source/blockbench/garlandinair.bbmodel"),
    }
    two_vodnoi_for_stairs_project = json_file(ROOT / "assets-source/blockbench/2vodnoiforstairs.bbmodel")
    two_vodnoi_for_stairs_normal = [element for element in two_vodnoi_for_stairs_project["elements"]
                                    if element.get("rotation") in (None, 0, 0.0, [0, 0, 0])]
    two_vodnoi_for_stairs_rotated = [element for element in two_vodnoi_for_stairs_project["elements"]
                                     if element.get("rotation") == [180, 0, 180]]
    two_vodnoi_project = json_file(ROOT / "assets-source/blockbench/2vodnoi.bbmodel")
    two_vodnoi_normal = [element for element in two_vodnoi_project["elements"]
                         if element.get("rotation") in (None, 0, 0.0, [0, 0, 0])]
    two_vodnoi_rotated = [element for element in two_vodnoi_project["elements"]
                          if element.get("rotation") == [180, 0, 180]]
    require(len(two_vodnoi_normal) == 66 and len(two_vodnoi_rotated) == 64
            and len(two_vodnoi_normal) + len(two_vodnoi_rotated) == 130,
            "2vodnoi must preserve 66 normal and 64 180-degree mirrored source elements")
    two_vodnoi_profiles = (
        (endpoint_y_bounds({"elements": two_vodnoi_normal}, "start"),
         endpoint_y_bounds({"elements": two_vodnoi_rotated}, "end")),
        (endpoint_y_bounds({"elements": two_vodnoi_normal}, "end"),
         endpoint_y_bounds({"elements": two_vodnoi_rotated}, "start")),
    )
    require(two_vodnoi_profiles == (
                ((1.5, 16.0), (-7.25, 0.25)),
                ((-7.25, 0.25), (1.5, 16.0)),
            ), "2vodnoi must preserve both high/low stypenka2 endpoint profiles")
    two_vodnoi_for_stairs_profiles = (
        (endpoint_y_bounds({"elements": two_vodnoi_for_stairs_normal}, "start"),
         endpoint_y_bounds({"elements": two_vodnoi_for_stairs_rotated}, "end")),
        (endpoint_y_bounds({"elements": two_vodnoi_for_stairs_normal}, "end"),),
    )
    two_vodnoi_for_stairs_profiles_reversed = (
        two_vodnoi_for_stairs_profiles[1],
        tuple(reversed(two_vodnoi_for_stairs_profiles[0])),
    )
    require(two_vodnoi_for_stairs_profiles == (
                ((1.5, 16.0), (-7.25, 0.25)),
                ((-7.25, 0.25),),
            ) and two_vodnoi_for_stairs_profiles_reversed == (
                ((-7.25, 0.25),),
                ((-7.25, 0.25), (1.5, 16.0)),
            ), "2vodnoiforstairs must preserve its one-high-branch and two-low-branch endpoint profiles")
    endpoint_profiles = {
        "main": ((4.25, 16.0), (4.0, 16.0)),
        "stair": ((2.5, 16.0), (0.25, 8.0)),
        "stypenka2": ((1.5, 16.0), (-7.25, 0.25)),
        "air": ((4.25, 16.0), (4.0, 16.0)),
    }
    for name, project in endpoint_projects.items():
        actual = (endpoint_y_bounds(project, "start"), endpoint_y_bounds(project, "end"))
        require(actual == endpoint_profiles[name],
                f"{name} endpoint heights changed: expected {endpoint_profiles[name]}, found {actual}")
    # Regression layout supplied by the user: four same-facing diagonal neighbors around the center.
    center_pos = (-1392, 64, 1081)
    same_facing_diagonal_neighbors = (
        ((-1391, 63, 1081), "north", "east", -1, (5, 7), 0),
        ((-1393, 63, 1081), "north", "west", -1, (6, 8), 1),
        ((-1393, 65, 1081), "north", "west", 1, (7,), 0),
        ((-1391, 65, 1081), "north", "east", 1, (8,), 1),
    )
    mode_endpoint_bounds = {
        5: endpoint_profiles["stair"],
        6: tuple(reversed(endpoint_profiles["stair"])),
        7: endpoint_profiles["stypenka2"],
        8: tuple(reversed(endpoint_profiles["stypenka2"])),
    }
    def intervals_overlap_at_world_height(first, first_y, second, second_y):
        first_bottom, first_top = first[0] + first_y * 16.0, first[1] + first_y * 16.0
        second_bottom, second_top = second[0] + second_y * 16.0, second[1] + second_y * 16.0
        return first_bottom <= second_top and second_bottom <= first_top

    for east_lower_mode in (5, 7):
        for west_lower_mode in (6, 8):
            selected_modes = (east_lower_mode, west_lower_mode, 7, 8)
            for (neighbor_pos, neighbor_facing, side, vertical_offset, allowed_modes, own_profile_index), mode in zip(
                same_facing_diagonal_neighbors, selected_modes
            ):
                require(neighbor_facing == "north",
                        f"Same-facing 2vodnoi regression neighbor changed facing at {neighbor_pos}")
                require(mode in allowed_modes,
                        f"Unexpected mode {mode} for same-facing 2vodnoi diagonal at {neighbor_pos}")
                expected_x = center_pos[0] + (1 if side == "east" else -1)
                expected_y = center_pos[1] + vertical_offset
                require(neighbor_pos == (expected_x, expected_y, center_pos[2]),
                        f"2vodnoi diagonal regression position changed: {neighbor_pos}")
                own_start = side == "west"
                neighbor_start = side == "east"
                own_profiles = two_vodnoi_profiles[0 if own_start else 1]
                neighbor_profile = mode_endpoint_bounds[mode][0 if neighbor_start else 1]
                require(intervals_overlap_at_world_height(
                            own_profiles[own_profile_index], center_pos[1],
                            neighbor_profile, neighbor_pos[1]),
                        f"2vodnoi same-facing diagonal endpoint does not meet for mode {mode} at {neighbor_pos}")

    # Regression: 2vodnoiforstairs has both lower diagonal neighbors and exactly one upper neighbor.
    stairs_center = (-1392, 64, 1081)
    stairs_lower_neighbors = (
        ((-1391, 63, 1081), "east", (5, 7)),
        ((-1393, 63, 1081), "west", (6, 8)),
    )
    for up_on_counter_clockwise, upper_side in ((True, "west"), (False, "east")):
        current_profiles = (two_vodnoi_for_stairs_profiles if up_on_counter_clockwise
                            else two_vodnoi_for_stairs_profiles_reversed)
        for east_mode in (5, 7):
            for west_mode in (6, 8):
                lower_modes = (east_mode, west_mode)
                for (neighbor_pos, side, allowed_modes), mode in zip(stairs_lower_neighbors, lower_modes):
                    require(mode in allowed_modes,
                            f"Unexpected lower 2vodnoiforstairs neighbor mode {mode} at {neighbor_pos}")
                    expected_pos = (stairs_center[0] + (1 if side == "east" else -1),
                                    stairs_center[1] - 1, stairs_center[2])
                    require(neighbor_pos == expected_pos,
                            f"2vodnoiforstairs lower neighbor position changed: {neighbor_pos}")
                    own_profile_index = (0 if not up_on_counter_clockwise else 1) if side == "west" else 0
                    own_profiles = current_profiles[0 if side == "west" else 1]
                    neighbor_start = side == "east"
                    neighbor_profile = mode_endpoint_bounds[mode][0 if neighbor_start else 1]
                    require(intervals_overlap_at_world_height(
                                own_profiles[own_profile_index], stairs_center[1],
                                neighbor_profile, neighbor_pos[1]),
                            f"2vodnoiforstairs lower endpoint does not meet at {neighbor_pos} mode {mode}")

                upper_neighbor = ((-1393, 65, 1081), 7, "west") if up_on_counter_clockwise else ((-1391, 65, 1081), 8, "east")
                upper_pos, upper_mode, upper_side = upper_neighbor
                require(upper_side == ("west" if up_on_counter_clockwise else "east")
                        and upper_pos == (
                            stairs_center[0] + (-1 if upper_side == "west" else 1),
                            stairs_center[1] + 1, stairs_center[2]),
                        "2vodnoiforstairs must select exactly the requested upper diagonal position")
                own_high_profile = current_profiles[0][0] if up_on_counter_clockwise else current_profiles[1][1]
                neighbor_start = upper_side == "east"
                upper_profile = mode_endpoint_bounds[upper_mode][0 if neighbor_start else 1]
                require(intervals_overlap_at_world_height(
                            own_high_profile, stairs_center[1], upper_profile, upper_pos[1]),
                        f"2vodnoiforstairs upper endpoint does not meet at {upper_pos} mode {upper_mode}")
                other_upper_side = "east" if upper_side == "west" else "west"
                other_upper_pos = (stairs_center[0] + (1 if other_upper_side == "east" else -1),
                                   stairs_center[1] + 1, stairs_center[2])
                other_mode = 7 if other_upper_side == "east" else 8
                other_neighbor_start = other_upper_side == "east"
                other_profile = mode_endpoint_bounds[other_mode][0 if other_neighbor_start else 1]
                other_current_low = current_profiles[1][0] if other_upper_side == "east" else current_profiles[0][0]
                require(not intervals_overlap_at_world_height(
                            other_current_low, stairs_center[1], other_profile, other_upper_pos[1]),
                        "2vodnoiforstairs must not treat a second upper neighbor as a valid high-end connection")

    endpoint_java_source = (ROOT / "src/main/java/com/den919191/christmasleaves/ChristmasGarlandBlock.java").read_text(encoding="utf-8")
    for bounds in ("new EndpointYBounds(4.25D, 16.0D)", "new EndpointYBounds(4.0D, 16.0D)",
                   "new EndpointYBounds(2.0D, 16.0D)", "new EndpointYBounds(0.25D, 8.0D)",
                   "new EndpointYBounds(1.5D, 16.0D)", "new EndpointYBounds(-7.25D, 0.25D)"):
        require(bounds in endpoint_java_source,
                f"Java endpoint collision data must match Blockbench profile {bounds}")
    require('IntegerProperty.create("mode", 0, 15)' in endpoint_java_source
            and "MODE_TWO_VODNOI_AUTO = 10;" in endpoint_java_source
            and "MODE_TWO_VODNOI_MANUAL = 11;" in endpoint_java_source
            and "MODE_TWO_VODNOI_STAIRS_AUTO_UP_CCW = 12;" in endpoint_java_source
            and "MODE_TWO_VODNOI_STAIRS_AUTO_UP_CW = 13;" in endpoint_java_source
            and "MODE_TWO_VODNOI_STAIRS_MANUAL_UP_CCW = 14;" in endpoint_java_source
            and "MODE_TWO_VODNOI_STAIRS_MANUAL_UP_CW = 15;" in endpoint_java_source
            and "countDiagonalCornerConnections(level, pos, twoVodnoiCandidate);" in endpoint_java_source
            and "if (connectedCorners == 4)" in endpoint_java_source
            and endpoint_java_source.index("if (connectedCorners == 4)") < endpoint_java_source.index("hasTwoVodnoiForStairsConnections(level, pos, stairsUpCounterClockwise, true)")
            and "new int[]{-1, 1}" in endpoint_java_source
            and "hasDiagonalEndpointConnection(level, pos, candidate, facing, side," in endpoint_java_source
            and "verticalOffset, false, -1)) connected++;" in endpoint_java_source
            and "private boolean hasDiagonalEndpointConnection(" in endpoint_java_source
            and "hasParallelDiagonalEndpointConnection(level, pos, state, mountFacing, side," in endpoint_java_source
            and "private boolean hasParallelDiagonalEndpointConnection(" in endpoint_java_source
            and "if (verticalOffset == 0) return false;" in endpoint_java_source
            and "BlockPos neighborPos = pos.relative(side).above(verticalOffset);" in endpoint_java_source
            and "Direction neighborFacing = getMatchingFacing(neighborState, mountFacing);" in endpoint_java_source
            and "boolean neighborStart = isStartEndpoint(neighborFacing, side.getOpposite());" in endpoint_java_source
            and "private static boolean isTwoVodnoiMode(BlockState state)" in endpoint_java_source
            and "getEndpointYProfiles(BlockState state, boolean atStart)" in endpoint_java_source
            and "MODE_TWO_VODNOI_AUTO || mode == MODE_TWO_VODNOI_MANUAL" in endpoint_java_source
            and "isTwoVodnoiForStairsMode(mode)" in endpoint_java_source
            and "hasTwoVodnoiForStairsConnections(level, pos, stairsUpCounterClockwise, true)" in endpoint_java_source
            and "hasTwoVodnoiForStairsConnections(level, pos, stairsUpClockwise, false)" in endpoint_java_source
            and "if (connectedCorners == 4)" in endpoint_java_source
            and "int counterClockwiseLow = upOnCounterClockwise ? 1 : 0;" in endpoint_java_source
            and "Direction upperSide = upOnCounterClockwise ? counterClockwise : clockwise;" in endpoint_java_source
            and "int upperProfile = upOnCounterClockwise ? 0 : 1;" in endpoint_java_source
            and "if (hasDiagonalEndpointConnection(level, pos, state, mountFacing, cornerDirection," in endpoint_java_source,
            "2vodnoi and 2vodnoiforstairs auto-selection must check all live endpoint connections and expose the one-sided upper profile")
    require("case MODE_STYPENKA2_REVERSED -> MODE_TWO_VODNOI_STAIRS_MANUAL_UP_CCW;" in endpoint_java_source
            and "case MODE_TWO_VODNOI_AUTO -> MODE_TWO_VODNOI_MANUAL;" in endpoint_java_source
            and "case MODE_TWO_VODNOI_STAIRS_AUTO_UP_CCW -> MODE_TWO_VODNOI_STAIRS_MANUAL_UP_CCW;" in endpoint_java_source
            and "case MODE_TWO_VODNOI_STAIRS_AUTO_UP_CW -> MODE_TWO_VODNOI_STAIRS_MANUAL_UP_CW;" in endpoint_java_source
            and "case MODE_TWO_VODNOI_STAIRS_MANUAL_UP_CCW -> MODE_TWO_VODNOI_STAIRS_MANUAL_UP_CW;" in endpoint_java_source
            and "case MODE_TWO_VODNOI_STAIRS_MANUAL_UP_CW -> MODE_TWO_VODNOI_MANUAL;" in endpoint_java_source
            and "case MODE_TWO_VODNOI_MANUAL -> MODE_DEFAULT;" in endpoint_java_source,
            "2vodnoi must remain manually selectable and escapable through right-click cycling")
    require("isStartEndpoint(" in endpoint_java_source
            and "getEndpointYBounds(" in endpoint_java_source
            and "if (isTwoVodnoiForStairsMode(resolvedMode))" in endpoint_java_source
            and ".setValue(OUTER_CORNER, upOnCounterClockwise" in endpoint_java_source
            and ".setValue(OUTER_CORNER_REVERSED, !upOnCounterClockwise" in endpoint_java_source
            and ".setValue(PAIR_UP, hasOuterCornerProfile(level, pos, structuralState," in endpoint_java_source
            and ".setValue(PAIR_REVERSED, hasOuterCornerProfile(level, pos, structuralState," in endpoint_java_source
            and "if (hasDiagonalEndpointConnection(level, pos, state, mountFacing, cornerDirection," in endpoint_java_source
            and "hasOuterCorner(level, pos, structuralState," in endpoint_java_source
            and "facing, facing.getCounterClockWise())" in endpoint_java_source
            and "facing, facing.getClockWise())" in endpoint_java_source
            and "isCanonicalCornerOwner(" in endpoint_java_source
            and ".above(verticalOffset)" in endpoint_java_source
            and "verticalOffset = -1; verticalOffset <= 1; verticalOffset++" in endpoint_java_source,
            "Corner detection must compare the exact facing-side endpoints and elect only one owner per join")
    require("OUTER_CORNER_DUAL = PAIR_UP;" in endpoint_java_source
            and "OUTER_CORNER_DUAL_REVERSED = PAIR_REVERSED;" in endpoint_java_source
            and "builder.add(FACING, OUTER_CORNER, OUTER_CORNER_REVERSED, STAIR_SIDE, STAIR_REVERSED," in endpoint_java_source
            and "Direction dualFacing = facing.getClockWise();" in endpoint_java_source
            and "hasOuterCorner(level, pos, structuralState," in endpoint_java_source
            and "dualFacing, dualFacing.getCounterClockWise())" in endpoint_java_source
            and "dualFacing, dualFacing.getClockWise())" in endpoint_java_source
            and "Direction mountFacing, Direction cornerDirection" in endpoint_java_source
            and "isStartEndpoint(mountFacing, cornerDirection)" in endpoint_java_source
            and "getSupportPos(pos, mountFacing)" in endpoint_java_source
            and "isStartEndpoint(neighborFacing, mountFacing)" in endpoint_java_source,
            "Dual-mount garland must calculate secondary-arm corners from its own support and endpoint direction")
    require("if (structuralState.getValue(MODE) != MODE_DUAL) {" in endpoint_java_source
            and "supportsContinuation(structuralState)" in endpoint_java_source
            and "level.getBlockState(pos.below()).is(ModGarland.CONTINUATION_BLOCK)" in endpoint_java_source
            and "updated = updated.setValue(PAIR_UP, true);" in endpoint_java_source
            and "return updated;" in endpoint_java_source,
            "A continuation below a compatible normal garland must set the existing PAIR_UP visual flag without entering dual-mount mode")
    require("private BlockState updateStructuralState(" in endpoint_java_source
            and "BlockState structuralState = updateStructuralState(level, pos, state);" in endpoint_java_source
            and "BlockState neighborProfile = updateStructuralState(level, neighborPos, neighborState);" in endpoint_java_source
            and "getEndpointYProfiles(neighborProfile, neighborStart)" in endpoint_java_source
            and "getEndpointYProfiles(neighborState, neighborStart)" not in endpoint_java_source
            and "if (enforceCanonicalOwner) {" in endpoint_java_source
            and "if (ownTop > neighborTop + CORNER_HEIGHT_EPSILON) continue;" in endpoint_java_source
            and "if (ownTop < neighborBottom - CORNER_HEIGHT_EPSILON) continue;" in endpoint_java_source
            and "if (neighborTop < ownBottom - CORNER_HEIGHT_EPSILON) continue;" in endpoint_java_source,
            "Corner endpoint profiles must be recalculated from live structural inputs, not cached neighbor flags")
    placement_method_start = endpoint_java_source.index("public void setPlacedBy(")
    placement_method_end = endpoint_java_source.index("@Override", placement_method_start)
    placement_method = endpoint_java_source[placement_method_start:placement_method_end]
    require("BlockState placedState = level.getBlockState(pos);" in placement_method
            and "BlockState updated = updateDerivedState(level, pos, placedState);" in placement_method
            and placement_method.index("updateDerivedState(level, pos, placedState)")
                < placement_method.index("refreshGarlandNeighborsAround(level, pos)"),
            "Placed garland must recompute its own derived state after it exists in the world before refreshing neighbors")
    require("ArrayDeque<BlockPos> pending = new ArrayDeque<>();" in endpoint_java_source
            and "Set<BlockPos> queued = new HashSet<>();" in endpoint_java_source
            and "private void enqueueNearbyGarlands(" in endpoint_java_source
            and "for (int x = -1; x <= 1; x++)" in endpoint_java_source
            and "for (int y = -1; y <= 1; y++)" in endpoint_java_source
            and "for (int z = -1; z <= 1; z++)" in endpoint_java_source
            and "BlockPos candidatePos = pos.offset(x, y, z);" in endpoint_java_source
            and "while (!pending.isEmpty())" in endpoint_java_source
            and "queued.remove(neighborPos);" in endpoint_java_source
            and "enqueueNearbyGarlands(neighborPos, pending, queued);" in endpoint_java_source,
            "A changed garland must refresh every nearby dependent, including diagonal-pair and corner matches, then propagate until the affected cluster stabilizes")
    mode_method_start = endpoint_java_source.index("protected InteractionResult useWithoutItem(")
    mode_method_end = endpoint_java_source.index("@Override", mode_method_start)
    mode_method = endpoint_java_source[mode_method_start:mode_method_end]
    require("level.setBlock(pos, state.setValue(MODE, nextMode), Block.UPDATE_ALL);" in mode_method
            and "BlockState current = level.getBlockState(pos);" in mode_method
            and "BlockState updated = updateDerivedState(level, pos, current);" in mode_method
            and mode_method.index("level.setBlock(pos, state.setValue(MODE, nextMode), Block.UPDATE_ALL);")
                < mode_method.index("BlockState updated = updateDerivedState(level, pos, current);")
            and "refreshGarlandNeighborsAround(level, pos);" in mode_method,
            "Manual model cycling must store the new mode before recomputing the placed block and propagating updated endpoint profiles to nearby joins")
    dual_mount_project = json_file(ROOT / "assets-source/blockbench/stikblockov.bbmodel")
    main_garland_project = json_file(ROOT / "assets-source/blockbench/oeoqf.bbmodel")
    expected_dual_model = garland_generator["convert_dual_mount_model"](dual_mount_project, main_garland_project)
    require(json_file(assets / MOD_ID / "models/block/christmas_garland_dual.json") == expected_dual_model,
            "Dual-mount garland model must match stikblockov.bbmodel and reuse the main textures")

    require(not any((assets / MOD_ID / "models/block" / name).exists() for name in (
                "christmas_garland_offset_12.json",
                "christmas_garland_outer_corner_offset_12.json",
                "christmas_garland_outer_corner_offset_12_reversed.json")),
            "Generator must not emit the unrequested 12px model variant")
    corner_model = json_file(garland_corner_model_path)
    corner_elements = corner_model.get("elements", [])
    require(len(corner_elements) == 1
            and corner_elements[0].get("from") == [0, 15, -1]
            and corner_elements[0].get("to") == [1, 16, 0],
            "Outer-corner overlay must preserve its exact one-pixel Blockbench geometry")
    require(corner_model.get("textures") == {
                "0": f"{MOD_ID}:block/christmas_garland_outer_corner",
                "particle": "#0",
            },
            "Outer-corner overlay must use its own texture and particle texture")
    corner_reversed_model = json_file(assets / MOD_ID / "models/block/christmas_garland_outer_corner_reversed.json")
    require(corner_reversed_model == garland_generator["mirror_corner_model"](corner_model),
            "Reversed garland corner model must mirror the Blockbench overlay to the opposite side")
    corner_texture_bytes = garland_corner_texture_path.read_bytes()
    require(len(corner_texture_bytes) >= 24
            and corner_texture_bytes[:8] == bytes.fromhex("89504e470d0a1a0a")
            and corner_texture_bytes[12:16] == b"IHDR",
            "Outer-corner texture is not a valid PNG")
    corner_project = json_file(ROOT / "assets-source/blockbench/garland_outer_corner.bbmodel")
    corner_source_texture = corner_project["textures"][0]
    corner_expected_size = (
        int(corner_source_texture.get("width", 0)),
        int(corner_source_texture.get("height", 0)),
    )
    corner_actual_size = (
        int.from_bytes(corner_texture_bytes[16:20], "big"),
        int.from_bytes(corner_texture_bytes[20:24], "big"),
    )
    require(corner_actual_size == corner_expected_size,
            f"Outer-corner texture dimensions changed: expected {corner_expected_size}, found {corner_actual_size}")
    require(corner_texture_bytes == embedded_texture_bytes(corner_project, "texture"),
            "Outer-corner texture differs from its original Blockbench texture bytes")
    stair_project = json_file(ROOT / "assets-source/blockbench/stypenka.bbmodel")
    stair_model, stair_base_texture, stair_labpbr_texture = garland_generator["convert_stair_model"](stair_project)
    stair_reversed_model = garland_generator["reverse_stair_model"](stair_model)
    stair_base_png = garland_generator["texture_bytes"](stair_base_texture, "stypenka base", (128, 128))
    stair_labpbr_png = garland_generator["texture_bytes"](stair_labpbr_texture, "stypenka LabPBR", (128, 128))
    stair_model_path = assets / MOD_ID / "models/block/christmas_garland_stypenka.json"
    stair_reversed_model_path = assets / MOD_ID / "models/block/christmas_garland_stypenka_reversed.json"
    require(json_file(stair_model_path) == stair_model,
            "Stair-side garland model differs from its stypenka Blockbench source")
    require(json_file(stair_reversed_model_path) == stair_reversed_model,
            "Reverse stair-side garland model does not preserve the source while reversing its downhill direction")
    require((assets / MOD_ID / "textures/block/christmas_garland_stypenka.png").read_bytes() == stair_base_png
            and (assets / MOD_ID / "textures/block/christmas_garland_stypenka_s.png").read_bytes() == stair_labpbr_png,
            "Stair-side garland textures differ from the replacement stypenka Blockbench PNG bytes")
    stair_forp_project = json_file(ROOT / "assets-source/blockbench/stypenkaforp.bbmodel")
    require(not (ROOT / "stypenka.bbmodel").exists()
            and not (ROOT / "stypenkaforp.bbmodel").exists(),
            "Both stypenka source models must be stored under assets-source/blockbench")
    garland_generator["validate_stypenka_forp_source"](stair_project, stair_forp_project)
    stair_forp_model, stair_forp_base_texture, stair_forp_labpbr_texture = garland_generator["convert_stair_model"](
        stair_forp_project, expected_elements=59, expected_lights=22, expected_min_y=1
    )
    stair_forp_reversed_model = garland_generator["reverse_stair_model"](stair_forp_model)
    stair_forp_reversed_model["credit"] = "Generated from stypenkaforp.bbmodel with the downhill direction mirrored"
    require(json_file(assets / MOD_ID / "models/block/christmas_garland_stypenka_forp.json") == stair_forp_model
            and json_file(assets / MOD_ID / "models/block/christmas_garland_stypenka_forp_reversed.json") == stair_forp_reversed_model,
            "Shortened stypenka parent models differ from stypenkaforp.bbmodel")
    require(garland_generator["texture_bytes"](stair_forp_base_texture, "stypenkaforp base", (128, 128)) == stair_base_png
            and garland_generator["texture_bytes"](stair_forp_labpbr_texture, "stypenkaforp LabPBR", (128, 128)) == stair_labpbr_png,
            "Shortened stypenka parent must reuse both full stypenka texture maps byte-for-byte")
    stair_continuation_project = json_file(ROOT / "assets-source/blockbench/stypenkaprodolzhenie.bbmodel")
    stair_continuation_rear_air_project = json_file(ROOT / "assets-source/blockbench/stypenkaprodolzhenieinair.bbmodel")
    garland_generator["validate_rear_air_continuation_source"](stair_continuation_project, stair_continuation_rear_air_project, "stypenka", 29)
    expected_stair_continuation = garland_generator["convert_auxiliary_model"](
        stair_continuation_project, "stypenka continuation", ["texture", "texture"], 117, 77,
        (0, 2, 0, 18.5, 0, 17), f"{MOD_ID}:block/christmas_garland_stypenka"
    )[0]
    expected_stair_continuation_reversed = garland_generator["reverse_stair_model"](expected_stair_continuation)
    expected_stair_continuation_reversed["credit"] = "Generated from stypenkaprodolzhenie.bbmodel with the downhill direction mirrored"
    require(json_file(assets / MOD_ID / "models/block/christmas_garland_stypenka_continuation.json") == expected_stair_continuation
            and json_file(assets / MOD_ID / "models/block/christmas_garland_stypenka_continuation_reversed.json") == expected_stair_continuation_reversed,
            "Stypenka continuation generated models differ from the dedicated combined Blockbench source")
    expected_stair_continuation_rear_air = garland_generator["convert_auxiliary_model"](
        stair_continuation_rear_air_project, "stypenka rear-air continuation", ["texture", "texture"], 146, 106,
        (-1, 2, 0, 18.5, 0, 17), f"{MOD_ID}:block/christmas_garland_stypenka"
    )[0]
    expected_stair_continuation_rear_air_reversed = garland_generator["reverse_stair_model"](expected_stair_continuation_rear_air)
    expected_stair_continuation_rear_air_reversed["credit"] = "Generated from stypenkaprodolzhenieinair.bbmodel with the downhill direction mirrored"
    require(json_file(assets / MOD_ID / "models/block/christmas_garland_stypenka_continuation_rear_air.json") == expected_stair_continuation_rear_air
            and json_file(assets / MOD_ID / "models/block/christmas_garland_stypenka_continuation_rear_air_reversed.json") == expected_stair_continuation_rear_air_reversed,
            "Both rear-air stypenka continuation models must match the supplied Blockbench source")
    require(garland_generator["texture_bytes"](stair_continuation_project["textures"][0], "stypenka continuation base", (128, 128)) == stair_base_png
            and garland_generator["texture_bytes"](stair_continuation_project["textures"][1], "stypenka continuation LabPBR", (128, 128)) == stair_labpbr_png,
            "Stypenka continuation must reuse both replacement stypenka texture maps byte-for-byte")
    stypenka_blockstate_entries = [entry for entry in garland_blockstate.get("multipart", [])
                                   if entry.get("apply", {}).get("model") in {
                                       f"{MOD_ID}:block/christmas_garland_stypenka",
                                       f"{MOD_ID}:block/christmas_garland_stypenka_reversed"}]
    require(stypenka_blockstate_entries
            and all(entry.get("when", {}).get("pair_up") == "false" for entry in stypenka_blockstate_entries
                    if entry.get("when", {}).get("mode") in ("0", "5", "6")),
            "Full standalone stypenka models must be selected only without a continuation below")
    stypenka_forp_entries = [entry for entry in garland_blockstate.get("multipart", [])
                             if entry.get("apply", {}).get("model") in {
                                 f"{MOD_ID}:block/christmas_garland_stypenka_forp",
                                 f"{MOD_ID}:block/christmas_garland_stypenka_forp_reversed"}]
    require(len(stypenka_forp_entries) == 16
            and all(entry.get("when", {}).get("pair_up") == "true" for entry in stypenka_forp_entries),
            "The shortened stypenka parent must replace the full model for all four facings and both stair directions when the continuation sentinel is true")
    for facing in ("east", "south", "west", "north"):
        facing_forp = {
            (entry["when"].get("mode"), entry["when"].get("stair_reversed")): entry["apply"].get("model")
            for entry in stypenka_forp_entries if entry["when"].get("facing") == facing
        }
        require(facing_forp.get(("0", "false")) == f"{MOD_ID}:block/christmas_garland_stypenka_forp"
                and facing_forp.get(("0", "true")) == f"{MOD_ID}:block/christmas_garland_stypenka_forp_reversed"
                and facing_forp.get(("5", None)) == f"{MOD_ID}:block/christmas_garland_stypenka_forp"
                and facing_forp.get(("6", None)) == f"{MOD_ID}:block/christmas_garland_stypenka_forp_reversed",
                f"Shortened stypenka parent has incorrect automatic/manual mode mapping for facing {facing}")
    air_project = json_file(ROOT / "assets-source/blockbench/garlandinair.bbmodel")
    air_model, air_base_texture, air_labpbr_texture = garland_generator["convert_auxiliary_model"](
        air_project, "garlandinair", ["texture", "texture_s.png"], 70, 46,
        (-1, 2, 2.75, 16, 0, 16), "christmas_leaves:block/christmas_garland_air"
    )
    air_model_path = assets / MOD_ID / "models/block/christmas_garland_air.json"
    require(json_file(air_model_path) == air_model,
            "Air-supported garland model differs from assets-source/blockbench/garlandinair.bbmodel")
    require((assets / MOD_ID / "textures/block/christmas_garland_air.png").read_bytes()
                == garland_generator["texture_bytes"](air_base_texture, "garlandinair base", (128, 128))
            and (assets / MOD_ID / "textures/block/christmas_garland_air_s.png").read_bytes()
                == garland_generator["texture_bytes"](air_labpbr_texture, "garlandinair LabPBR", (128, 128)),
            "Air-supported garland textures differ from assets-source/blockbench/garlandinair.bbmodel")

    main_garland_project = json_file(ROOT / "assets-source/blockbench/oeoqf.bbmodel")
    main_garland_model = garland_generator["convert_model"](main_garland_project)[0]
    offset_8_model = garland_generator["offset_model_y"](main_garland_model, 8, "lower half-block and lower stair face")
    offset_13_model = garland_generator["offset_model_y"](main_garland_model, 13, "closed bottom trapdoor")
    require(json_file(assets / MOD_ID / "models/block/christmas_garland_offset_8.json") == offset_8_model
            and json_file(assets / MOD_ID / "models/block/christmas_garland_offset_13.json") == offset_13_model,
            "The 8px and 13px garland models must be exact translations of the main model")
    base_corner_model = json_file(assets / MOD_ID / "models/block/christmas_garland_outer_corner.json")
    require(json_file(assets / MOD_ID / "models/block/christmas_garland_outer_corner_offset_8.json")
                == garland_generator["offset_model_y"](base_corner_model, 8, "lower corner")
            and json_file(assets / MOD_ID / "models/block/christmas_garland_outer_corner_offset_13.json")
                == garland_generator["offset_model_y"](base_corner_model, 13, "trapdoor-height corner")
            and json_file(assets / MOD_ID / "models/block/christmas_garland_outer_corner_offset_15_75.json")
                == garland_generator["offset_model_y"](base_corner_model, 15.75, "lower stypenka2 endpoint")
            and json_file(assets / MOD_ID / "models/block/christmas_garland_outer_corner_offset_15_75_reversed.json")
                == garland_generator["mirror_corner_model"](
                    garland_generator["offset_model_y"](base_corner_model, 15.75, "lower stypenka2 endpoint")
                ),
            "Offset outer-corner overlays must match the vertical position and mirror of their source-model endpoints")
    generated_blockstate = garland_generator["make_garland_blockstate"]()
    require(any(entry.get("when", {}).get("pair_reversed") == "false" for entry in generated_blockstate["multipart"])
            and any(entry.get("when", {}).get("pair_reversed") == "true" for entry in generated_blockstate["multipart"]),
            "Diagonal stypenka2 must have separate normal and mirrored blockstate entries")

    stair2_project = json_file(ROOT / "assets-source/blockbench/stypenka2.bbmodel")
    stair2_model, stair2_base_texture, stair2_labpbr_texture = garland_generator["convert_auxiliary_model"](
        stair2_project, "stypenka2", ["texture", "texture"], 85, 37,
        (0, 2, -10, 16, 0, 16), "christmas_leaves:block/christmas_garland_stypenka2"
    )
    stair2_models = {
        "christmas_garland_stypenka2": stair2_model,
        "christmas_garland_stypenka2_reversed": garland_generator["reverse_stair_model"](stair2_model),
    }
    for model_name, expected_model in stair2_models.items():
        require(json_file(assets / MOD_ID / "models/block" / f"{model_name}.json") == expected_model,
                f"Diagonal-pair model differs from the stypenka2 source transformation: {model_name}")
    require((assets / MOD_ID / "textures/block/christmas_garland_stypenka2.png").read_bytes()
                == garland_generator["texture_bytes"](stair2_base_texture, "stypenka2 base", (128, 128))
            and (assets / MOD_ID / "textures/block/christmas_garland_stypenka2_s.png").read_bytes()
                == garland_generator["texture_bytes"](stair2_labpbr_texture, "stypenka2 LabPBR", (128, 128)),
            "stypenka2 base and LabPBR textures differ from their Blockbench source")
    stair2_forp_path = ROOT / "assets-source/blockbench/stypenka2forp.bbmodel"
    stair2_continuation_path = ROOT / "assets-source/blockbench/stypenka2prodolzhenie.bbmodel"
    require(not (ROOT / "stypenka2forp.bbmodel").exists()
            and not (ROOT / "stypenka2prodolzhenie.bbmodel").exists()
            and not (ROOT / "prodolzhenieinair.bbmodel").exists()
            and not (ROOT / "stypenkaprodolzhenieinair.bbmodel").exists()
            and not (ROOT / "stypenka2prodolzhenieinair.bbmodel").exists(),
            "All stypenka and rear-air continuation Blockbench sources must be stored under assets-source/blockbench")
    stair2_forp_project = json_file(stair2_forp_path)
    garland_generator["validate_stypenka2_forp_source"](stair2_project, stair2_forp_project)
    stair2_forp_model, stair2_forp_base_texture, stair2_forp_labpbr_texture = garland_generator["convert_auxiliary_model"](
        stair2_forp_project, "stypenka2forp", ["texture", "texture"], 81, 33,
        (0, 2, -9, 16, 0, 16), f"{MOD_ID}:block/christmas_garland_stypenka2"
    )
    stair2_forp_reversed = garland_generator["reverse_stair_model"](stair2_forp_model)
    stair2_forp_reversed["credit"] = "Generated from stypenka2forp.bbmodel with the downhill direction mirrored"
    require(json_file(assets / MOD_ID / "models/block/christmas_garland_stypenka2_forp.json") == stair2_forp_model
            and json_file(assets / MOD_ID / "models/block/christmas_garland_stypenka2_forp_reversed.json") == stair2_forp_reversed,
            "Shortened stypenka2 parent models differ from stypenka2forp.bbmodel")
    require(garland_generator["texture_bytes"](stair2_forp_base_texture, "stypenka2forp base", (128, 128))
                == garland_generator["texture_bytes"](stair2_base_texture, "stypenka2 base", (128, 128))
            and garland_generator["texture_bytes"](stair2_forp_labpbr_texture, "stypenka2forp LabPBR", (128, 128))
                == garland_generator["texture_bytes"](stair2_labpbr_texture, "stypenka2 LabPBR", (128, 128)),
            "Shortened stypenka2 parent must reuse both full model texture maps byte-for-byte")
    stair2_continuation_project = json_file(stair2_continuation_path)
    stair2_continuation_rear_air_project = json_file(ROOT / "assets-source/blockbench/stypenka2prodolzhenieinair.bbmodel")
    garland_generator["validate_rear_air_continuation_source"](stair2_continuation_project, stair2_continuation_rear_air_project, "stypenka2", 26)
    stair2_continuation_model = garland_generator["convert_auxiliary_model"](
        stair2_continuation_project, "stypenka2 continuation", ["texture", "texture"], 119, 73,
        (-0.5, 2, -10, 17.5, 0.25, 16), f"{MOD_ID}:block/christmas_garland_stypenka2"
    )[0]
    stair2_continuation_reversed = garland_generator["reverse_stair_model"](stair2_continuation_model)
    stair2_continuation_reversed["credit"] = "Generated from stypenka2prodolzhenie.bbmodel with the downhill direction mirrored"
    require(json_file(assets / MOD_ID / "models/block/christmas_garland_stypenka2_continuation.json") == stair2_continuation_model
            and json_file(assets / MOD_ID / "models/block/christmas_garland_stypenka2_continuation_reversed.json") == stair2_continuation_reversed,
            "Stypenka2 continuation models differ from the dedicated Blockbench source")
    expected_stair2_continuation_rear_air = garland_generator["convert_auxiliary_model"](
        stair2_continuation_rear_air_project, "stypenka2 rear-air continuation", ["texture", "texture"], 145, 99,
        (-1, 2, -10, 17.5, 0.25, 16), f"{MOD_ID}:block/christmas_garland_stypenka2"
    )[0]
    expected_stair2_continuation_rear_air_reversed = garland_generator["reverse_stair_model"](expected_stair2_continuation_rear_air)
    expected_stair2_continuation_rear_air_reversed["credit"] = "Generated from stypenka2prodolzhenieinair.bbmodel with the downhill direction mirrored"
    require(json_file(assets / MOD_ID / "models/block/christmas_garland_stypenka2_continuation_rear_air.json") == expected_stair2_continuation_rear_air
            and json_file(assets / MOD_ID / "models/block/christmas_garland_stypenka2_continuation_rear_air_reversed.json") == expected_stair2_continuation_rear_air_reversed,
            "Both rear-air stypenka2 continuation models must match the supplied Blockbench source")
    require(all(garland_generator["texture_bytes"](texture, "stypenka2 continuation texture", (128, 128))
                == garland_generator["texture_bytes"](stair2_base_texture if index == 0 else stair2_labpbr_texture,
                    "stypenka2 source texture", (128, 128))
                for index, texture in enumerate(stair2_continuation_project["textures"])),
            "Stypenka2 continuation must reuse both exact stypenka2 texture maps")
    stair2_full_entries = [entry for entry in generated_blockstate["multipart"]
                           if entry.get("apply", {}).get("model") in {
                               f"{MOD_ID}:block/christmas_garland_stypenka2",
                               f"{MOD_ID}:block/christmas_garland_stypenka2_reversed"}]
    stair2_forp_entries = [entry for entry in generated_blockstate["multipart"]
                           if entry.get("apply", {}).get("model") in {
                               f"{MOD_ID}:block/christmas_garland_stypenka2_forp",
                               f"{MOD_ID}:block/christmas_garland_stypenka2_forp_reversed"}]
    require(len(stair2_full_entries) == 16 and all(entry.get("when", {}).get("pair_up") == "false" for entry in stair2_full_entries)
            and len(stair2_forp_entries) == 16 and all(entry.get("when", {}).get("pair_up") == "true" for entry in stair2_forp_entries),
            "Full and shortened stypenka2 models must be selected only by the actual continuation sentinel")
    for facing in ("east", "south", "west", "north"):
        facing_auto = {
            (entry["when"].get("pair_reversed"), entry["when"].get("pair_up")): entry["apply"].get("model")
            for entry in generated_blockstate["multipart"]
            if entry.get("when", {}).get("facing") == facing and entry.get("when", {}).get("mode") == "0"
            and entry.get("when", {}).get("diagonal_pair") == "true"
            and entry.get("apply", {}).get("model") in {
                f"{MOD_ID}:block/christmas_garland_stypenka2",
                f"{MOD_ID}:block/christmas_garland_stypenka2_reversed",
                f"{MOD_ID}:block/christmas_garland_stypenka2_forp",
                f"{MOD_ID}:block/christmas_garland_stypenka2_forp_reversed"}
        }
        require(facing_auto == {
            ("false", "false"): f"{MOD_ID}:block/christmas_garland_stypenka2",
            ("true", "false"): f"{MOD_ID}:block/christmas_garland_stypenka2_reversed",
            ("false", "true"): f"{MOD_ID}:block/christmas_garland_stypenka2_forp",
            ("true", "true"): f"{MOD_ID}:block/christmas_garland_stypenka2_forp_reversed"},
            f"Automatic stypenka2 parent must preserve both orientations with and without continuation for {facing}")

    two_vodnoi_for_stairs_project = json_file(ROOT / "assets-source/blockbench/2vodnoiforstairs.bbmodel")
    two_vodnoi_for_stairs_model, two_vodnoi_for_stairs_base, two_vodnoi_for_stairs_labpbr = garland_generator["convert_two_vodnoi_for_stairs_model"](
        two_vodnoi_for_stairs_project, stair2_project
    )
    two_vodnoi_for_stairs_reversed = garland_generator["reverse_stair_model"](two_vodnoi_for_stairs_model)
    require(len(two_vodnoi_for_stairs_model["elements"]) == 103
            and len(two_vodnoi_for_stairs_reversed["elements"]) == 103,
            "2vodnoiforstairs generated variants must preserve all 103 source cubes")
    require(json_file(assets / MOD_ID / "models/block/christmas_garland_2vodnoiforstairs.json")
                == two_vodnoi_for_stairs_model
            and json_file(assets / MOD_ID / "models/block/christmas_garland_2vodnoiforstairs_reversed.json")
                == two_vodnoi_for_stairs_reversed,
            "Generated normal/reversed 2vodnoiforstairs models must exactly match their source transformations")
    require(garland_generator["texture_bytes"](two_vodnoi_for_stairs_base, "2vodnoiforstairs base", (128, 128))
                == garland_generator["texture_bytes"](stair2_base_texture, "stypenka2 base", (128, 128))
            and garland_generator["texture_bytes"](two_vodnoi_for_stairs_labpbr, "2vodnoiforstairs LabPBR", (128, 128))
                == garland_generator["texture_bytes"](stair2_labpbr_texture, "stypenka2 LabPBR", (128, 128)),
            "2vodnoiforstairs must reuse stypenka2 base and LabPBR byte-for-byte")
    two_vodnoi_model, two_vodnoi_base, two_vodnoi_labpbr = garland_generator["convert_two_vodnoi_model"](
        two_vodnoi_project, stair2_project
    )
    require(json_file(assets / MOD_ID / "models/block/christmas_garland_2vodnoi.json") == two_vodnoi_model,
            "2vodnoi generated model must preserve its 130 source elements and mirrored strand")
    require(garland_generator["texture_bytes"](two_vodnoi_base, "2vodnoi base", (128, 128))
                == garland_generator["texture_bytes"](stair2_base_texture, "stypenka2 base", (128, 128))
            and garland_generator["texture_bytes"](two_vodnoi_labpbr, "2vodnoi LabPBR", (128, 128))
                == garland_generator["texture_bytes"](stair2_labpbr_texture, "stypenka2 LabPBR", (128, 128)),
            "2vodnoi must reuse stypenka2 base and LabPBR textures byte-for-byte")

    particle_project = json_file(ROOT / "assets-source/blockbench/oeoqf.bbmodel")
    particle_source_texture = particle_project["textures"][0]
    wire_particle = assets / MOD_ID / "textures/particle/garland_wire.png"
    bulb_particle = assets / MOD_ID / "textures/particle/garland_bulb.png"
    require(wire_particle.read_bytes() == garland_generator["crop_particle_texture"](
                particle_source_texture, (0, 0, 64, 4))
            and bulb_particle.read_bytes() == garland_generator["crop_particle_texture"](
                particle_source_texture, (84, 24, 88, 28)),
            "Garland wire and bulb particle sprites differ from the original garland texture regions")
    garland_block_source = (java / "ChristmasGarlandBlock.java").read_text(encoding="utf-8")

    require(json_file(assets / MOD_ID / "particles/garland_wire.json")
                == {"textures": [f"{MOD_ID}:garland_wire"]}
            and json_file(assets / MOD_ID / "particles/garland_bulb.json")
                == {"textures": [f"{MOD_ID}:garland_bulb"]},
            "Garland particle definitions do not reference their individual sprites")

    garland_particle_source = (java / "GarlandParticle.java").read_text(encoding="utf-8")
    garland_client_source = (java / "ChristmasLeavesClient.java").read_text(encoding="utf-8")
    require("extends SingleQuadParticle" in garland_particle_source
            and "this.gravity = 1.0F" in garland_particle_source
            and "this.quadSize /= 2.0F" in garland_particle_source
            and "SingleQuadParticle.Layer.bySprite(sprite)" in garland_particle_source
            and "this.sprites.get(random)" in garland_particle_source
            and "move(" not in garland_particle_source
            and "hasPhysics = false" not in garland_particle_source
            and "GarlandParticle.Provider::new" in garland_client_source
            and "EndRodParticle" not in garland_client_source,
            "Garland particles must use terrain-particle size, gravity, default lifetime and world collisions")
    require("(index == 1) ^ neighborAbove" in garland_block_source,
            "Both endpoints of a diagonal garland pair must select the same slope orientation")

    require('IntegerProperty.create("mode", 0, 15)' in garland_block_source
            and "MODE_DUAL" in garland_block_source and "canBeReplaced(" in garland_block_source
            and "context.getClickedFace()" in garland_block_source
            and 'IntegerProperty.create("snow_layers", 0, 8)' in garland_block_source
            and 'BooleanProperty.create("slab_support")' in garland_block_source
            and 'BooleanProperty.create("trapdoor_support")' in garland_block_source
            and "useWithoutItem(" in garland_block_source
            and "getDiagonalPair(" in garland_block_source
            and "getSlabPairVariant(" in garland_block_source
            and "refreshGarlandNeighborsAround(" in garland_block_source
            and "MODE_STYPENKA2_REVERSED" in garland_block_source
            and "MODE_TWO_VODNOI_AUTO" in garland_block_source
            and "MODE_TWO_VODNOI_MANUAL" in garland_block_source
            and "MODE_TWO_VODNOI_STAIRS_AUTO_UP_CCW" in garland_block_source
            and "MODE_TWO_VODNOI_STAIRS_AUTO_UP_CW" in garland_block_source
            and "MODE_TWO_VODNOI_STAIRS_MANUAL_UP_CCW" in garland_block_source
            and "MODE_TWO_VODNOI_STAIRS_MANUAL_UP_CW" in garland_block_source
            and "case MODE_TWO_VODNOI_MANUAL -> MODE_DEFAULT;" in garland_block_source
            and "MODE_OFFSET_8" in garland_block_source
            and "MODE_OFFSET_13" in garland_block_source
            and "MODE_STAIR_REVERSED" in garland_block_source
            and "useItemOn(" in garland_block_source
            and "itemStack.is(Items.SNOW)" in garland_block_source
            and "itemStack.is(ItemTags.SHOVELS)" in garland_block_source
            and "Shapes.or(garlandShape, snowShape)" in garland_block_source
            and "case MODE_OFFSET_8 -> MODE_OFFSET_13;" in garland_block_source
            and "if (!player.getAbilities().instabuild) itemStack.shrink(1);" in garland_block_source
            and "if (!player.getAbilities().instabuild) itemStack.hurtAndBreak(1, player, hand);" in garland_block_source,
            "Garland must expose all manual model variants, mirrored directions and same-height slab-pair updates")

    stair_block_source = (java / "ChristmasGarlandBlock.java").read_text(encoding="utf-8")
    require('BooleanProperty.create("stair_side")' in stair_block_source
            and 'BooleanProperty.create("stair_reversed")' in stair_block_source
            and 'BooleanProperty.create("slab_support")' in stair_block_source
            and "instanceof SlabBlock" in stair_block_source
            and "SlabType.DOUBLE" in stair_block_source
            and "instanceof TrapDoorBlock" in stair_block_source
            and "TrapDoorBlock.OPEN" in stair_block_source
            and "TrapDoorBlock.HALF" in stair_block_source
            and "getSlabPairVariant(" in stair_block_source
            and "instanceof StairBlock" in stair_block_source
            and "Half.BOTTOM" in stair_block_source
            and "StairsShape.STRAIGHT" in stair_block_source
            and "supportState.getValue(StairBlock.FACING).getOpposite()" in stair_block_source
            and "getClockWise()" in stair_block_source
            and "getCounterClockWise()" in stair_block_source
            and "EAST_STAIR_SHAPE" in stair_block_source,
            "Garland block does not select the stair-side model from the supported stair states")

    garland_item = json_file(garland_item_path)
    require(garland_item.get("model", {}).get("model") == f"{MOD_ID}:block/{garland_block_id}",
            "Wall-garland item definition must reuse its block model")
    garland_loot = json_file(garland_loot_path)
    garland_loot_items = {
        node["name"] for node in nested(garland_loot) if isinstance(node.get("name"), str)
    }
    require(f"{MOD_ID}:{garland_block_id}" in garland_loot_items,
            "Wall-garland loot table must drop the custom block item")

    texture_bytes = garland_texture_path.read_bytes()
    require(len(texture_bytes) >= 24 and texture_bytes[12:16] == b"IHDR",
            "Wall-garland PNG has an invalid IHDR chunk")
    texture_width = int.from_bytes(texture_bytes[16:20], "big")
    texture_height = int.from_bytes(texture_bytes[20:24], "big")
    require((texture_width, texture_height) == (128, 128),
            f"Wall-garland texture must remain 128x128, found {texture_width}x{texture_height}")

    blockbench_project = json_file(ROOT / "assets-source/blockbench/oeoqf.bbmodel")
    require(texture_bytes == embedded_texture_bytes(blockbench_project, "texture"),
            "Generated garland base texture differs from the original Blockbench texture bytes")

    specular_texture_bytes = garland_specular_texture_path.read_bytes()
    require(len(specular_texture_bytes) >= 24
            and specular_texture_bytes[:8] == bytes.fromhex("89504e470d0a1a0a")
            and specular_texture_bytes[12:16] == b"IHDR",
            "Wall-garland LabPBR _s texture is not a valid PNG")
    specular_width = int.from_bytes(specular_texture_bytes[16:20], "big")
    specular_height = int.from_bytes(specular_texture_bytes[20:24], "big")
    require((specular_width, specular_height) == (128, 128),
            f"Wall-garland LabPBR _s texture must remain 128x128, found {specular_width}x{specular_height}")
    require(specular_texture_bytes == embedded_texture_bytes(blockbench_project, "texture_s.png"),
            "Generated garland LabPBR texture differs from the original Blockbench texture bytes")

    garland_block_source = (java / "ChristmasGarlandBlock.java").read_text(encoding="utf-8")
    garland_registration_source = (java / "ModGarland.java").read_text(encoding="utf-8")
    main_source = (java / "ChristmasLeaves.java").read_text(encoding="utf-8")
    creative_source = (java / "ModCreativeTab.java").read_text(encoding="utf-8")
    require("extends HorizontalDirectionalBlock" in garland_block_source
            and 'BooleanProperty.create("outer_corner")' in garland_block_source
            and "context.getHorizontalDirection().getOpposite()" in garland_block_source
            and "setValue(FACING, facing)" in garland_block_source
            and "facing.getCounterClockWise()" in garland_block_source
            and ".above(verticalOffset)" in garland_block_source
            and "getMatchingFacing(neighborState, cornerDirection)" in garland_block_source
            and "getEndpointYBounds(" in garland_block_source
            and "isCanonicalCornerOwner(" in garland_block_source
            and "getMountFacings(state)" in garland_block_source
            and "isFaceSturdy" not in garland_block_source
            and "neighborChanged(" in garland_block_source
            and "affectNeighborsAfterRemoval(" in garland_block_source
            and "updateSupportNeighbors(level, pos, state)" in garland_block_source
            and "refreshGarlandNeighborsAround(level, pos)" in garland_block_source
            and "for (Direction mountFacing : getMountFacings(state))" in garland_block_source
            and "canSurvive(" not in garland_block_source
            and "return Blocks.AIR.defaultBlockState()" not in garland_block_source,
            "Wall-garland must be freely placeable with a horizontal orientation based on the player's facing direction")
    require('ChristmasLeaves.id("christmas_garland")' in garland_registration_source
            and ".lightLevel(state -> 15)" in garland_registration_source
            and "new ChristmasGarlandBlock(blockProperties)" in garland_registration_source,
            "Wall-garland block must register with world light level 15")
    require("ModGarland.initialize()" in main_source and "output.accept(ModGarland.ITEM)" in creative_source,
            "Wall-garland block/item must be registered and visible in the Christmas creative tab")

    for language, expected_name in (
        ("en_us", "Christmas Wall Garland"),
        ("ru_ru", "Настенная рождественская гирлянда"),
    ):
        lang = json_file(assets / MOD_ID / f"lang/{language}.json")
        require(lang.get(f"block.{MOD_ID}.{garland_block_id}") == expected_name,
                f"Missing or incorrect {language} name for the wall-mounted garland")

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

    bookshelf_item = json_file(item_defs / "christmas_bookshelf.json")
    require(bookshelf_item.get("model", {}).get("model") == f"{MOD_ID}:block/bookshelf/bookshelf",
            "Christmas bookshelf item must use the custom bookshelf model")
    lily_pad_item = json_file(item_defs / "christmas_lily_pad.json")
    require(lily_pad_item.get("model", {}).get("model") == f"{MOD_ID}:block/lily_pad/floe_2",
            "Christmas lily-pad item must use the custom frozen-floe model")
    leaf_litter_item = json_file(item_defs / "christmas_leaf_litter.json")
    require(leaf_litter_item.get("model", {}).get("model") == f"{MOD_ID}:item/christmas_leaf_litter",
            "Christmas leaf-litter item must use its generated custom icon")
    leaf_litter_model = json_file(item_models / "christmas_leaf_litter.json")
    require(leaf_litter_model.get("parent") == "minecraft:item/generated"
            and leaf_litter_model.get("textures", {}).get("layer0") == f"{MOD_ID}:block/leaf_litter",
            "Christmas leaf-litter item icon must use the resource-pack texture")

    elytra_asset_path = assets / MOD_ID / "equipment/christmas_elytra.json"
    elytra_texture_path = assets / MOD_ID / "textures/entity/equipment/wings/christmas_elytra.png"
    elytra_asset = json_file(elytra_asset_path)
    require(elytra_asset == {
        "layers": {
            "wings": [{
                "texture": f"{MOD_ID}:christmas_elytra",
                "use_player_texture": False,
            }]
        }
    }, "Christmas elytra equipment asset has an unexpected layer definition")
    source_pack = ROOT / "assets-source/packs/ChristmasPack_26.3_v3.3.zip"
    with zipfile.ZipFile(source_pack) as pack:
        original_elytra_texture = pack.read("assets/minecraft/textures/entity/elytra.png")
    require(elytra_texture_path.read_bytes() == original_elytra_texture,
            "Worn Christmas elytra texture differs from the original resource-pack PNG bytes")
    item_cloner_source = (java / "ItemCloner.java").read_text(encoding="utf-8")
    require('if (path.equals("bundle") || path.endsWith("_bundle"))' in item_cloner_source
            and "DataComponents.BUNDLE_CONTENTS" in item_cloner_source
            and "BundleContents.EMPTY" in item_cloner_source,
            "All Christmas bundles must start with an empty bundle_contents component and stack size one")
    require('if (path.equals("elytra"))' in item_cloner_source
            and "properties.stacksTo(1).durability(432)" in item_cloner_source
            and "DataComponents.EQUIPPABLE" in item_cloner_source
            and "DataComponents.GLIDER" in item_cloner_source,
            "Christmas elytra must keep the vanilla single-item stack size, chest equipment asset and glider component")

    beacon_texture_path = assets / MOD_ID / "textures/entity/beacon_beam.png"
    with zipfile.ZipFile(source_pack) as pack:
        original_beacon_texture = pack.read("assets/minecraft/textures/entity/beacon_beam.png")
    beacon_texture = beacon_texture_path.read_bytes()
    require(beacon_texture == original_beacon_texture,
            "Christmas beacon beam texture differs from the original resource-pack PNG bytes")
    require(len(beacon_texture) >= 24 and beacon_texture[:8] == bytes.fromhex("89504e470d0a1a0a")
            and beacon_texture[12:16] == b"IHDR"
            and (int.from_bytes(beacon_texture[16:20], "big"), int.from_bytes(beacon_texture[20:24], "big")) == (16, 16),
            "Christmas beacon beam texture must be a valid 16x16 PNG")
    beacon_renderer_source = (java / "ChristmasBeaconRenderer.java").read_text(encoding="utf-8")
    client_source = (java / "ChristmasLeavesClient.java").read_text(encoding="utf-8")
    require("extends BeaconRenderer<BeaconBlockEntity>" in beacon_renderer_source
            and 'ChristmasLeaves.id("textures/entity/beacon_beam.png")' in beacon_renderer_source
            and "BeaconRenderer.submitBeaconBeam(" in beacon_renderer_source
            and "super.submit(state, poseStack, submitNodeCollector, camera)" in beacon_renderer_source
            and "context -> new ChristmasBeaconRenderer()" in client_source,
            "Christmas beacon renderer must reuse vanilla beam geometry and keep vanilla rendering as fallback")

    boat_entity_source = (java / "ModBoatEntities.java").read_text(encoding="utf-8")
    boat_renderer_source = (java / "ChristmasBoatRenderers.java").read_text(encoding="utf-8")
    item_registration_source = (java / "ModItems.java").read_text(encoding="utf-8")
    main_source = (java / "ChristmasLeaves.java").read_text(encoding="utf-8")
    require("new ChestBoat(" in boat_entity_source and "new ChestRaft(" in boat_entity_source
            and "pale_oak_chest_boat" in boat_entity_source
            and "ModBoatEntities.initialize()" in main_source,
            "Christmas chest boats and bamboo chest raft must use dedicated registered entity types")
    require("new BoatItem(boatType, properties)" in item_registration_source
            and "ModBoatEntities.get(vanillaId)" in item_registration_source,
            "Christmas boat items must spawn their dedicated Christmas entity type")
    minecart_entity_source = (java / "ModMinecartEntities.java").read_text(encoding="utf-8")
    minecart_source = (java / "ChristmasChestMinecart.java").read_text(encoding="utf-8")
    minecart_renderer_source = (java / "ChristmasChestMinecartRenderer.java").read_text(encoding="utf-8")
    minecart_renderers_source = (java / "ChristmasMinecartRenderers.java").read_text(encoding="utf-8")
    require("ChristmasChestMinecart::new" in minecart_entity_source
            and "passengerAttachments(0.1875F)" in minecart_entity_source
            and 'getChristmasBlock("chest")' in minecart_source
            and 'getChristmasItem("chest_minecart")' in minecart_source
            and "new MinecartItem(minecartType, properties)" in item_registration_source
            and "ModMinecartEntities.initialize()" in main_source
            and "ChristmasMinecartRenderers.register()" in client_source
            and "extends MinecartRenderer" in minecart_renderer_source
            and 'Sheets.CHEST_MAPPER.apply(ChristmasLeaves.id("normal"))' in minecart_renderer_source
            and "EntityRenderers.register(" in minecart_renderers_source,
            "Christmas chest minecart must use a dedicated entity, item, renderer and chest sprite")
    require("ModelLayerRegistry.registerModelLayer(" in boat_renderer_source
            and "BoatModel::createChestBoatModel" in boat_renderer_source
            and "RaftModel::createChestRaftModel" in boat_renderer_source
            and "EntityRenderers.register(" in boat_renderer_source
            and '"minecraft", "chest_boat/pale_oak"' in boat_renderer_source,
            "Christmas boat and raft renderers must use chest geometry and vanilla Pale Oak texture fallback")

    with zipfile.ZipFile(source_pack) as pack:
        for wood in CHEST_BOAT_TEXTURES:
            source_path = f"assets/minecraft/textures/entity/chest_boat/{wood}.png"
            target_path = assets / MOD_ID / "textures/entity/chest_boat" / f"{wood}.png"
            texture = pack.read(source_path)
            require(target_path.is_file() and target_path.read_bytes() == texture,
                    f"Christmas {wood} chest-boat texture differs from the original PNG bytes")
            require((int.from_bytes(texture[16:20], "big"), int.from_bytes(texture[20:24], "big")) == (128, 128),
                    f"Christmas {wood} chest-boat texture must be 128x128")
        raft_source = pack.read(f"assets/minecraft/textures/entity/chest_boat/{CHEST_RAFT_TEXTURE}.png")
        raft_target = assets / MOD_ID / "textures/entity/chest_boat" / f"{CHEST_RAFT_TEXTURE}.png"
        require(raft_target.is_file() and raft_target.read_bytes() == raft_source,
                "Christmas bamboo chest-raft texture differs from the original PNG bytes")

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
        for entity_id, display_names in name_maps["ENTITY_NAMES"].items():
            key_id = entity_id if entity_id.startswith("christmas_") else f"christmas_{entity_id}"
            key = f"entity.{MOD_ID}.{key_id}"
            require(lang.get(key) == display_names[name_index],
                    f"Incorrect {language} entity display name: {key}")
        require(f"item.{MOD_ID}.christmas_cocoa" not in lang,
                f"Obsolete duplicate cocoa item translation remains in {language}")

    item_cloner_source = (java / "ItemCloner.java").read_text(encoding="utf-8")
    require("DataComponents.EQUIPPABLE" in item_cloner_source
            and "DataComponents.GLIDER" in item_cloner_source
            and "Equippable.builder(EquipmentSlot.CHEST)" in item_cloner_source,
            "Christmas elytra is missing its chest-slot equipment or glider components")
    require("addFlammable(registry, id, 30, 20)" in blocks_source
            and 'addFlammable(registry, "vine", 15, 100)' in blocks_source,
            "Christmas bookshelf/lectern or vine flammability differs from vanilla values")
    require("for (String id : FLOWERS) addFlammable(registry, id, 60, 100)" in blocks_source
            and 'new String[]{"peony", "lilac", "rose_bush", "sunflower"}' in blocks_source,
            "Christmas one- or two-block flowers are missing vanilla fire behavior")

    registered_leaves = set(java_array(blocks_source, "LEAVES"))
    registered_saplings = set(java_array(blocks_source, "SAPLINGS"))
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
    registered_flowers = set(java_array(blocks_source, "FLOWERS"))
    for flower_id in java_array(blocks_source, "FLOWERS"):
        require(flower_id in registered_flowers, f"Christmas flower is not registered: {flower_id}")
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

    slime_block_recipe_path = transmute_recipe_dir / "christmas_slime_block_from_balls.json"
    require(json_file(slime_block_recipe_path) == christmas_slime_block_recipe(),
            "Christmas slime balls must craft into the Christmas slime block using a 3x3 recipe")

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
    blocks_source = (ROOT / "src/main/java/com/den919191/christmasleaves/ModBlocks.java").read_text(encoding="utf-8")
    with zipfile.ZipFile(jar) as archive:
        bad = archive.testzip()
        require(bad is None, f"Corrupt JAR entry: {bad}")
        names = set(archive.namelist())
        pig_texture_member = f"assets/{MOD_ID}/textures/entity/pig/pig.png"
        require(pig_texture_member in names, "Built JAR is missing the Christmas pig texture")
        packaged_pig_texture = archive.read(pig_texture_member)
        require(len(packaged_pig_texture) >= 24
                and int.from_bytes(packaged_pig_texture[16:20], "big") == 64
                and int.from_bytes(packaged_pig_texture[20:24], "big") == 32,
                "Built JAR Christmas pig texture must keep the original 64x32 UV atlas")
        with zipfile.ZipFile(ROOT / "assets-source/packs/ChristmasPack_26.3_v3.3.zip") as source_pack:
            source_pig_texture = source_pack.read("assets/minecraft/textures/entity/pig/pig.png")
            require(packaged_pig_texture == source_pig_texture,
                    "Built JAR Christmas pig texture must be byte-for-byte identical to the resource pack")
        for required in (
            "fabric.mod.json",
            f"data/{MOD_ID}/recipe/transmute.json",
            f"assets/{MOD_ID}/lang/en_us.json",
            f"assets/{MOD_ID}/lang/ru_ru.json",
            "christmas-collection.mixins.json",
            "com/den919191/christmasleaves/mixin/ShulkerBoxBlockEntityMixin.class",
            "com/den919191/christmasleaves/mixin/BeaconMenuMixin.class",
            "com/den919191/christmasleaves/mixin/PistonHeadBlockMixin.class",
            "com/den919191/christmasleaves/mixin/PistonBaseBlockMixin.class",
            f"assets/{MOD_ID}/blockstates/christmas_sticky_piston_head.json",
            f"assets/{MOD_ID}/models/block/christmas_piston_head_sticky.json",
            f"assets/{MOD_ID}/models/block/christmas_piston_head_short_sticky.json",
            f"assets/{MOD_ID}/textures/block/piston_top_sticky.png",
            "com/den919191/christmasleaves/mixin/SaplingBlockMixin.class",
            "com/den919191/christmasleaves/mixin/TreeFeatureMixin.class",
            "com/den919191/christmasleaves/mixin/TreeDecoratorContextMixin.class",
            "com/den919191/christmasleaves/mixin/EnderChestBlockEntityMixin.class",
            "com/den919191/christmasleaves/mixin/SpreadingSnowyBlockMixin.class",
            "com/den919191/christmasleaves/mixin/ShapelessRecipeMixin.class",
            "com/den919191/christmasleaves/mixin/TransmuteRecipeMixin.class",
            "com/den919191/christmasleaves/mixin/SplashManagerMixin.class",
            "com/den919191/christmasleaves/mixin/ChristmasMobLootMixin.class",
            "com/den919191/christmasleaves/mixin/ChristmasNaturalSpawnerMixin.class",
            "com/den919191/christmasleaves/mixin/ChristmasVillageGolemMixin.class",
            "com/den919191/christmasleaves/mixin/ChristmasPumpkinGolemMixin.class",
            "com/den919191/christmasleaves/mixin/SpawnPlacementsAccessor.class",
            "com/den919191/christmasleaves/mixin/PigRendererAccessor.class",
            "com/den919191/christmasleaves/mixin/ChristmasPigEmfModelMappingMixin.class",
            "com/den919191/christmasleaves/ChristmasMobSpawns.class",
            "com/den919191/christmasleaves/ModChristmasMobs.class",
            "com/den919191/christmasleaves/ChristmasMobSpawnEggs.class",
            "com/den919191/christmasleaves/ChristmasMobRenderers.class",
            f"assets/{MOD_ID}/optifine/cem/pig.jem",
            f"assets/{MOD_ID}/optifine/cem/pig_animations.jpm",
            f"assets/{MOD_ID}/optifine/cem/pig.properties",
            f"assets/{MOD_ID}/optifine/cem/creeper_animations.jpm",
            f"assets/{MOD_ID}/optifine/cem/creeper_charge.jem",
            f"assets/{MOD_ID}/optifine/cem/iron_golem_animations.jpm",
            "data/christmas_leaves/painting_variant/christmas_graham.json",
            "data/christmas_leaves/painting_variant/christmas_skeleton.json",
            "data/christmas_leaves/painting_variant/christmas_wither.json",
            "data/minecraft/tags/painting_variant/placeable.json",
            "assets/christmas_leaves/texts/splashes.txt",
            "assets/christmas_leaves/textures/painting/christmas_graham.png",
            "assets/christmas_leaves/textures/painting/christmas_skeleton.png",
            "assets/christmas_leaves/textures/painting/christmas_wither.png",
            "com/den919191/christmasleaves/ChristmasSnowmanBlock.class",
            "com/den919191/christmasleaves/ChristmasMugBlock.class",
            "com/den919191/christmasleaves/ChristmasMugItem.class",
            "com/den919191/christmasleaves/MugDesign.class",
            "com/den919191/christmasleaves/ChristmasPottedFlowerBlock.class",
            "com/den919191/christmasleaves/ModPottedFlowers.class",
            "com/den919191/christmasleaves/ChristmasGarlandBlock.class",
            "com/den919191/christmasleaves/ModGarlandParticles.class",
            "com/den919191/christmasleaves/GarlandParticle.class",
            "com/den919191/christmasleaves/GarlandParticle$Provider.class",
            "com/den919191/christmasleaves/ChristmasBeaconRenderer.class",
            "com/den919191/christmasleaves/ModBoatEntities.class",
            "com/den919191/christmasleaves/ChristmasBoatRenderers.class",
            "com/den919191/christmasleaves/ModMinecartEntities.class",
            "com/den919191/christmasleaves/ChristmasChestMinecart.class",
            "com/den919191/christmasleaves/ChristmasChestMinecartRenderer.class",
            "com/den919191/christmasleaves/ChristmasMinecartRenderers.class",
            f"assets/{MOD_ID}/textures/entity/beacon_beam.png",
            *[f"assets/{MOD_ID}/textures/entity/chest_boat/{wood}.png" for wood in CHEST_BOAT_TEXTURES],
            f"assets/{MOD_ID}/textures/entity/chest_boat/{CHEST_RAFT_TEXTURE}.png",
            "com/den919191/christmasleaves/ModGarland.class",
            f"assets/{MOD_ID}/blockstates/christmas_garland.json",
            f"assets/{MOD_ID}/models/block/christmas_garland.json",
            f"assets/{MOD_ID}/models/block/christmas_garland_offset_8.json",
            f"assets/{MOD_ID}/models/block/christmas_garland_offset_13.json",
            f"assets/{MOD_ID}/models/block/christmas_garland_outer_corner_offset_8.json",
            f"assets/{MOD_ID}/models/block/christmas_garland_outer_corner_offset_8_reversed.json",
            f"assets/{MOD_ID}/models/block/christmas_garland_outer_corner_offset_13.json",
            f"assets/{MOD_ID}/models/block/christmas_garland_outer_corner_offset_13_reversed.json",
            f"assets/{MOD_ID}/models/block/christmas_garland_outer_corner_offset_15_75.json",
            f"assets/{MOD_ID}/models/block/christmas_garland_outer_corner_offset_15_75_reversed.json",
            f"assets/{MOD_ID}/models/block/christmas_garland_air.json",
            *[f"assets/{MOD_ID}/models/block/christmas_garland_stypenka2{suffix}.json"
              for suffix in ("", "_reversed")],
            f"assets/{MOD_ID}/textures/block/christmas_garland_air.png",
            f"assets/{MOD_ID}/textures/block/christmas_garland_air_s.png",
            f"assets/{MOD_ID}/textures/block/christmas_garland_stypenka2.png",
            f"assets/{MOD_ID}/textures/block/christmas_garland_stypenka2_s.png",
            f"assets/{MOD_ID}/textures/particle/garland_wire.png",
            f"assets/{MOD_ID}/textures/particle/garland_bulb.png",
            f"assets/{MOD_ID}/particles/garland_wire.json",
            f"assets/{MOD_ID}/particles/garland_bulb.json",
            f"assets/{MOD_ID}/models/block/christmas_garland_outer_corner.json",
            f"assets/{MOD_ID}/textures/block/christmas_garland.png",
            f"assets/{MOD_ID}/textures/block/christmas_garland_outer_corner.png",
            f"assets/{MOD_ID}/textures/block/christmas_garland_s.png",
            f"assets/{MOD_ID}/items/christmas_garland.json",
            f"assets/{MOD_ID}/blockstates/christmas_peony.json",
            f"assets/{MOD_ID}/blockstates/christmas_flower_pot.json",
            *[f"assets/{MOD_ID}/models/block/pot_mugs/{design}.json" for design in ("candycane", "creeper", "flannel", "gingerbread", "present", "spots", "snowflakes", "snowman")],
            *[f"assets/{MOD_ID}/models/block/potted_flower_overlay/{flower}.json" for flower in java_array(blocks_source, "FLOWERS")],
            *[f"assets/{MOD_ID}/models/block/potted_flower_overlay/vanilla_{flower}.json" for flower in java_array(blocks_source, "FLOWERS")],
            *[f"assets/{MOD_ID}/models/block/vanilla_potted_flowers/{flower}.json" for flower in java_array(blocks_source, "FLOWERS")],
            *[f"assets/{MOD_ID}/textures/block/pot_mugs/{design}.png" for design in ("candycane", "creeper", "flannel", "gingerbread", "present", "spots", "snowflakes", "snowman")],
            *[f"data/{MOD_ID}/loot_table/blocks/christmas_potted_{flower}.json" for flower in java_array(blocks_source, "FLOWERS")],
            *[f"data/{MOD_ID}/loot_table/blocks/christmas_mug_potted_{flower}.json" for flower in java_array(blocks_source, "FLOWERS")],
            *[f"data/{MOD_ID}/loot_table/blocks/christmas_vanilla_potted_{flower}.json" for flower in java_array(blocks_source, "FLOWERS")],
            *[f"assets/{MOD_ID}/blockstates/christmas_potted_{flower}.json" for flower in java_array(blocks_source, "FLOWERS")],
            *[f"assets/{MOD_ID}/blockstates/christmas_mug_potted_{flower}.json" for flower in java_array(blocks_source, "FLOWERS")],
            *[f"assets/{MOD_ID}/blockstates/christmas_vanilla_potted_{flower}.json" for flower in java_array(blocks_source, "FLOWERS")],
            *[f"assets/{MOD_ID}/textures/block/pot_mugs/{design}.png" for design in ("candycane", "creeper", "flannel", "gingerbread", "present", "spots", "snowflakes", "snowman")],
            f"data/{MOD_ID}/recipe/christmas_garland.json",
            f"data/{MOD_ID}/loot_table/blocks/christmas_garland.json",
            "data/minecraft/tags/block/mineable/axe.json",
            "data/minecraft/tags/block/mineable/pickaxe.json",
            "data/minecraft/tags/item/bundles.json",
            "data/minecraft/tags/item/shulker_boxes.json",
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
            expected_garland_name = (
                "Christmas Wall Garland" if language == "en_us"
                else "Настенная рождественская гирлянда"
            )
            require(lang.get(f"block.{MOD_ID}.christmas_garland") == expected_garland_name,
                    f"Built JAR has an incorrect {language} wall-garland name")
            for block_id, display_names in name_maps["BLOCK_NAMES"].items():
                key = f"block.{MOD_ID}.christmas_{block_id}"
                require(lang.get(key) == display_names[name_index],
                        f"Built JAR has an incorrect {language} block name: {block_id}")
            for item_id, display_names in name_maps["ITEM_NAMES"].items():
                key = f"item.{MOD_ID}.christmas_{item_id}"
                require(lang.get(key) == display_names[name_index],
                        f"Built JAR has an incorrect {language} item name: {item_id}")
            for entity_id, display_names in name_maps["ENTITY_NAMES"].items():
                key_id = entity_id if entity_id.startswith("christmas_") else f"christmas_{entity_id}"
                key = f"entity.{MOD_ID}.{key_id}"
                require(lang.get(key) == display_names[name_index],
                        f"Built JAR has an incorrect {language} entity name: {entity_id}")
            require(f"item.{MOD_ID}.christmas_cocoa" not in lang,
                    f"Built JAR still has the obsolete cocoa item translation in {language}")
        for flower_id in java_array(blocks_source, "FLOWERS"):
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
        items_source = (ROOT / "src/main/java/com/den919191/christmasleaves/ModItems.java").read_text(encoding="utf-8")
        bundle_ids = [
            item_id for item_id in java_array(items_source, "CLONED_ITEMS")
            if item_id == "bundle" or item_id.endswith("_bundle")
        ]
        shulker_ids = java_array(blocks_source, "SHULKER_BOXES")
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

        slime_block_recipe_path = f"data/{MOD_ID}/recipe/christmas_slime_block_from_balls.json"
        require(json.loads(archive.read(slime_block_recipe_path)) == christmas_slime_block_recipe(),
                "Built JAR is missing the 3x3 Christmas slime-ball to Christmas slime-block recipe")
        meta = json.loads(archive.read("fabric.mod.json"))
        require(meta.get("id") == MOD_ID, "Built JAR has the wrong Fabric mod ID")
        require(meta.get("name") == "Christmas Collection", "Built JAR has the wrong display name")
        require("christmas-collection.mixins.json" in meta.get("mixins", []),
                "Built JAR does not register the mixin configuration")
        mixin_config = json.loads(archive.read("christmas-collection.mixins.json"))
        required_mixins = {
            "ShulkerBoxBlockEntityMixin",
            "PistonHeadBlockMixin",
            "SaplingBlockMixin",
            "TreeFeatureMixin",
            "TreeDecoratorContextMixin",
            "EnderChestBlockEntityMixin",
            "SpreadingSnowyBlockMixin",
            "ShapelessRecipeMixin",
            "TransmuteRecipeMixin",
        }
        require(required_mixins.issubset(set(mixin_config.get("mixins", []))),
                "Built JAR does not register all required mixins")

        transmute_mixin_source = (
            ROOT / "src/main/java/com/den919191/christmasleaves/mixin/TransmuteRecipeMixin.java"
        ).read_text(encoding="utf-8")
        require("@Mixin(TransmuteRecipe.class)" in transmute_mixin_source
                and "ModTransmute.isChristmasCopy(stack.getItem())" in transmute_mixin_source
                and "source.transmuteCopy(christmasTarget, this.result.count())" in transmute_mixin_source,
                "Dyeing a Christmas item must preserve its custom item ID and stack components")
        transmute_registry_source = (
            ROOT / "src/main/java/com/den919191/christmasleaves/ModTransmute.java"
        ).read_text(encoding="utf-8")
        require("registerDyeableItemPairs(DYEABLE_BUNDLES)" in transmute_registry_source
                and "registerDyeableBlockPairs(ModBlocks.SHULKER_BOXES)" in transmute_registry_source
                and "DYEABLE_COUNTERPARTS.put(original, christmas)" in transmute_registry_source
                and "CHRISTMAS_ITEMS.add(christmas)" in transmute_registry_source,
                "Christmas stockings and gift boxes are not registered for dye-preserving transmutation")

        expected_dye_tags = {
            "data/minecraft/tags/item/bundles.json": {
                f"{MOD_ID}:christmas_{item_id}" for item_id in bundle_ids
            },
            "data/minecraft/tags/item/shulker_boxes.json": {
                f"{MOD_ID}:christmas_{item_id}" for item_id in shulker_ids
            },
        }
        for tag_path, expected_values in expected_dye_tags.items():
            tag_doc = json.loads(archive.read(tag_path))
            require(tag_doc.get("replace") is False,
                    f"Built JAR replaces the vanilla item tag instead of extending it: {tag_path}")
            actual_values = {
                entry if isinstance(entry, str) else entry.get("id")
                for entry in tag_doc.get("values", [])
                if isinstance(entry, str) or (isinstance(entry, dict) and isinstance(entry.get("id"), str))
            }
            expected_vanilla_values = {
                f"minecraft:{item_id}" for item_id in
                (bundle_ids if tag_path.endswith("bundles.json") else shulker_ids)
            }
            require(expected_vanilla_values.issubset(actual_values),
                    f"Built JAR lost vanilla item tag entries in {tag_path}")
            require(expected_values.issubset(actual_values),
                    f"Built JAR is missing Christmas dyeable items in {tag_path}")
        with zipfile.ZipFile(ROOT / "assets-source/packs/ChristmasPack_26.3_v3.3.zip") as source_pack:
            source_paths = set(source_pack.namelist())
            for filename in ("bee.jem", "shulker.jem"):
                member = f"assets/{MOD_ID}/optifine/cem/{filename}"
                source_member = f"assets/minecraft/optifine/cem/{filename}"
                require(member in names and source_member in source_paths,
                        f"Built JAR is missing the mob CEM asset: {filename}")
                source_document = json.loads(source_pack.read(source_member).decode("utf-8"))
                expected_document, remapped_count = normalize_cem_document(source_document, filename)
                packaged_document = json.loads(archive.read(member).decode("utf-8"))
                if filename in CEM_PART_REMAPS:
                    require(remapped_count > 0,
                            f"Source CEM does not contain expected OptiFine part names for {filename}")
                require(packaged_document == expected_document,
                        f"Packaged CEM must preserve source geometry/UVs and change only required part names: {filename}")

        require(FRESH_ANIMATIONS_PACK.is_file(), f"Missing committed Fresh Animations archive: {FRESH_ANIMATIONS_PACK.name}")
        with zipfile.ZipFile(FRESH_ANIMATIONS_PACK) as fresh_pack:
            fresh_base = "assets/minecraft/optifine/cem/"
            pig_source = json.loads(fresh_pack.read(fresh_base + "pig.jem").decode("utf-8"))
            expected_pig, remapped_count = normalize_cem_document(pig_source, "pig.jem")
            require(remapped_count == 0
                    and {"head", "root", "body", "leg1", "leg2", "leg3", "leg4"}.issubset(
                        {part.get("part") for part in expected_pig.get("models", []) if isinstance(part, dict)}),
                    "Fresh Animations pig model must preserve its vanilla OptiFine part identifiers for the EMF model alias")
            expected_pig["textureSize"] = [64, 32]
            pig_member = f"assets/{MOD_ID}/optifine/cem/pig.jem"
            packaged_pig = json.loads(archive.read(pig_member).decode("utf-8"))
            require(packaged_pig == expected_pig,
                    "Built JAR Fresh Animations pig model has incorrect part mappings or UV atlas size")
            for filename in ("pig_animations.jpm", "pig.properties"):
                member = f"assets/{MOD_ID}/optifine/cem/{filename}"
                source_member = fresh_base + filename
                require(archive.read(member) == fresh_pack.read(source_member),
                        f"Built JAR Fresh Animations companion differs from its source: {filename}")
            require(f"assets/{MOD_ID}/optifine/cem/pig_baby.jem" not in names,
                    "Built JAR must not apply Fresh Animations' incompatible 32x32 baby pig model")

            with zipfile.ZipFile(ROOT / "assets-source/packs/ChristmasPack_26.3_v3.3.zip") as christmas_pack:
                for mob, decoration_ids in (("creeper", ("hat", "bone")), ("iron_golem", ("hat",))):
                    fresh_document = json.loads(fresh_pack.read(fresh_base + mob + ".jem").decode("utf-8"))
                    source_document = json.loads(christmas_pack.read(f"assets/minecraft/optifine/cem/{mob}.jem").decode("utf-8"))
                    expected_document = merge_christmas_head_decorations(
                        fresh_document, source_document, decoration_ids,
                        (0, 0, -2) if mob == "iron_golem" else (0, 0, 0)
                    )
                    if mob == "creeper":
                        expected_document["textureSize"] = [64, 64]
                    member = f"assets/{MOD_ID}/optifine/cem/{mob}.jem"
                    require(json.loads(archive.read(member).decode("utf-8")) == expected_document,
                            f"Built JAR {mob} CEM does not preserve Fresh Animations and the Christmas head decorations")
                    animation_member = f"assets/{MOD_ID}/optifine/cem/{mob}_animations.jpm"
                    require(archive.read(animation_member) == fresh_pack.read(fresh_base + mob + "_animations.jpm"),
                            f"Built JAR {mob} animation companion differs from Fresh Animations")
                fresh_charge = json.loads(fresh_pack.read(fresh_base + "creeper_charge.jem").decode("utf-8"))
                source_creeper = json.loads(christmas_pack.read("assets/minecraft/optifine/cem/creeper.jem").decode("utf-8"))
                expected_charge = merge_christmas_head_decorations(fresh_charge, source_creeper, ("hat", "bone"), (0, 0, 0))
                expected_charge["textureSize"] = [64, 64]
                require(json.loads(archive.read(f"assets/{MOD_ID}/optifine/cem/creeper_charge.jem").decode("utf-8")) == expected_charge,
                        "Built JAR charged creeper model must preserve its festive head decorations")

        for egg_id in EGG_IDS:
            member = f"assets/{MOD_ID}/items/{egg_id}.json"
            require(member in names, f"Built JAR is missing the Christmas spawn egg model: {egg_id}")
            item_definition = json.loads(archive.read(member).decode("utf-8"))
            model_definition = item_definition.get("model", {})
            require(model_definition.get("type") == "minecraft:model"
                    and model_definition.get("model") == expected_spawn_egg_model(egg_id),
                    f"Packaged spawn egg does not use its dedicated vanilla 26.3 model: {egg_id}")
            if egg_id == "christmas_slime_spawn_egg":
                custom_member = f"assets/{MOD_ID}/models/item/christmas_slime_spawn_egg.json"
                require(custom_member in names, "Built JAR is missing the custom Christmas slime spawn-egg model")
                custom_model = json.loads(archive.read(custom_member).decode("utf-8"))
                require(custom_model.get("parent") == "minecraft:item/generated"
                        and custom_model.get("textures", {}).get("layer0") == f"{MOD_ID}:item/slime_spawn_egg",
                        "Packaged Christmas slime spawn-egg model does not use its source-pack texture")

        require(jar.name == "christmas-collection-2.0.71.jar",
                "Built JAR does not use the christmas-collection 2.0.71 release artifact name")
        hat_definition_member = f"assets/{MOD_ID}/punchy/model_parts_items/definitions/christmas_hat.json"
        hat_geometry_member = f"assets/{MOD_ID}/punchy/model_parts_items/geo/christmas_hat.geo.json"
        require(hat_definition_member in names, "Built JAR is missing the static Punchy Christmas hat definition")
        require(hat_geometry_member in names, "Built JAR is missing the static Punchy Christmas hat geometry")
        require(
            "com/den919191/christmasleaves/ChristmasWolfHatModelData.class" in names
            and "com/den919191/christmasleaves/ChristmasWolfHatModel.class" in names
            and "com/den919191/christmasleaves/ChristmasWolfHatRenderLayer.class" in names
            and "com/den919191/christmasleaves/mixin/ChristmasModelPartAccessor.class" in names
            and "com/den919191/christmasleaves/mixin/ChristmasWolfModelMixin.class" in names
            and "com/den919191/christmasleaves/mixin/ChristmasWolfRenderStateMixin.class" in names
            and "com/den919191/christmasleaves/mixin/ChristmasWolfRendererMixin.class" in names
            and "com/den919191/christmasleaves/ChristmasWolfRenderStateAccess.class" in names,
            "Built JAR is missing the wolf hat model, render layer or ear visibility mixins",
        )
        hat_definition = json.loads(archive.read(hat_definition_member).decode("utf-8"))
        expected_hand_transform = {
            "rotation": [0, 200, 10],
            "translation": [18.08, 51.2, 18.08],
            "scale": [0.85, 0.85, 0.85],
        }
        require(hat_definition == {
            "items": [f"{MOD_ID}:christmas_hat"],
            "geo": f"{MOD_ID}:punchy/model_parts_items/geo/christmas_hat.geo.json",
            "texture": f"{MOD_ID}:textures/entity/accessories/christmas_hat",
            "display": {
                "firstperson_righthand": expected_hand_transform,
                "firstperson_lefthand": expected_hand_transform,
            },
        }, "Packaged Punchy hat definition must keep original Blockbench size and use explicit full-size first-person transforms")
        hat_geometry = json.loads(archive.read(hat_geometry_member).decode("utf-8"))
        geometry_entries = hat_geometry.get("minecraft:geometry", [])
        require(len(geometry_entries) == 1, "Packaged Punchy hat geometry must contain exactly one geometry")
        hat_bones = geometry_entries[0].get("bones", [])
        require(sum(len(bone.get("cubes", [])) for bone in hat_bones) == 7,
                "Packaged Punchy hat geometry must preserve all seven Blockbench cubes")
        hat_bones_by_name = {bone.get("name"): bone for bone in hat_bones}
        hat_base_cubes = hat_bones_by_name.get("hat", {}).get("cubes", [])
        hat_base_cube = hat_base_cubes[0] if hat_base_cubes else {}
        require(
            hat_base_cube.get("origin") == [-3.0, -3.30411, -4.375]
            and hat_base_cube.get("size") == [6.0, 2.0, 6.0]
            and hat_base_cube.get("uv", {}).get("up") == {
                "uv": [17.0, 2.0], "uv_size": [-6.0, -2.0]
            }
            and hat_bones_by_name.get("bone", {}).get("pivot") == [-0.25, -1.80411, 2.125]
            and hat_bones_by_name.get("bone", {}).get("rotation") == [10.0, -0.0, 0.0]
            and hat_bones_by_name.get("hat1", {}).get("rotation") == [-22.5, -0.0, 0.0],
            "Packaged Punchy hat geometry does not match the Blockbench OptiFine-to-Bedrock axis, pivot, rotation and UV conversion",
        )
        require(f"assets/{MOD_ID}/equipment/christmas_elytra.json" in names
                and f"assets/{MOD_ID}/textures/entity/equipment/wings/christmas_elytra.png" in names,
                "Built JAR is missing the custom worn-elytra equipment asset or texture")
        packaged_elytra_asset = json.loads(archive.read(f"assets/{MOD_ID}/equipment/christmas_elytra.json"))
        require(packaged_elytra_asset == {
            "layers": {
                "wings": [{
                    "texture": f"{MOD_ID}:christmas_elytra",
                    "use_player_texture": False,
                }]
            }
        }, "Built JAR has an invalid custom elytra equipment layer")
        with zipfile.ZipFile(ROOT / "assets-source/packs/ChristmasPack_26.3_v3.3.zip") as source_pack:
            source_elytra_texture = source_pack.read("assets/minecraft/textures/entity/elytra.png")
            source_beacon_texture = source_pack.read("assets/minecraft/textures/entity/beacon_beam.png")
            source_boat_textures = {
                wood: source_pack.read(f"assets/minecraft/textures/entity/chest_boat/{wood}.png")
                for wood in CHEST_BOAT_TEXTURES
            }
            source_raft_texture = source_pack.read(f"assets/minecraft/textures/entity/chest_boat/{CHEST_RAFT_TEXTURE}.png")
            source_menu_resources = {
                name: source_pack.read(name)
                for name in menu_gui_resources(source_pack.namelist())
            }
            require(MENU_GUI_REQUIRED_RESOURCES.issubset(source_menu_resources),
                    "Source resource pack is missing required GUI resources")
            require(sum(path.startswith(MENU_GUI_HUD_PREFIX) for path in source_menu_resources) == 47
                    and sum(path.startswith(MENU_GUI_SOCIAL_PREFIX) for path in source_menu_resources) == 7,
                    "Source resource pack must contain all 47 HUD and 7 social GUI sprites")
            for source_path, source_bytes in source_menu_resources.items():
                require(source_path in names,
                        f"Built JAR is missing GUI resource: {source_path}")
                require(archive.read(source_path) == source_bytes,
                        f"Built JAR GUI resource differs from source pack: {source_path}")
            source_painting_resources = {
                painting_id: source_pack.read(spec["source"])
                for painting_id, spec in PAINTINGS.items()
            }
            source_splashes_bytes = source_pack.read(SPLASHES_SOURCE)
        for painting_id, spec in PAINTINGS.items():
            texture_path = f"assets/{MOD_ID}/textures/painting/{painting_id}.png"
            require(archive.read(texture_path) == source_painting_resources[painting_id],
                    f"Built JAR painting texture differs from the original pack: {painting_id}")
            variant_path = f"data/{MOD_ID}/painting_variant/{painting_id}.json"
            require(json.loads(archive.read(variant_path)) == painting_variant_document(painting_id, spec),
                    f"Built JAR has an incorrect painting variant: {painting_id}")
        packaged_painting_tag = json.loads(archive.read("data/minecraft/tags/painting_variant/placeable.json"))
        packaged_painting_values = set(packaged_painting_tag.get("values", []))
        require(packaged_painting_tag.get("replace") is False
                and {f"{MOD_ID}:{painting_id}" for painting_id in PAINTINGS}.issubset(packaged_painting_values),
                "Built JAR painting tag must add all three variants without replacing vanilla paintings")
        require(archive.read(f"assets/{MOD_ID}/texts/splashes.txt") == source_splashes_bytes,
                "Built JAR holiday splash texts differ from the source pack")
        packaged_mixin_config = json.loads(archive.read("christmas-collection.mixins.json"))
        require("SplashManagerMixin" in packaged_mixin_config.get("client", []),
                "Built JAR does not register its splash mixin as client-only")
        require(archive.read(f"assets/{MOD_ID}/textures/entity/equipment/wings/christmas_elytra.png")
                == source_elytra_texture,
                "Built JAR worn-elytra texture differs from the source pack PNG bytes")
        require(archive.read(f"assets/{MOD_ID}/textures/entity/beacon_beam.png") == source_beacon_texture,
                "Built JAR beacon beam texture differs from the source pack PNG bytes")
        for wood, source_texture in source_boat_textures.items():
            texture_path = f"assets/{MOD_ID}/textures/entity/chest_boat/{wood}.png"
            require(archive.read(texture_path) == source_texture,
                    f"Built JAR {wood} chest-boat texture differs from the source pack PNG bytes")
        raft_texture_path = f"assets/{MOD_ID}/textures/entity/chest_boat/{CHEST_RAFT_TEXTURE}.png"
        require(archive.read(raft_texture_path) == source_raft_texture,
                "Built JAR bamboo chest-raft texture differs from the source pack PNG bytes")
        boat_entity_source = (ROOT / "src/main/java/com/den919191/christmasleaves/ModBoatEntities.java").read_text(encoding="utf-8")
        boat_renderer_source = (ROOT / "src/main/java/com/den919191/christmasleaves/ChristmasBoatRenderers.java").read_text(encoding="utf-8")
        item_registration_source = (ROOT / "src/main/java/com/den919191/christmasleaves/ModItems.java").read_text(encoding="utf-8")
        main_source = (ROOT / "src/main/java/com/den919191/christmasleaves/ChristmasLeaves.java").read_text(encoding="utf-8")
        require("new ChestBoat(" in boat_entity_source and "new ChestRaft(" in boat_entity_source
                and "ModBoatEntities.initialize()" in main_source
                and "new BoatItem(boatType, properties)" in item_registration_source
                and "EntityRenderers.register(" in boat_renderer_source,
                "Built mod source does not wire the custom boat entities, items and renderers together")
        beacon_renderer_source = (ROOT / "src/main/java/com/den919191/christmasleaves/ChristmasBeaconRenderer.java").read_text(encoding="utf-8")
        client_source = (ROOT / "src/main/java/com/den919191/christmasleaves/ChristmasLeavesClient.java").read_text(encoding="utf-8")
        require("BeaconRenderer.submitBeaconBeam(" in beacon_renderer_source
                and "context -> new ChristmasBeaconRenderer()" in client_source,
                "Built mod source does not register the Christmas beacon beam renderer")
        minecart_entity_source = (ROOT / "src/main/java/com/den919191/christmasleaves/ModMinecartEntities.java").read_text(encoding="utf-8")
        minecart_source = (ROOT / "src/main/java/com/den919191/christmasleaves/ChristmasChestMinecart.java").read_text(encoding="utf-8")
        minecart_renderer_source = (ROOT / "src/main/java/com/den919191/christmasleaves/ChristmasChestMinecartRenderer.java").read_text(encoding="utf-8")
        minecart_renderers_source = (ROOT / "src/main/java/com/den919191/christmasleaves/ChristmasMinecartRenderers.java").read_text(encoding="utf-8")
        require("ChristmasChestMinecart::new" in minecart_entity_source
                and 'getChristmasItem("chest_minecart")' in minecart_source
                and 'getChristmasBlock("chest")' in minecart_source
                and "extends MinecartRenderer" in minecart_renderer_source
                and "EntityRenderers.register(" in minecart_renderers_source
                and "new MinecartItem(minecartType, properties)" in item_registration_source,
                "Built mod source does not wire the Christmas chest minecart type, renderer and item")
        item_cloner_source = (
            ROOT / "src/main/java/com/den919191/christmasleaves/ItemCloner.java"
        ).read_text(encoding="utf-8")
        require('if (path.equals("cookie"))' in item_cloner_source
                and "properties.food(new FoodProperties.Builder()" in item_cloner_source
                and ".nutrition(2)" in item_cloner_source
                and ".saturationModifier(0.1F)" in item_cloner_source,
                "Christmas cookie must preserve vanilla food nutrition and saturation")
        require("DataComponents.EQUIPPABLE" in item_cloner_source
                and "DataComponents.GLIDER" in item_cloner_source,
                "Built mod source does not assign elytra equip/glider components")
        for lily_model_name in ("floe", "floe_2"):
            lily_model = json.loads(archive.read(f"assets/{MOD_ID}/models/block/lily_pad/{lily_model_name}.json"))
            require("minecraft:block/packed_ice" in lily_model.get("textures", {}).values()
                    and "block/packed_ice" not in lily_model.get("textures", {}).values(),
                    f"Built JAR lily-pad model has an unqualified packed-ice texture: {lily_model_name}")
        for item_id, expected_model in (
            ("bookshelf", f"{MOD_ID}:block/bookshelf/bookshelf"),
            ("lily_pad", f"{MOD_ID}:block/lily_pad/floe_2"),
            ("leaf_litter", f"{MOD_ID}:item/christmas_leaf_litter"),
        ):
            item_doc = json.loads(archive.read(f"assets/{MOD_ID}/items/christmas_{item_id}.json"))
            require(item_doc.get("model", {}).get("model") == expected_model,
                    f"Built JAR has an incorrect custom item model for {item_id}")
        cocoa_item_definition = f"assets/{MOD_ID}/items/christmas_cocoa_beans.json"
        require(cocoa_item_definition in names,
                "Built JAR is missing the canonical Christmas cocoa beans item definition")
        cocoa_definition = json.loads(archive.read(cocoa_item_definition))
        require(cocoa_definition.get("model", {}).get("model") == f"{MOD_ID}:item/cocoa_beans",
                "Built JAR maps the canonical Christmas cocoa beans item to the wrong model")
        garland_model_path = f"assets/{MOD_ID}/models/block/christmas_garland.json"
        garland_model = json.loads(archive.read(garland_model_path))
        garland_elements = garland_model.get("elements", [])
        require(len(garland_elements) == 59
                and sum(1 for element in garland_elements if element.get("light_emission") == 15) == 35
                and sum(1 for element in garland_elements if element.get("light_emission") == 0) == 24,
                "Built JAR has incorrect wall-garland element counts or emission values")
        blockbench_project = json_file(ROOT / "assets-source/blockbench/oeoqf.bbmodel")
        garland_generator = runpy.run_path(str(ROOT / "tools/generate_garland_assets.py"))
        expected_item_display = garland_generator["make_garland_item_display"](blockbench_project.get("display"))
        require(garland_model.get("display") == expected_item_display,
                "Built JAR wall-garland item has incorrect first/third-person, ground or GUI transforms")
        expected_texture_bytes = {
            "christmas_garland.png": embedded_texture_bytes(blockbench_project, "texture"),
            "christmas_garland_s.png": embedded_texture_bytes(blockbench_project, "texture_s.png"),
        }
        for texture_name, source_texture_bytes in expected_texture_bytes.items():
            garland_texture = archive.read(f"assets/{MOD_ID}/textures/block/{texture_name}")
            require(garland_texture[:8] == bytes.fromhex("89504e470d0a1a0a")
                    and garland_texture[12:16] == b"IHDR"
                    and int.from_bytes(garland_texture[16:20], "big") == 128
                    and int.from_bytes(garland_texture[20:24], "big") == 128,
                    f"Built JAR does not contain a valid 128x128 garland texture: {texture_name}")
            require(garland_texture == source_texture_bytes,
                    f"Built JAR modified the original Blockbench texture bytes: {texture_name}")
        require(garland_model.get("textures") == {
                    "0": f"{MOD_ID}:block/christmas_garland",
                    "particle": "#0",
                }
                and garland_model.get("display", {}).get("gui", {}).get("rotation") == [22.5, 300.0, 0.0]
                and garland_model["display"]["gui"].get("scale") == [0.7, 0.7, 0.7],
                "Built JAR wall-garland model is missing the particle texture or corrected GUI angle")
        garland_blockstate = json.loads(archive.read(f"assets/{MOD_ID}/blockstates/christmas_garland.json"))
        require(garland_blockstate == garland_generator["make_garland_blockstate"](),
                "Built JAR garland blockstate does not contain the correct stair-side and outer-corner conditions")

        short_garland_project = json_file(ROOT / "assets-source/blockbench/oeoqfforp.bbmodel")
        continuation_project = json_file(ROOT / "assets-source/blockbench/prodolzhenie.bbmodel")
        continuation_rear_air_project = json_file(ROOT / "assets-source/blockbench/prodolzhenieinair.bbmodel")
        garland_generator["validate_continuation_parent_source"](blockbench_project, short_garland_project)
        garland_generator["validate_rear_air_continuation_source"](continuation_project, continuation_rear_air_project, "regular", 24)
        expected_short_garland = garland_generator["convert_model"](
            short_garland_project, expected_elements=54, expected_lights=30, expected_y_bounds=(3.75, 16)
        )[0]
        expected_short_garland["display"] = expected_item_display
        expected_continuation = garland_generator["convert_auxiliary_model"](
            continuation_project, "garland continuation", ["texture", "texture_s.png"], 92, 58,
            (0, 2, 2.75, 23.25, 0, 16), f"{MOD_ID}:block/christmas_garland"
        )[0]
        expected_continuation["display"] = garland_generator["make_garland_item_display"](
            blockbench_project.get("display"), gui_translation=[1.0, -1.0, 0.0]
        )
        expected_continuation_rear_air = garland_generator["convert_auxiliary_model"](
            continuation_rear_air_project, "regular rear-air garland continuation", ["texture", "texture_s.png"], 116, 82,
            (-1, 2, 2.75, 23.25, 0, 16), f"{MOD_ID}:block/christmas_garland"
        )[0]
        expected_continuation_rear_air["display"] = expected_continuation["display"]
        expected_continuation_rear_air_offset_8 = garland_generator["offset_model_y"](expected_continuation_rear_air, 8, "rear-air continuation above a bottom slab")
        expected_continuation_rear_air_offset_13 = garland_generator["offset_model_y"](expected_continuation_rear_air, 13, "rear-air continuation above a closed bottom trapdoor")
        for model_name, expected_model in (
            ("christmas_garland_with_continuation", expected_short_garland),
            ("christmas_garland_with_continuation_offset_8",
             garland_generator["offset_model_y"](expected_short_garland, 8, "continuation parent above a bottom slab")),
            ("christmas_garland_with_continuation_offset_13",
             garland_generator["offset_model_y"](expected_short_garland, 13, "continuation parent above a closed bottom trapdoor")),
            ("christmas_garland_continuation", expected_continuation),
            ("christmas_garland_continuation_offset_8",
             garland_generator["offset_model_y"](expected_continuation, 8, "continuation above a bottom slab")),
            ("christmas_garland_continuation_offset_13",
             garland_generator["offset_model_y"](expected_continuation, 13, "continuation above a closed bottom trapdoor")),
            ("christmas_garland_continuation_rear_air", expected_continuation_rear_air),
            ("christmas_garland_continuation_rear_air_offset_8", expected_continuation_rear_air_offset_8),
            ("christmas_garland_continuation_rear_air_offset_13", expected_continuation_rear_air_offset_13),
        ):
            member = f"assets/{MOD_ID}/models/block/{model_name}.json"
            require(json.loads(archive.read(member)) == expected_model,
                    f"Built JAR continuation model differs from its verified source: {model_name}")
        continuation_blockstate_member = f"assets/{MOD_ID}/blockstates/christmas_garland_continuation.json"
        require(json.loads(archive.read(continuation_blockstate_member))
                == garland_generator["make_continuation_blockstate"]()
                and len(json.loads(archive.read(continuation_blockstate_member)).get("variants", {})) == 56,
                "Built JAR garland continuation blockstate is missing its rear-air facing/offset/model variants")
        continuation_item_member = f"assets/{MOD_ID}/items/christmas_garland_continuation.json"
        require(json.loads(archive.read(continuation_item_member)) == {
                    "model": {"type": "minecraft:model", "model": f"{MOD_ID}:block/christmas_garland_continuation"}
                }, "Built JAR garland continuation item definition is incorrect")
        continuation_loot_member = f"data/{MOD_ID}/loot_table/blocks/christmas_garland_continuation.json"
        expected_continuation_loot = christmas_garland_loot_table()
        expected_continuation_loot["pools"][0]["entries"][0]["name"] = f"{MOD_ID}:christmas_garland_continuation"
        require(json.loads(archive.read(continuation_loot_member)) == expected_continuation_loot,
                "Built JAR garland continuation loot table is incorrect")
        garland_java = (ROOT / "src/main/java/com/den919191/christmasleaves/ChristmasGarlandBlock.java").read_text(encoding="utf-8")
        continuation_java = (ROOT / "src/main/java/com/den919191/christmasleaves/ChristmasGarlandContinuationBlock.java").read_text(encoding="utf-8")
        require("static void spawnGarlandParticles(" in garland_java
                and "static VoxelShape getGarlandShape(" in garland_java
                and 'OFFSET = IntegerProperty.create("offset", 0, 6)' in continuation_java
                and "state.getValue(OFFSET) >= 3" in continuation_java
                and "ChristmasGarlandBlock.getGarlandShape(state.getValue(FACING)" in continuation_java
                and "ChristmasGarlandBlock.spawnGarlandParticles(level, pos, entity)" in continuation_java
                and "ChristmasGarlandBlock.spawnGarlandParticles(level, pos, null)" in continuation_java
                and 'BooleanProperty.create("rear_air")' in continuation_java
                and "builder.add(FACING, OFFSET, REAR_AIR)" in continuation_java
                and "isRearAir(context.getLevel(), context.getClickedPos(), facing)" in continuation_java
                and "isRearAir(level, pos, facing)" in continuation_java
                and "pos.relative(facing.getOpposite())).isAir()" in continuation_java,
                "Built JAR sources must refresh rear-air model selection from the block behind the continuation")
        dual_mount_project = json_file(ROOT / "assets-source/blockbench/stikblockov.bbmodel")
        main_garland_project = json_file(ROOT / "assets-source/blockbench/oeoqf.bbmodel")
        expected_dual_model = garland_generator["convert_dual_mount_model"](dual_mount_project, main_garland_project)
        dual_model_path = f"assets/{MOD_ID}/models/block/christmas_garland_dual.json"
        require(json.loads(archive.read(dual_model_path)) == expected_dual_model,
                "Built JAR dual-mount garland model differs from stikblockov.bbmodel")
        two_vodnoi_project = json_file(ROOT / "assets-source/blockbench/2vodnoi.bbmodel")
        stypenka2_project = json_file(ROOT / "assets-source/blockbench/stypenka2.bbmodel")
        expected_two_vodnoi_model = garland_generator["convert_two_vodnoi_model"](
            two_vodnoi_project, stypenka2_project
        )[0]
        two_vodnoi_model_path = f"assets/{MOD_ID}/models/block/christmas_garland_2vodnoi.json"
        require(json.loads(archive.read(two_vodnoi_model_path)) == expected_two_vodnoi_model,
                "Built JAR 2vodnoi model must preserve the crossed two-strand Blockbench geometry")
        two_vodnoi_for_stairs_project = json_file(ROOT / "assets-source/blockbench/2vodnoiforstairs.bbmodel")
        expected_two_vodnoi_for_stairs_model = garland_generator["convert_two_vodnoi_for_stairs_model"](
            two_vodnoi_for_stairs_project, stypenka2_project
        )[0]
        expected_two_vodnoi_for_stairs_reversed = garland_generator["reverse_stair_model"](
            expected_two_vodnoi_for_stairs_model
        )
        require(json.loads(archive.read(f"assets/{MOD_ID}/models/block/christmas_garland_2vodnoiforstairs.json"))
                    == expected_two_vodnoi_for_stairs_model
                and json.loads(archive.read(f"assets/{MOD_ID}/models/block/christmas_garland_2vodnoiforstairs_reversed.json"))
                    == expected_two_vodnoi_for_stairs_reversed,
                "Built JAR must contain both exact 2vodnoiforstairs Blockbench model orientations")
        stair_source = json_file(ROOT / "assets-source/blockbench/stypenka.bbmodel")
        expected_stair_model, stair_base_texture, stair_labpbr_texture = garland_generator["convert_stair_model"](stair_source)
        expected_stair_reversed = garland_generator["reverse_stair_model"](expected_stair_model)
        expected_stair_base_png = garland_generator["texture_bytes"](stair_base_texture, "stypenka base", (128, 128))
        expected_stair_labpbr_png = garland_generator["texture_bytes"](stair_labpbr_texture, "stypenka LabPBR", (128, 128))
        stair_model_path = f"assets/{MOD_ID}/models/block/christmas_garland_stypenka.json"
        stair_reversed_model_path = f"assets/{MOD_ID}/models/block/christmas_garland_stypenka_reversed.json"
        require(json.loads(archive.read(stair_model_path)) == expected_stair_model
                and json.loads(archive.read(stair_reversed_model_path)) == expected_stair_reversed,
                "Built JAR stair-side model geometry differs from the original stypenka source")
        require(archive.read(f"assets/{MOD_ID}/textures/block/christmas_garland_stypenka.png") == expected_stair_base_png
                and archive.read(f"assets/{MOD_ID}/textures/block/christmas_garland_stypenka_s.png") == expected_stair_labpbr_png,
                "Built JAR stair-side textures differ from the replacement stypenka PNG bytes")
        stair_forp_source = json_file(ROOT / "assets-source/blockbench/stypenkaforp.bbmodel")
        garland_generator["validate_stypenka_forp_source"](stair_source, stair_forp_source)
        expected_stair_forp_model, forp_base_texture, forp_labpbr_texture = garland_generator["convert_stair_model"](
            stair_forp_source, expected_elements=59, expected_lights=22, expected_min_y=1
        )
        expected_stair_forp_reversed = garland_generator["reverse_stair_model"](expected_stair_forp_model)
        expected_stair_forp_reversed["credit"] = "Generated from stypenkaforp.bbmodel with the downhill direction mirrored"
        require(json.loads(archive.read(f"assets/{MOD_ID}/models/block/christmas_garland_stypenka_forp.json")) == expected_stair_forp_model
                and json.loads(archive.read(f"assets/{MOD_ID}/models/block/christmas_garland_stypenka_forp_reversed.json")) == expected_stair_forp_reversed,
                "Built JAR shortened stypenka parent models differ from stypenkaforp.bbmodel")
        require(garland_generator["texture_bytes"](forp_base_texture, "stypenkaforp base", (128, 128)) == expected_stair_base_png
                and garland_generator["texture_bytes"](forp_labpbr_texture, "stypenkaforp LabPBR", (128, 128)) == expected_stair_labpbr_png,
                "Built JAR shortened stypenka parent must reuse both original stypenka texture maps")
        jar_garland_blockstate = json.loads(archive.read(f"assets/{MOD_ID}/blockstates/christmas_garland.json"))
        jar_forp_entries = [entry for entry in jar_garland_blockstate.get("multipart", [])
                            if entry.get("apply", {}).get("model") in {
                                f"{MOD_ID}:block/christmas_garland_stypenka_forp",
                                f"{MOD_ID}:block/christmas_garland_stypenka_forp_reversed"}]
        require(len(jar_forp_entries) == 16
                and all(entry.get("when", {}).get("pair_up") == "true" for entry in jar_forp_entries),
                "Built JAR must select the shortened stypenka parent in every continuation-enabled stair state")
        stair_continuation_source = json_file(ROOT / "assets-source/blockbench/stypenkaprodolzhenie.bbmodel")
        stair_continuation_rear_air_source = json_file(ROOT / "assets-source/blockbench/stypenkaprodolzhenieinair.bbmodel")
        garland_generator["validate_rear_air_continuation_source"](stair_continuation_source, stair_continuation_rear_air_source, "stypenka", 29)
        expected_stair_continuation = garland_generator["convert_auxiliary_model"](
            stair_continuation_source, "stypenka continuation", ["texture", "texture"], 117, 77,
            (0, 2, 0, 18.5, 0, 17), f"{MOD_ID}:block/christmas_garland_stypenka"
        )[0]
        expected_stair_continuation_reversed = garland_generator["reverse_stair_model"](expected_stair_continuation)
        expected_stair_continuation_reversed["credit"] = "Generated from stypenkaprodolzhenie.bbmodel with the downhill direction mirrored"
        require(json.loads(archive.read(f"assets/{MOD_ID}/models/block/christmas_garland_stypenka_continuation.json")) == expected_stair_continuation
                and json.loads(archive.read(f"assets/{MOD_ID}/models/block/christmas_garland_stypenka_continuation_reversed.json")) == expected_stair_continuation_reversed,
                "Built JAR must contain both orientations of the combined stypenka continuation model")
        expected_stair_continuation_rear_air = garland_generator["convert_auxiliary_model"](
            stair_continuation_rear_air_source, "stypenka rear-air continuation", ["texture", "texture"], 146, 106,
            (-1, 2, 0, 18.5, 0, 17), f"{MOD_ID}:block/christmas_garland_stypenka"
        )[0]
        expected_stair_continuation_rear_air_reversed = garland_generator["reverse_stair_model"](expected_stair_continuation_rear_air)
        expected_stair_continuation_rear_air_reversed["credit"] = "Generated from stypenkaprodolzhenieinair.bbmodel with the downhill direction mirrored"
        require(json.loads(archive.read(f"assets/{MOD_ID}/models/block/christmas_garland_stypenka_continuation_rear_air.json")) == expected_stair_continuation_rear_air
                and json.loads(archive.read(f"assets/{MOD_ID}/models/block/christmas_garland_stypenka_continuation_rear_air_reversed.json")) == expected_stair_continuation_rear_air_reversed,
                "Built JAR must contain both rear-air stypenka continuation models")
        require(garland_generator["texture_bytes"](stair_continuation_source["textures"][0], "stypenka continuation base", (128, 128)) == expected_stair_base_png
                and garland_generator["texture_bytes"](stair_continuation_source["textures"][1], "stypenka continuation LabPBR", (128, 128)) == expected_stair_labpbr_png,
                "Built JAR stypenka continuation source must reuse both exact replacement stypenka textures")
        stair2_source = json_file(ROOT / "assets-source/blockbench/stypenka2.bbmodel")
        stair2_forp_source = json_file(ROOT / "assets-source/blockbench/stypenka2forp.bbmodel")
        garland_generator["validate_stypenka2_forp_source"](stair2_source, stair2_forp_source)
        expected_stair2_model, stair2_base_texture, stair2_labpbr_texture = garland_generator["convert_auxiliary_model"](
            stair2_source, "stypenka2", ["texture", "texture"], 85, 37,
            (0, 2, -10, 16, 0, 16), f"{MOD_ID}:block/christmas_garland_stypenka2"
        )
        expected_stair2_forp, stair2_forp_base, stair2_forp_labpbr = garland_generator["convert_auxiliary_model"](
            stair2_forp_source, "stypenka2forp", ["texture", "texture"], 81, 33,
            (0, 2, -9, 16, 0, 16), f"{MOD_ID}:block/christmas_garland_stypenka2"
        )
        expected_stair2_forp_reversed = garland_generator["reverse_stair_model"](expected_stair2_forp)
        expected_stair2_forp_reversed["credit"] = "Generated from stypenka2forp.bbmodel with the downhill direction mirrored"
        require(json.loads(archive.read(f"assets/{MOD_ID}/models/block/christmas_garland_stypenka2_forp.json")) == expected_stair2_forp
                and json.loads(archive.read(f"assets/{MOD_ID}/models/block/christmas_garland_stypenka2_forp_reversed.json")) == expected_stair2_forp_reversed,
                "Built JAR shortened stypenka2 parent models differ from stypenka2forp.bbmodel")
        require(garland_generator["texture_bytes"](stair2_forp_base, "stypenka2forp base", (128, 128))
                == garland_generator["texture_bytes"](stair2_base_texture, "stypenka2 base", (128, 128))
                and garland_generator["texture_bytes"](stair2_forp_labpbr, "stypenka2forp LabPBR", (128, 128))
                == garland_generator["texture_bytes"](stair2_labpbr_texture, "stypenka2 LabPBR", (128, 128)),
                "Built JAR shortened stypenka2 parent must reuse both full model texture maps")
        stair2_continuation_source = json_file(ROOT / "assets-source/blockbench/stypenka2prodolzhenie.bbmodel")
        stair2_continuation_rear_air_source = json_file(ROOT / "assets-source/blockbench/stypenka2prodolzhenieinair.bbmodel")
        garland_generator["validate_rear_air_continuation_source"](stair2_continuation_source, stair2_continuation_rear_air_source, "stypenka2", 26)
        expected_stair2_continuation = garland_generator["convert_auxiliary_model"](
            stair2_continuation_source, "stypenka2 continuation", ["texture", "texture"], 119, 73,
            (-0.5, 2, -10, 17.5, 0.25, 16), f"{MOD_ID}:block/christmas_garland_stypenka2"
        )[0]
        expected_stair2_continuation_reversed = garland_generator["reverse_stair_model"](expected_stair2_continuation)
        expected_stair2_continuation_reversed["credit"] = "Generated from stypenka2prodolzhenie.bbmodel with the downhill direction mirrored"
        require(json.loads(archive.read(f"assets/{MOD_ID}/models/block/christmas_garland_stypenka2_continuation.json")) == expected_stair2_continuation
                and json.loads(archive.read(f"assets/{MOD_ID}/models/block/christmas_garland_stypenka2_continuation_reversed.json")) == expected_stair2_continuation_reversed,
                "Built JAR must contain both orientations of the stypenka2 continuation model")
        expected_stair2_continuation_rear_air = garland_generator["convert_auxiliary_model"](
            stair2_continuation_rear_air_source, "stypenka2 rear-air continuation", ["texture", "texture"], 145, 99,
            (-1, 2, -10, 17.5, 0.25, 16), f"{MOD_ID}:block/christmas_garland_stypenka2"
        )[0]
        expected_stair2_continuation_rear_air_reversed = garland_generator["reverse_stair_model"](expected_stair2_continuation_rear_air)
        expected_stair2_continuation_rear_air_reversed["credit"] = "Generated from stypenka2prodolzhenieinair.bbmodel with the downhill direction mirrored"
        require(json.loads(archive.read(f"assets/{MOD_ID}/models/block/christmas_garland_stypenka2_continuation_rear_air.json")) == expected_stair2_continuation_rear_air
                and json.loads(archive.read(f"assets/{MOD_ID}/models/block/christmas_garland_stypenka2_continuation_rear_air_reversed.json")) == expected_stair2_continuation_rear_air_reversed,
                "Built JAR must contain both rear-air stypenka2 continuation models")
        require(all(garland_generator["texture_bytes"](texture, "stypenka2 continuation texture", (128, 128))
                    == garland_generator["texture_bytes"](stair2_base_texture if index == 0 else stair2_labpbr_texture,
                        "stypenka2 source texture", (128, 128))
                    for index, texture in enumerate(stair2_continuation_source["textures"])),
                "Built JAR stypenka2 continuation source must reuse both exact stypenka2 textures")
        jar_stair2_entries = [entry for entry in jar_garland_blockstate.get("multipart", [])
                              if entry.get("apply", {}).get("model") in {
                                  f"{MOD_ID}:block/christmas_garland_stypenka2",
                                  f"{MOD_ID}:block/christmas_garland_stypenka2_reversed"}]
        jar_stair2_forp_entries = [entry for entry in jar_garland_blockstate.get("multipart", [])
                                   if entry.get("apply", {}).get("model") in {
                                       f"{MOD_ID}:block/christmas_garland_stypenka2_forp",
                                       f"{MOD_ID}:block/christmas_garland_stypenka2_forp_reversed"}]
        require(len(jar_stair2_entries) == 16 and all(entry.get("when", {}).get("pair_up") == "false" for entry in jar_stair2_entries)
                and len(jar_stair2_forp_entries) == 16 and all(entry.get("when", {}).get("pair_up") == "true" for entry in jar_stair2_forp_entries),
                "Built JAR must switch the stypenka2 parent to the shortened models only with a continuation")
        require(not any(name in names for name in (
                    f"assets/{MOD_ID}/models/block/christmas_garland_offset_12.json",
                    f"assets/{MOD_ID}/models/block/christmas_garland_outer_corner_offset_12.json",
                    f"assets/{MOD_ID}/models/block/christmas_garland_outer_corner_offset_12_reversed.json")),
                "Built JAR must not contain the unrequested 12px model variant")
        main_garland_model = json.loads(archive.read(f"assets/{MOD_ID}/models/block/christmas_garland.json"))
        require(json.loads(archive.read(f"assets/{MOD_ID}/models/block/christmas_garland_offset_8.json"))
                    == garland_generator["offset_model_y"](main_garland_model, 8, "lower half-block and lower stair face")
                and json.loads(archive.read(f"assets/{MOD_ID}/models/block/christmas_garland_offset_13.json"))
                    == garland_generator["offset_model_y"](main_garland_model, 13, "closed bottom trapdoor"),
                "Built JAR offset garland models differ from exact main-model translations")
        main_corner_model = json.loads(archive.read(f"assets/{MOD_ID}/models/block/christmas_garland_outer_corner.json"))
        require(json.loads(archive.read(f"assets/{MOD_ID}/models/block/christmas_garland_outer_corner_offset_8.json"))
                    == garland_generator["offset_model_y"](main_corner_model, 8, "lower corner")
                and json.loads(archive.read(f"assets/{MOD_ID}/models/block/christmas_garland_outer_corner_offset_13.json"))
                    == garland_generator["offset_model_y"](main_corner_model, 13, "trapdoor-height corner")
                and json.loads(archive.read(f"assets/{MOD_ID}/models/block/christmas_garland_outer_corner_offset_15_75.json"))
                    == garland_generator["offset_model_y"](main_corner_model, 15.75, "lower stypenka2 endpoint")
                and json.loads(archive.read(f"assets/{MOD_ID}/models/block/christmas_garland_outer_corner_offset_15_75_reversed.json"))
                    == garland_generator["mirror_corner_model"](
                        garland_generator["offset_model_y"](main_corner_model, 15.75, "lower stypenka2 endpoint")
                    ),
                "Built JAR offset corner overlays do not match exact endpoint translations and mirrored geometry")
        stair_block_source = (ROOT / "src/main/java/com/den919191/christmasleaves/ChristmasGarlandBlock.java").read_text(encoding="utf-8")
        require('BooleanProperty.create("stair_side")' in stair_block_source
                and 'BooleanProperty.create("stair_reversed")' in stair_block_source
                and "MODE_STAIR || mode == MODE_STAIR_REVERSED" in stair_block_source
                and "return 3;" in stair_block_source and "return 4;" in stair_block_source
                and 'OFFSET = IntegerProperty.create("offset", 0, 6)' in continuation_java
                and 'BooleanProperty.create("slab_support")' in stair_block_source
                and 'IntegerProperty.create("snow_layers", 0, 8)' in stair_block_source
                and "useItemOn(" in stair_block_source
                and "itemStack.is(Items.SNOW)" in stair_block_source
                and "itemStack.is(ItemTags.SHOVELS)" in stair_block_source
                and "Shapes.or(garlandShape, snowShape)" in stair_block_source
                and "instanceof StairBlock" in stair_block_source
                and "instanceof SlabBlock" in stair_block_source
                and "SlabType.DOUBLE" in stair_block_source
            and "instanceof TrapDoorBlock" in stair_block_source
            and "TrapDoorBlock.OPEN" in stair_block_source
            and "TrapDoorBlock.HALF" in stair_block_source
                and "Half.BOTTOM" in stair_block_source
                and "StairsShape.STRAIGHT" in stair_block_source
                and "supportState.getValue(StairBlock.FACING).getOpposite()" in stair_block_source
                and "getSlabPairVariant(" in stair_block_source,
                "Built mod source does not select downhill stypenka from bottom stairs and neighboring half slabs")
        corner_model = json.loads(archive.read(f"assets/{MOD_ID}/models/block/christmas_garland_outer_corner.json"))
        expected_corner_reversed = garland_generator["mirror_corner_model"](corner_model)
        corner_reversed_model = json.loads(archive.read(f"assets/{MOD_ID}/models/block/christmas_garland_outer_corner_reversed.json"))
        require(corner_reversed_model == expected_corner_reversed,
                "Built JAR reversed garland corner model does not mirror the Blockbench overlay")
        require(len(corner_model.get("elements", [])) == 1
                and corner_model["elements"][0].get("from") == [0, 15, -1]
                and corner_model["elements"][0].get("to") == [1, 16, 0]
                and corner_model.get("textures") == {
                    "0": f"{MOD_ID}:block/christmas_garland_outer_corner",
                    "particle": "#0",
                },
                "Built JAR outer-corner model differs from its Blockbench geometry")
        corner_project = json_file(ROOT / "assets-source/blockbench/garland_outer_corner.bbmodel")
        corner_texture = archive.read(f"assets/{MOD_ID}/textures/block/christmas_garland_outer_corner.png")
        require(corner_texture == embedded_texture_bytes(corner_project, "texture"),
                "Built JAR outer-corner texture differs from its original Blockbench bytes")
        require(f"assets/{MOD_ID}/items/christmas_garland.json" in names
                and f"data/{MOD_ID}/recipe/christmas_garland.json" in names
                and f"data/{MOD_ID}/loot_table/blocks/christmas_garland.json" in names,
                "Built JAR is missing wall-garland item, recipe or loot-table resources")
        packaged_garland_recipe = json.loads(
            archive.read(f"data/{MOD_ID}/recipe/christmas_garland.json")
        )
        require(packaged_garland_recipe == christmas_garland_recipe(),
                "Built JAR has an incorrect 16-item wall-garland crafting recipe")
        packaged_garland_loot = json.loads(
            archive.read(f"data/{MOD_ID}/loot_table/blocks/christmas_garland.json")
        )
        require(packaged_garland_loot == christmas_garland_loot_table(),
                "Built JAR wall-garland loot must drop itself without a tool requirement")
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
