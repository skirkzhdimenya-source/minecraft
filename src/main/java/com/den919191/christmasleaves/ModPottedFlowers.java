package com.den919191.christmasleaves;

import java.util.LinkedHashMap;
import java.util.Map;

import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockBehaviour;

public final class ModPottedFlowers {
    private static final Map<Block, Block> BY_FLOWER = new LinkedHashMap<>();

    public static void initialize() {
        for (String flowerId : ModBlocks.FLOWERS) {
            Block flower = ModBlocks.getChristmasBlock(flowerId);
            Block vanillaPotted = BuiltInRegistries.BLOCK.getValue(
                Identifier.fromNamespaceAndPath("minecraft", "potted_" + flowerId)
            );
            Identifier id = ChristmasLeaves.id("christmas_potted_" + flowerId);
            ResourceKey<Block> key = ResourceKey.create(BuiltInRegistries.BLOCK.key(), id);
            BlockBehaviour.Properties properties = BlockBehaviour.Properties.ofFullCopy(vanillaPotted).setId(key);
            Block potted = new ChristmasPottedFlowerBlock(flower, properties);
            Registry.register(BuiltInRegistries.BLOCK, key, potted);
            BY_FLOWER.put(flower, potted);
        }
    }

    public static Block getForFlower(Block flower) {
        return BY_FLOWER.get(flower);
    }

    private ModPottedFlowers() {
    }
}
