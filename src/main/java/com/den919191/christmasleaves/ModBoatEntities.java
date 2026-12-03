package com.den919191.christmasleaves;

import java.util.LinkedHashMap;
import java.util.Map;

import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.vehicle.boat.AbstractBoat;
import net.minecraft.world.entity.vehicle.boat.ChestBoat;
import net.minecraft.world.entity.vehicle.boat.ChestRaft;

public final class ModBoatEntities {
    private static final Map<String, EntityType<? extends AbstractBoat>> TYPES = new LinkedHashMap<>();
    private static final String[] CHEST_BOATS = {
        "oak_chest_boat", "spruce_chest_boat", "birch_chest_boat", "jungle_chest_boat",
        "acacia_chest_boat", "dark_oak_chest_boat", "mangrove_chest_boat", "cherry_chest_boat",
        "pale_oak_chest_boat"
    };

    public static void initialize() {
        for (String itemId : CHEST_BOATS) registerChestBoat(itemId);
        registerChestRaft("bamboo_chest_raft");
    }

    public static EntityType<? extends AbstractBoat> get(String vanillaItemId) {
        return TYPES.get(vanillaItemId);
    }

    private static void registerChestBoat(String itemId) {
        ResourceKey<EntityType<?>> key = ResourceKey.create(
            BuiltInRegistries.ENTITY_TYPE.key(),
            ChristmasLeaves.id("christmas_" + itemId)
        );
        EntityType<ChestBoat> type = EntityType.Builder.<ChestBoat>of(
            (entityType, level) -> new ChestBoat(
                entityType, level, () -> ModItems.getChristmasItem(itemId)
            ),
            MobCategory.MISC
        ).noLootTable().sized(1.375F, 0.5625F).eyeHeight(0.5625F).clientTrackingRange(10).build(key);
        Registry.register(BuiltInRegistries.ENTITY_TYPE, key, type);
        TYPES.put(itemId, type);
    }

    private static void registerChestRaft(String itemId) {
        ResourceKey<EntityType<?>> key = ResourceKey.create(
            BuiltInRegistries.ENTITY_TYPE.key(),
            ChristmasLeaves.id("christmas_" + itemId)
        );
        EntityType<ChestRaft> type = EntityType.Builder.<ChestRaft>of(
            (entityType, level) -> new ChestRaft(
                entityType, level, () -> ModItems.getChristmasItem(itemId)
            ),
            MobCategory.MISC
        ).noLootTable().sized(1.375F, 0.5625F).eyeHeight(0.5625F).clientTrackingRange(10).build(key);
        Registry.register(BuiltInRegistries.ENTITY_TYPE, key, type);
        TYPES.put(itemId, type);
    }

    private ModBoatEntities() {
    }
}
