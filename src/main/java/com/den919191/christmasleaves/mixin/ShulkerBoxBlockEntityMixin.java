package com.den919191.christmasleaves.mixin;

import com.den919191.christmasleaves.ModBlocks;
import net.minecraft.network.chat.Component;
import net.minecraft.world.level.block.entity.ShulkerBoxBlockEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(ShulkerBoxBlockEntity.class)
public abstract class ShulkerBoxBlockEntityMixin {
    @Inject(method = "getDefaultName", at = @At("HEAD"), cancellable = true)
    private void christmasCollection$useGiftName(CallbackInfoReturnable<Component> cir) {
        ShulkerBoxBlockEntity blockEntity = (ShulkerBoxBlockEntity) (Object) this;
        if (ModBlocks.isChristmasShulkerBox(blockEntity.getBlockState().getBlock())) {
            cir.setReturnValue(Component.translatable("container.christmas_leaves.gift"));
        }
    }
}
