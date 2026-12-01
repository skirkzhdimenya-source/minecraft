package com.den919191.christmasleaves;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.model.object.chest.ChestModel;
import net.minecraft.client.renderer.MultiblockChestResources;
import net.minecraft.client.renderer.Sheets;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.blockentity.BlockEntityRendererProvider;
import net.minecraft.client.renderer.blockentity.ChestRenderer;
import net.minecraft.client.renderer.blockentity.state.ChestRenderState;
import net.minecraft.client.renderer.feature.ModelFeatureRenderer;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.resources.model.sprite.SpriteGetter;
import net.minecraft.client.resources.model.sprite.SpriteId;
import net.minecraft.resources.Identifier;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.LidBlockEntity;
import net.minecraft.world.level.block.state.properties.ChestType;
import net.minecraft.world.phys.Vec3;

public final class ChristmasChestRenderer<T extends BlockEntity & LidBlockEntity> extends ChestRenderer<T> {
    private final SpriteGetter sprites;
    private final MultiblockChestResources<ChestModel> models;

    public ChristmasChestRenderer(BlockEntityRendererProvider.Context context) {
        super(context);
        this.sprites = context.sprites();
        this.models = LAYERS.map(layer -> new ChestModel(context.bakeLayer(layer)));
    }

    @Override
    public ChestRenderState createRenderState() {
        return new ChristmasChestRenderState();
    }

    @Override
    public void extractRenderState(
        T blockEntity,
        ChestRenderState state,
        float partialTicks,
        Vec3 cameraPosition,
        ModelFeatureRenderer.CrumblingOverlay breakProgress
    ) {
        super.extractRenderState(blockEntity, state, partialTicks, cameraPosition, breakProgress);
        if (state instanceof ChristmasChestRenderState christmasState) {
            christmasState.texture = ModBlocks.getChristmasChestTexture(blockEntity.getBlockState().getBlock());
        }
    }

    @Override
    public void submit(
        ChestRenderState state,
        PoseStack poseStack,
        SubmitNodeCollector submitNodeCollector,
        CameraRenderState camera
    ) {
        if (!(state instanceof ChristmasChestRenderState christmasState) || christmasState.texture == null) {
            super.submit(state, poseStack, submitNodeCollector, camera);
            return;
        }

        poseStack.pushPose();
        poseStack.mulPose(ChestRenderer.modelTransformation(state.facing));

        float open = state.open;
        open = 1.0F - open;
        open = 1.0F - open * open * open;

        String texturePath = switch (state.type) {
            case LEFT -> christmasState.texture.getPath() + "_left";
            case RIGHT -> christmasState.texture.getPath() + "_right";
            case SINGLE -> christmasState.texture.getPath();
        };
        Identifier texture = Identifier.fromNamespaceAndPath(
            christmasState.texture.getNamespace(),
            texturePath
        );
        SpriteId sprite = Sheets.CHEST_MAPPER.apply(texture);
        ChestModel model = this.models.select(state.type);

        submitNodeCollector.submitModel(
            model,
            open,
            poseStack,
            state.lightCoords,
            OverlayTexture.NO_OVERLAY,
            -1,
            sprite,
            this.sprites,
            0
        );

        if (state.breakProgress != null) {
            submitNodeCollector.order(1).submitCrumblingOverlay(
                model,
                open,
                poseStack,
                sprite.renderType(model.renderType()),
                state.lightCoords,
                OverlayTexture.NO_OVERLAY,
                -1,
                state.breakProgress
            );
        }

        poseStack.popPose();
    }

    private static final class ChristmasChestRenderState extends ChestRenderState {
        private Identifier texture;
    }
}
