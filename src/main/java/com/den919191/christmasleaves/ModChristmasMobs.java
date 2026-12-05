package com.den919191.christmasleaves;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricDefaultAttributeRegistry;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.monster.Witch;
import net.minecraft.world.entity.animal.golem.IronGolem;
import net.minecraft.world.entity.animal.pig.Pig;
import net.minecraft.world.entity.monster.EnderMan;
import net.minecraft.world.entity.monster.Slime;
import net.minecraft.world.entity.animal.Bee;
import net.minecraft.world.entity.monster.Creeper;
import net.minecraft.world.entity.monster.Shulker;

public final class ModChristmasMobs {
    public static EntityType<Witch> WITCH;
    public static EntityType<IronGolem> IRON_GOLEM;
    public static EntityType<Pig> PIG;
    public static EntityType<EnderMan> ENDERMAN;
    public static EntityType<Slime> SLIME;
    public static EntityType<Bee> BEE;
    public static EntityType<Creeper> CREEPER;
    public static EntityType<Shulker> SHULKER;

    public static void initialize() {
        WITCH = register("christmas_witch", EntityType.WITCH, Witch::new, Witch.createAttributes());
        IRON_GOLEM = register("christmas_iron_golem", EntityType.IRON_GOLEM, IronGolem::new, IronGolem.createAttributes());
        PIG = register("christmas_pig", EntityType.PIG, Pig::new, Pig.createAttributes());
        ENDERMAN = register("christmas_enderman", EntityType.ENDERMAN, EnderMan::new, EnderMan.createAttributes());
        SLIME = register("christmas_slime", EntityType.SLIME, Slime::new, Slime.createAttributes());
        BEE = register("christmas_bee", EntityType.BEE, Bee::new, Bee.createAttributes());
        CREEPER = register("christmas_creeper", EntityType.CREEPER, Creeper::new, Creeper.createAttributes());
        SHULKER = register("christmas_shulker", EntityType.SHULKER, Shulker::new, Shulker.createAttributes());
    }

    private static <T extends Mob> EntityType<T> register(
        String id, EntityType<? extends T> vanilla, EntityType.EntityFactory<T> factory,
        AttributeSupplier.Builder attributes
    ) {
        ResourceKey<EntityType<?>> key = ResourceKey.create(BuiltInRegistries.ENTITY_TYPE.key(), ChristmasLeaves.id(id));
        EntityType<T> type = EntityType.Builder.<T>of(factory, vanilla.getCategory())
            .sized(vanilla.getWidth(), vanilla.getHeight()).clientTrackingRange(10).build(key);
        Registry.register(BuiltInRegistries.ENTITY_TYPE, key, type);
        FabricDefaultAttributeRegistry.register(type, attributes);
        return type;
    }
    private ModChristmasMobs() {}
}
