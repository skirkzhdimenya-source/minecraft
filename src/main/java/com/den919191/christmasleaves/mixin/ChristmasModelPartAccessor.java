package com.den919191.christmasleaves.mixin;

import java.util.List;
import java.util.Map;

import net.minecraft.client.model.geom.ModelPart;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Mutable;
import org.spongepowered.asm.mixin.gen.Accessor;

@Mixin(ModelPart.class)
public interface ChristmasModelPartAccessor {
    @Accessor("children")
    Map<String, ModelPart> christmas$getChildren();

    @Accessor("cubes")
    List<ModelPart.Cube> christmas$getCubes();

    @Mutable
    @Accessor("cubes")
    void christmas$setCubes(List<ModelPart.Cube> cubes);
}
