import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MOD_ID = "christmas_leaves"
JAVA_DIR = ROOT / "src/main/java/com/den919191/christmasleaves"
LANG_DIR = ROOT / "src/generated/resources/assets" / MOD_ID / "lang"

BLOCK_NAMES = {
    "oak_leaves": ("Christmas Oak Leaves", "Рождественская дубовая листва"),
    "spruce_leaves": ("Christmas Spruce Leaves", "Рождественская еловая хвоя"),
    "birch_leaves": ("Christmas Birch Leaves", "Рождественская берёзовая листва"),
    "jungle_leaves": ("Christmas Jungle Leaves", "Рождественская тропическая листва"),
    "acacia_leaves": ("Christmas Acacia Leaves", "Рождественская акациевая листва"),
    "dark_oak_leaves": ("Christmas Dark Oak Leaves", "Рождественская листва тёмного дуба"),
    "mangrove_leaves": ("Christmas Mangrove Leaves", "Рождественская мангровая листва"),
    "cherry_leaves": ("Christmas Cherry Leaves", "Рождественская вишнёвая листва"),
    "pale_oak_leaves": ("Christmas Pale Oak Leaves", "Рождественская листва бледного дуба"),

    "oak_sapling": ("Christmas Oak Sapling", "Саженец рождественского дуба"),
    "spruce_sapling": ("Christmas Spruce Sapling", "Саженец рождественской ели"),
    "birch_sapling": ("Christmas Birch Sapling", "Саженец рождественской берёзы"),
    "jungle_sapling": ("Christmas Jungle Sapling", "Саженец рождественского тропического дерева"),
    "acacia_sapling": ("Christmas Acacia Sapling", "Саженец рождественской акации"),
    "dark_oak_sapling": ("Christmas Dark Oak Sapling", "Саженец рождественского тёмного дуба"),
    "cherry_sapling": ("Christmas Cherry Sapling", "Саженец рождественской вишни"),
    "pale_oak_sapling": ("Christmas Pale Oak Sapling", "Саженец рождественского бледного дуба"),

    "oak_door": ("Christmas Oak Door", "Рождественская дубовая дверь"),
    "spruce_door": ("Christmas Spruce Door", "Рождественская еловая дверь"),
    "birch_door": ("Christmas Birch Door", "Рождественская берёзовая дверь"),
    "jungle_door": ("Christmas Jungle Door", "Рождественская дверь из тропического дерева"),
    "acacia_door": ("Christmas Acacia Door", "Рождественская акациевая дверь"),
    "dark_oak_door": ("Christmas Dark Oak Door", "Рождественская дверь из тёмного дуба"),
    "mangrove_door": ("Christmas Mangrove Door", "Рождественская мангровая дверь"),
    "cherry_door": ("Christmas Cherry Door", "Рождественская вишнёвая дверь"),
    "bamboo_door": ("Christmas Bamboo Door", "Рождественская бамбуковая дверь"),
    "iron_door": ("Christmas Iron Door", "Рождественская железная дверь"),

    "chest": ("Christmas Chest", "Рождественский сундук"),
    "trapped_chest": ("Christmas Trapped Chest", "Рождественский сундук-ловушка"),
    "ender_chest": ("Christmas Ender Chest", "Рождественский сундук Края"),

    "shulker_box": ("Christmas Shulker Box", "Рождественский шалкеровый ящик"),
    "white_shulker_box": ("Christmas White Shulker Box", "Белый рождественский шалкеровый ящик"),
    "orange_shulker_box": ("Christmas Orange Shulker Box", "Оранжевый рождественский шалкеровый ящик"),
    "magenta_shulker_box": ("Christmas Magenta Shulker Box", "Пурпурный рождественский шалкеровый ящик"),
    "light_blue_shulker_box": ("Christmas Light Blue Shulker Box", "Голубой рождественский шалкеровый ящик"),
    "yellow_shulker_box": ("Christmas Yellow Shulker Box", "Жёлтый рождественский шалкеровый ящик"),
    "lime_shulker_box": ("Christmas Lime Shulker Box", "Лаймовый рождественский шалкеровый ящик"),
    "pink_shulker_box": ("Christmas Pink Shulker Box", "Розовый рождественский шалкеровый ящик"),
    "gray_shulker_box": ("Christmas Gray Shulker Box", "Серый рождественский шалкеровый ящик"),
    "light_gray_shulker_box": ("Christmas Light Gray Shulker Box", "Светло-серый рождественский шалкеровый ящик"),
    "cyan_shulker_box": ("Christmas Cyan Shulker Box", "Бирюзовый рождественский шалкеровый ящик"),
    "purple_shulker_box": ("Christmas Purple Shulker Box", "Фиолетовый рождественский шалкеровый ящик"),
    "blue_shulker_box": ("Christmas Blue Shulker Box", "Синий рождественский шалкеровый ящик"),
    "brown_shulker_box": ("Christmas Brown Shulker Box", "Коричневый рождественский шалкеровый ящик"),
    "green_shulker_box": ("Christmas Green Shulker Box", "Зелёный рождественский шалкеровый ящик"),
    "red_shulker_box": ("Christmas Red Shulker Box", "Красный рождественский шалкеровый ящик"),
    "black_shulker_box": ("Christmas Black Shulker Box", "Чёрный рождественский шалкеровый ящик"),

    "allium": ("Christmas Allium", "Рождественский лук-батун"),
    "azure_bluet": ("Christmas Azure Bluet", "Рождественская хаустония серая"),
    "blue_orchid": ("Christmas Blue Orchid", "Рождественская синяя орхидея"),
    "cornflower": ("Christmas Cornflower", "Рождественский синий василёк"),
    "dandelion": ("Christmas Dandelion", "Рождественский одуванчик"),
    "lily_of_the_valley": ("Christmas Lily of the Valley", "Рождественский ландыш"),
    "oxeye_daisy": ("Christmas Oxeye Daisy", "Рождественская ромашка"),
    "poppy": ("Christmas Poppy", "Рождественский мак"),
    "orange_tulip": ("Christmas Orange Tulip", "Рождественский оранжевый тюльпан"),
    "pink_tulip": ("Christmas Pink Tulip", "Рождественский розовый тюльпан"),
    "red_tulip": ("Christmas Red Tulip", "Рождественский красный тюльпан"),
    "white_tulip": ("Christmas White Tulip", "Рождественский белый тюльпан"),

    "dirt": ("Christmas Dirt", "Рождественская земля"),
    "coarse_dirt": ("Christmas Coarse Dirt", "Рождественская каменистая земля"),
    "rooted_dirt": ("Christmas Rooted Dirt", "Рождественская земля с корнями"),
    "mycelium": ("Christmas Mycelium", "Рождественский мицелий"),
    "podzol": ("Christmas Podzol", "Рождественский подзол"),
    "dirt_path": ("Christmas Dirt Path", "Рождественская грунтовая тропинка"),
    "grass_block": ("Christmas Grass Block", "Рождественский дёрн"),
    "fern": ("Christmas Fern", "Рождественский папоротник"),
    "short_grass": ("Christmas Short Grass", "Рождественская короткая трава"),
    "tall_grass": ("Christmas Tall Grass", "Рождественская высокая трава"),
    "large_fern": ("Little Christmas Tree", "Рождественская ёлочка"),
    "bush": ("Christmas Bush", "Рождественский куст"),
    "vine": ("Christmas Vines", "Рождественские лианы"),
    "lily_pad": ("Christmas Lily Pad", "Рождественская кувшинка"),
    "sugar_cane": ("Christmas Sugar Cane", "Рождественский сахарный тростник"),
    "cocoa": ("Christmas Cocoa Pods", "Рождественские стручки какао"),
    "leaf_litter": ("Christmas Leaf Litter", "Рождественский листовой опад"),
    "pink_petals": ("Christmas Pink Petals", "Рождественские розовые лепестки"),
    "wildflowers": ("Christmas Wildflowers", "Рождественские полевые цветы"),
    "flower_pot": ("Christmas Mug", "Рождественская кружка"),
    "potted_spruce_sapling": ("Potted Christmas Spruce Sapling", "Саженец рождественской ели в горшке"),
    "bookshelf": ("Christmas Bookshelf", "Рождественская книжная полка"),
    "iron_bars": ("Christmas Garland", "Рождественская гирлянда"),
    "beacon": ("Christmas Beacon", "Рождественский маяк"),
    "lectern": ("Christmas Lectern", "Рождественская кафедра"),
    "lever": ("Christmas Lever", "Рождественский рычаг"),
    "sticky_piston": ("Christmas Sticky Piston", "Рождественский липкий поршень"),
    "slime_block": ("Christmas Slime Block", "Блок рождественской слизи"),
    "peony": ("Snowman", "Снеговик"),
    "lilac": ("Christmas Lilac", "Рождественская сирень"),
    "rose_bush": ("Christmas Rose Bush", "Рождественский розовый куст"),
    "sunflower": ("Christmas Sunflower", "Рождественский подсолнух"),
}

