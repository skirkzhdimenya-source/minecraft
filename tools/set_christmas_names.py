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
    "large_fern": ("Christmas Large Fern", "Рождественский большой папоротник"),
    "bush": ("Christmas Bush", "Рождественский куст"),
    "vine": ("Christmas Vines", "Рождественские лианы"),
    "lily_pad": ("Christmas Lily Pad", "Рождественская кувшинка"),
    "sugar_cane": ("Christmas Sugar Cane", "Рождественский сахарный тростник"),
    "cocoa": ("Christmas Cocoa Pods", "Рождественские стручки какао"),
    "leaf_litter": ("Christmas Leaf Litter", "Рождественский листовой опад"),
    "pink_petals": ("Christmas Pink Petals", "Рождественские розовые лепестки"),
    "wildflowers": ("Christmas Wildflowers", "Рождественские полевые цветы"),
    "flower_pot": ("Christmas Flower Pot", "Рождественский цветочный горшок"),
    "potted_spruce_sapling": ("Potted Christmas Spruce Sapling", "Саженец рождественской ели в горшке"),
    "bookshelf": ("Christmas Bookshelf", "Рождественская книжная полка"),
    "iron_bars": ("Christmas Iron Bars", "Рождественские железные прутья"),
    "beacon": ("Christmas Beacon", "Рождественский маяк"),
    "lectern": ("Christmas Lectern", "Рождественская кафедра"),
    "lever": ("Christmas Lever", "Рождественский рычаг"),
    "sticky_piston": ("Christmas Sticky Piston", "Рождественский липкий поршень"),
    "slime_block": ("Christmas Slime Block", "Рождественский блок слизи"),
    "peony": ("Christmas Peony", "Рождественский пион"),
    "lilac": ("Christmas Lilac", "Рождественская сирень"),
    "rose_bush": ("Christmas Rose Bush", "Рождественский розовый куст"),
    "sunflower": ("Christmas Sunflower", "Рождественский подсолнух"),
}

ITEM_NAMES = {
    "bundle": ("Christmas Bundle", "Рождественский мешочек"),
    "white_bundle": ("Christmas White Bundle", "Белый рождественский мешочек"),
    "orange_bundle": ("Christmas Orange Bundle", "Оранжевый рождественский мешочек"),
    "magenta_bundle": ("Christmas Magenta Bundle", "Пурпурный рождественский мешочек"),
    "light_blue_bundle": ("Christmas Light Blue Bundle", "Голубой рождественский мешочек"),
    "yellow_bundle": ("Christmas Yellow Bundle", "Жёлтый рождественский мешочек"),
    "lime_bundle": ("Christmas Lime Bundle", "Лаймовый рождественский мешочек"),
    "pink_bundle": ("Christmas Pink Bundle", "Розовый рождественский мешочек"),
    "gray_bundle": ("Christmas Gray Bundle", "Серый рождественский мешочек"),
    "light_gray_bundle": ("Christmas Light Gray Bundle", "Светло-серый рождественский мешочек"),
    "cyan_bundle": ("Christmas Cyan Bundle", "Бирюзовый рождественский мешочек"),
    "purple_bundle": ("Christmas Purple Bundle", "Фиолетовый рождественский мешочек"),
    "blue_bundle": ("Christmas Blue Bundle", "Синий рождественский мешочек"),
    "brown_bundle": ("Christmas Brown Bundle", "Коричневый рождественский мешочек"),
    "green_bundle": ("Christmas Green Bundle", "Зелёный рождественский мешочек"),
    "red_bundle": ("Christmas Red Bundle", "Красный рождественский мешочек"),
    "black_bundle": ("Christmas Black Bundle", "Чёрный рождественский мешочек"),

    "oak_chest_boat": ("Christmas Oak Boat with Chest", "Рождественская дубовая лодка с сундуком"),
    "spruce_chest_boat": ("Christmas Spruce Boat with Chest", "Рождественская еловая лодка с сундуком"),
    "birch_chest_boat": ("Christmas Birch Boat with Chest", "Рождественская берёзовая лодка с сундуком"),
    "jungle_chest_boat": ("Christmas Jungle Boat with Chest", "Рождественская лодка с сундуком из тропического дерева"),
    "acacia_chest_boat": ("Christmas Acacia Boat with Chest", "Рождественская акациевая лодка с сундуком"),
    "dark_oak_chest_boat": ("Christmas Dark Oak Boat with Chest", "Рождественская лодка с сундуком из тёмного дуба"),
    "mangrove_chest_boat": ("Christmas Mangrove Boat with Chest", "Рождественская мангровая лодка с сундуком"),
    "cherry_chest_boat": ("Christmas Cherry Boat with Chest", "Рождественская вишнёвая лодка с сундуком"),
    "pale_oak_chest_boat": ("Christmas Pale Oak Boat with Chest", "Рождественская лодка с сундуком из бледного дуба"),
    "bamboo_chest_raft": ("Christmas Bamboo Raft with Chest", "Рождественский бамбуковый плот с сундуком"),

    "elytra": ("Christmas Elytra", "Рождественские элитры"),
    "chest_minecart": ("Christmas Minecart with Chest", "Рождественская вагонетка с сундуком"),
    "cocoa_beans": ("Christmas Cocoa Beans", "Рождественские какао-бобы"),
    "cookie": ("Christmas Cookie", "Рождественское печенье"),
    "magma_cream": ("Christmas Magma Cream", "Рождественский сгусток магмы"),
    "slime_ball": ("Christmas Slimeball", "Рождественский сгусток слизи"),
    "slime_spawn_egg": ("Christmas Slime Spawn Egg", "Рождественское яйцо призыва слизня"),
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
