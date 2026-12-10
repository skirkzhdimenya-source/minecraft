package com.den919191.christmasleaves;

import net.minecraft.client.model.Model;
import net.minecraft.client.renderer.entity.state.WolfRenderState;
import net.minecraft.client.renderer.rendertype.RenderTypes;

public final class ChristmasWolfHatModel extends Model<WolfRenderState> {
    public ChristmasWolfHatModel(boolean baby) {
        super(
            baby ? ChristmasWolfHatModelData.createBabyRoot() : ChristmasWolfHatModelData.createRoot(),
            RenderTypes::entityCutout
        );
    }

    @Override
    public void setupAnim(WolfRenderState state) {
        super.setupAnim(state);
    }
}
