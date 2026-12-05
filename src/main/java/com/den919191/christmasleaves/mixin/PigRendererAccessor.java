package com.den919191.christmasleaves.mixin;

import java.util.Map;

import net.minecraft.client.model.AdultAndBabyModelPair;
import net.minecraft.client.model.animal.pig.PigModel;
import net.minecraft.client.renderer.entity.PigRenderer;
import net.minecraft.world.entity.animal.pig.PigVariant;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Mutable;
import org.spongepowered.asm.mixin.gen.Accessor;

@Mixin(PigRenderer.class)
public interface PigRendererAccessor {
    @Mutable
    @Accessor("models")
    void christmas$setModels(Map<PigVariant.ModelType, AdultAndBabyModelPair<PigModel>> models);
}
