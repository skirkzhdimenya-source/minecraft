package com.den919191.christmasleaves;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.blockentity.BeaconRenderer;
import net.minecraft.client.renderer.blockentity.state.BeaconRenderState;
import net.minecraft.client.renderer.feature.ModelFeatureRenderer;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.resources.Identifier;
import net.minecraft.world.level.block.entity.BeaconBlockEntity;
import net.minecraft.world.phys.Vec3;

public final class ChristmasBeaconRenderer extends BeaconRenderer<BeaconBlockEntity> {
    private static final Identifier CHRISTMAS_BEAM_TEXTURE =
        ChristmasLeaves.id("textures/entity/beacon_beam.png");

    @Override
    public BeaconRenderState createRenderState() {
        return new ChristmasBeaconRenderState();
    }

    @Override
    public void extractRenderState(
        BeaconBlockEntity blockEntity,
        BeaconRenderState state,
        float partialTicks,
        Vec3 cameraPosition,
        ModelFeatureRenderer.CrumblingOverlay breakProgress
    ) {
        super.extractRenderState(blockEntity, state, partialTicks, cameraPosition, breakProgress);
        if (state instanceof ChristmasBeaconRenderState christmasState) {
            christmasState.christmasBeacon =
                blockEntity.getBlockState().getBlock() == ModBlocks.getChristmasBlock("beacon");
        }
    }

    @Override
    public void submit(
        BeaconRenderState state,
        PoseStack poseStack,
        SubmitNodeCollector submitNodeCollector,
        CameraRenderState camera
    ) {
        if (!(state instanceof ChristmasBeaconRenderState christmasState)
            || !christmasState.christmasBeacon) {
            super.submit(state, poseStack, submitNodeCollector, camera);
            return;
        }

        int beamStart = 0;
        for (int i = 0; i < state.sections.size(); i++) {
            BeaconRenderState.Section section = state.sections.get(i);
            BeaconRenderer.submitBeaconBeam(
                poseStack,
                submitNodeCollector,
                CHRISTMAS_BEAM_TEXTURE,
                1.0F,
                state.animationTime,
                beamStart,
                i == state.sections.size() - 1 ? BeaconRenderer.MAX_RENDER_Y : section.height(),
                section.color(),
                BeaconRenderer.SOLID_BEAM_RADIUS * state.beamRadiusScale,
                BeaconRenderer.BEAM_GLOW_RADIUS * state.beamRadiusScale
            );
            beamStart += section.height();
        }
    }

    private static final class ChristmasBeaconRenderState extends BeaconRenderState {
        private boolean christmasBeacon;
    }
}
