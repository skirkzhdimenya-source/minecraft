package com.den919191.christmasleaves.mixin;

import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.ItemStackTemplate;
import net.minecraft.world.item.crafting.CraftingInput;
import net.minecraft.world.item.crafting.ShapelessRecipe;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(ShapelessRecipe.class)
public abstract class ShapelessRecipeMixin {
    @Shadow
    @Final
    private ItemStackTemplate result;

    @Inject(method = "assemble", at = @At("HEAD"), cancellable = true)
    private void christmas$preserveTransmutedComponents(
        CraftingInput input,
        CallbackInfoReturnable<ItemStack> cir
    ) {
        ShapelessRecipe recipe = (ShapelessRecipe) (Object) this;
        if (!recipe.group().startsWith("christmas_leaves:transmute_")) return;

        ItemStackTemplate template = this.result;
        if (template == null) return;

        ItemStack source = ItemStack.EMPTY;
        for (ItemStack stack : input.items()) {
            if (stack.isEmpty()) continue;
            if (!source.isEmpty()) return;
            source = stack;
        }
        if (source.isEmpty()) return;

        Item target = template.item().value();
        cir.setReturnValue(source.transmuteCopy(target, 1));
    }
}
