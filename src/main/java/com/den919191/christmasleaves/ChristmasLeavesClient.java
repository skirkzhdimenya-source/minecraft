package com.den919191.christmasleaves;

import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.rendering.v1.LivingEntityRenderLayerRegistrationCallback;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderers;
import net.minecraft.client.renderer.entity.CatRenderer;
import net.minecraft.client.renderer.entity.WolfRenderer;
import net.fabricmc.fabric.api.client.particle.v1.ParticleProviderRegistry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.level.block.entity.ShulkerBoxBlockEntity;
import net.minecraft.world.level.block.entity.BeaconBlockEntity;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.LidBlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityType;

public final class ChristmasLeavesClient implements ClientModInitializer {
    @Override
    @SuppressWarnings("unchecked")
    public void onInitializeClient() {
        LivingEntityRenderLayerRegistrationCallback.EVENT.register(
            (entityType, entityRenderer, registrationHelper, context) -> {
                if (entityType == BuiltInRegistries.ENTITY_TYPE.getValue(Identifier.fromNamespaceAndPath("minecraft", "cat")) && entityRenderer instanceof CatRenderer catRenderer) {
                    registrationHelper.register(new ChristmasCatHatRenderLayer(catRenderer));
                }
                if (entityType == BuiltInRegistries.ENTITY_TYPE.getValue(Identifier.fromNamespaceAndPath("minecraft", "wolf")) && entityRenderer instanceof WolfRenderer wolfRenderer) {
                    registrationHelper.register(new ChristmasWolfHatRenderLayer(wolfRenderer));
                }
            }
        );
        BlockEntityType<ShulkerBoxBlockEntity> type =
            (BlockEntityType<ShulkerBoxBlockEntity>) (Object) BuiltInRegistries.BLOCK_ENTITY_TYPE.getValue(
                Identifier.fromNamespaceAndPath("minecraft", "shulker_box")
            );
        BlockEntityRenderers.register(type, ChristmasShulkerBoxRenderer::new);
        registerChestRenderer("chest");
        registerChestRenderer("trapped_chest");
        registerChestRenderer("ender_chest");
        registerBeaconRenderer();
        ChristmasBoatRenderers.register();
        ChristmasMinecartRenderers.register();
        ChristmasMobRenderers.register();
        ParticleProviderRegistry.getInstance().register(
            ModGarlandParticles.GARLAND_WIRE, GarlandParticle.Provider::new
        );
        ParticleProviderRegistry.getInstance().register(
            ModGarlandParticles.GARLAND_BULB, GarlandParticle.Provider::new
        );
    }

    @SuppressWarnings("unchecked")
    private static void registerBeaconRenderer() {
        BlockEntityType<BeaconBlockEntity> type =
            (BlockEntityType<BeaconBlockEntity>) (Object) BuiltInRegistries.BLOCK_ENTITY_TYPE.getValue(
                Identifier.fromNamespaceAndPath("minecraft", "beacon")
            );
        BlockEntityRenderers.register(type, context -> new ChristmasBeaconRenderer());
    }

    @SuppressWarnings("unchecked")
    private static <T extends BlockEntity & LidBlockEntity> void registerChestRenderer(String id) {
        BlockEntityType<T> type = (BlockEntityType<T>) (Object) BuiltInRegistries.BLOCK_ENTITY_TYPE.getValue(
            Identifier.fromNamespaceAndPath("minecraft", id)
        );
        BlockEntityRenderers.register(type, ChristmasChestRenderer::new);
    }
}
