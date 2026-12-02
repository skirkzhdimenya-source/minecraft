package com.den919191.christmasleaves.mixin;

import com.den919191.christmasleaves.ModTransmute;
import net.minecraft.core.Holder;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.CraftingInput;
import net.minecraft.world.item.crafting.TransmuteRecipe;
import net.minecraft.world.item.crafting.TransmuteResult;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(TransmuteRecipe.class)
public abstract class TransmuteRecipeMixin {
    @Shadow
    @Final
    private TransmuteResult result;

    @Inject(method = "assemble", at = @At("HEAD"), cancellable = true)
    private void christmas$keepDyeingChristmasItems(
        CraftingInput input,
        CallbackInfoReturnable<ItemStack> cir
    ) {
        if (this.result == null) return;

        ItemStack source = ItemStack.EMPTY;
        for (ItemStack stack : input.items()) {
            if (stack.isEmpty() || !ModTransmute.isChristmasCopy(stack.getItem())) continue;
            if (!source.isEmpty()) return;
            source = stack;
        }
        if (source.isEmpty()) return;

        Item vanillaTarget = this.result.item().map(Holder::value).orElse(null);
        if (vanillaTarget == null) return;

        Item christmasTarget = ModTransmute.getDyeCounterpart(vanillaTarget);
        if (christmasTarget == null) return;

        cir.setReturnValue(source.transmuteCopy(christmasTarget, this.result.count()));
    }
}
