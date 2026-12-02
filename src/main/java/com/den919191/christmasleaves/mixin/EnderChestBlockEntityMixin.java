package com.den919191.christmasleaves.mixin;

import com.den919191.christmasleaves.ModBlocks;
import net.minecraft.world.entity.ContainerUser;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.ContainerOpenersCounter;
import net.minecraft.world.level.block.entity.EnderChestBlockEntity;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(EnderChestBlockEntity.class)
public abstract class EnderChestBlockEntityMixin {
    @Shadow
    @Final
    private ContainerOpenersCounter openersCounter;

    @Inject(method = "startOpen", at = @At("TAIL"))
    private void christmas$openCustomEnderChest(ContainerUser user, CallbackInfo ci) {
        christmas$syncCustomEnderChestOpenCount();
    }

    @Inject(method = "stopOpen", at = @At("TAIL"))
    private void christmas$closeCustomEnderChest(ContainerUser user, CallbackInfo ci) {
        christmas$syncCustomEnderChestOpenCount();
    }

    @Unique
    private void christmas$syncCustomEnderChestOpenCount() {
        EnderChestBlockEntity blockEntity = (EnderChestBlockEntity) (Object) this;
        Level level = blockEntity.getLevel();
        if (level == null || level.isClientSide()) {
            return;
        }

        Block block = blockEntity.getBlockState().getBlock();
        if (!ModBlocks.isChristmasEnderChest(block)) {
            return;
        }

        level.blockEvent(
            blockEntity.getBlockPos(),
            block,
            1,
            this.openersCounter.getOpenerCount()
        );
    }
}
