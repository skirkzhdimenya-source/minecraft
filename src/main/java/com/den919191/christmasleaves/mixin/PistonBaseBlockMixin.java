package com.den919191.christmasleaves.mixin;

import com.den919191.christmasleaves.ModBlocks;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.piston.PistonBaseBlock;
import net.minecraft.world.level.block.piston.PistonHeadBlock;
import org.objectweb.asm.Opcodes;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

@Mixin(PistonBaseBlock.class)
public abstract class PistonBaseBlockMixin {
    @Redirect(
        method = "moveBlocks",
        at = @At(
            value = "FIELD",
            target = "Lnet/minecraft/world/level/block/Blocks;PISTON_HEAD:Lnet/minecraft/world/level/block/piston/PistonHeadBlock;",
            opcode = Opcodes.GETSTATIC
        )
    )
    private PistonHeadBlock christmasCollection$useChristmasHeadForChristmasBase() {
        if ((Object) this == ModBlocks.getChristmasBlock("sticky_piston")) {
            return ModBlocks.getChristmasStickyPistonHead();
        }
        return Blocks.PISTON_HEAD;
    }
}
