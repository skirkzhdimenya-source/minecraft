package com.den919191.christmasleaves;

import net.fabricmc.fabric.api.object.builder.v1.entity.FabricDefaultAttributeRegistry;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.animal.Bee;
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
        WITCH = register("christmas_witch", "witch", Witch::new, Witch.createAttributes());
        IRON_GOLEM = register("christmas_iron_golem", "iron_golem", IronGolem::new, IronGolem.createAttributes());
        PIG = register("christmas_pig", "pig", Pig::new, Pig.createAttributes());
        ENDERMAN = register("christmas_enderman", "enderman", Enderman::new, Enderman.createAttributes());
        SLIME = register("christmas_slime", "slime", Slime::new, Slime.createAttributes());
        BEE = register("christmas_bee", "bee", Bee::new, Bee.createAttributes());
        CREEPER = register("christmas_creeper", "creeper", Creeper::new, Creeper.createAttributes());
        SHULKER = register("christmas_shulker", "shulker", Shulker::new, Shulker.createAttributes());
    }

    private static <T extends Mob> EntityType<T> register(
        String id, String vanillaId, EntityType.EntityFactory<T> factory, AttributeSupplier.Builder attributes
    ) {
        EntityType<?> vanilla = BuiltInRegistries.ENTITY_TYPE.getValue(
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
        FabricDefaultAttributeRegistry.register(type, attributes);
        return type;
    }

    private ModChristmasMobs() {}
}
