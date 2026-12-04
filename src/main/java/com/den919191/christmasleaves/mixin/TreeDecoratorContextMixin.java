package com.den919191.christmasleaves.mixin;

import com.den919191.christmasleaves.TreeFoliageReplacement;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.feature.treedecorators.TreeDecorator;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

@Mixin(TreeDecorator.Context.class)
public abstract class TreeDecoratorContextMixin {
    @ModifyArg(
        method = "setBlock",
        at = @At(
            value = "INVOKE",
            target = "Ljava/util/function/BiConsumer;accept(Ljava/lang/Object;Ljava/lang/Object;)V"
        ),
        index = 1
    )
    private Object christmasCollection$replaceTreeDecorationVines(Object state) {
        return state instanceof BlockState blockState
            ? TreeFoliageReplacement.replaceTreeDecoration(blockState)
            : state;
    }
}
