package com.den919191.christmasleaves;

import java.util.Collections;
import java.util.HashMap;
import java.util.Map;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;

public final class ModTransmute {
    private static final Map<Item, Item> COUNTERPARTS = new HashMap<>();

    public static void initialize() {
        registerBlockPairs(ModBlocks.LEAVES);
        registerBlockPairs(ModBlocks.DOORS);
        registerBlockPairs(ModBlocks.CHESTS);
        registerBlockPairs(ModBlocks.SHULKER_BOXES);
        registerBlockPairs(ModBlocks.FLOWERS);
    }

    private static void registerBlockPairs(String[] vanillaIds) {
        for (String vanillaId : vanillaIds) {
            Block originalBlock = BuiltInRegistries.BLOCK.getValue(
                Identifier.fromNamespaceAndPath("minecraft", vanillaId)
            );
            Item christmasItem = ModBlocks.getChristmasBlockItem(vanillaId);
            Item originalItem = originalBlock == null ? null : originalBlock.asItem();
            addPair(originalItem, christmasItem);
        }
    }

    private static void addPair(Item original, Item christmas) {
        if (original == null || original == Items.AIR || christmas == null) return;
        COUNTERPARTS.put(original, christmas);
        COUNTERPARTS.put(christmas, original);
    }

    public static Item getCounterpart(Item item) {
        return COUNTERPARTS.get(item);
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
