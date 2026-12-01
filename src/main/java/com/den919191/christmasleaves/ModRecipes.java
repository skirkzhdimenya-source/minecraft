package com.den919191.christmasleaves;

import net.fabricmc.fabric.api.recipe.v1.sync.RecipeSynchronization;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;

public final class ModRecipes {
    public static void initialize() {
        Registry.register(BuiltInRegistries.RECIPE_SERIALIZER, ChristmasLeaves.id("transmute"), ChristmasTransmuteRecipe.SERIALIZER);
        RecipeSynchronization.synchronizeRecipeSerializer(ChristmasTransmuteRecipe.SERIALIZER);
    }

    private ModRecipes() {
    }
}
