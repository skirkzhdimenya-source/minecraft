package com.den919191.christmasleaves.mixin;

import com.den919191.christmasleaves.ChristmasMobSpawns;
import com.den919191.christmasleaves.ModChristmasMobs;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.npc.villager.Villager;
import net.minecraft.util.SpawnUtil;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

@Mixin(Villager.class)
public abstract class ChristmasVillageGolemMixin {
    @ModifyArg(
        method = "spawnGolemIfNeeded",
        at = @At(
            value = "INVOKE",
            target = "Lnet/minecraft/util/SpawnUtil;trySpawnMob(Lnet/minecraft/world/entity/EntityType;Lnet/minecraft/world/entity/EntitySpawnReason;Lnet/minecraft/server/level/ServerLevel;Lnet/minecraft/core/BlockPos;IIILnet/minecraft/util/SpawnUtil$Strategy;Z)Ljava/util/Optional;"
        ),
        index = 0
    )
    private EntityType<?> christmas$replaceWinterVillageGolem(EntityType<?> vanillaType) {
        Villager villager = (Villager) (Object) this;
        if (!(villager.level() instanceof ServerLevel level)) return vanillaType;

        Identifier id = BuiltInRegistries.ENTITY_TYPE.getKey(vanillaType);
        BlockPos villagerPos = villager.blockPosition();
        if (Identifier.fromNamespaceAndPath("minecraft", "iron_golem").equals(id)) {
            int christmasChancePercent = ChristmasMobSpawns.isWinterBiome(level, villagerPos)
                ? ChristmasMobSpawns.COLD_BIOME_CHRISTMAS_CHANCE_PERCENT
                : ChristmasMobSpawns.DEFAULT_CHRISTMAS_CHANCE_PERCENT;
            return ChristmasMobSpawns.rollSpawnChance(level.getRandom(), christmasChancePercent)
                ? ModChristmasMobs.IRON_GOLEM : vanillaType;
        }
        return vanillaType;
    }
}
