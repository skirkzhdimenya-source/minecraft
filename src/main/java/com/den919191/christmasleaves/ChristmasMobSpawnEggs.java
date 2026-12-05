package com.den919191.christmasleaves;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.SpawnEggItem;

public final class ChristmasMobSpawnEggs {
    public static void register() {
        register("christmas_witch_spawn_egg", ModChristmasMobs.WITCH);
        register("christmas_iron_golem_spawn_egg", ModChristmasMobs.IRON_GOLEM);
        register("christmas_pig_spawn_egg", ModChristmasMobs.PIG);
        register("christmas_enderman_spawn_egg", ModChristmasMobs.ENDERMAN);
        register("christmas_bee_spawn_egg", ModChristmasMobs.BEE);
        register("christmas_creeper_spawn_egg", ModChristmasMobs.CREEPER);
        register("christmas_shulker_spawn_egg", ModChristmasMobs.SHULKER);
        ModItems.addCustomItem("christmas_slime_spawn_egg",
            BuiltInRegistries.ITEM.getValue(ChristmasLeaves.id("christmas_slime_spawn_egg")));
    }
    private static void register(String path, EntityType<? extends Mob> type) {
        ResourceKey<Item> key = ResourceKey.create(BuiltInRegistries.ITEM.key(), ChristmasLeaves.id(path));
        Item egg = new SpawnEggItem(new Item.Properties().setId(key).spawnEgg(type));
        Registry.register(BuiltInRegistries.ITEM, key, egg);
        ModItems.addCustomItem(path, egg);
    }
    private ChristmasMobSpawnEggs() {}
}