ITEM_NAMES = {
    "bundle": ("Christmas Stocking", "Рождественский носок"),
    "white_bundle": ("White Christmas Stocking", "Белый рождественский носок"),
    "orange_bundle": ("Orange Christmas Stocking", "Оранжевый рождественский носок"),
    "magenta_bundle": ("Magenta Christmas Stocking", "Пурпурный рождественский носок"),
    "light_blue_bundle": ("Light Blue Christmas Stocking", "Голубой рождественский носок"),
    "yellow_bundle": ("Yellow Christmas Stocking", "Жёлтый рождественский носок"),
    "lime_bundle": ("Lime Christmas Stocking", "Лаймовый рождественский носок"),
    "pink_bundle": ("Pink Christmas Stocking", "Розовый рождественский носок"),
    "gray_bundle": ("Gray Christmas Stocking", "Серый рождественский носок"),
    "light_gray_bundle": ("Light Gray Christmas Stocking", "Светло-серый рождественский носок"),
    "cyan_bundle": ("Cyan Christmas Stocking", "Бирюзовый рождественский носок"),
    "purple_bundle": ("Purple Christmas Stocking", "Фиолетовый рождественский носок"),
    "blue_bundle": ("Blue Christmas Stocking", "Синий рождественский носок"),
    "brown_bundle": ("Brown Christmas Stocking", "Коричневый рождественский носок"),
    "green_bundle": ("Green Christmas Stocking", "Зелёный рождественский носок"),
    "red_bundle": ("Red Christmas Stocking", "Красный рождественский носок"),
    "black_bundle": ("Black Christmas Stocking", "Чёрный рождественский носок"),

    "oak_chest_boat": ("Oak Boat with Christmas Chest", "Дубовая лодка с рождественским сундуком"),
    "spruce_chest_boat": ("Spruce Boat with Christmas Chest", "Еловая лодка с рождественским сундуком"),
    "birch_chest_boat": ("Birch Boat with Christmas Chest", "Берёзовая лодка с рождественским сундуком"),
    "jungle_chest_boat": ("Jungle Boat with Christmas Chest", "Лодка с рождественским сундуком из тропического дерева"),
    "acacia_chest_boat": ("Acacia Boat with Christmas Chest", "Акациевая лодка с рождественским сундуком"),
    "dark_oak_chest_boat": ("Dark Oak Boat with Christmas Chest", "Лодка с рождественским сундуком из тёмного дуба"),
    "mangrove_chest_boat": ("Mangrove Boat with Christmas Chest", "Мангровая лодка с рождественским сундуком"),
    "cherry_chest_boat": ("Cherry Boat with Christmas Chest", "Вишнёвая лодка с рождественским сундуком"),
    "pale_oak_chest_boat": ("Pale Oak Boat with Christmas Chest", "Лодка с рождественским сундуком из бледного дуба"),
    "bamboo_chest_raft": ("Bamboo Raft with Christmas Chest", "Бамбуковый плот с рождественским сундуком"),

    "elytra": ("Christmas Elytra", "Рождественские элитры"),
    "chest_minecart": ("Minecart with Christmas Chest", "Вагонетка с рождественским сундуком"),
    "cocoa_beans": ("Christmas Cocoa Beans", "Рождественские какао-бобы"),
    "cookie": ("Christmas Cookie", "Рождественское печенье"),
    "magma_cream": ("Christmas Magma Cream", "Сгусток рождественской магмы"),
    "slime_ball": ("Christmas Slimeball", "Сгусток рождественской слизи"),
    "slime_spawn_egg": ("Christmas Slime Spawn Egg", "Яйцо призыва рождественского слизня"),
}


