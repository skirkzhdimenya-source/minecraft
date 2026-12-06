package com.den919191.christmasleaves;

import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.references.BlockItemId;
import net.minecraft.resources.Identifier;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;

public final class ModGarland {
    public static Block BLOCK;
    public static Item ITEM;
    public static Block CONTINUATION_BLOCK;
    public static Item CONTINUATION_ITEM;

    public static void initialize() {
        ModGarlandParticles.initialize();
        Identifier id = ChristmasLeaves.id("christmas_garland");
        BlockItemId pair = BlockItemId.create(id, id);

        BlockBehaviour.Properties blockProperties = BlockBehaviour.Properties.of()
            .setId(pair.block())
            .strength(0.2F)
            .noCollision()
            .noOcclusion()
            .sound(SoundType.VINE)
            .lightLevel(state -> 15);

        BLOCK = Registry.register(
            BuiltInRegistries.BLOCK,
            pair.block(),
            new ChristmasGarlandBlock(blockProperties)
        );

        Item.Properties itemProperties = new Item.Properties()
            .setId(pair.item())
            .useBlockDescriptionPrefix();

        ITEM = Registry.register(
            BuiltInRegistries.ITEM,
            pair.item(),
            new BlockItem(BLOCK, itemProperties)
        );

        Identifier continuationId = ChristmasLeaves.id("christmas_garland_continuation");
        BlockItemId continuationPair = BlockItemId.create(continuationId, continuationId);
        BlockBehaviour.Properties continuationProperties = BlockBehaviour.Properties.of()
            .setId(continuationPair.block())
            .strength(0.2F)
            .noCollision()
            .noOcclusion()
            .sound(SoundType.VINE)
            .lightLevel(state -> 15);
        CONTINUATION_BLOCK = Registry.register(
            BuiltInRegistries.BLOCK,
            continuationPair.block(),
            new ChristmasGarlandContinuationBlock(continuationProperties)
        );
        Item.Properties continuationItemProperties = new Item.Properties()
            .setId(continuationPair.item())
            .useBlockDescriptionPrefix();
        CONTINUATION_ITEM = Registry.register(
            BuiltInRegistries.ITEM,
            continuationPair.item(),
            new BlockItem(CONTINUATION_BLOCK, continuationItemProperties)
        );
    }

    private ModGarland() {
    }
}
