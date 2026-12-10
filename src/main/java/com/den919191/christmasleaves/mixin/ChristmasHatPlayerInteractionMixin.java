package com.den919191.christmasleaves.mixin;

import com.den919191.christmasleaves.ModItems;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.animal.feline.Cat;
import net.minecraft.world.entity.animal.wolf.Wolf;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.gameevent.GameEvent;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(Player.class)
public abstract class ChristmasHatPlayerInteractionMixin {
    @Inject(
        method = "interactOn(Lnet/minecraft/world/entity/Entity;Lnet/minecraft/world/InteractionHand;Lnet/minecraft/world/phys/Vec3;)Lnet/minecraft/world/InteractionResult;",
        at = @At("HEAD"),
        cancellable = true
    )
    private void christmas$equipHatBeforeCatOrWolfInteraction(
        Entity entity,
        InteractionHand hand,
        Vec3 location,
        CallbackInfoReturnable<InteractionResult> cir
    ) {
        Player player = (Player) (Object) this;
        if (player.isSpectator() || player.isShiftKeyDown()
            || !(entity instanceof LivingEntity target)
            || (!(target instanceof Cat) && !(target instanceof Wolf))) {
            return;
        }

        ItemStack heldStack = player.getItemInHand(hand);
        if (!heldStack.is(ModItems.CHRISTMAS_HAT)) {
            return;
        }

        ItemStack interactionStack = player.hasInfiniteMaterials() ? heldStack.copy() : heldStack;
        InteractionResult result = interactionStack.interactLivingEntity(player, target, hand);
        if (result.consumesAction()) {
            player.level().gameEvent(GameEvent.ENTITY_INTERACT, entity.position(), GameEvent.Context.of(player));
            if (interactionStack.isEmpty() && !player.hasInfiniteMaterials()) {
                player.setItemInHand(hand, ItemStack.EMPTY);
            }
            cir.setReturnValue(result);
        }
    }
}
