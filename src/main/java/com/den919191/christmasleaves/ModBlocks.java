package com.den919191.christmasleaves;


import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.Map;

import net.fabricmc.fabric.api.object.builder.v1.block.entity.FabricBlockEntityType;
import net.fabricmc.fabric.api.registry.FlammableBlockRegistry;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.references.BlockItemId;
import net.minecraft.resources.Identifier;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.piston.PistonHeadBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

public final class ModBlocks {
    private static final Logger LOGGER = LoggerFactory.getLogger(ChristmasLeaves.MOD_ID);
    private static final Map<String, Block> BLOCKS = new LinkedHashMap<>();
    private static final Map<String, Item> BLOCK_ITEMS = new LinkedHashMap<>();
    private static PistonHeadBlock CHRISTMAS_STICKY_PISTON_HEAD;

    public static final String[] LEAVES = {
        "oak_leaves", "spruce_leaves", "birch_leaves", "jungle_leaves", "acacia_leaves",
        "dark_oak_leaves", "mangrove_leaves", "cherry_leaves", "pale_oak_leaves"
    };
    public static final String[] SAPLINGS = {
        "oak_sapling", "spruce_sapling", "birch_sapling", "jungle_sapling", "acacia_sapling",
        "dark_oak_sapling", "cherry_sapling", "pale_oak_sapling"
    };
    public static final String[] DOORS = {
        "oak_door", "spruce_door", "birch_door", "jungle_door", "acacia_door",
        "dark_oak_door", "mangrove_door", "cherry_door", "bamboo_door", "iron_door"
    };

    public static final String[] CHESTS = {"chest", "trapped_chest", "ender_chest"};
    public static final String[] SHULKER_BOXES = {
        "shulker_box", "white_shulker_box", "orange_shulker_box", "magenta_shulker_box",
        "light_blue_shulker_box", "yellow_shulker_box", "lime_shulker_box", "pink_shulker_box",
        "gray_shulker_box", "light_gray_shulker_box", "cyan_shulker_box", "purple_shulker_box",
        "blue_shulker_box", "brown_shulker_box", "green_shulker_box", "red_shulker_box",
        "black_shulker_box"
    };
    public static final String[] FLOWERS = {
        "allium", "azure_bluet", "blue_orchid", "cornflower", "dandelion", "lily_of_the_valley",
        "oxeye_daisy", "poppy", "orange_tulip", "pink_tulip", "red_tulip", "white_tulip"
    };
    public static final String[] OTHER_BLOCKS = {
        "dirt", "coarse_dirt", "rooted_dirt", "mycelium", "podzol", "dirt_path", "grass_block",
        "fern", "short_grass", "tall_grass", "large_fern", "bush", "vine", "lily_pad", "sugar_cane",
        "cocoa", "leaf_litter", "pink_petals", "wildflowers", "flower_pot", "potted_spruce_sapling",
        "bookshelf", "iron_bars", "beacon", "lectern", "lever", "sticky_piston", "slime_block",
        "peony", "lilac", "rose_bush", "sunflower"
    };

    public static void initialize() {
        for (String id : LEAVES) registerVanillaBlock(id);
        for (String id : SAPLINGS) registerVanillaBlock(id);
        for (String id : DOORS) registerVanillaBlock(id);
        for (String id : CHESTS) registerVanillaBlock(id);
        for (String id : SHULKER_BOXES) registerVanillaBlock(id);
        for (String id : FLOWERS) registerVanillaBlock(id);
        for (String id : OTHER_BLOCKS) registerVanillaBlock(id);
        registerChristmasStickyPistonHead();
        registerBlockEntityCompatibility();
        registerFlammability();
    }

    public static Identifier getChristmasChestTexture(Block block) {
        if (BLOCKS.get("chest") == block) return ChristmasLeaves.id("normal");
        if (BLOCKS.get("trapped_chest") == block) return ChristmasLeaves.id("trapped");
        if (BLOCKS.get("ender_chest") == block) return ChristmasLeaves.id("ender");
        return null;
    }

    public static boolean isChristmasEnderChest(Block block) {
        return BLOCKS.get("ender_chest") == block;
    }

    public static Identifier getChristmasShulkerTexture(Block block) {
        for (String vanillaId : SHULKER_BOXES) {
            if (BLOCKS.get(vanillaId) != block) continue;
            String textureId = vanillaId.equals("shulker_box")
                ? "shulker"
                : "shulker_" + vanillaId.substring(0, vanillaId.length() - "_shulker_box".length());
            return ChristmasLeaves.id(textureId);
        }
        return null;
    }

    public static boolean isChristmasShulkerBox(Block block) {
        for (String vanillaId : SHULKER_BOXES) {
            if (BLOCKS.get(vanillaId) == block) return true;
        }
        return false;
    }

    public static Map<String, Block> allBlocks() {
        return Collections.unmodifiableMap(BLOCKS);
    }

    public static Map<String, Item> allBlockItems() {
        return Collections.unmodifiableMap(BLOCK_ITEMS);
    }

    public static Block getChristmasBlock(String vanillaId) {
        return BLOCKS.get(vanillaId);
    }

    public static Item getChristmasBlockItem(String vanillaId) {
        return BLOCK_ITEMS.get(vanillaId);
    }

    public static PistonHeadBlock getChristmasStickyPistonHead() {
        return CHRISTMAS_STICKY_PISTON_HEAD;
    }

