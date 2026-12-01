package com.den919191.christmasleaves;

import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.Item;

public final class ItemCloner {
    public static Item.Properties copyProperties(Item original, ResourceKey<Item> itemId) {
        Item.Properties properties = new Item.Properties().setId(itemId);

        // Default data components are bound only during the first datapack load.
        // Mod initialization runs before that point, so creating an ItemStack here
        // would throw "Components not bound yet" and prevent every copy registering.
        String path = BuiltInRegistries.ITEM.getKey(original).getPath();
        if (path.endsWith("_bundle")
            || path.endsWith("_boat")
            || path.endsWith("_chest_boat")
            || path.endsWith("_raft")
            || path.equals("chest_minecart")
            || path.endsWith("shulker_box")) {
            properties.stacksTo(1);
        }
        if (path.equals("elytra")) {
            properties.durability(432);
        }

        return properties;
    }

    private ItemCloner() {
    }
}
