package com.den919191.christmasleaves;

import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.vehicle.minecart.AbstractMinecart;

public final class ModMinecartEntities {
    private static EntityType<ChristmasChestMinecart> CHEST_MINECART;

    public static void initialize() {
        ResourceKey<EntityType<?>> key = ResourceKey.create(
            BuiltInRegistries.ENTITY_TYPE.key(),
            ChristmasLeaves.id("christmas_chest_minecart")
        );
        EntityType<ChristmasChestMinecart> type = EntityType.Builder.<ChristmasChestMinecart>of(
            ChristmasChestMinecart::new,
            MobCategory.MISC
        ).noLootTable().sized(0.98F, 0.7F).passengerAttachments(0.1875F).clientTrackingRange(8).build(key);
        Registry.register(BuiltInRegistries.ENTITY_TYPE, key, type);
        CHEST_MINECART = type;
    }

    public static EntityType<? extends AbstractMinecart> get(String vanillaItemId) {
        return "chest_minecart".equals(vanillaItemId) ? CHEST_MINECART : null;
    }

    private ModMinecartEntities() {
    }
}
