package com.den919191.christmasleaves;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.level.block.Blocks;

import java.util.Set;

public final class ChristmasMobSpawns {
    private static final Set<String> WINTER_BIOMES = Set.of(
        "snowy_plains", "ice_spikes", "snowy_taiga", "grove", "snowy_slopes",
        "frozen_peaks", "jagged_peaks", "frozen_river", "snowy_beach",
        "frozen_ocean", "deep_frozen_ocean"
    );

    public static boolean isWinterBiome(ServerLevelAccessor level, BlockPos pos) {
        Identifier biomeId = BuiltInRegistries.BIOME.getKey(level.getBiome(pos).value());
        return biomeId != null && "minecraft".equals(biomeId.getNamespace())
            && WINTER_BIOMES.contains(biomeId.getPath());
    }

    public static boolean isSwampBiome(ServerLevelAccessor level, BlockPos pos) {
        Identifier biomeId = BuiltInRegistries.BIOME.getKey(level.getBiome(pos).value());
        return biomeId != null && "minecraft".equals(biomeId.getNamespace())
            && "swamp".equals(biomeId.getPath());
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
                || !level.getBlockState(middle.relative(axis.getOpposite())).is(Blocks.IRON_BLOCK)) {
                continue;
            }
            if (level.getBlockState(bottom.relative(axis)).is(Blocks.SNOW_BLOCK)
                || level.getBlockState(bottom.relative(axis.getOpposite())).is(Blocks.SNOW_BLOCK)) {
                return axis;
            }
        }
        return null;
    }

    private ChristmasMobSpawns() {}
}
