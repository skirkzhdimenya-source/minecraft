package com.den919191.christmasleaves;

import net.minecraft.client.model.Model;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.entity.state.CatRenderState;
import net.minecraft.client.renderer.rendertype.RenderTypes;

public final class ChristmasCatHatModel extends Model<CatRenderState> {
    private boolean freshAnimationsHead;
    private final boolean baby;

    public ChristmasCatHatModel() {
        this(false);
    }

    public ChristmasCatHatModel(boolean baby) {
        super(
            baby ? ChristmasCatHatModelData.createBabyRoot() : ChristmasCatHatModelData.createRoot(),
            RenderTypes::entityCutout
        );
        this.baby = baby;
    }

    public void setFreshAnimationsHead(boolean value) {
        this.freshAnimationsHead = value;
    }

    @Override
    public void setupAnim(CatRenderState state) {
        super.setupAnim(state);
        ModelPart hat = this.root().getChild("hat");
        if (this.baby) {
            return;
        }
        if (this.freshAnimationsHead) {
            hat.setPos(0.0F, 9.0F, 8.0F);
        } else {
            hat.setPos(0.0F, 9.0F, 9.0F);
        }
    }
}
