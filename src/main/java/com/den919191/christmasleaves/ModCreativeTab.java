package com.den919191.christmasleaves;

import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

public final class ModCreativeTab {
    private static final ResourceKey<CreativeModeTab> KEY = ResourceKey.create(
        BuiltInRegistries.CREATIVE_MODE_TAB.key(), ChristmasLeaves.id("collection")
    );

    private static final CreativeModeTab TAB = CreativeModeTab.builder(CreativeModeTab.Row.TOP, 0)
        .icon(() -> {
            Item icon = ModBlocks.getChristmasBlockItem("spruce_leaves");
            return new ItemStack(icon == null ? Items.SPRUCE_LEAVES : icon);
        })
        .title(Component.translatable("itemGroup.christmas_leaves.collection"))
        .displayItems((params, output) -> {
            ModBlocks.allBlockItems().values().forEach(output::accept);
            output.accept(ModGarland.ITEM);
            output.accept(ModGarland.CONTINUATION_ITEM);
            ModItems.allItems().values().forEach(output::accept);
        })
        .build();

    public static void initialize() {
        Registry.register(BuiltInRegistries.CREATIVE_MODE_TAB, KEY, TAB);
    }

    private ModCreativeTab() {
    }
}
