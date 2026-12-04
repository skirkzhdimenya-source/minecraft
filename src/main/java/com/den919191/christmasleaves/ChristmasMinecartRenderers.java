package com.den919191.christmasleaves;

import net.minecraft.client.renderer.entity.EntityRenderers;

public final class ChristmasMinecartRenderers {
    public static void register() {
        EntityRenderers.register(
            ModMinecartEntities.get("chest_minecart"),
            ChristmasChestMinecartRenderer::new
        );
    }

    private ChristmasMinecartRenderers() {
    }
}