ENTITY_NAMES = {
    "oak_chest_boat": ("Oak Boat with Christmas Chest", "Дубовая лодка с рождественским сундуком"),
    "spruce_chest_boat": ("Spruce Boat with Christmas Chest", "Еловая лодка с рождественским сундуком"),
    "birch_chest_boat": ("Birch Boat with Christmas Chest", "Берёзовая лодка с рождественским сундуком"),
    "jungle_chest_boat": ("Jungle Boat with Christmas Chest", "Лодка с рождественским сундуком из тропического дерева"),
    "acacia_chest_boat": ("Acacia Boat with Christmas Chest", "Акациевая лодка с рождественским сундуком"),
    "dark_oak_chest_boat": ("Dark Oak Boat with Christmas Chest", "Лодка с рождественским сундуком из тёмного дуба"),
    "mangrove_chest_boat": ("Mangrove Boat with Christmas Chest", "Мангровая лодка с рождественским сундуком"),
    "cherry_chest_boat": ("Cherry Boat with Christmas Chest", "Вишнёвая лодка с рождественским сундуком"),
    "pale_oak_chest_boat": ("Pale Oak Boat with Christmas Chest", "Лодка с рождественским сундуком из бледного дуба"),
    "bamboo_chest_raft": ("Bamboo Raft with Christmas Chest", "Бамбуковый плот с рождественским сундуком"),
    "chest_minecart": ("Minecart with Christmas Chest", "Вагонетка с рождественским сундуком"),
    "christmas_witch": ("Christmas Witch", "Рождественская ведьма"),
    "christmas_iron_golem": ("Christmas Iron Golem", "Рождественский железный голем"),
    "christmas_pig": ("Christmas Pig", "Рождественская свинья"),
    "christmas_enderman": ("Christmas Enderman", "Рождественский эндермен"),
    "christmas_slime": ("Christmas Slime", "Рождественский слизень"),
    "christmas_bee": ("Christmas Bee", "Рождественская пчела"),
    "christmas_creeper": ("Christmas Creeper", "Рождественский крипер"),
    "christmas_shulker": ("Christmas Shulker", "Рождественский шалкер"),
}


