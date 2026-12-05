package com.den919191.christmasleaves.mixin;

import java.util.Map;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Pseudo
@Mixin(targets = "traben.entity_model_features.models.EMFModelMappings", remap = false)
public abstract class ChristmasPigEmfModelMappingMixin {
    @Shadow(remap = false)
    private static Map<String, String> getKnownMap(String mobName) {
        throw new AssertionError();
    }

    @Inject(method = "getKnownMap", at = @At("HEAD"), cancellable = true, remap = false)
    private static void christmas$useVanillaPigCemMapping(String mobName,
            CallbackInfoReturnable<Map<String, String>> cir) {
        if ("christmas_leaves:pig".equals(mobName)) {
            cir.setReturnValue(getKnownMap("pig"));
        }
    }
}
