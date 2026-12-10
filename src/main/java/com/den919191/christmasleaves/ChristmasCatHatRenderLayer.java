package com.den919191.christmasleaves;

import java.util.NoSuchElementException;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.model.animal.feline.AbstractFelineModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.CatRenderer;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.entity.state.CatRenderState;
import net.minecraft.resources.Identifier;

public final class ChristmasCatHatRenderLayer extends RenderLayer<CatRenderState, AbstractFelineModel<CatRenderState>> {
    private static final Identifier TEXTURE = ChristmasLeaves.id(
        "textures/entity/accessories/christmas_hat.png"
    );

    private final ChristmasCatHatModel adultHatModel = new ChristmasCatHatModel(false);
    private final ChristmasCatHatModel babyHatModel = new ChristmasCatHatModel(true);

    public ChristmasCatHatRenderLayer(CatRenderer renderer) {
        super(renderer);
    }

    @Override
    public void submit(
        PoseStack poseStack,
        SubmitNodeCollector submitNodeCollector,
        int lightCoords,
        CatRenderState state,
        float yRot,
        float xRot
    ) {
        if (!((ChristmasCatRenderStateAccess) state).christmas$hasHat() || state.isInvisible) {
            return;
        }

        poseStack.pushPose();
        ModelPart root = getParentModel().root();
        root.translateAndRotate(poseStack);

        boolean freshAnimationsHead = false;
        ModelPart body = root.getChild("body");
        try {
            ModelPart freshBody = body.getChild("EMF_body");
            ModelPart freshHead = freshBody.getChild("EMF_head2");

            body.translateAndRotate(poseStack);
            freshBody.translateAndRotate(poseStack);
            freshHead.translateAndRotate(poseStack);
            freshAnimationsHead = true;
        } catch (NoSuchElementException missingFreshAnimationsHead) {
            root.getChild("head").translateAndRotate(poseStack);
        }

        ChristmasCatHatModel hatModel = state.isBaby ? this.babyHatModel : this.adultHatModel;
        hatModel.setFreshAnimationsHead(freshAnimationsHead);

        renderColoredCutoutModel(
            hatModel,
            TEXTURE,
            poseStack,
            submitNodeCollector,
            lightCoords,
            state,
            -1,
            0
        );
        poseStack.popPose();
    }
}