def java_array(source, name):
    match = re.search(
        rf"public static final String\[\] {re.escape(name)}\s*=\s*\{{(.*?)\}};",
        source,
        re.S,
    )
    if match is None:
        raise SystemExit(f"Java registration array not found: {name}")
    return re.findall(r'"([a-z0-9_]+)"', match.group(1))


def apply_names(translations, kind, object_ids, names, language):
    missing = sorted(set(object_ids) - set(names))
    extra = sorted(set(names) - set(object_ids))
    if missing or extra:
        raise SystemExit(
            f"{language} {kind} name map does not match registered IDs; "
            f"missing={missing}, extra={extra}"
        )

    for object_id in object_ids:
        key = f"{kind}.{MOD_ID}.christmas_{object_id}"
        if key not in translations:
            raise SystemExit(f"Generated {language} translation key is missing: {key}")
        translations[key] = names[object_id][0 if language == "en_us" else 1]


def main():
    blocks_source = (JAVA_DIR / "ModBlocks.java").read_text(encoding="utf-8")
    items_source = (JAVA_DIR / "ModItems.java").read_text(encoding="utf-8")

    block_groups = ("LEAVES", "SAPLINGS", "DOORS", "CHESTS", "SHULKER_BOXES", "FLOWERS", "OTHER_BLOCKS")
    block_ids = [item for group in block_groups for item in java_array(blocks_source, group)]
    item_ids = java_array(items_source, "CLONED_ITEMS")

    for language in ("en_us", "ru_ru"):
        path = LANG_DIR / f"{language}.json"
        if not path.is_file():
            raise SystemExit(f"Generated language file is missing: {path}")
        translations = json.loads(path.read_text(encoding="utf-8"))
        translations.pop(f"item.{MOD_ID}.christmas_cocoa", None)

        apply_names(translations, "block", block_ids, BLOCK_NAMES, language)
        apply_names(translations, "item", item_ids, ITEM_NAMES, language)
        translations[f"item.{MOD_ID}.christmas_hat"] = (
            "Christmas Hat" if language == "en_us" else "Рождественская шапка"
        )
        for entity_id, display_names in ENTITY_NAMES.items():
            key_id = entity_id if entity_id.startswith("christmas_") else f"christmas_{entity_id}"
            translations[f"entity.{MOD_ID}.{key_id}"] = display_names[0 if language == "en_us" else 1]
        egg_names = {
            "christmas_witch_spawn_egg": ("Christmas Witch Spawn Egg", "Яйцо призыва рождественской ведьмы"),
            "christmas_iron_golem_spawn_egg": ("Christmas Iron Golem Spawn Egg", "Яйцо призыва рождественского железного голема"),
            "christmas_pig_spawn_egg": ("Christmas Pig Spawn Egg", "Яйцо призыва рождественской свиньи"),
            "christmas_enderman_spawn_egg": ("Christmas Enderman Spawn Egg", "Яйцо призыва рождественского эндермена"),
            "christmas_bee_spawn_egg": ("Christmas Bee Spawn Egg", "Яйцо призыва рождественской пчелы"),
            "christmas_creeper_spawn_egg": ("Christmas Creeper Spawn Egg", "Яйцо призыва рождественского крипера"),
            "christmas_shulker_spawn_egg": ("Christmas Shulker Spawn Egg", "Яйцо призыва рождественского шалкера"),
            "christmas_slime_spawn_egg": ("Christmas Slime Spawn Egg", "Яйцо призыва рождественского слизня"),
        }
        for item_id, display_names in egg_names.items():
            translations[f"item.{MOD_ID}.{item_id}"] = display_names[0 if language == "en_us" else 1]

        custom_garland_name = (
            "Christmas Wall Garland"
            if language == "en_us"
            else "Настенная рождественская гирлянда"
        )
        translations[f"block.{MOD_ID}.christmas_garland"] = custom_garland_name
        translations[f"block.{MOD_ID}.christmas_garland_continuation"] = (
            "Garland Continuation" if language == "en_us" else "Продолжение гирлянды"
        )

        path.write_text(
            json.dumps(translations, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    print(
        f"Set natural English and Russian display names for "
        f"{len(block_ids)} block copies and {len(item_ids)} item IDs"
    )


if __name__ == "__main__":
    main()
