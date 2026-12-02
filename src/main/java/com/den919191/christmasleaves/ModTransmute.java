package com.den919191.christmasleaves;

import java.util.Collections;
import java.util.HashMap;
import java.util.Map;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Block;

public final class ModTransmute {
    private static final Map<Item, Item> COUNTERPARTS = new HashMap<>();

    public static void initialize() {
        for (Map.Entry<String, Item> entry : ModBlocks.allBlockItems().entrySet()) {
            Block originalBlock = BuiltInRegistries.BLOCK.getValue(
                Identifier.fromNamespaceAndPath("minecraft", entry.getKey())
            );
            Item original = originalBlock == null ? null : originalBlock.asItem();
            addPair(original, entry.getValue(), false);
        }
        for (Map.Entry<String, Item> entry : ModItems.allItems().entrySet()) {
            Item vanilla = BuiltInRegistries.ITEM.getValue(
                Identifier.fromNamespaceAndPath("minecraft", entry.getKey())
            );
            addPair(vanilla, entry.getValue(), true);
        }
    }

    private static void addPair(Item original, Item christmas, boolean preferOriginal) {
        if (original == null || original == Items.AIR || christmas == null) return;
        if (preferOriginal) {
            COUNTERPARTS.put(original, christmas);
        } else {
            COUNTERPARTS.putIfAbsent(original, christmas);
        }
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
