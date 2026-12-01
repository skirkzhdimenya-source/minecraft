package com.den919191.christmasleaves;

import net.fabricmc.api.ClientModInitializer;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderers;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.world.level.block.entity.ShulkerBoxBlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityType;

public final class ChristmasLeavesClient implements ClientModInitializer {
    @Override
    @SuppressWarnings("unchecked")
    public void onInitializeClient() {
        BlockEntityType<ShulkerBoxBlockEntity> type =
            (BlockEntityType<ShulkerBoxBlockEntity>) (Object) BuiltInRegistries.BLOCK_ENTITY_TYPE.getValue(
                Identifier.fromNamespaceAndPath("minecraft", "shulker_box")
            );
        BlockEntityRenderers.register(type, ChristmasShulkerBoxRenderer::new);
    }
}
