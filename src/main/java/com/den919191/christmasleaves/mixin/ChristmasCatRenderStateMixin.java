package com.den919191.christmasleaves.mixin;

import com.den919191.christmasleaves.ChristmasCatRenderStateAccess;
import net.minecraft.client.renderer.entity.state.CatRenderState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;

@Mixin(CatRenderState.class)
public abstract class ChristmasCatRenderStateMixin implements ChristmasCatRenderStateAccess {
    @Unique
    private boolean christmas$hasHat;

    @Override
    public boolean christmas$hasHat() {
        return this.christmas$hasHat;
    }

    @Override
    public void christmas$setHasHat(boolean value) {
        this.christmas$hasHat = value;
    }
}
