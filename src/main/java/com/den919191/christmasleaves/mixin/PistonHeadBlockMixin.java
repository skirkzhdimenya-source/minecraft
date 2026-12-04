package com.den919191.christmasleaves.mixin;

import com.den919191.christmasleaves.ModBlocks;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.DirectionalBlock;
import net.minecraft.world.level.block.piston.PistonHeadBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.PistonType;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(PistonHeadBlock.class)
public abstract class PistonHeadBlockMixin {
    @Inject(method = "isFittingBase", at = @At("RETURN"), cancellable = true)
    private void christmasCollection$allowChristmasStickyPiston(
        BlockState armState,
        BlockState potentialBase,
        CallbackInfoReturnable<Boolean> cir
    ) {
        if (cir.getReturnValueZ()) return;

        Block christmasStickyPiston = ModBlocks.getChristmasBlock("sticky_piston");
        if (christmasStickyPiston == null || !potentialBase.is(christmasStickyPiston)) return;
        if (armState.getValue(PistonHeadBlock.TYPE) != PistonType.STICKY) return;
        if (!potentialBase.getValue(BlockStateProperties.EXTENDED)) return;
        if (potentialBase.getValue(DirectionalBlock.FACING) != armState.getValue(DirectionalBlock.FACING)) return;

        cir.setReturnValue(true);
    }
}
