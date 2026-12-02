package com.den919191.christmasleaves.mixin;

import com.den919191.christmasleaves.TreeFoliageReplacement;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.SaplingBlock;
import net.minecraft.world.level.block.grower.TreeGrower;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.ChunkGenerator;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

@Mixin(SaplingBlock.class)
public abstract class SaplingBlockMixin {
    @Redirect(
        method = "advanceTree",
        at = @At(
            value = "INVOKE",
            target = "Lnet/minecraft/world/level/block/grower/TreeGrower;growTree(Lnet/minecraft/server/level/ServerLevel;Lnet/minecraft/world/level/chunk/ChunkGenerator;Lnet/minecraft/core/BlockPos;Lnet/minecraft/world/level/block/state/BlockState;Lnet/minecraft/util/RandomSource;)Z"
        )
    )
    private boolean christmasCollection$growWithCustomFoliage(
        TreeGrower treeGrower,
        ServerLevel level,
        ChunkGenerator generator,
        BlockPos pos,
        BlockState state,
        RandomSource random
    ) {
        TreeFoliageReplacement.begin(state);
        try {
            return treeGrower.growTree(level, generator, pos, state, random);
        } finally {
            TreeFoliageReplacement.end();
        }
    }
}
