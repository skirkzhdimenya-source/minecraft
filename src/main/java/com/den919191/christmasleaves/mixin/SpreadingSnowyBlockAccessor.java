package com.den919191.christmasleaves.mixin;

import net.minecraft.resources.ResourceKey;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SpreadingSnowyBlock;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Mutable;
import org.spongepowered.asm.mixin.gen.Accessor;

@Mixin(SpreadingSnowyBlock.class)
public interface SpreadingSnowyBlockAccessor {
    @Mutable
    @Accessor("baseBlock")
    void christmas$setBaseBlock(ResourceKey<Block> baseBlock);
}
