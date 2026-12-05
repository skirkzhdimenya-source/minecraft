package com.den919191.christmasleaves;

import net.fabricmc.api.ModInitializer;
import net.minecraft.resources.Identifier;

public final class ChristmasLeaves implements ModInitializer {
    public static final String MOD_ID = "christmas_leaves";

    @Override
    public void onInitialize() {
        ModBlocks.initialize();
        ModPottedFlowers.initialize();
        ModBoatEntities.initialize();
        ModMinecartEntities.initialize();
        ModChristmasMobs.initialize();
        ModItems.initialize();
        ChristmasMobSpawnEggs.register();
        ModGarland.initialize();
        ModTransmute.initialize();
        ModRecipes.initialize();
        ModCreativeTab.initialize();
    }

    public static Identifier id(String path) {
        return Identifier.fromNamespaceAndPath(MOD_ID, path);
    }
}
