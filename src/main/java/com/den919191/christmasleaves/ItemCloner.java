package com.den919191.christmasleaves;

import net.minecraft.core.component.TypedDataComponent;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.item.Item;

public final class ItemCloner {
    public static Item.Properties copyProperties(Item original, ResourceKey<Item> itemId) {
        Item.Properties properties = new Item.Properties().setId(itemId);
        for (TypedDataComponent<?> component : original.getDefaultInstance().getComponents()) copyComponent(properties, component);
        return properties;
    }

    private static <T> void copyComponent(Item.Properties properties, TypedDataComponent<T> component) {
        properties.component(component.type(), component.value());
    }

    public static Item getVanillaItem(String id) {
        return BuiltInRegistries.ITEM.getValue(Identifier.fromNamespaceAndPath("minecraft", id));
    }

    private ItemCloner() {
    }
}
