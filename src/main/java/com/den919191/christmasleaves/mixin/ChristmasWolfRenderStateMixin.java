package com.den919191.christmasleaves.mixin;

import com.den919191.christmasleaves.ChristmasWolfRenderStateAccess;
import net.minecraft.client.renderer.entity.state.WolfRenderState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;

@Mixin(WolfRenderState.class)
public abstract class ChristmasWolfRenderStateMixin implements ChristmasWolfRenderStateAccess {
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
