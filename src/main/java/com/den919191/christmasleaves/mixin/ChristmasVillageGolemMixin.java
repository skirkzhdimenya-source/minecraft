package com.den919191.christmasleaves.mixin;

import com.den919191.christmasleaves.ChristmasMobSpawns;
import com.den919191.christmasleaves.ModChristmasMobs;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.Identifier;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.Level;
import net.minecraft.world.entity.npc.villager.Villager;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

@Mixin(Villager.class)
public abstract class ChristmasVillageGolemMixin {
    @Redirect(
        method = "spawnGolemIfNeeded",
        at = @At(
            value = "INVOKE",
            target = "Lnet/minecraft/world/entity/EntityType;create(Lnet/minecraft/world/level/Level;Lnet/minecraft/world/entity/EntitySpawnReason;)Lnet/minecraft/world/entity/Entity;"
        )
    )
    private Entity christmas$createWinterVillageGolem(
        EntityType<?> type,
        Level entityLevel,
        EntitySpawnReason reason,
        ServerLevel level,
        long timestamp,
        int villagersNeededToAgree
    ) {
        Identifier id = BuiltInRegistries.ENTITY_TYPE.getKey(type);
        BlockPos villagerPos = ((Villager) (Object) this).blockPosition();
        if (Identifier.fromNamespaceAndPath("minecraft", "iron_golem").equals(id)
            && ChristmasMobSpawns.isWinterBiome(level, villagerPos)) {
            return ModChristmasMobs.IRON_GOLEM.create(entityLevel, reason);
        }
        return type.create(entityLevel, reason);
    }
}
