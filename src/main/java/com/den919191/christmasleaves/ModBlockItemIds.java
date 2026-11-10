package com.den919191.christmasleaves;

import net.minecraft.references.BlockItemId;
import net.minecraft.resources.Identifier;

public final class ModBlockItemIds {
    public static final BlockItemId CHRISTMAS_SPRUCE_LEAVES = create("christmas_spruce_leaves");

    private static BlockItemId create(String name) {
        Identifier id = ChristmasLeaves.id(name);
        return BlockItemId.create(id, id);
    }

    private ModBlockItemIds() {
    }
}
