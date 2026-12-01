package com.den919191.christmasleaves;

import com.mojang.serialization.MapCodec;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.CraftingInput;
import net.minecraft.world.item.crafting.CustomRecipe;
import net.minecraft.world.item.crafting.RecipeSerializer;
import net.minecraft.world.level.Level;

public final class ChristmasTransmuteRecipe extends CustomRecipe {
    public static final ChristmasTransmuteRecipe INSTANCE = new ChristmasTransmuteRecipe();
    public static final MapCodec<ChristmasTransmuteRecipe> CODEC = MapCodec.unit(INSTANCE);
    public static final StreamCodec<RegistryFriendlyByteBuf, ChristmasTransmuteRecipe> STREAM_CODEC = StreamCodec.unit(INSTANCE);
    public static final RecipeSerializer<ChristmasTransmuteRecipe> SERIALIZER = new RecipeSerializer<>(CODEC, STREAM_CODEC);

    @Override
    public boolean matches(CraftingInput input, Level level) {
        ItemStack ingredient = getIngredient(input);
        return !ingredient.isEmpty() && ModTransmute.canTransmute(ingredient);
    }

    @Override
    public ItemStack assemble(CraftingInput input) {
        ItemStack ingredient = getIngredient(input);
        if (ingredient.isEmpty()) return ItemStack.EMPTY;
        Item counterpart = ModTransmute.getCounterpart(ingredient.getItem());
        if (counterpart == null) return ItemStack.EMPTY;
        return ingredient.transmuteCopy(counterpart, 1);
    }

    private static ItemStack getIngredient(CraftingInput input) {
        ItemStack found = ItemStack.EMPTY;
        for (ItemStack stack : input.items()) {
            if (stack.isEmpty()) continue;
            if (!found.isEmpty()) return ItemStack.EMPTY;
            found = stack;
        }
        return found;
    }

    @Override
    public RecipeSerializer<? extends CustomRecipe> getSerializer() {
        return SERIALIZER;
    }
}
