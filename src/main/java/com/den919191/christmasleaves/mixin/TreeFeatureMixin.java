package com.den919191.christmasleaves.mixin;

import com.den919191.christmasleaves.TreeFoliageReplacement;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.feature.TreeFeature;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyVariable;

@Mixin(TreeFeature.class)
public abstract class TreeFeatureMixin {
    @ModifyVariable(method = "setBlock", at = @At("HEAD"), argsOnly = true, ordinal = 0)
    private BlockState christmasCollection$replaceLeaves(BlockState state) {
        return TreeFoliageReplacement.replaceLeaves(state);
    }
}
