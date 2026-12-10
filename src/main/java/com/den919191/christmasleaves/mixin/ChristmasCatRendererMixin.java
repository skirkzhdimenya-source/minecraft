package com.den919191.christmasleaves.mixin;

import com.den919191.christmasleaves.ChristmasCatRenderStateAccess;
import com.den919191.christmasleaves.ModItems;
import net.minecraft.client.renderer.entity.CatRenderer;
import net.minecraft.client.renderer.entity.state.CatRenderState;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.animal.feline.Cat;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(CatRenderer.class)
public abstract class ChristmasCatRendererMixin {
    @Inject(method = "extractRenderState", at = @At("TAIL"))
    private void christmas$extractHat(Cat cat, CatRenderState state, float partialTicks, CallbackInfo ci) {
        boolean hasHat = cat.getItemBySlot(EquipmentSlot.HEAD).is(ModItems.CHRISTMAS_HAT);
        ((ChristmasCatRenderStateAccess) state).christmas$setHasHat(hasHat);
    }
}