    private static void registerChristmasStickyPistonHead() {
        Identifier id = ChristmasLeaves.id("christmas_sticky_piston_head");
        BlockItemId pair = BlockItemId.create(id, id);
        BlockBehaviour.Properties properties = BlockBehaviour.Properties.ofFullCopy(Blocks.PISTON_HEAD)
            .setId(pair.block());
        CHRISTMAS_STICKY_PISTON_HEAD = Registry.register(
            BuiltInRegistries.BLOCK,
            pair.block(),
            new PistonHeadBlock(properties)
        );
    }

    private static void registerVanillaBlock(String vanillaId) {
        if (BLOCKS.containsKey(vanillaId)) return;
        Identifier vanillaIdentifier = Identifier.fromNamespaceAndPath("minecraft", vanillaId);
        Block original = BuiltInRegistries.BLOCK.getValue(vanillaIdentifier);
        if (original == null || original == Blocks.AIR) {
            LOGGER.warn("Skipping missing vanilla block {}", vanillaId);
            return;
        }

        try {
            Identifier customIdentifier = ChristmasLeaves.id("christmas_" + vanillaId);
            Identifier itemIdentifier = "cocoa".equals(vanillaId)
                ? ChristmasLeaves.id("christmas_cocoa_beans")
                : customIdentifier;
            BlockItemId pair = BlockItemId.create(customIdentifier, itemIdentifier);
            BlockBehaviour.Properties properties = BlockBehaviour.Properties.ofFullCopy(original).setId(pair.block());
            Block copy = switch (vanillaId) {
                case "peony" -> new ChristmasSnowmanBlock(properties);
                case "flower_pot" -> new ChristmasMugBlock(properties);
                default -> (Block) ConstructorCloner.clone(
                    original.getClass(), original, BlockBehaviour.Properties.class, properties, null
                );
            };
            Registry.register(BuiltInRegistries.BLOCK, pair.block(), copy);
            BLOCKS.put(vanillaId, copy);

            Item originalItem = original.asItem();
            if (originalItem == Items.AIR) {
                LOGGER.info("Registered block-only Christmas copy of {}; vanilla has no standalone item for it", vanillaId);
                return;
            }

            Item.Properties itemProperties = ItemCloner.copyProperties(originalItem, pair.item());
            if (!"cocoa".equals(vanillaId)) {
                itemProperties = itemProperties.useBlockDescriptionPrefix();
            }
            Item blockItem;
            try {
                if ("flower_pot".equals(vanillaId)) {
                    blockItem = new ChristmasMugItem(copy, itemProperties);
                } else {
                    Object cloned = ConstructorCloner.clone(originalItem.getClass(), originalItem, Item.Properties.class, itemProperties, copy);
                    blockItem = cloned instanceof Item item ? item : new BlockItem(copy, itemProperties);
                }
            } catch (RuntimeException cloneFailure) {
                LOGGER.warn("Using standard BlockItem for Christmas copy of {}", vanillaId, cloneFailure);
                blockItem = "flower_pot".equals(vanillaId)
                    ? new ChristmasMugItem(copy, itemProperties)
                    : new BlockItem(copy, itemProperties);
            }
            Registry.register(BuiltInRegistries.ITEM, pair.item(), blockItem);
            BLOCK_ITEMS.put(vanillaId, blockItem);
            LOGGER.info("Registered Christmas copy of block {}", vanillaId);
        } catch (RuntimeException exception) {
            LOGGER.error("Could not register Christmas copy of block {}", vanillaId, exception);
        }
    }

    private static void registerBlockEntityCompatibility() {
        addValidBlock("beacon", "beacon");
        addValidBlock("lectern", "lectern");
        addValidBlock("chest", "chest");
        addValidBlock("trapped_chest", "trapped_chest");
        addValidBlock("ender_chest", "ender_chest");
        addValidBlock("flower_pot", "potted_spruce_sapling");
        for (String id : SHULKER_BOXES) addValidBlock("shulker_box", id);
    }

    private static void addValidBlock(String blockEntityTypeId, String vanillaBlockId) {
        Block block = BLOCKS.get(vanillaBlockId);
        BlockEntityType<?> type = BuiltInRegistries.BLOCK_ENTITY_TYPE.getValue(Identifier.fromNamespaceAndPath("minecraft", blockEntityTypeId));
        if (block != null && type != null) ((FabricBlockEntityType) (Object) type).addValidBlock(block);
    }

    private static void registerFlammability() {
        FlammableBlockRegistry registry = FlammableBlockRegistry.getDefaultInstance();
        for (String id : LEAVES) addFlammable(registry, id, 30, 60);
        for (String id : SAPLINGS) addFlammable(registry, id, 60, 100);
        for (String id : new String[]{"oak_door", "spruce_door", "birch_door", "jungle_door", "acacia_door", "dark_oak_door", "mangrove_door", "cherry_door", "bamboo_door"}) addFlammable(registry, id, 5, 20);
        for (String id : new String[]{"bookshelf", "lectern"}) addFlammable(registry, id, 30, 20);
        for (String id : FLOWERS) addFlammable(registry, id, 60, 100);
        for (String id : new String[]{"peony", "lilac", "rose_bush", "sunflower"}) addFlammable(registry, id, 60, 100);
        for (String id : new String[]{"fern", "short_grass", "tall_grass", "large_fern", "bush", "sugar_cane", "leaf_litter", "pink_petals", "wildflowers"}) addFlammable(registry, id, 60, 100);
        addFlammable(registry, "vine", 15, 100);
    }

    private static void addFlammable(FlammableBlockRegistry registry, String vanillaId, int burn, int spread) {
        Block block = BLOCKS.get(vanillaId);
        if (block != null) registry.add(block, burn, spread);
    }

    private ModBlocks() {
    }
}
