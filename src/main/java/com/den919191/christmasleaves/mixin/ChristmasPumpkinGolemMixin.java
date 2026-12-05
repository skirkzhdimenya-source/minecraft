package com.den919191.christmasleaves.mixin;

import com.den919191.christmasleaves.ChristmasMobSpawns;
import com.den919191.christmasleaves.ModChristmasMobs;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.animal.golem.IronGolem;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.CarvedPumpkinBlock;
import net.minecraft.world.level.block.Blocks;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(CarvedPumpkinBlock.class)
public abstract class ChristmasPumpkinGolemMixin {
    @Inject(method = "canSpawnGolem", at = @At("RETURN"), cancellable = true)
    private void christmas$allowSnowSidePattern(
        net.minecraft.world.level.LevelReader level,
        BlockPos topPos,
        CallbackInfoReturnable<Boolean> cir
    ) {
        if (ChristmasMobSpawns.snowGolemPatternAxis(level, topPos) != null) cir.setReturnValue(true);
    }

    @Inject(method = "trySpawnGolem", at = @At("HEAD"), cancellable = true)
    private void christmas$spawnSnowSideGolem(Level level, BlockPos topPos, CallbackInfo ci) {
        Direction axis = ChristmasMobSpawns.snowGolemPatternAxis(level, topPos);
        if (axis == null || level.isClientSide()) return;

        BlockPos middle = topPos.below();
        BlockPos bottom = topPos.below(2);
        IronGolem golem = ModChristmasMobs.IRON_GOLEM.create(level, EntitySpawnReason.TRIGGERED);
        if (golem == null) return;

        BlockPos leftSnow = bottom.relative(axis);
        BlockPos rightSnow = bottom.relative(axis.getOpposite());
        level.destroyBlock(topPos, false);
        level.destroyBlock(middle, false);
        level.destroyBlock(middle.relative(axis), false);
        level.destroyBlock(middle.relative(axis.getOpposite()), false);
        level.destroyBlock(bottom, false);
        if (level.getBlockState(leftSnow).is(Blocks.SNOW_BLOCK)) level.destroyBlock(leftSnow, false);
        if (level.getBlockState(rightSnow).is(Blocks.SNOW_BLOCK)) level.destroyBlock(rightSnow, false);

        golem.setPos(bottom.getX() + 0.5D, bottom.getY(), bottom.getZ() + 0.5D);
        golem.setYRot(level.getRandom().nextFloat() * 360.0F);
        golem.setXRot(0.0F);
        level.addFreshEntity(golem);
        ci.cancel();
    }
}
