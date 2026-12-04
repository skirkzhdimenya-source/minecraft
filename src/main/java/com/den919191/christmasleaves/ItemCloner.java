package com.den919191.christmasleaves;

import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.util.Unit;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.component.BundleContents;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.equipment.EquipmentAsset;
import net.minecraft.world.item.equipment.EquipmentAssets;
import net.minecraft.world.item.equipment.Equippable;

public final class ItemCloner {
    public static Item.Properties copyProperties(Item original, ResourceKey<Item> itemId) {
        Item.Properties properties = new Item.Properties().setId(itemId);

        // Default data components are bound only during the first datapack load.
        // Mod initialization runs before that point, so creating an ItemStack here
        // would throw "Components not bound yet" and prevent every copy registering.
        String path = BuiltInRegistries.ITEM.getKey(original).getPath();
        if (path.equals("bundle") || path.endsWith("_bundle")) {
            properties.stacksTo(1)
                .component(DataComponents.BUNDLE_CONTENTS, BundleContents.EMPTY);
        }
        if (path.endsWith("_bundle")
            || path.endsWith("_boat")
            || path.endsWith("_chest_boat")
            || path.endsWith("_raft")
            || path.equals("chest_minecart")
            || path.endsWith("shulker_box")) {
            properties.stacksTo(1);
        }
        if (path.equals("cookie")) {
            properties.food(new FoodProperties.Builder()
                .nutrition(2)
                .saturationModifier(0.1F)
                .build());
        }
        if (path.equals("elytra")) {
            ResourceKey<EquipmentAsset> equipmentAsset = ResourceKey.create(
                EquipmentAssets.ROOT_ID,
                ChristmasLeaves.id("christmas_elytra")
            );
            properties.stacksTo(1).durability(432)
                .component(
                    DataComponents.EQUIPPABLE,
                    Equippable.builder(EquipmentSlot.CHEST).setAsset(equipmentAsset).build()
                )
                .component(DataComponents.GLIDER, Unit.INSTANCE);
        }

        return properties;
    }

    private ItemCloner() {
    }
}
