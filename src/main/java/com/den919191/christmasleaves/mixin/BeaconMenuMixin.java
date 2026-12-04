package com.den919191.christmasleaves.mixin;

import java.util.Optional;

import com.den919191.christmasleaves.ModBlocks;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.BeaconMenu;
import net.minecraft.world.inventory.ContainerLevelAccess;
import net.minecraft.world.level.block.Block;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

@Mixin(BeaconMenu.class)
public abstract class BeaconMenuMixin {
    @Shadow
    @Final
    private ContainerLevelAccess access;

    @Inject(method = "stillValid", at = @At("HEAD"), cancellable = true)
    private void christmasCollection$allowChristmasBeacon(
        Player player,
        CallbackInfoReturnable<Boolean> cir
    ) {
        Block christmasBeacon = ModBlocks.getChristmasBlock("beacon");
        if (christmasBeacon == null) return;

        Optional<Boolean> christmasBeaconValidity = this.access.evaluate((level, pos) -> {
            if (!level.getBlockState(pos).is(christmasBeacon)) return null;
            return player.isWithinBlockInteractionRange(pos, 4.0);
        });
        christmasBeaconValidity.ifPresent(cir::setReturnValue);
    }
}
