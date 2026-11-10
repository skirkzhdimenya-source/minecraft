package com.den919191.christmasleaves;

import java.util.function.Function;

import net.fabricmc.fabric.api.creativetab.v1.CreativeModeTabEvents;
import net.fabricmc.fabric.api.registry.FlammableBlockRegistry;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.references.BlockItemId;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.sounds.AmbientLeavesBlockSoundPlayer;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.storage.loot.providers.number.ints.ContextIntProviders;

public final class ModBlocks {
    public static final Block CHRISTMAS_SPRUCE_LEAVES = register(
        ModBlockItemIds.CHRISTMAS_SPRUCE_LEAVES,
        properties -> new LeavesBlock(AmbientLeavesBlockSoundPlayer.noAmbientSound(), properties),
        BlockBehaviour.Properties.ofFullCopy(Blocks.SPRUCE_LEAVES)
    );

    private static Block register(
        BlockItemId id,
        Function<BlockBehaviour.Properties, Block> blockFactory,
        BlockBehaviour.Properties properties
    ) {
        Block block = register(id.block(), blockFactory, properties);
        Item.Properties itemProperties = new Item.Properties()
            .useBlockDescriptionPrefix()
            .compostable(ContextIntProviders.COMPOSTABLE_LOW)
            .setId(id.item());
        BlockItem blockItem = new BlockItem(block, itemProperties);
        Registry.register(BuiltInRegistries.ITEM, id.item(), blockItem);
        return block;
    }

    private static Block register(
        ResourceKey<Block> id,
        Function<BlockBehaviour.Properties, Block> blockFactory,
        BlockBehaviour.Properties properties
    ) {
        Block block = blockFactory.apply(properties.setId(id));
        return Registry.register(BuiltInRegistries.BLOCK, id, block);
    }

    public static void initialize() {
        FlammableBlockRegistry.getDefaultInstance().add(CHRISTMAS_SPRUCE_LEAVES, 30, 60);
        CreativeModeTabEvents.modifyOutputEvent(CreativeModeTabs.NATURAL_BLOCKS).register(entries ->
            entries.accept(CHRISTMAS_SPRUCE_LEAVES.asItem())
        );
    }

    private ModBlocks() {
    }
}
