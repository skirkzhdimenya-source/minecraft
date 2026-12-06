package com.den919191.christmasleaves.mixin;

import com.den919191.christmasleaves.ChristmasMobSpawns;
import com.den919191.christmasleaves.ModChristmasMobs;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.random.Weighted;
import net.minecraft.util.random.WeightedList;
import net.minecraft.util.valueproviders.ConstantInt;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.level.NaturalSpawner;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.biome.MobSpawnSettings;
import net.minecraft.world.level.chunk.ChunkGenerator;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

import java.util.List;

@Mixin(NaturalSpawner.class)
public abstract class ChristmasNaturalSpawnerMixin {
    @Inject(method = "mobsAt", at = @At("RETURN"), cancellable = true)
    private static void christmas$splitEligibleSpawnWeights(
        ServerLevel level,
        StructureManager structureManager,
        ChunkGenerator generator,
        MobCategory category,
        BlockPos pos,
        CallbackInfoReturnable<WeightedList<MobSpawnSettings.SpawnerData>> cir
    ) {
        boolean winter = ChristmasMobSpawns.isWinterBiome(level, pos);
        boolean swamp = ChristmasMobSpawns.isSwampBiome(level, pos);
        WeightedList<MobSpawnSettings.SpawnerData> original = cir.getReturnValue();

        WeightedList.Builder<MobSpawnSettings.SpawnerData> candidates = WeightedList.builder();
        candidates.addAll(original);
        List<MobSpawnSettings.SpawnerData> entries = original.unwrap().stream()
            .map(weighted -> weighted.value()).toList();

        if (winter && category == MobCategory.MONSTER) {
            addIfMissing(candidates, entries, "creeper");
            addIfMissing(candidates, entries, "enderman");
            addIfMissing(candidates, entries, "witch");
        }
        if (winter && category == MobCategory.CREATURE) {
            addIfMissing(candidates, entries, "pig");
        }
        if (swamp && category == MobCategory.MONSTER) {
            addIfMissing(candidates, entries, "slime");
        }

        WeightedList<MobSpawnSettings.SpawnerData> eligible = candidates.build();
        boolean hasChristmasCandidate = eligible.unwrap().stream()
            .anyMatch(weighted -> christmasTypeFor(weighted.value().type()) != null);
        if (!hasChristmasCandidate) return;

        WeightedList.Builder<MobSpawnSettings.SpawnerData> split = WeightedList.builder();
        for (Weighted<MobSpawnSettings.SpawnerData> weighted : eligible.unwrap()) {
            MobSpawnSettings.SpawnerData spawnData = weighted.value();
            int weight = weighted.weight();
            EntityType<?> christmasType = christmasTypeFor(spawnData.type());
            int totalWeight = Math.multiplyExact(weight, 10);

            if (christmasType == null) {
                split.add(spawnData, totalWeight);
                continue;
            }

            int variantSharePerTen = winter && christmasType != ModChristmasMobs.SLIME ? 7 : 5;
            int christmasWeight = Math.multiplyExact(weight, variantSharePerTen);
            int vanillaWeight = totalWeight - christmasWeight;
            split.add(spawnData, vanillaWeight);
            split.add(new MobSpawnSettings.SpawnerData(christmasType, spawnData.count()), christmasWeight);
        }

        cir.setReturnValue(split.build());
    }

    private static EntityType<?> christmasTypeFor(EntityType<?> type) {
        if (isVanilla(type, "pig")) return ModChristmasMobs.PIG;
        if (isVanilla(type, "bee")) return ModChristmasMobs.BEE;
        if (isVanilla(type, "creeper")) return ModChristmasMobs.CREEPER;
        if (isVanilla(type, "enderman")) return ModChristmasMobs.ENDERMAN;
        if (isVanilla(type, "witch")) return ModChristmasMobs.WITCH;
        if (isVanilla(type, "slime")) return ModChristmasMobs.SLIME;
        return null;
    }

    private static void addIfMissing(
        WeightedList.Builder<MobSpawnSettings.SpawnerData> builder,
        List<MobSpawnSettings.SpawnerData> entries,
        String vanillaId
    ) {
        EntityType<?> type = BuiltInRegistries.ENTITY_TYPE.getValue(
            Identifier.fromNamespaceAndPath("minecraft", vanillaId)
        );
        if (type == null || entries.stream().anyMatch(entry -> entry.type() == type)) return;
        builder.add(new MobSpawnSettings.SpawnerData(type, ConstantInt.of(1)), 1);
    }

    private static boolean isVanilla(EntityType<?> type, String id) {
        return Identifier.fromNamespaceAndPath("minecraft", id).equals(BuiltInRegistries.ENTITY_TYPE.getKey(type));
    }

    private ChristmasNaturalSpawnerMixin() {}
}
