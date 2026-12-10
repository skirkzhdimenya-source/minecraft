package com.den919191.christmasleaves;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;

import com.mojang.blaze3d.vertex.PoseStack;
import com.den919191.christmasleaves.ChristmasWolfRenderStateAccess;
import com.den919191.christmasleaves.mixin.ChristmasModelPartAccessor;
import net.minecraft.client.model.animal.wolf.WolfModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.WolfRenderer;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.entity.state.WolfRenderState;
import net.minecraft.resources.Identifier;

public final class ChristmasWolfHatRenderLayer extends RenderLayer<WolfRenderState, WolfModel> {
    private static final Identifier TEXTURE = ChristmasLeaves.id(
        "textures/entity/accessories/christmas_hat.png"
    );

    private final ChristmasWolfHatModel adultHatModel = new ChristmasWolfHatModel(false);
    private final ChristmasWolfHatModel puppyHatModel = new ChristmasWolfHatModel(true);

    public ChristmasWolfHatRenderLayer(WolfRenderer renderer) {
        super(renderer);
    }

    @Override
    public void submit(
        PoseStack poseStack,
        SubmitNodeCollector submitNodeCollector,
        int lightCoords,
        WolfRenderState state,
        float yRot,
        float xRot
    ) {
        if (!((ChristmasWolfRenderStateAccess) state).christmas$hasHat() || state.isInvisible) {
            return;
        }

        poseStack.pushPose();
        ModelPart root = getParentModel().root();
        root.translateAndRotate(poseStack);
        List<ModelPart> headPath = findHeadPath(root);
        if (headPath.isEmpty()) {
            poseStack.popPose();
            return;
        }
        for (int index = 1; index < headPath.size(); index++) {
            headPath.get(index).translateAndRotate(poseStack);
        }

        ChristmasWolfHatModel hatModel = state.isBaby ? this.puppyHatModel : this.adultHatModel;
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

    private static List<ModelPart> findHeadPath(ModelPart root) {
        for (String target : List.of("EMF_head2", "EMF_head", "head2", "head", "real_head")) {
            List<ModelPart> path = new ArrayList<>();
            path.add(root);
            if (findHeadPath(root, target, path)) {
                return path;
            }
        }
        return List.of();
    }

    private static boolean findHeadPath(ModelPart part, String target, List<ModelPart> path) {
        Map<String, ModelPart> children =
            ((ChristmasModelPartAccessor) (Object) part).christmas$getChildren();
        for (Map.Entry<String, ModelPart> entry : children.entrySet()) {
            ModelPart child = entry.getValue();
            path.add(child);
            if (entry.getKey().equals(target) || entry.getKey().startsWith(target + "_")) {
                return true;
            }
            if (findHeadPath(child, target, path)) {
                return true;
            }
            path.remove(path.size() - 1);
        }
        return false;
    }
}
