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
        String vanillaModel = switch (mobName) {
            case "christmas_leaves:pig" -> "pig";
            case "christmas_leaves:creeper", "christmas_leaves:creeper_charge" -> "creeper";
            case "christmas_leaves:iron_golem" -> "iron_golem";
            default -> null;
        };
        if (vanillaModel != null) {
            cir.setReturnValue(getKnownMap(vanillaModel));
        }
    }
}
