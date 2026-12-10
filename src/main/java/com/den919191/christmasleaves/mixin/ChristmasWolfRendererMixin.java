package com.den919191.christmasleaves.mixin;

import com.den919191.christmasleaves.ChristmasWolfRenderStateAccess;
import com.den919191.christmasleaves.ModItems;
import net.minecraft.client.renderer.entity.WolfRenderer;
import net.minecraft.client.renderer.entity.state.WolfRenderState;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.animal.wolf.Wolf;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(WolfRenderer.class)
public abstract class ChristmasWolfRendererMixin {
    @Inject(method = "extractRenderState", at = @At("TAIL"))
    private void christmas$extractHat(Wolf wolf, WolfRenderState state, float partialTicks, CallbackInfo ci) {
        boolean hasHat = wolf.getItemBySlot(EquipmentSlot.HEAD).is(ModItems.CHRISTMAS_HAT);
        ((ChristmasWolfRenderStateAccess) state).christmas$setHasHat(hasHat);
    }
}
