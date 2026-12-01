package com.den919191.christmasleaves;

import net.fabricmc.fabric.api.itemgroup.v1.FabricCreativeModeTab;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.ItemStack;

public final class ModCreativeTab {
    private static final ResourceKey<CreativeModeTab> KEY = ResourceKey.create(
        BuiltInRegistries.CREATIVE_MODE_TAB.key(), ChristmasLeaves.id("collection")
    );

    private static final CreativeModeTab TAB = FabricCreativeModeTab.builder()
        .icon(() -> new ItemStack(ModBlocks.getChristmasBlockItem("spruce_leaves")))
        .title(Component.translatable("itemGroup.christmas_leaves.collection"))
        .displayItems((params, output) -> {
            ModBlocks.allBlockItems().values().forEach(output::accept);
            ModItems.allItems().values().forEach(output::accept);
        })
        .build();

    public static void initialize() {
        Registry.register(BuiltInRegistries.CREATIVE_MODE_TAB, KEY, TAB);
    }

    private ModCreativeTab() {
    }
}
