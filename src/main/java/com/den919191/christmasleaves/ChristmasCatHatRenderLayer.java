package com.den919191.christmasleaves;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;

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

    private final ChristmasCatHatModel hatModel = new ChristmasCatHatModel();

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

        ModelPart body = root.getChild("body");
        body.translateAndRotate(poseStack);

        List<ModelPart> headPath = new ArrayList<>();
        boolean freshAnimationsHead = findChildPath(body, "head2", headPath);
        if (freshAnimationsHead) {
            for (ModelPart part : headPath) {
                part.translateAndRotate(poseStack);
            }
        } else {
            root.getChild("head").translateAndRotate(poseStack);
        }

        this.hatModel.setFreshAnimationsHead(freshAnimationsHead);
        if (!state.isBaby) {
            poseStack.scale(0.8F, 0.8F, 0.8F);
        }

        renderColoredCutoutModel(
            this.hatModel,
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

    private static boolean findChildPath(ModelPart parent, String target, List<ModelPart> path) {
        for (Map.Entry<String, ModelPart> entry : parent.children.entrySet()) {
            ModelPart child = entry.getValue();
            path.add(child);
            if (entry.getKey().equals(target) || findChildPath(child, target, path)) {
                return true;
            }
            path.remove(path.size() - 1);
        }
        return false;
    }
}
