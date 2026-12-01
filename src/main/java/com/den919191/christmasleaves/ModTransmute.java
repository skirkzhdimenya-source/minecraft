package com.den919191.christmasleaves;

import java.util.Collections;
import java.util.HashMap;
import java.util.Map;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

public final class ModTransmute {
    private static final Map<Item, Item> COUNTERPARTS = new HashMap<>();

    public static void initialize() {
        for (Map.Entry<String, Item> entry : ModBlocks.allBlockItems().entrySet()) {
            Item vanilla = BuiltInRegistries.ITEM.getValue(Identifier.fromNamespaceAndPath("minecraft", entry.getKey()));
            addPair(vanilla, entry.getValue());
        }
        for (Map.Entry<String, Item> entry : ModItems.allItems().entrySet()) {
            if (entry.getKey().equals("snowman") || entry.getKey().equals("string_lights")) continue;
            Item vanilla = BuiltInRegistries.ITEM.getValue(Identifier.fromNamespaceAndPath("minecraft", entry.getKey()));
            addPair(vanilla, entry.getValue());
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
