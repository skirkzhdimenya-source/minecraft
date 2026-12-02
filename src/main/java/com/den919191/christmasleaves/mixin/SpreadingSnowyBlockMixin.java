package com.den919191.christmasleaves.mixin;

import com.den919191.christmasleaves.ModBlocks;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.SnowLayerBlock;
import net.minecraft.world.level.block.SnowyBlock;
import net.minecraft.world.level.block.SpreadingSnowyBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.lighting.LightEngine;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(SpreadingSnowyBlock.class)
public abstract class SpreadingSnowyBlockMixin {
    @Inject(method = "randomTick", at = @At("HEAD"), cancellable = true)
    private void christmas$spreadAcrossBothDirtVariants(
        BlockState state,
        ServerLevel level,
        BlockPos pos,
        RandomSource random,
        CallbackInfo ci
    ) {
        Block self = (Block) (Object) this;
        Block christmasGrass = ModBlocks.getChristmasBlock("grass_block");
        Block christmasMycelium = ModBlocks.getChristmasBlock("mycelium");
        boolean christmasVariant = self == christmasGrass || self == christmasMycelium;

        if (self != Blocks.GRASS_BLOCK && self != Blocks.MYCELIUM && !christmasVariant) {
            return;
        }

        Block christmasDirt = ModBlocks.getChristmasBlock("dirt");
        Block fallbackDirt = christmasVariant && christmasDirt != null
            ? christmasDirt
            : Blocks.DIRT;

        if (!christmas$canStayAlive(state, level, pos)) {
            level.setBlockAndUpdate(pos, fallbackDirt.defaultBlockState());
            ci.cancel();
            return;
        }

        if (level.getMaxLocalRawBrightness(pos.above()) >= 9) {
            BlockState defaultBlockState = state.getBlock().defaultBlockState();

            for (int i = 0; i < 4; i++) {
                BlockPos testPos = pos.offset(
                    random.nextInt(3) - 1,
                    random.nextInt(5) - 3,
                    random.nextInt(3) - 1
                );
                Block ground = level.getBlockState(testPos).getBlock();
                boolean validGround = ground == Blocks.DIRT
                    || (christmasDirt != null && ground == christmasDirt);

                if (validGround && christmas$canPropagate(defaultBlockState, level, testPos)) {
                    BlockState aboveState = level.getBlockState(testPos.above());
                    level.setBlockAndUpdate(
                        testPos,
                        defaultBlockState.setValue(SnowyBlock.SNOWY, aboveState.is(BlockTags.SNOW))
                    );
                }
            }
        }

        ci.cancel();
    }

    private static boolean christmas$canStayAlive(BlockState state, LevelReader level, BlockPos pos) {
        BlockPos above = pos.above();
        BlockState aboveState = level.getBlockState(above);

        if (aboveState.is(Blocks.SNOW) && aboveState.getValue(SnowLayerBlock.LAYERS) == 1) {
            return true;
        }

        if (aboveState.getFluidState().isFull()) {
            return false;
        }

        int lightDampeningTopFace = LightEngine.getLightDampeningInto(
            state,
            aboveState,
            Direction.UP,
            aboveState.getLightDampening()
        );
        return lightDampeningTopFace < 15;
    }

    private static boolean christmas$canPropagate(BlockState state, LevelReader level, BlockPos pos) {
        BlockPos above = pos.above();
        return christmas$canStayAlive(state, level, pos)
            && !level.getFluidState(above).is(FluidTags.WATER);
    }
}
