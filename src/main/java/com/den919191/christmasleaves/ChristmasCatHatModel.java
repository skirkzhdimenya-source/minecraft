package com.den919191.christmasleaves;

import net.minecraft.client.model.Model;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.entity.state.CatRenderState;
import net.minecraft.client.renderer.rendertype.RenderTypes;

public final class ChristmasCatHatModel extends Model<CatRenderState> {
    private boolean freshAnimationsHead;

    public ChristmasCatHatModel() {
        super(ChristmasCatHatModelData.createRoot(), RenderTypes::entityCutout);
    }

    public void setFreshAnimationsHead(boolean value) {
        this.freshAnimationsHead = value;
    }

    @Override
    public void setupAnim(CatRenderState state) {
        super.setupAnim(state);
        ModelPart hat = this.root().getChild("hat");
        if (this.freshAnimationsHead) {
            hat.setPos(0.0F, 9.0F, 8.0F);
        } else if (state.isBaby) {
            hat.setPos(0.0F, 8.0F, 8.625F);
        } else {
            hat.setPos(0.0F, 9.0F, 9.0F);
        }
    }
}
