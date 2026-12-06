package com.den919191.christmasleaves;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.block.Blocks;

import java.util.Set;

public final class ChristmasMobSpawns {
    public static final int DEFAULT_CHRISTMAS_CHANCE_PERCENT = 50;
    public static final int COLD_BIOME_CHRISTMAS_CHANCE_PERCENT = 70;

    private static final Set<String> WINTER_BIOMES = Set.of(
        "snowy_plains", "ice_spikes", "snowy_taiga", "grove", "snowy_slopes",
        "frozen_peaks", "jagged_peaks", "frozen_river", "snowy_beach",
        "frozen_ocean", "deep_frozen_ocean"
    );

    public static boolean isWinterBiome(ServerLevelAccessor level, BlockPos pos) {
        for (String biomeId : WINTER_BIOMES) {
            if (level.getBiome(pos).is(biomeKey(biomeId))) return true;
        }
        return false;
    }

    public static boolean isSwampBiome(ServerLevelAccessor level, BlockPos pos) {
        return level.getBiome(pos).is(biomeKey("swamp"));
    }

    private static ResourceKey<Biome> biomeKey(String path) {
        return ResourceKey.create(
            Registries.BIOME, Identifier.fromNamespaceAndPath("minecraft", path)
        );
    }

    public static boolean rollSpawnChance(RandomSource random, int chancePercent) {
        return chancePercent >= 100 || (chancePercent > 0 && random.nextInt(100) < chancePercent);
    }

    public static Direction snowGolemPatternAxis(LevelReader level, BlockPos pumpkinPos) {
        if (!level.getBlockState(pumpkinPos).is(Blocks.CARVED_PUMPKIN)
            && !level.getBlockState(pumpkinPos).is(Blocks.JACK_O_LANTERN)) return null;

        BlockPos middle = pumpkinPos.below();
        BlockPos bottom = pumpkinPos.below(2);
        if (!level.getBlockState(middle).is(Blocks.IRON_BLOCK)
            || !level.getBlockState(bottom).is(Blocks.IRON_BLOCK)) return null;

        for (Direction axis : new Direction[] {Direction.NORTH, Direction.EAST}) {
            if (!level.getBlockState(middle.relative(axis)).is(Blocks.IRON_BLOCK)
                || !level.getBlockState(middle.relative(axis.getOpposite())).is(Blocks.IRON_BLOCK)) continue;
            if (level.getBlockState(bottom.relative(axis)).is(Blocks.SNOW_BLOCK)
                || level.getBlockState(bottom.relative(axis.getOpposite())).is(Blocks.SNOW_BLOCK)) return axis;
        }
        return null;
    }

    private ChristmasMobSpawns() {}
}
