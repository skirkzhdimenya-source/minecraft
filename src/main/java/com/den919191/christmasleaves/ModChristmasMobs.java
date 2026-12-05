package com.den919191.christmasleaves;

import com.den919191.christmasleaves.mixin.SpawnPlacementsAccessor;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricDefaultAttributeRegistry;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.DefaultAttributes;
import net.minecraft.world.entity.animal.bee.Bee;
import net.minecraft.world.entity.animal.golem.IronGolem;
import net.minecraft.world.entity.animal.pig.Pig;
import net.minecraft.world.entity.monster.Creeper;
import net.minecraft.world.entity.monster.Enderman;
import net.minecraft.world.entity.monster.Shulker;
import net.minecraft.world.entity.monster.Witch;
import net.minecraft.world.entity.monster.cubemob.Slime;

public final class ModChristmasMobs {
    public static EntityType<Witch> WITCH;
    public static EntityType<IronGolem> IRON_GOLEM;
    public static EntityType<Pig> PIG;
    public static EntityType<Enderman> ENDERMAN;
    public static EntityType<Slime> SLIME;
    public static EntityType<Bee> BEE;
    public static EntityType<Creeper> CREEPER;
    public static EntityType<Shulker> SHULKER;

    public static void initialize() {
        WITCH = register("christmas_witch", "witch", Witch::new);
        IRON_GOLEM = register("christmas_iron_golem", "iron_golem", IronGolem::new);
        PIG = register("christmas_pig", "pig", Pig::new);
        ENDERMAN = register("christmas_enderman", "enderman", Enderman::new);
        SLIME = register("christmas_slime", "slime", Slime::new);
        BEE = register("christmas_bee", "bee", Bee::new);
        CREEPER = register("christmas_creeper", "creeper", Creeper::new);
        SHULKER = register("christmas_shulker", "shulker", Shulker::new);
        copyVanillaSpawnPlacements();
    }

    private static <T extends Mob> EntityType<T> register(
        String id, String vanillaId, EntityType.EntityFactory<T> factory
    ) {
        EntityType<? extends T> vanilla = (EntityType<? extends T>) BuiltInRegistries.ENTITY_TYPE.getValue(
            Identifier.fromNamespaceAndPath("minecraft", vanillaId)
        );
        if (vanilla == null) throw new IllegalStateException("Missing vanilla entity type: " + vanillaId);
        ResourceKey<EntityType<?>> key = ResourceKey.create(
            BuiltInRegistries.ENTITY_TYPE.key(), ChristmasLeaves.id(id)
        );
        EntityType<T> type = EntityType.Builder.<T>of(factory, vanilla.getCategory())
            .sized(vanilla.getWidth(), vanilla.getHeight())
            .clientTrackingRange(10)
            .build(key);
        Registry.register(BuiltInRegistries.ENTITY_TYPE, key, type);
        FabricDefaultAttributeRegistry.register(type, DefaultAttributes.getSupplier(vanilla));
        return type;
    }

    @SuppressWarnings({"rawtypes", "unchecked"})
    private static void copyVanillaSpawnPlacements() {
        java.util.Map placementData = SpawnPlacementsAccessor.christmas$getDataByType();
        copyPlacement(placementData, "pig", PIG);
        copyPlacement(placementData, "bee", BEE);
        copyPlacement(placementData, "creeper", CREEPER);
        copyPlacement(placementData, "enderman", ENDERMAN);
        copyPlacement(placementData, "witch", WITCH);
        copyPlacement(placementData, "shulker", SHULKER);
        copyPlacement(placementData, "slime", SLIME);
    }

    @SuppressWarnings({"rawtypes", "unchecked"})
    private static void copyPlacement(java.util.Map placementData, String vanillaId, EntityType<?> christmasType) {
        EntityType<?> vanillaType = BuiltInRegistries.ENTITY_TYPE.getValue(
            Identifier.fromNamespaceAndPath("minecraft", vanillaId)
        );
        Object data = placementData.get(vanillaType);
        if (data != null) placementData.put(christmasType, data);
    }

    private ModChristmasMobs() {}
}
