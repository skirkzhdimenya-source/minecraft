package com.den919191.christmasleaves;

import net.minecraft.core.component.DataComponents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.animal.feline.Cat;
import net.minecraft.world.entity.animal.wolf.Wolf;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.equipment.Equippable;

public final class ChristmasHatItem extends Item {
    public ChristmasHatItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResult interactLivingEntity(
        ItemStack stack,
        Player player,
        LivingEntity target,
        InteractionHand hand
    ) {
        if (player.isShiftKeyDown() || player.isSpectator()
            || (!(target instanceof Cat) && !(target instanceof Wolf))) {
            return InteractionResult.PASS;
        }

        Equippable equippable = stack.get(DataComponents.EQUIPPABLE);
        if (equippable == null) {
            return InteractionResult.PASS;
        }
        return equippable.equipOnTarget(player, target, stack);
    }
}
