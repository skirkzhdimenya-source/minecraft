package com.den919191.christmasleaves.mixin;

import com.den919191.christmasleaves.ChristmasMobSpawns;
import com.den919191.christmasleaves.ModChristmasMobs;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.util.random.WeightedList;
import net.minecraft.util.valueproviders.ConstantInt;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.level.NaturalSpawner;
import net.minecraft.world.level.biome.MobSpawnSettings;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.StructureManager;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

import java.util.List;
import java.util.Optional;

@Mixin(NaturalSpawner.class)
public abstract class ChristmasNaturalSpawnerMixin {
    @Inject(method = "mobsAt", at = @At("RETURN"), cancellable = true)
    private static void christmas$addWinterAndSwampCandidates(
        ServerLevel level,
        StructureManager structureManager,
        ChunkGenerator generator,
        MobCategory category,
        BlockPos pos,
        CallbackInfoReturnable<WeightedList<MobSpawnSettings.SpawnerData>> cir
    ) {
        boolean winter = ChristmasMobSpawns.isWinterBiome(level, pos);
        boolean swamp = ChristmasMobSpawns.isSwampBiome(level, pos);
        if (!winter && !swamp) return;

        WeightedList<MobSpawnSettings.SpawnerData> original = cir.getReturnValue();
        WeightedList.Builder<MobSpawnSettings.SpawnerData> builder = WeightedList.builder();
        builder.addAll(original);
        List<MobSpawnSettings.SpawnerData> entries = original.unwrap().stream()
            .map(weighted -> weighted.value()).toList();
        boolean changed = false;

        if (winter && category == MobCategory.MONSTER) {
            changed |= addIfMissing(builder, entries, "creeper");
            changed |= addIfMissing(builder, entries, "enderman");
            changed |= addIfMissing(builder, entries, "witch");
            changed |= addIfMissing(builder, entries, "shulker");
        }
        if (winter && category == MobCategory.CREATURE) {
            changed |= addIfMissing(builder, entries, "pig");
            changed |= addIfMissing(builder, entries, "bee");
        }
        if (swamp && category == MobCategory.MONSTER) {
            changed |= addIfMissing(builder, entries, "slime");
        }
        if (changed) cir.setReturnValue(builder.build());
    }

    @Inject(method = "getRandomSpawnMobAt", at = @At("RETURN"), cancellable = true)
    private static void christmas$chooseChristmasTypeHalfTheTime(
        ServerLevel level,
        StructureManager structureManager,
        ChunkGenerator generator,
        MobCategory category,
        RandomSource random,
        BlockPos pos,
        CallbackInfoReturnable<Optional<MobSpawnSettings.SpawnerData>> cir
    ) {
        Optional<MobSpawnSettings.SpawnerData> selected = cir.getReturnValue();
        if (selected.isEmpty()) return;

        EntityType<?> baseType = selected.get().type();
        EntityType<?> christmasType = null;
        if (ChristmasMobSpawns.isWinterBiome(level, pos)) {
            if (isVanilla(baseType, "pig")) christmasType = ModChristmasMobs.PIG;
            else if (isVanilla(baseType, "bee")) christmasType = ModChristmasMobs.BEE;
            else if (isVanilla(baseType, "creeper")) christmasType = ModChristmasMobs.CREEPER;
            else if (isVanilla(baseType, "enderman")) christmasType = ModChristmasMobs.ENDERMAN;
            else if (isVanilla(baseType, "witch")) christmasType = ModChristmasMobs.WITCH;
            else if (isVanilla(baseType, "shulker")) christmasType = ModChristmasMobs.SHULKER;
        } else if (ChristmasMobSpawns.isSwampBiome(level, pos) && isVanilla(baseType, "slime")) {
            christmasType = ModChristmasMobs.SLIME;
        }

        if (christmasType != null && random.nextBoolean()) {
            cir.setReturnValue(Optional.of(
                new MobSpawnSettings.SpawnerData(christmasType, selected.get().count())
            ));
        }
    }

    private static boolean addIfMissing(
        WeightedList.Builder<MobSpawnSettings.SpawnerData> builder,
        List<MobSpawnSettings.SpawnerData> entries,
        String vanillaId
    ) {
        EntityType<?> type = BuiltInRegistries.ENTITY_TYPE.getValue(
            Identifier.fromNamespaceAndPath("minecraft", vanillaId)
        );
        if (type == null || entries.stream().anyMatch(entry -> entry.type() == type)) return false;
        builder.add(new MobSpawnSettings.SpawnerData(type, ConstantInt.of(1)), 1);
        return true;
    }

    private static boolean isVanilla(EntityType<?> type, String id) {
        return Identifier.fromNamespaceAndPath("minecraft", id).equals(BuiltInRegistries.ENTITY_TYPE.getKey(type));
    }

    private ChristmasNaturalSpawnerMixin() {}
}
