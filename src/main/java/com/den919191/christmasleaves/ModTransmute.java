package com.den919191.christmasleaves;

import java.util.Collections;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;

public final class ModTransmute {
    private static final Map<Item, Item> COUNTERPARTS = new HashMap<>();
    private static final Map<Item, Item> DYEABLE_COUNTERPARTS = new HashMap<>();
    private static final Set<Item> CHRISTMAS_ITEMS = new HashSet<>();
    private static final String[] DYEABLE_BUNDLES = {
        "bundle", "white_bundle", "orange_bundle", "magenta_bundle", "light_blue_bundle",
        "yellow_bundle", "lime_bundle", "pink_bundle", "gray_bundle", "light_gray_bundle",
        "cyan_bundle", "purple_bundle", "blue_bundle", "brown_bundle", "green_bundle",
        "red_bundle", "black_bundle"
    };

    private static final Set<String> BLOCKS_WITH_SNOWBALL_RECIPES = Set.of(
        "cocoa", "sugar_cane", "slime_block", "pink_petals", "wildflowers",
        "peony", "lilac", "rose_bush", "sunflower"
    );

    public static void initialize() {
        registerBlockPairs(ModBlocks.LEAVES);
        registerBlockPairs(ModBlocks.SAPLINGS);
        registerBlockPairs(ModBlocks.DOORS);
        registerBlockPairs(ModBlocks.CHESTS);
        registerBlockPairs(ModBlocks.SHULKER_BOXES);
        registerBlockPairs(ModBlocks.OTHER_BLOCKS);
        registerItemPairs(ModItems.CLONED_ITEMS);
        registerDyeableBlockPairs(ModBlocks.SHULKER_BOXES);
        registerDyeableItemPairs(DYEABLE_BUNDLES);
    }

    private static void registerBlockPairs(String[] vanillaIds) {
        for (String vanillaId : vanillaIds) {
            if (BLOCKS_WITH_SNOWBALL_RECIPES.contains(vanillaId)) continue;
            Block originalBlock = BuiltInRegistries.BLOCK.getValue(
                Identifier.fromNamespaceAndPath("minecraft", vanillaId)
            );
            Item christmasItem = ModBlocks.getChristmasBlockItem(vanillaId);
            Item originalItem = originalBlock == null ? null : originalBlock.asItem();
            addPair(originalItem, christmasItem);
        }
    }

    private static void registerItemPairs(String[] vanillaIds) {
        for (String vanillaId : vanillaIds) {
            if ("cocoa_beans".equals(vanillaId)) continue;
            Item original = BuiltInRegistries.ITEM.getValue(
                Identifier.fromNamespaceAndPath("minecraft", vanillaId)
            );
            addPair(original, ModItems.getChristmasItem(vanillaId));
        }
    }

    private static void registerDyeableBlockPairs(String[] vanillaIds) {
        for (String vanillaId : vanillaIds) {
            Block originalBlock = BuiltInRegistries.BLOCK.getValue(
                Identifier.fromNamespaceAndPath("minecraft", vanillaId)
            );
            Item original = originalBlock == null ? null : originalBlock.asItem();
            Item christmas = ModBlocks.getChristmasBlockItem(vanillaId);
            registerDyeablePair(original, christmas);
        }
    }

    private static void registerDyeableItemPairs(String[] vanillaIds) {
        for (String vanillaId : vanillaIds) {
            Item original = BuiltInRegistries.ITEM.getValue(
                Identifier.fromNamespaceAndPath("minecraft", vanillaId)
            );
            Item christmas = ModItems.getChristmasItem(vanillaId);
            registerDyeablePair(original, christmas);
        }
    }

    private static void registerDyeablePair(Item original, Item christmas) {
        if (original == null || original == Items.AIR || christmas == null) return;
        DYEABLE_COUNTERPARTS.put(original, christmas);
        DYEABLE_COUNTERPARTS.put(christmas, original);
        CHRISTMAS_ITEMS.add(christmas);
    }

    private static void addPair(Item original, Item christmas) {
        if (original == null || original == Items.AIR || christmas == null) return;
        COUNTERPARTS.put(original, christmas);
        COUNTERPARTS.put(christmas, original);
        CHRISTMAS_ITEMS.add(christmas);
    }

    public static Item getCounterpart(Item item) {
        return COUNTERPARTS.get(item);
    }

    public static boolean isChristmasCopy(Item item) {
        return CHRISTMAS_ITEMS.contains(item);
    }

    public static Item getDyeCounterpart(Item item) {
        Item dyeCounterpart = DYEABLE_COUNTERPARTS.get(item);
        return dyeCounterpart != null ? dyeCounterpart : COUNTERPARTS.get(item);
    }

    public static boolean canTransmute(ItemStack stack) {
        return !stack.isEmpty() && COUNTERPARTS.containsKey(stack.getItem());
    }

    public static Map<Item, Item> allCounterparts() {
        return Collections.unmodifiableMap(COUNTERPARTS);
    }

    private ModTransmute() {
    }
}
