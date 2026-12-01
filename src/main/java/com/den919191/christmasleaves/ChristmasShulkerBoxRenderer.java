package com.den919191.christmasleaves;

import java.util.Map;
import java.util.WeakHashMap;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.Sheets;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.client.renderer.blockentity.ShulkerBoxRenderer;
import net.minecraft.client.renderer.blockentity.state.ShulkerBoxRenderState;
import net.minecraft.client.renderer.feature.ModelFeatureRenderer;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.resources.model.sprite.SpriteId;
import net.minecraft.world.level.block.entity.ShulkerBoxBlockEntity;
import net.minecraft.world.phys.Vec3;

public final class ChristmasShulkerBoxRenderer extends ShulkerBoxRenderer {
    private final Map<ShulkerBoxRenderState, SpriteId> christmasSprites = new WeakHashMap<>();

    public ChristmasShulkerBoxRenderer(BlockEntityRendererProvider.Context context) {
        super(context);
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
        var texture = ModBlocks.getChristmasShulkerTexture(blockEntity.getBlockState().getBlock());
        if (texture == null) {
            christmasSprites.remove(state);
        } else {
            christmasSprites.put(state, Sheets.SHULKER_MAPPER.apply(texture));
        }
    }

    @Override
    public void submit(
        ShulkerBoxRenderState state,
        PoseStack poseStack,
        SubmitNodeCollector submitNodeCollector,
        CameraRenderState camera
    ) {
        SpriteId sprite = christmasSprites.get(state);
        if (sprite == null) {
            super.submit(state, poseStack, submitNodeCollector, camera);
            return;
        }

        poseStack.pushPose();
        poseStack.mulPose(ShulkerBoxRenderer.modelTransform(state.direction));
        super.submit(
            poseStack,
            submitNodeCollector,
            state.lightCoords,
            OverlayTexture.NO_OVERLAY,
            state.progress,
            state.breakProgress,
            sprite,
            0
        );
        poseStack.popPose();
    }
}
