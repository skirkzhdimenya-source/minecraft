package com.den919191.christmasleaves;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.Sheets;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderers;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.client.renderer.blockentity.ShulkerBoxRenderer;
import net.minecraft.client.renderer.blockentity.state.ShulkerBoxRenderState;
import net.minecraft.client.renderer.feature.ModelFeatureRenderer;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.resources.model.sprite.SpriteGetter;
import net.minecraft.client.resources.model.sprite.SpriteId;
import net.minecraft.world.level.block.entity.ShulkerBoxBlockEntity;
import net.minecraft.world.phys.Vec3;

public final class ChristmasShulkerBoxRenderer extends ShulkerBoxRenderer {
    private final SpriteGetter sprites;
    private final ChristmasShulkerBoxModel christmasModel = new ChristmasShulkerBoxModel();

    public ChristmasShulkerBoxRenderer(BlockEntityRendererProvider.Context context) {
        super(context);
        this.sprites = context.sprites();
    }

    @Override
    public ShulkerBoxRenderState createRenderState() {
        return new ChristmasShulkerRenderState();
    }

    @Override
    public void extractRenderState(
        ShulkerBoxBlockEntity blockEntity,
        ShulkerBoxRenderState state,
        float partialTicks,
        Vec3 cameraPosition,
        ModelFeatureRenderer.CrumblingOverlay breakProgress
    ) {
        super.extractRenderState(blockEntity, state, partialTicks, cameraPosition, breakProgress);
        if (state instanceof ChristmasShulkerRenderState christmasState) {
            var texture = ModBlocks.getChristmasShulkerTexture(blockEntity.getBlockState().getBlock());
            christmasState.sprite = texture == null ? null : Sheets.SHULKER_MAPPER.apply(texture);
        }
    }

    @Override
    public void submit(
        ShulkerBoxRenderState state,
        PoseStack poseStack,
        SubmitNodeCollector submitNodeCollector,
        CameraRenderState camera
    ) {
        if (!(state instanceof ChristmasShulkerRenderState christmasState) || christmasState.sprite == null) {
            super.submit(state, poseStack, submitNodeCollector, camera);
            return;
        }

        poseStack.pushPose();
        poseStack.mulPose(ShulkerBoxRenderer.modelTransform(state.direction));
        this.christmasModel.setupAnim(state.progress);
        submitNodeCollector.submitModel(
            this.christmasModel,
            state.progress,
            poseStack,
            state.lightCoords,
            OverlayTexture.NO_OVERLAY,
            -1,
            christmasState.sprite,
            this.sprites,
            0
        );
        if (state.breakProgress != null) {
            submitNodeCollector.order(1).submitCrumblingOverlay(
                this.christmasModel,
                state.progress,
                poseStack,
                christmasState.sprite.renderType(this.christmasModel.renderType()),
                state.lightCoords,
                OverlayTexture.NO_OVERLAY,
                -1,
                state.breakProgress
            );
        }
        poseStack.popPose();
    }

    private static final class ChristmasShulkerRenderState extends ShulkerBoxRenderState {
        private SpriteId sprite;
    }
}
